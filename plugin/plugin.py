# plugin/plugin.py -- MIT, stdlib, no I/O.
# Open source plugin tooling protocol, agent
# workflows. Agent proposes structured action,
# deterministic tool executes, receipt returns.
# No pixels guessed, no raw mesh, no silent run.
# Host MIT. GPL tools operator separate process,
# never vendored/imported/spawned here. Apache
# culled. Unknown license refused, never assumed.
# Trit dim64, scorer 11dot-9ham gate-320, Flagstaff
# 6-vote pore deny=held, close-linked receipt.
# Absent tool = skip_absent, never download, never
# silent smaller-tool fallback, never stale-as-live.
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
PLUGIN_PROTOCOL = "junior-plugin/1"
RATE_MILLI = 50
GATE = -320
DIM = 64
STATUS = "bench_protocol_not_trained_not_future_proof"
SLOT = 8  # JuniorEngrTools, registry 28 / 22 pin:live
VOTES = ("v1_manifest_sealed", "v2_license_clear",
         "v3_action_structured", "v4_tool_deterministic",
         "v5_receipt_required", "v6_flags_sealed")
# license -> (vendorable, mode). Only MIT ships in
# repo. GPL/BSD operator process. Apache culled.
LICENSES = {"MIT": (True, "host"),
            "GPL-2.0": (False, "operator"),
            "GPL-3.0": (False, "operator"),
            "LGPL-2.1": (False, "operator"),
            "BSD-2-Clause": (False, "operator"),
            "BSD-3-Clause": (False, "operator")}
CULLED = ("Apache-2.0", "CC-BY-NC-4.0", "proprietary")
KINDS = ("cad", "fea", "scene", "compiler", "check")
_NAME = re.compile(r"^[a-z][a-z0-9_-]{1,31}$")
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
# Built-in tool table, external labelled. cad/fea
# are this repo MIT modules; blender/openscad GPL
# operator; compiler operator-probed, absent=skip.
TOOLS = (
    {"name": "cad", "kind": "cad", "license": "MIT",
     "entry": "cad/cad.py", "deterministic": True},
    {"name": "fea", "kind": "fea", "license": "MIT",
     "entry": "fea/fea.py", "deterministic": True},
    {"name": "blender", "kind": "scene",
     "license": "GPL-3.0", "entry": "operator:blender",
     "deterministic": True},
    {"name": "openscad", "kind": "cad",
     "license": "GPL-2.0", "entry": "operator:openscad",
     "deterministic": True},
    {"name": "c11", "kind": "compiler",
     "license": "GPL-3.0", "entry": "operator:cc",
     "deterministic": True},
)


def _canon(obj):
    return json.dumps(obj, sort_keys=True,
                      separators=(",", ":")).encode()


def _close(prev, obj):
    h = hashlib.sha256(prev.encode() + b"|" + _canon(obj))
    return h.hexdigest()


def validate_manifest(m):
    """Exact fields, license gate. Returns mode."""
    if not isinstance(m, dict):
        raise ValueError("manifest dict")
    if set(m) != {"name", "kind", "license", "entry",
                  "deterministic"}:
        raise ValueError("manifest fields exact")
    if not _NAME.match(str(m["name"])):
        raise ValueError("name")
    if m["kind"] not in KINDS:
        raise ValueError("kind")
    if m["license"] in CULLED:
        raise ValueError("license culled")
    if m["license"] not in LICENSES:
        raise ValueError("license unknown refused")
    if not isinstance(m["entry"], str) or not m["entry"]:
        raise ValueError("entry")
    if m["deterministic"] is not True:
        raise ValueError("deterministic required")
    vendorable, mode = LICENSES[m["license"]]
    if mode == "operator" and not m["entry"].startswith(
            "operator:"):
        raise ValueError("operator entry required")
    if mode == "host" and m["entry"].startswith(
            "operator:"):
        raise ValueError("host entry in repo")
    return {"vendorable": vendorable, "mode": mode}


def registry(tools=TOOLS):
    out, seen = [], set()
    for m in tools:
        v = validate_manifest(m)
        if m["name"] in seen:
            raise ValueError("duplicate tool")
        seen.add(m["name"])
        out.append({**m, **v})
    return out


