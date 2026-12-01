#!/usr/bin/env python3
"""LMTD heat exchanger sizing (stdlib only, offline).

Computes log-mean temperature difference for counter-flow or parallel-flow
exchangers, then duty Q = U*A*LMTD, or required area A = Q/(U*LMTD).
Optional --serve exposes /calc as JSON on 127.0.0.1 only.
"""
import argparse
import json
import math
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

HOST = "127.0.0.1"


def lmtd(th_in, th_out, tc_in, tc_out, flow="counter"):
    if flow == "counter":
        d1, d2 = th_in - tc_out, th_out - tc_in
    elif flow == "parallel":
        d1, d2 = th_in - tc_in, th_out - tc_out
    else:
        raise ValueError("flow must be counter or parallel")
    if d1 <= 0 or d2 <= 0:
        raise ValueError("temperature approach must be positive at both ends")
    if math.isclose(d1, d2, rel_tol=1e-9):
        return d1
    return (d1 - d2) / math.log(d1 / d2)


def size(th_in, th_out, tc_in, tc_out, u, q=None, area=None, flow="counter"):
    m = lmtd(th_in, th_out, tc_in, tc_out, flow)
    out = {"lmtd_K": m, "flow": flow}
    if q is not None:
        out["duty_W"] = q
        out["area_m2"] = q / (u * m)
    elif area is not None:
        out["area_m2"] = area
        out["duty_W"] = u * area * m
    else:
        raise ValueError("give --duty or --area")
    return out


def selftest():
    m = lmtd(100, 60, 20, 50, "counter")
    assert abs(m - (50 - 40) / math.log(50 / 40)) < 1e-9
    assert lmtd(80, 60, 20, 40, "counter") == 40
    r = size(100, 60, 20, 50, 500, q=10000)
    assert abs(size(100, 60, 20, 50, 500, area=r["area_m2"])["duty_W"] - 10000) < 1e-6
    try:
        lmtd(100, 60, 20, 105)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
    print("selftest ok")


def serve(port):
    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            try:
                n = int(self.headers.get("Content-Length", 0))
                d = json.loads(self.rfile.read(n) or b"{}")
                body = size(d["th_in"], d["th_out"], d["tc_in"], d["tc_out"], d["u"],
                            d.get("duty"), d.get("area"), d.get("flow", "counter"))
                code = 200
            except Exception as e:
                body, code = {"error": str(e)}, 400
            raw = json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def log_message(self, *a):
            pass

    HTTPServer((HOST, port), H).serve_forever()


def main(argv=None):
    p = argparse.ArgumentParser(description="LMTD heat exchanger sizing (K, W, m2)")
    p.add_argument("--th-in", type=float)
    p.add_argument("--th-out", type=float)
    p.add_argument("--tc-in", type=float)
    p.add_argument("--tc-out", type=float)
    p.add_argument("--u", type=float, help="overall coefficient W/m2K")
    p.add_argument("--duty", type=float, help="Q in W")
    p.add_argument("--area", type=float, help="area in m2")
    p.add_argument("--flow", choices=["counter", "parallel"], default="counter")
    p.add_argument("--selftest", action="store_true")
    p.add_argument("--serve", type=int, metavar="PORT", help="serve on 127.0.0.1")
    a = p.parse_args(argv)
    if a.selftest:
        selftest()
        return 0
    if a.serve:
        serve(a.serve)
        return 0
    need = [a.th_in, a.th_out, a.tc_in, a.tc_out, a.u]
    if any(x is None for x in need):
        p.error("need --th-in --th-out --tc-in --tc-out --u")
    try:
        print(json.dumps(size(a.th_in, a.th_out, a.tc_in, a.tc_out, a.u, a.duty, a.area, a.flow), indent=2))
    except ValueError as e:
        print("error:", e, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
