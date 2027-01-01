# SPDX-License-Identifier: MIT
"""fab250 - JuniorMCE print/robotics rails interop research.

Cloud: research against JuniorMCE 3D printing
hardware and robotics previous iterations pulls
for rails interoperability across suite and IRL
workflows.

Answer codified: one packet rail, many operator
processes. JuniorMCE/JuniorHome owns integer
records, plane identity, timing/power budgets,
license/process boundaries and receipts. It does
not own slicer, printer firmware, ROS graph,
servo loop, resin process or robot motion.
Those stay operator/file/separate-process nodes;
physical actuation is held in this module.

Previous pulls aligned, none rewritten:
Omega/Land G-code dry-run hash only; CAD189
structured ops + GPL worker text; FEA190;
plugin192 manifest/process boundary; MCE187
EtherCAT/CAN FD/RS485/ROS2 layers; DEV188
proof-gated roadmap; rails163/247 board rails;
edge210 MCP/loopback; rooms246 SceneForge
bounds; protect245 held actions/personal keys.

IRL shape: CAD -> FEA -> 3MF/STL -> operator
slicer -> hashed job file -> operator printer
handoff -> wash/cure or FDM removal -> inspect
-> optional robot-cell packet. Sensors return
as MCE temporals/actives telemetry. A printer
is a machine power domain, not silently folded
into the 45W edge envelope: Mars-class MSLA
24V/3A supply is 72W nameplate, operator mains,
labelled separately; edge compute/sensors/rails
still deny-not-trim above 45W.

Architecture: 6 planes os/vault/notes/media/
cad/stock, present_mask absent null; MCE
strand-qualified temporals/actives, bare
refused; dim64 trit, junior_absmean Winsor-P95
strict deadband, magnitude milli outside, hard
split_id; uint64 masks, scorer 11dot-9ham
gate-320 margin0 tie photon-held; Gaia I2_S
0x24 internal / MS 0x49 export-labelled;
vote_mask pore candidate deny=held not wired;
summary close=None not a record; seal once;
float/bool refused in, bools boundary only;
probe skip_absent; goldend slot28 consumed
never forked, registry 28/22, JUNIOR_SVD=0,
train=false, weights/hardware absent here.
MIT stdlib pure no I/O. Copy anywhere:
  python3 fab.py
  python3 -m unittest test_fab
AS IS, not responsible. Not manufacturing,
robotics, electrical, chemical or safety advice.
Verify independently; if unsure, do not print,
wire, cure, or run motion hardware.
"""
from __future__ import annotations
import hashlib, json
from collections import namedtuple
SCHEMA = "fab-interop/1"; RECORD = "juniorllm-inference-run/1"
DIM = 64; GATE = -320; FULL = (1 << DIM) - 1
ENVELOPE_MW = 45000; RATE_MILLI = 50
PLANES = ("os", "vault", "notes", "media", "cad", "stock")
STRANDS = ("temporals", "actives")
FLAG_NAMES = ("actuate", "advice", "executed", "fetch", "flash",
 "mint", "ml_kem", "model_pull", "print_start", "render_claim",
 "socket", "train", "ue5_launch", "wired")
