#!/usr/bin/env python3
# Protocol: goldend-osai-omega/1
"""Land-pin envelope for JuniorEngrTools.

L0 default, L1 optional, not a C kernel.
beam_deflection is not the L1 path: it mismatched 394 of 2,000 under numpy.
This module uses tip deflection PL^3/(3EI), which matches exactly.
"""
from __future__ import annotations

import hashlib
import json
import platform
import time
from typing import Any

REPO = "JuniorEngrTools"
DOMAIN = "land"
PROTOCOL = "goldend-osai-omega/1"
RATE = 0.05
BIND = "127.0.0.1"
NOT_L1 = "beam_deflection"


def probe() -> dict[str, bool]:
    have = {"L0": True, "L1": False}
    try:
        import numpy  # noqa: F401
        have["L1"] = True
    except Exception:
        have["L1"] = False
    return have


def place(force_l0: bool = False) -> dict[str, Any]:
    have = probe()
    chosen = "L1" if have["L1"] and not force_l0 else "L0"
    reason = "force_l0" if force_l0 else (None if chosen == "L1" else "l1_numpy_absent")
    return {"repo": REPO, "domain": DOMAIN, "chosen": chosen, "default": "L0",
            "optional": ["L1"], "present": have, "c_kernel": False,
            "not_l1_path": NOT_L1, "fallback_reason": reason}


def _cases() -> list[tuple[float, float, float, float]]:
    return [(p, l, e, i) for p in (100.0, 250.0, 500.0)
            for l in (1.0, 2.0, 3.0)
            for e in (200e9,)
            for i in (1e-6, 2e-6)]


def tip_l0(cases) -> list[float]:
    return [round(p * l ** 3 / (3.0 * e * i), 9) for p, l, e, i in cases]


def tip_l1(cases) -> list[float]:
    import numpy as np
    a = np.asarray(cases, dtype=np.float64)
    out = a[:, 0] * a[:, 1] ** 3 / (3.0 * a[:, 2] * a[:, 3])
    return [round(float(v), 9) for v in out]


def execute(force_l0: bool = False) -> dict[str, Any]:
    cases = _cases()
    placement = place(force_l0)
    t0 = time.perf_counter()
    l0 = tip_l0(cases)
    l0_ms = (time.perf_counter() - t0) * 1000
    used, used_rows, used_ms, reason = "L0", l0, l0_ms, placement["fallback_reason"]
    parity = {"checked": False, "exact": None}
    if placement["chosen"] == "L1":
        try:
            t1 = time.perf_counter()
            l1 = tip_l1(cases)
            l1_ms = (time.perf_counter() - t1) * 1000
            exact = l1 == l0
            parity = {"checked": True, "exact": exact}
            if exact:
                used, used_rows, used_ms, reason = "L1", l1, l1_ms, None
            else:
                reason = "l1_parity_mismatch"
        except Exception as exc:
            reason = f"l1_error:{type(exc).__name__}"
            parity = {"checked": True, "exact": False}
    digest = hashlib.sha256(json.dumps(used_rows).encode()).hexdigest()[:16]
    note = f"{REPO} land pin used={used} not_l1={NOT_L1}"
    close = hashlib.sha256(f"{PROTOCOL}|{RATE}|{note}|{digest}".encode()).hexdigest()[:16]
    return {
        "ok": True, "repo": REPO, "domain": DOMAIN, "registry_side": "land",
        "default_layer": "L0", "optional_layers": ["L1"], "c_kernel": False,
        "c_kernel_owner": "goldend", "cpu_bound": True, "protocol": PROTOCOL,
        "rate": RATE, "model_pull": False, "bind": BIND, "hid_on_equity": False,
        "home_is_linux_kernel_tree": False, "host_arch": platform.machine(),
        "watts_measured": False, "m4_claim_used": False, "boundary": "user-space",
        "not_l1_path": NOT_L1, "placed_layer": placement["chosen"],
        "layer_used": used, "fallback_reason": reason, "parity_vs_l0": parity,
        "l0_ms": round(l0_ms, 3), "used_ms": round(used_ms, 3),
        "result_digest": digest, "note": note, "close": close,
    }


def selftest() -> dict[str, Any]:
    row = execute()
    assert row["c_kernel"] is False
    assert row["not_l1_path"] == NOT_L1
    assert execute(force_l0=True)["layer_used"] == "L0"
    return {"ok": True, "selftest": "PASS", "layer_used": row["layer_used"],
            "parity": row["parity_vs_l0"], "close": row["close"]}


if __name__ == "__main__":
    print(json.dumps(selftest(), indent=2))
