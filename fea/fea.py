# fea/fea.py -- MIT, stdlib, no I/O.
# FEA x web3node. Linear-elastic 2D truss, small
# systems, deterministic. Structured model in,
# quantized receipt out. No numpy, no SVD.
# Web3node split: element stress SIGN is trit
# (+1 tension / -1 compression / 0 deadband),
# magnitude milli-MPa kept outside trit, never
# prob off trit. Trit dim64, scorer 11dot-9ham
# gate-320 etched/photon/passed, tie photon-held.
# Flagstaff 6-vote pore deny=held, close-linked.
# Honest: bench solver, not certified FEA, no
# nonlinear/contact/buckling/fatigue. Singular =
# mechanism, refused, never regularized silently.
import hashlib
import json
import math

FLAGS = {"mint": False, "socket": False, "fetch": False,
         "model_pull": False, "ue5_launch": False,
         "ml_kem": False, "train": False,
         "actuate": False, "spawn": False,
         "render": False}
JUNIOR_SVD = 0
PROTOCOL = "goldend-osai-omega/1"
RATE_MILLI = 50
GATE = -320
DIM = 64
STATUS = "bench_protocol_not_trained_not_future_proof"
SLOT = 13  # web3node, registry 28 / 22 pin:live
VOTES = ("v1_model_sealed", "v2_solver_stdlib",
         "v3_supports_present", "v4_within_watts",
         "v5_no_arena", "v6_receipt_ready")


def _int(v, name):
    if isinstance(v, bool) or not isinstance(v, int):
        raise ValueError("int only: " + name)
    return v


def validate(nodes, elems, loads, fixed):
    """nodes [(x_milli,y_milli)], elems [(a,b,
    area_milli_mm2,E_mpa)], loads {node:(fx_mN,
    fy_mN)}, fixed {(node,axis0/1)}. Exact ints."""
    if len(nodes) < 2 or not elems or not fixed:
        raise ValueError("nodes/elems/fixed required")
    nodes = [tuple(_int(c, "node") for c in n)
             for n in nodes]
    if any(len(n) != 2 for n in nodes):
        raise ValueError("node xy")
    out_e = []
    for a, b, area, e_mod in elems:
        a, b = _int(a, "a"), _int(b, "b")
        area, e_mod = _int(area, "area"), _int(e_mod, "E")
        if a == b or not (0 <= a < len(nodes)) \
                or not (0 <= b < len(nodes)):
            raise ValueError("element nodes")
        if area <= 0 or e_mod <= 0:
            raise ValueError("area/E positive")
        if nodes[a] == nodes[b]:
            raise ValueError("zero-length element")
        out_e.append((a, b, area, e_mod))
    out_l = {}
    for node, f in loads.items():
        node = _int(node, "load node")
        if not (0 <= node < len(nodes)) or len(f) != 2:
            raise ValueError("load node")
        out_l[node] = tuple(_int(c, "load") for c in f)
    out_f = set()
    for node, axis in fixed:
        node, axis = _int(node, "fixed"), _int(axis, "axis")
        if not (0 <= node < len(nodes)) \
                or axis not in (0, 1):
            raise ValueError("fixed dof")
        out_f.add((node, axis))
    return nodes, out_e, out_l, out_f


def _solve(mat, rhs):
    """Gaussian elimination, partial pivot. Singular
    refused: mechanism, no silent regularization."""
    n = len(rhs)
    aug = [row[:] + [rhs[i]] for i, row in enumerate(mat)]
    scale = max((abs(v) for row in mat for v in row),
                default=0.0)
    if scale == 0:
        raise ValueError("singular: mechanism")
    for col in range(n):
        piv = max(range(col, n),
                  key=lambda r: abs(aug[r][col]))
        if abs(aug[piv][col]) < scale * 1e-12:
            raise ValueError("singular: mechanism")
        aug[col], aug[piv] = aug[piv], aug[col]
        for r in range(col + 1, n):
            f = aug[r][col] / aug[col][col]
            for c in range(col, n + 1):
                aug[r][c] -= f * aug[col][c]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (aug[i][n] - sum(aug[i][j] * x[j]
                for j in range(i + 1, n))) / aug[i][i]
    return x