# node -> kind, plane, strand, license, process, cycle_us, actuation
# license: mit/open_spec vendored-or-spec; gpl/agpl/apache/
# proprietary/unknown are never vendored into this MIT host.
NODES = {
 "cad_ops":      ("design", "cad", "actives", "mit", "host", 0, "none"),
 "fea":          ("design", "cad", "temporals", "mit", "host", 0, "none"),
 "sceneforge":   ("design", "media", "actives", "mit", "host", 0, "none"),
 "openscad":     ("design", "cad", "actives", "gpl", "operator", 0, "file"),
 "blender":      ("design", "media", "actives", "gpl", "operator", 0, "file"),
 "slicer_fdm":   ("slice", "cad", "temporals", "gpl", "operator", 0, "file"),
 "slicer_resin": ("slice", "cad", "temporals", "proprietary", "operator", 0, "file"),
 "octoprint":    ("host", "os", "temporals", "agpl", "operator", 0, "packet"),
 "moonraker":    ("host", "os", "temporals", "gpl", "operator", 0, "packet"),
 "prusalink":    ("host", "os", "temporals", "gpl", "operator", 0, "packet"),
 "vendor_cloud": ("host", "os", "temporals", "proprietary", "cloud", 0, "packet"),
 "msla_usb":     ("print", "cad", "temporals", "proprietary", "file", 0, "file"),
 "msla_wifi":    ("print", "cad", "temporals", "proprietary", "operator", 0, "packet"),
 "fdm_serial":   ("print", "cad", "temporals", "gpl", "operator", 0, "packet"),
 "wash_cure":    ("post", "stock", "temporals", "proprietary", "operator", 0, "physical"),
 "inspect":      ("post", "notes", "actives", "mit", "host", 0, "none"),
 "ros2_plan":    ("robot", "os", "temporals", "apache", "operator", 10000, "packet"),
 "ethercat":     ("robot", "os", "temporals", "gpl", "operator", 1000, "packet"),
 "can_fd":       ("robot", "os", "temporals", "open_spec", "operator", 5000, "packet"),
 "canopen":      ("robot", "os", "temporals", "apache", "operator", 5000, "packet"),
 "rs485":        ("robot", "os", "temporals", "open_spec", "operator", 20000, "packet"),
 "drive_mcu":    ("robot", "os", "actives", "proprietary", "operator", 100, "physical"),
 "gpio":         ("sensor", "os", "actives", "mit", "host", 0, "none"),
 "i2c":          ("sensor", "vault", "temporals", "mit", "host", 0, "none"),
 "spi":          ("sensor", "notes", "temporals", "mit", "host", 0, "none"),
 "uart":         ("sensor", "media", "temporals", "mit", "host", 0, "none"),
 "pwm":          ("sensor", "cad", "temporals", "mit", "host", 0, "none"),
 "usbc_pd":      ("sensor", "stock", "actives", "mit", "host", 0, "none"),
}
NODE_ORDER = tuple(NODES)
FORMATS = ("scad", "stl", "3mf", "glb", "gcode", "resin_slice",
           "jsonl", "receipt")
# format -> formats it may become at the next node. GLB is a
# scene/inspect surface, never a direct print job. A resin
# slice is machine/slicer-specific; it is not G-code.
FLOW = {
 "scad": ("stl", "3mf", "glb"),
 "stl": ("3mf", "gcode", "resin_slice"),
 "3mf": ("stl", "gcode", "resin_slice"),
 "glb": ("stl", "3mf", "receipt"),
 "gcode": ("receipt", "jsonl"),
 "resin_slice": ("receipt", "jsonl"),
 "jsonl": ("receipt",),
 "receipt": (),
}
ALLOWED = ("audit", "describe", "export_local", "paper", "plan",
           "probe", "receipt", "score", "sim")
HELD = ("actuate", "advice", "bind_public", "delete", "docker_sock",
 "executed", "fetch", "flash", "motion", "open_device",
 "print_start", "socket", "train", "wired", "write")
PERSONAL = ("address", "driver", "email", "name", "owner",
            "phone", "plate", "vin")
CAND = {"margin_thr": 40, "edge_warn_mw": 40000,
        "servo_max_us": 1000, "plan_min_us": 10000}
SEALED = {"gate": GATE, "train": False, "actuate": False,
          "print_start": False, "junior_svd": 0,
          "envelope_mw": ENVELOPE_MW}
Step = namedtuple("Step", "node fmt_in fmt_out edge_mw machine_mw "
                  "cycle_us jitter_us checks value_milli")
Work = namedtuple("Work", "steps packet scores best margin "
                  "edge_mw machine_mw vote decision split_id")
State = namedtuple("State", "prev_close step")
GENESIS = "0" * 64

def _int(v, name, lo=None, hi=None):
    if isinstance(v, bool) or not isinstance(v, int):
        raise ValueError(name + " int required")
    if lo is not None and v < lo: raise ValueError(name + " low")
    if hi is not None and v > hi: raise ValueError(name + " high")
    return v

def _name(v, table, what):
    if not isinstance(v, str) or v not in table:
        raise ValueError("unknown " + what)
    return v

