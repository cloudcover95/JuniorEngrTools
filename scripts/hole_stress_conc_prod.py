#!/usr/bin/env python3
"""hole_stress_conc_prod.py - plate-with-hole stress concentration screening CLI.

Stdlib only, offline. No network, no sockets, no servers.
JuniorEngrTools / JuniorCloud LLC. Additive tool; screening estimates only,
verify against your reference (e.g. Peterson, Roark) before relying on a result.

Finite-width plate, central circular hole, axial load P (Heywood fit):
    Kt  = 3.00 - 3.13*(d/w) + 3.66*(d/w)**2 - 1.53*(d/w)**3   (on net section)
    Kt is referenced to the NET section stress: sigma_nom = P / ((w - d) * t)
    sigma_max = Kt * sigma_nom
Valid for 0 < d/w < 0.65 or so.  Safety factor = yield / sigma_max.
"""
import argparse
import json
import sys


def kt_net(d, w):
    r = d / w
    if not 0 < r < 1:
        raise SystemExit("hole diameter must satisfy 0 < d < w")
    return 3.00 - 3.13 * r + 3.66 * r ** 2 - 1.53 * r ** 3


def analyze(P, w, t, d, yield_strength):
    for name, v in (("load", P), ("width", w), ("thickness", t), ("diameter", d)):
        if v <= 0:
            raise SystemExit("%s must be positive" % name)
    kt = kt_net(d, w)
    net_area = (w - d) * t
    s_nom = P / net_area
    s_max = kt * s_nom
    out = {"d_over_w": d / w, "Kt_net": kt, "net_area": net_area,
           "sigma_nominal": s_nom, "sigma_max": s_max,
           "gross_sigma": P / (w * t)}
    if yield_strength:
        out["yield"] = yield_strength
        out["safety_factor"] = yield_strength / s_max
        out["status"] = "ok" if out["safety_factor"] >= 1.0 else "yields at hole"
    if d / w > 0.65:
        out["warning"] = "d/w above 0.65: fit is outside its validated range"
    return out


def build_parser():
    p = argparse.ArgumentParser(
        description="Stress concentration at a central hole in a flat plate under axial load "
                    "(consistent units, e.g. N, mm, MPa). Screening only.")
    p.add_argument("--load", type=float, help="axial load P")
    p.add_argument("--width", type=float, help="plate width w")
    p.add_argument("--thickness", type=float, help="plate thickness t")
    p.add_argument("--diameter", type=float, help="hole diameter d")
    p.add_argument("--yield-strength", type=float, default=0.0, help="material yield, same stress unit")
    p.add_argument("--json", action="store_true", help="print JSON")
    p.add_argument("--selftest", action="store_true", help="run built-in checks")
    return p


def selftest():
    assert abs(kt_net(1e-9, 1.0) - 3.0) < 1e-6
    k = kt_net(10, 100)
    assert 2.7 < k < 2.8, k
    a = analyze(10000, 100, 5, 10, 250)
    assert abs(a["sigma_nominal"] - 10000 / (90 * 5)) < 1e-9
    assert a["safety_factor"] > 0
    print("selftest ok")
    return 0


def main(argv=None):
    p = build_parser()
    a = p.parse_args(argv)
    if a.selftest:
        return selftest()
    if None in (a.load, a.width, a.thickness, a.diameter):
        p.error("--load, --width, --thickness and --diameter are required")
    res = analyze(a.load, a.width, a.thickness, a.diameter, a.yield_strength)
    if a.json:
        print(json.dumps(res, indent=2, sort_keys=True))
    else:
        for k, v in res.items():
            print("%-16s %s" % (k, ("%.4f" % v) if isinstance(v, float) else v))
    return 0


if __name__ == "__main__":
    sys.exit(main())