def trit_vec(action):
    """Structured action -> trit dim64, deterministic."""
    raw = hashlib.sha256(_canon(action)).digest()
    return [((raw[i % 32] >> (i % 8)) & 3) - 1
            if ((raw[i % 32] >> (i % 8)) & 3) < 3 else 0
            for i in range(DIM)]


def score(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    ham = sum(abs(x - y) for x, y in zip(a, b))
    return 11 * dot - 9 * ham


def classify(s, tie=False):
    if tie or s == GATE:
        return "photon"  # held, never etched
    return "etched" if s > GATE else "passed"


def plan(action, tool, present=True, watts_milli=0,
         prev="genesis"):
    """Agent action -> packet or held. Never runs."""
    tool = {k: tool[k] for k in
            ("name", "kind", "license", "entry",
             "deterministic")}
    v = validate_manifest(tool)
    if not isinstance(action, dict) or set(action) != {
            "op", "inputs"}:
        raise ValueError("action fields exact")
    if not _NAME.match(str(action["op"])):
        raise ValueError("op")
    if not isinstance(action["inputs"], dict):
        raise ValueError("inputs dict")
    for k, val in action["inputs"].items():
        if isinstance(val, float):
            raise ValueError("float refused, milli ints")
        if not isinstance(val, (int, str, bool)):
            raise ValueError("input scalar exact")
    vec = trit_vec(action)
    s = score(vec, vec)
    votes = {
        "v1_manifest_sealed": True,
        "v2_license_clear": True,
        "v3_action_structured": True,
        "v4_tool_deterministic": tool["deterministic"],
        "v5_receipt_required": True,
        "v6_flags_sealed": not any(FLAGS.values()),
    }
    held = []
    if not all(votes.values()):
        held.append("pore")
    if watts_milli > 45000:
        held.append("watts")  # deny, never trim
    if not present:
        held.append("skip_absent")
    rec = {"protocol": PLUGIN_PROTOCOL, "tool": tool["name"],
           "kind": tool["kind"], "license": tool["license"],
           "mode": v["mode"], "vendorable": v["vendorable"],
           "op": action["op"], "score": s,
           "class": classify(s), "votes": votes,
           "held": held, "run": "packet_only",
           "spawn": False, "fetch": False,
           "weights_absent": True, "status": STATUS}
    rec["close_256"] = _close(prev, rec)
    rec["close"] = rec["close_256"][:16]
    return rec


def verify(rec, prev, output_sha256=None):
    """Operator receipt check. Tamper refused; only a
    real output hash flips claim, in receipt only."""
    body = {k: v for k, v in rec.items()
            if k not in ("close", "close_256")}
    if _close(prev, body) != rec.get("close_256"):
        raise ValueError("tamper")
    if output_sha256 is not None and not _HEX64.match(
            output_sha256):
        raise ValueError("output hash 64hex")
    return {"verified": True, "close": rec["close"],
            "output_claim": output_sha256 is not None
            and not rec["held"]}


def workflow(steps, present=None):
    """Ordered agent steps, close-linked. Held step
    stops chain; later steps never run silently."""
    present = present or {}
    reg = {t["name"]: t for t in registry()}
    prev, out = "genesis", []
    for tool_name, action in steps:
        if tool_name not in reg:
            raise ValueError("unknown tool refused")
        rec = plan(action, reg[tool_name],
                   present=present.get(tool_name, True),
                   prev=prev)
        out.append(rec)
        prev = rec["close_256"]
        if rec["held"]:
            break
    return {"steps": out, "done": len(out),
            "held": bool(out and out[-1]["held"]),
            "close": prev[:16]}


def bench(n=400):
    reg = registry()
    staged = held = etched = 0
    prev = "genesis"
    for i in range(n):
        tool = reg[i % len(reg)]
        rec = plan({"op": "run", "inputs": {"seed": i}},
                   tool, present=(i % 10 != 9), prev=prev)
        prev = rec["close_256"]
        if rec["held"]:
            held += 1
        else:
            staged += 1
        etched += rec["class"] == "etched"
    return {"n": n, "staged": staged, "held": held,
            "etched": etched, "close": prev[:16],
            "evidence": "synthetic_labelled"}
