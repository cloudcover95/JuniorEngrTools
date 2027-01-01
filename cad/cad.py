# cad/cad.py -- MIT, stdlib, no I/O.
# CAD x Blender enhance. Structured actions in,
# deterministic tool script text out. Model/frontier
# proposes ops; engine executes geometry. No pixels
# guessed, no raw mesh invented here.
# Host MIT, never imports bpy, never spawns. Blender
# and OpenSCAD are GPL operator tools, separate
# process, not vendored, not shipped in this repo.
# Exact integer milli-mm coords; float refused.
# Trit dim64, scorer 11dot-9ham gate-320, Flagstaff
# 6-vote pore deny=held, close-linked receipt.
# glb_claim=false until operator phase-0 run returns
# a real GLB sha256 (BLENDER164). Absent=skip_absent.
import hashlib
import json
import re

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
PLANE = "cad"  # registry 28 / 22 pin:live
VOTES = ("v1_ops_sealed", "v2_worker_separate",
         "v3_tool_present", "v4_within_watts",
         "v5_no_arena", "v6_receipt_ready")
# op: required int fields (milli-mm / milli-deg)
OPS = {
    "box": ("x", "y", "z", "dx", "dy", "dz"),
    "cyl": ("x", "y", "z", "r", "h"),
    "sphere": ("x", "y", "z", "r"),
    "cut_box": ("x", "y", "z", "dx", "dy", "dz"),
    "cut_cyl": ("x", "y", "z", "r", "h"),
}
POSITIVE = {"dx", "dy", "dz", "r", "h"}


def _int(v, name):
    if isinstance(v, bool) or not isinstance(v, int):
        raise ValueError("int milli only: " + name)
    return v


def validate(ops):
    """Structured actions only. Unknown op, missing/
    extra field, float, non-positive size refused.
    Order preserved: CSG order is meaning."""
    if not ops:
        raise ValueError("ops empty")
    out = []
    for op in ops:
        if not isinstance(op, dict):
            raise ValueError("op dict only")
        kind = op.get("op")
        if kind not in OPS:
            raise ValueError("unknown op: %r" % (kind,))
        want = set(OPS[kind]) | {"op"}
        if set(op) != want:
            raise ValueError("fields exact: " + kind)
        rec = {"op": kind}
        for f in OPS[kind]:
            v = _int(op[f], f)
            if f in POSITIVE and v <= 0:
                raise ValueError("positive: " + f)
            rec[f] = v
        out.append(rec)
    if all(o["op"].startswith("cut_") for o in out):
        raise ValueError("cut with no solid")
    return out