def strand(name):
    if not isinstance(name, str): raise ValueError("strand str")
    n = name.strip().lower()
    if n == "mce":
        raise ValueError("bare MCE refused: qualify temporals|actives")
    if n.startswith("mce:"): n = n[4:]
    if n not in STRANDS: raise ValueError("unknown MCE strand")
    return n

def variables(over=None):
    v = dict(CAND)
    for k, val in (over or {}).items():
        if k in SEALED: raise ValueError("sealed " + k)
        if k not in CAND: raise ValueError("unknown var " + k)
        v[k] = _int(val, k, 0, 10 ** 9)
    return v

def describe(node=None):
    """Interop catalog. Descriptors only; nothing is opened."""
    names = NODE_ORDER if node is None else (_name(node, NODES, "node"),)
    out = []
    for n in names:
        kind, plane, st, lic, proc, cycle, act = NODES[n]
        out.append({"tool": "fab." + n, "node": n, "kind": kind,
         "plane": plane, "strand": "mce:" + st, "license": lic,
         "process": proc, "cycle_us": cycle, "actuation": act,
         "vendorable_mit": lic == "mit",
         "probe": "skip_absent", "parity_required": True,
         "flags": {k: False for k in FLAG_NAMES}})
    return out

def probe(name):
    """Crash-safe: never imports, spawns, or opens hardware."""
    _name(name, NODES, "node")
    return {"probe": name, "state": "skip_absent",
            "parity_required": True, "opened": False,
            "hardware_present": False}

def protect(action, payload=None):
    if not isinstance(action, str): raise ValueError("action str")
    a = action.strip().lower(); hits = []
    if isinstance(payload, dict):
        hits = sorted(k for k in payload
                      if str(k).lower() in PERSONAL)
    if hits: return {"action": a, "class": "held",
                     "reason": "personal_key", "hits": hits}
    if a in HELD: return {"action": a, "class": "held",
                          "reason": "sealed", "hits": []}
    if a in ALLOWED: return {"action": a, "class": "etched",
                             "reason": "read_only", "hits": []}
    return {"action": a, "class": "photon",
            "reason": "unknown_action", "hits": []}

def step(raw):
    """Validate one workflow step dict -> Step tuple. Ints only."""
    if not isinstance(raw, dict): raise ValueError("step dict")
    bad = sorted(k for k in raw if str(k).lower() in PERSONAL)
    if bad: raise ValueError("personal key refused")
    node = _name(raw.get("node"), NODES, "node")
    fmt_in = _name(raw.get("fmt_in", "receipt"), FLOW, "fmt_in")
    fmt_out = _name(raw.get("fmt_out", "receipt"), FLOW, "fmt_out")
    return Step(node, fmt_in, fmt_out,
        _int(raw.get("edge_mw", 0), "edge_mw", 0, 10 ** 6),
        _int(raw.get("machine_mw", 0), "machine_mw", 0, 10 ** 6),
        _int(raw.get("cycle_us", NODES[node][5]), "cycle_us",
             0, 10 ** 7),
        _int(raw.get("jitter_us", 0), "jitter_us", 0, 10 ** 7),
        _int(raw.get("checks", 0), "checks", 0, 5),
        _int(raw.get("value_milli", 0), "value_milli",
             -10 ** 6, 10 ** 6))