def solve(nodes, elems, loads, fixed,
          deadband_milli_mpa=1000):
    """Returns quantized ints only: disp micro-mm,
    stress milli-MPa, sign trit separate.
    Float stays internal, never in seals."""
    nodes, elems, loads, fixed = validate(
        nodes, elems, loads, fixed)
    ndof = 2 * len(nodes)
    stiff = [[0.0] * ndof for _ in range(ndof)]
    geom = []
    for a, b, area_m, e_mod in elems:
        dx = (nodes[b][0] - nodes[a][0]) / 1000.0
        dy = (nodes[b][1] - nodes[a][1]) / 1000.0
        length = math.hypot(dx, dy)
        cx, cy = dx / length, dy / length
        k = e_mod * (area_m / 1000.0) / length  # N/mm
        geom.append((length, cx, cy))
        dofs = (2 * a, 2 * a + 1, 2 * b, 2 * b + 1)
        d = (cx, cy, -cx, -cy)
        for i in range(4):
            for j in range(4):
                stiff[dofs[i]][dofs[j]] += k * d[i] * d[j]
    force = [0.0] * ndof
    for node, (fx, fy) in loads.items():
        force[2 * node] += fx / 1000.0
        force[2 * node + 1] += fy / 1000.0
    free = [i for i in range(ndof)
            if (i // 2, i % 2) not in fixed]
    disp = [0.0] * ndof
    if free:
        sol = _solve([[stiff[i][j] for j in free]
                      for i in free],
                     [force[i] for i in free])
        for i, v in zip(free, sol):
            disp[i] = v
    stress, trits = [], []
    for (a, b, area_m, e_mod), (length, cx, cy) in \
            zip(elems, geom):
        elong = ((disp[2 * b] - disp[2 * a]) * cx
                 + (disp[2 * b + 1] - disp[2 * a + 1]) * cy)
        s_milli = round(e_mod * elong / length * 1000)
        stress.append(s_milli)
        trits.append(1 if s_milli > deadband_milli_mpa
                     else -1 if s_milli
                     < -deadband_milli_mpa else 0)
    # equilibrium residual on free dofs, milli-N
    resid = 0
    for i in free:
        r = sum(stiff[i][j] * disp[j]
                for j in range(ndof)) - force[i]
        resid = max(resid, abs(round(r * 1000)))
    return {"disp_micro": [round(d * 1_000_000)
                           for d in disp],
            "stress_milli_mpa": stress,
            "trits": trits,
            "max_abs_stress_milli_mpa":
                max((abs(s) for s in stress), default=0),
            "residual_milli_n": resid}


def vec(trits):
    """Trit dim64 folded from element sign trits."""
    if not trits or any(t not in (-1, 0, 1)
                        for t in trits):
        raise ValueError("trits")
    return [trits[(j * 7 + j // 8) % len(trits)]
            if (j % 5) else 0 for j in range(DIM)]


def score(a, b):
    if len(a) != DIM or len(b) != DIM:
        raise ValueError("trit dim64 only")
    dot = sum(x * y for x, y in zip(a, b))
    ham = sum(abs(x - y) for x, y in zip(a, b))
    return 11 * dot - 9 * ham


def classify(s, margin=0):
    """Gate-320. Tie/margin0 = photon-held."""
    if s >= GATE and margin > 0:
        return "etched"
    if s >= GATE:
        return "photon"
    return "passed"


def _close(body, prev):
    raw = (prev + "|" + json.dumps(
        body, sort_keys=True)).encode()
    return hashlib.sha256(raw).hexdigest()


def plan(nodes, elems, loads, fixed, have,
         watts_mw=0, prev="0" * 64):
    """Pore-gated receipt. Deny=held, still solved
    and ledgered, never actuated/rendered."""
    sol = solve(nodes, elems, loads, fixed)
    v = vec(sol["trits"])
    s = score(v, [0] * DIM)
    votes = {k: (k in have) for k in VOTES}
    if watts_mw > 45000:
        votes["v4_within_watts"] = False
    allow = all(votes.values())
    body = {"schema": "fea-web3node/1", "slot": SLOT,
            "nodes": [list(n) for n in nodes],
            "elems": [list(e) for e in elems],
            "solution": sol, "vec": v,
            "score_vs_zero": s, "gate": GATE,
            "class": classify(s, margin=abs(s - GATE)),
            "votes": votes, "allow": allow,
            "state": "staged" if allow else "held",
            "run": "solve_only", "render": "skip_absent",
            "glb_claim": False, "watts_mw": watts_mw,
            "watts_measured": False, "prev": prev,
            "flags": dict(FLAGS), "svd": JUNIOR_SVD,
            "status": STATUS}
    body["close_256"] = _close(body, prev)
    body["close"] = body["close_256"][:16]
    return body


def deformed_milli(nodes, sol, exaggerate=1):
    """Deformed node milli-mm for CAD189 emit.
    Exaggeration labelled by caller, receipt only."""
    _int(exaggerate, "exaggerate")
    out = []
    for i, (x, y) in enumerate(nodes):
        out.append([x + sol["disp_micro"][2 * i]
                    * exaggerate // 1000,
                    y + sol["disp_micro"][2 * i + 1]
                    * exaggerate // 1000])
    return out


def bench(n=400):
    """Synthetic labelled truss sweep."""
    nodes = [(0, 0), (1000000, 0), (1000000, 1000000),
             (0, 1000000)]
    elems = [(0, 1, 100000, 200000),
             (1, 2, 100000, 200000),
             (2, 3, 100000, 200000),
             (3, 0, 100000, 200000),
             (0, 2, 100000, 200000)]
    fixed = {(0, 0), (0, 1), (3, 0), (3, 1)}
    staged = held = etched = 0
    prev = "0" * 64
    for i in range(n):
        loads = {2: (0, -(1000000 + i * 1000))}
        have = set(VOTES)
        if i % 10 == 9:
            have.discard("v3_supports_present")
        job = plan(nodes, elems, loads, fixed, have,
                   prev=prev)
        prev = job["close_256"]
        staged += job["state"] == "staged"
        held += job["state"] == "held"
        etched += job["class"] == "etched"
    return {"n": n, "staged": staged, "held": held,
            "etched": etched, "close": prev[:16],
            "evidence": "synthetic_labelled"}


if __name__ == "__main__":
    print(json.dumps(bench(), sort_keys=True))