def mm(milli):
    """Exact decimal mm from milli, no float."""
    sign = "-" if milli < 0 else ""
    a = abs(milli)
    return "%s%d.%03d" % (sign, a // 1000, a % 1000)


def emit_scad(ops):
    """Deterministic OpenSCAD text. Emit only;
    operator runs it. difference() wraps cuts."""
    ops = validate(ops)
    solid = [o for o in ops if not o["op"].startswith("cut_")]
    cuts = [o for o in ops if o["op"].startswith("cut_")]

    def line(o):
        k = o["op"].replace("cut_", "")
        t = "translate([%s,%s,%s]) " % (
            mm(o["x"]), mm(o["y"]), mm(o["z"]))
        if k == "box":
            return t + "cube([%s,%s,%s]);" % (
                mm(o["dx"]), mm(o["dy"]), mm(o["dz"]))
        if k == "cyl":
            return t + "cylinder(r=%s,h=%s,$fn=64);" % (
                mm(o["r"]), mm(o["h"]))
        return t + "sphere(r=%s,$fn=64);" % mm(o["r"])

    body = [line(o) for o in solid]
    if cuts:
        return ("// cad189 emit only, operator OpenSCAD\n"
                "difference(){\n" + "\n".join(body) + "\n"
                + "\n".join(line(o) for o in cuts) + "\n}\n")
    return ("// cad189 emit only, operator OpenSCAD\n"
            + "\n".join(body) + "\n")


def emit_blender(ops):
    """Deterministic Blender worker script TEXT.
    bpy lives only inside emitted text, run by
    operator Blender --background separate process.
    This host never imports or executes it."""
    ops = validate(ops)
    lines = ["# cad189 worker, operator Blender only",
             "import bpy",
             "bpy.ops.object.select_all(action='SELECT')",
             "bpy.ops.object.delete()"]
    for i, o in enumerate(ops):
        k = o["op"]
        loc = "(%s,%s,%s)" % (mm(o["x"]), mm(o["y"]),
                              mm(o["z"]))
        if k in ("box", "cut_box"):
            lines.append(
                "bpy.ops.mesh.primitive_cube_add(location=%s)"
                % loc)
            lines.append(
                "bpy.context.object.dimensions=(%s,%s,%s)"
                % (mm(o["dx"]), mm(o["dy"]), mm(o["dz"])))
        elif k in ("cyl", "cut_cyl"):
            lines.append(
                "bpy.ops.mesh.primitive_cylinder_add("
                "radius=%s,depth=%s,location=%s,vertices=64)"
                % (mm(o["r"]), mm(o["h"]), loc))
        else:
            lines.append(
                "bpy.ops.mesh.primitive_uv_sphere_add("
                "radius=%s,location=%s,segments=64,ring_count=32)"
                % (mm(o["r"]), loc))
        lines.append("bpy.context.object.name='cad%d_%s'"
                     % (i, k))
    lines.append("# cuts are named objects; boolean apply")
    lines.append("# is operator step, not claimed here")
    lines.append("bpy.ops.export_scene.gltf("
                 "filepath='cad189.glb',export_format='GLB')")
    return "\n".join(lines) + "\n"


def vec(ops):
    """Trit dim64 folded from exact op ints."""
    ops = validate(ops)
    seed = []
    for o in ops:
        seed.extend(o[f] for f in OPS[o["op"]])
    out = []
    for j in range(DIM):
        v = sum(s * (j + 1 + i) for i, s in enumerate(seed))
        r = v % 401 - 200
        out.append(1 if r > 110 else -1 if r < -110 else 0)
    return out


def score(a, b):
    if len(a) != DIM or len(b) != DIM:
        raise ValueError("trit dim64 only")
    dot = sum(x * y for x, y in zip(a, b))
    ham = sum(abs(x - y) for x, y in zip(a, b))
    return 11 * dot - 9 * ham


def _close(body, prev):
    raw = (prev + "|" + json.dumps(
        body, sort_keys=True)).encode()
    return hashlib.sha256(raw).hexdigest()


def plan(ops, have, watts_mw=0, prev="0" * 64):
    """Pore-gated staged job. Deny=held, spawn=false
    always here. Script hashes seal exact text."""
    ops = validate(ops)
    scad, blend = emit_scad(ops), emit_blender(ops)
    v = vec(ops)
    s = score(v, [0] * DIM)
    votes = {k: (k in have) for k in VOTES}
    if watts_mw > 45000:
        votes["v4_within_watts"] = False
    allow = all(votes.values())
    job = {"schema": "cad-job/1", "plane": PLANE,
           "ops": ops, "op_count": len(ops),
           "cuts": sum(o["op"].startswith("cut_")
                       for o in ops),
           "vec": v, "score_vs_zero": s,
           "gate": GATE, "etched": s >= GATE,
           "scad_sha256": hashlib.sha256(
               scad.encode()).hexdigest(),
           "blender_sha256": hashlib.sha256(
               blend.encode()).hexdigest(),
           "votes": votes, "allow": allow,
           "state": "staged" if allow else "held",
           "run": "emit_only", "spawn": False,
           "render": "skip_absent", "glb_claim": False,
           "glb": None, "watts_mw": watts_mw,
           "watts_measured": False, "prev": prev,
           "flags": dict(FLAGS), "svd": JUNIOR_SVD,
           "status": STATUS}
    job["close_256"] = _close(job, prev)
    job["close"] = job["close_256"][:16]
    return job


def phase0(job):
    """One-command M4 bundle, text only. Nothing
    counts until operator returns GLB sha256."""
    return {"job_close": job["close"],
            "cmd": ("blender --background "
                    "--factory-startup --python "
                    "cad189_worker.py"),
            "alt_cmd": "openscad -o cad189.stl cad189.scad",
            "expect": "cad189.glb on disk + sha256",
            "glb_claim": False,
            "watts": "label measured or unmeasured"}


def verify(job, glb_sha256):
    """Operator receipt check. Only a real 64-hex
    GLB hash flips glb_claim, in receipt only.
    Tampered job close refused."""
    body = {k: v for k, v in job.items()
            if k not in ("close", "close_256")}
    if _close(body, job["prev"]) != job["close_256"]:
        raise ValueError("job close tamper")
    if not re.fullmatch(r"[0-9a-f]{64}", glb_sha256 or ""):
        raise ValueError("glb sha256 64hex only")
    rec = {"job_close": job["close"],
           "glb_sha256": glb_sha256, "glb_claim": True,
           "render": "operator_reported",
           "prev": job["close_256"]}
    rec["close_256"] = _close(rec, job["close_256"])
    rec["close"] = rec["close_256"][:16]
    return rec


def bench(n=400):
    """Synthetic labelled sweep. Deterministic."""
    staged = held = etched = 0
    prev = "0" * 64
    for i in range(n):
        ops = [{"op": "box", "x": 0, "y": 0, "z": 0,
                "dx": 10000 + i * 10, "dy": 8000,
                "dz": 4000},
               {"op": "cut_cyl", "x": 5000, "y": 4000,
                "z": -1000, "r": 1500, "h": 6000}]
        have = set(VOTES)
        if i % 10 == 9:  # tool absent fault
            have.discard("v3_tool_present")
        job = plan(ops, have, prev=prev)
        prev = job["close_256"]
        staged += job["state"] == "staged"
        held += job["state"] == "held"
        etched += job["etched"]
    return {"n": n, "staged": staged, "held": held,
            "etched": etched, "close": prev[:16],
            "evidence": "synthetic_labelled"}


if __name__ == "__main__":
    print(json.dumps(bench(), sort_keys=True))