def quantize(series):
    """junior_absmean Winsor-P95, strict deadband -> masks,gamma."""
    vals = [_int(v, "milli") for v in series]
    if len(vals) != DIM: raise ValueError("dim64 required")
    cap = sorted(abs(v) for v in vals)[(95 * DIM) // 100 - 1]
    capped = [max(-cap, min(cap, v)) for v in vals]
    total = sum(abs(v) for v in capped); pos = neg = 0
    for j, v in enumerate(capped):
        if total and 2 * abs(v) * DIM > total:
            if v > 0: pos |= 1 << j
            elif v < 0: neg |= 1 << j
    return pos, neg, total * 1000 // DIM

def packet(steps):
    """Deterministic milli series from step codes -> trit packet."""
    a = sum((NODE_ORDER.index(s.node) + 1) * 131 +
            FORMATS.index(s.fmt_out) * 17 for s in steps)
    b = sum(s.edge_mw // 1000 + s.machine_mw // 1000 +
            s.value_milli for s in steps)
    series = [(((j + 1) * a + b) % 2000) - 1000
              for j in range(DIM)]
    return quantize(series)

def score(qpos, qneg, pos, neg):
    """11dot-9ham via masks: 11A-29O-9Z, Z one-zero only."""
    agree = ((qpos & pos) | (qneg & neg)).bit_count()
    oppose = ((qpos & neg) | (qneg & pos)).bit_count()
    one_zero = DIM - agree - oppose - \
        ((FULL ^ qpos ^ qneg) & (FULL ^ pos ^ neg)).bit_count()
    return 11 * agree - 29 * oppose - 9 * one_zero

def pack(pos, neg, ms=False):
    """Gaia I2_S 0x24 internal; ms=True MS 0x49 export-labelled."""
    out = bytearray()
    for base in range(0, DIM, 4):
        byte = 0
        for k in range(4):
            j = base + k
            t = 1 if pos >> j & 1 else (-1 if neg >> j & 1 else 0)
            code = ({0: 1, 1: 2, -1: 0} if ms
                    else {0: 0, 1: 1, -1: 2})[t]
            byte |= code << (2 * k)
        out.append(byte)
    return bytes(out).hex()

def _flow_ok(steps):
    for i, s in enumerate(steps):
        if s.fmt_in != s.fmt_out and \
                s.fmt_out not in FLOW[s.fmt_in]:
            return False
        if i and steps[i - 1].fmt_out != s.fmt_in:
            return False
    return True

def _license_ok(steps):
    for s in steps:
        lic, proc = NODES[s.node][3], NODES[s.node][4]
        if lic in ("gpl", "agpl", "apache", "proprietary") \
                and proc == "host":
            return False
        if proc == "cloud":
            return False
    return True

def _timing_ok(steps, v):
    for s in steps:
        kind = NODES[s.node][0]
        if s.node in ("ethercat", "drive_mcu") and \
                s.cycle_us + s.jitter_us > v["servo_max_us"]:
            return False
        if s.node == "ros2_plan" and s.cycle_us < v["plan_min_us"]:
            return False
        if kind == "robot" and s.cycle_us == 0:
            return False
    return True

def prepare(raw_steps, split_id, query=None):
    if not isinstance(split_id, str) or not split_id:
        raise ValueError("split_id hard required")
    steps = tuple(step(r) for r in raw_steps)
    if not steps: raise ValueError("steps required")
    pkt = packet(steps)
    if query is None:
        qpos, qneg = pkt[0], pkt[1]
    else:
        qpos, qneg = query
        _int(qpos, "qpos", 0, FULL); _int(qneg, "qneg", 0, FULL)
        if qpos & qneg: raise ValueError("query masks overlap")
    # Score the workflow packet against per-plane presence:
    # present plane rows are the packet, absent rows score null
    # in the record and never enter as measured zero.
    present = 0
    for s in steps:
        present |= 1 << PLANES.index(NODES[s.node][1])
    scores = []
    for i in range(6):
        if not present >> i & 1:
            scores.append(None); continue
        pp, pn = pkt[0], pkt[1]
        for j in range(i, DIM, 13 + i):
            pp &= ~(1 << j); pn &= ~(1 << j)
        scores.append(score(qpos, qneg, pp, pn))
    scores = tuple(scores)
    return steps, pkt, scores, split_id

def step_ingest(raw_steps, split_id, query=None):
    steps, pkt, scores, sid = prepare(raw_steps, split_id, query)
    return Work(steps, pkt, scores, -1, 0, 0, 0, 0, "open", sid)

def step_score(w):
    live = [(s, i) for i, s in enumerate(w.scores) if s is not None]
    live.sort(key=lambda x: (-x[0], x[1]))
    best = live[0][1]
    margin = live[0][0] - live[1][0] if len(live) > 1 \
        else live[0][0] - GATE
    return w._replace(best=best, margin=margin)

def step_pore(w, over=None):
    v = variables(over)
    edge = sum(s.edge_mw for s in w.steps)
    machine = sum(s.machine_mw for s in w.steps)
    vote = 0
    vote |= 1 << 0  # nodes/formats known (validated)
    if _license_ok(w.steps): vote |= 1 << 1
    if _flow_ok(w.steps): vote |= 1 << 2
    if _timing_ok(w.steps, v): vote |= 1 << 3
    if edge <= ENVELOPE_MW: vote |= 1 << 4
    # Physical nodes need full operator checks and still do
    # not actuate here; incomplete checks deny the pore.
    if all(NODES[s.node][6] != "physical" or s.checks == 5
           for s in w.steps):
        vote |= 1 << 5
    return w._replace(edge_mw=edge, machine_mw=machine, vote=vote)

def step_decide(w, over=None):
    v = variables(over)
    physical = any(NODES[s.node][6] == "physical"
                   for s in w.steps)
    if w.vote != 63 or physical: d = "held"
    elif w.scores[w.best] < GATE: d = "passed"
    elif w.margin == 0 or w.edge_mw > v["edge_warn_mw"]: d = "photon"
    elif w.margin < v["margin_thr"]: d = "photon"
    else: d = "etched"
    return w._replace(decision=d)

def _seal(body):
    raw = json.dumps(body, sort_keys=True,
                     separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()

def step_record(w, state=None):
    st = state or State(GENESIS, 0)
    pos, neg, gamma = w.packet
    present = 0
    for s in w.steps:
        present |= 1 << PLANES.index(NODES[s.node][1])
    body = {"schema": RECORD, "source": SCHEMA,
     "plane": PLANES[w.best], "present_mask": present,
     "steps": [{"node": s.node, "kind": NODES[s.node][0],
       "plane": NODES[s.node][1],
       "strand": "mce:" + NODES[s.node][2],
       "license": NODES[s.node][3], "process": NODES[s.node][4],
       "actuation": NODES[s.node][6], "fmt_in": s.fmt_in,
       "fmt_out": s.fmt_out, "edge_mw": s.edge_mw,
       "machine_mw": s.machine_mw, "cycle_us": s.cycle_us,
       "jitter_us": s.jitter_us, "checks": s.checks}
      for s in w.steps],
     "split_id": w.split_id, "packed_i2s": pack(pos, neg),
     "packed_ms_export": pack(pos, neg, True),
     "pos_mask": pos, "neg_mask": neg, "gamma_milli": gamma,
     "scores": list(w.scores), "best": w.best,
     "margin": w.margin, "edge_mw": w.edge_mw,
     "machine_mw": w.machine_mw, "envelope_mw": ENVELOPE_MW,
     "machine_domain": "operator_mains_labelled",
     "vote_mask": w.vote, "decision": w.decision,
     "gate": GATE, "float_bytes": 0, "trit_bytes": 16,
     "weights_absent": True, "hardware_present": False,
     "prev_close": st.prev_close, "step": st.step,
     "flags": {k: False for k in FLAG_NAMES}, "junior_svd": 0}
    close = _seal(body)
    rec = dict(body, close=close, close_256=close,
               close_formula_id="sha256(canon-json-sort-keys)/1")
    return rec, State(close, st.step + 1)

def run(raw_steps, split_id, query=None, over=None, state=None):
    w = step_decide(step_pore(step_score(
        step_ingest(raw_steps, split_id, query)), over), over)
    return step_record(w, state)

def summary(raw_steps, split_id, query=None, over=None):
    """Screening path: no dict record, no seal. Not a record."""
    w = step_decide(step_pore(step_score(
        step_ingest(raw_steps, split_id, query)), over), over)
    return {"decision": w.decision, "best": w.best,
            "margin": w.margin, "vote_mask": w.vote,
            "edge_mw": w.edge_mw, "machine_mw": w.machine_mw,
            "close": None, "record": False}

def batch(plans, split_id, over=None):
    return [summary(p, split_id, over=over) for p in plans]

def verify(rec):
    body = {k: v for k, v in rec.items()
            if k not in ("close", "close_256", "close_formula_id")}
    return _seal(body) == rec.get("close") == rec.get("close_256")

def telemetry(rec):
    """desktop216 one-tab row."""
    return {"tab": "fab", "plane": rec["plane"],
     "present_mask": rec["present_mask"],
     "decision": rec["decision"], "vote_mask": rec["vote_mask"],
     "edge_mw": rec["edge_mw"], "machine_mw": rec["machine_mw"],
     "float_bytes": 0, "trit_bytes": rec["trit_bytes"],
     "weights_absent": True, "train": False, "junior_svd": 0}

# IRL workflow templates: packet/file handoffs only. Physical
# wash/cure and drive rows assess as held, by design.
WORKFLOWS = {
 "msla_ir": (
  {"node": "cad_ops", "fmt_in": "scad", "fmt_out": "3mf",
   "edge_mw": 8000, "checks": 5},
  {"node": "fea", "fmt_in": "3mf", "fmt_out": "3mf",
   "edge_mw": 8000, "checks": 5},
  {"node": "slicer_resin", "fmt_in": "3mf",
   "fmt_out": "resin_slice", "edge_mw": 0, "checks": 5},
  {"node": "msla_usb", "fmt_in": "resin_slice",
   "fmt_out": "receipt", "edge_mw": 2000,
   "machine_mw": 72000, "checks": 5},
  {"node": "inspect", "fmt_in": "receipt",
   "fmt_out": "receipt", "edge_mw": 3000, "checks": 5}),
 "fdm_ir": (
  {"node": "cad_ops", "fmt_in": "scad", "fmt_out": "3mf",
   "edge_mw": 8000, "checks": 5},
  {"node": "slicer_fdm", "fmt_in": "3mf", "fmt_out": "gcode",
   "edge_mw": 0, "checks": 5},
  {"node": "moonraker", "fmt_in": "gcode", "fmt_out": "gcode",
   "edge_mw": 5000, "checks": 5},
  {"node": "fdm_serial", "fmt_in": "gcode",
   "fmt_out": "receipt", "edge_mw": 2000,
   "machine_mw": 240000, "checks": 5},
  {"node": "inspect", "fmt_in": "receipt",
   "fmt_out": "receipt", "edge_mw": 3000, "checks": 5}),
 "robot_cell": (
  {"node": "ros2_plan", "fmt_in": "jsonl", "fmt_out": "jsonl",
   "edge_mw": 10000, "cycle_us": 10000, "checks": 5},
  {"node": "ethercat", "fmt_in": "jsonl", "fmt_out": "jsonl",
   "edge_mw": 5000, "cycle_us": 1000, "checks": 5},
  {"node": "can_fd", "fmt_in": "jsonl", "fmt_out": "jsonl",
   "edge_mw": 3000, "cycle_us": 5000, "checks": 5},
  {"node": "i2c", "fmt_in": "jsonl", "fmt_out": "receipt",
   "edge_mw": 1000, "checks": 5}),
}

def _lcg(seed):
    s = seed & 0xFFFFFFFF
    while True:
        s = (1664525 * s + 1013904223) & 0xFFFFFFFF
        yield s

def bench(n=400, seed=250):
    _int(n, "n", 1, 100000)
    g = _lcg(seed); counts = {"etched": 0, "photon": 0,
                              "passed": 0, "held": 0}
    names = tuple(WORKFLOWS); state = State(GENESIS, 0)
    edge = machine = 0
    for i in range(n):
        wname = names[next(g) % 3]
        base = [dict(s) for s in WORKFLOWS[wname]]
        # Deterministic faults: cloud, bad flow, edge watts,
        # servo jitter, incomplete physical checks.
        fault = next(g) % 10
        if fault == 0:
            base.append({"node": "vendor_cloud",
                         "fmt_in": "receipt",
                         "fmt_out": "receipt", "checks": 5})
        elif fault == 1:
            base[0]["fmt_out"] = "glb"
        elif fault == 2:
            base[0]["edge_mw"] = 60000
        elif fault == 3 and wname == "robot_cell":
            base[1]["jitter_us"] = 500
        elif fault == 4:
            base.append({"node": "wash_cure",
                         "fmt_in": "receipt",
                         "fmt_out": "receipt", "checks": 2})
        rec, state = run(base, "bench250", state=state)
        counts[rec["decision"]] += 1
        edge += rec["edge_mw"]; machine += rec["machine_mw"]
    return {"n": n, "denominator": n, **counts,
            "edge_mw": edge, "machine_mw": machine,
            "close": state.prev_close[:16],
            "synthetic": True, "weights_absent": True}

if __name__ == "__main__":
    print(json.dumps(bench(), sort_keys=True))
