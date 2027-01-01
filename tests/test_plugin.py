import os
import sys
import unittest

sys.path.insert(0, os.path.join(
    os.path.dirname(__file__), "..", "plugin"))
import plugin  # noqa: E402

CAD = plugin.TOOLS[0]
BLENDER = plugin.TOOLS[2]
ACT = {"op": "emit", "inputs": {"seed": 7, "dx": 10000}}


class Plugin(unittest.TestCase):
    def test_registry_licenses(self):
        reg = {t["name"]: t for t in plugin.registry()}
        self.assertTrue(reg["cad"]["vendorable"])
        self.assertEqual(reg["blender"]["mode"], "operator")
        self.assertFalse(reg["openscad"]["vendorable"])

    def test_manifest_refuses(self):
        for bad in (
                {**CAD, "license": "Apache-2.0"},
                {**CAD, "license": "unknown"},
                {**CAD, "deterministic": False},
                {**BLENDER, "entry": "blender.py"},
                {**CAD, "extra": 1}):
            with self.assertRaises(ValueError):
                plugin.validate_manifest(bad)

    def test_plan_packet_only(self):
        r = plugin.plan(ACT, CAD)
        self.assertEqual(r["run"], "packet_only")
        self.assertFalse(r["spawn"])
        self.assertEqual(r["held"], [])
        self.assertEqual(r["class"], "etched")

    def test_action_float_refused(self):
        with self.assertRaises(ValueError):
            plugin.plan({"op": "emit",
                         "inputs": {"dx": 1.5}}, CAD)

    def test_absent_and_watts_held(self):
        self.assertEqual(
            plugin.plan(ACT, BLENDER,
                        present=False)["held"],
            ["skip_absent"])
        self.assertEqual(
            plugin.plan(ACT, CAD,
                        watts_milli=46000)["held"],
            ["watts"])

    def test_verify_tamper(self):
        r = plugin.plan(ACT, CAD)
        self.assertTrue(plugin.verify(
            r, "genesis", "a" * 64)["output_claim"])
        with self.assertRaises(ValueError):
            plugin.verify({**r, "op": "x"}, "genesis")
        with self.assertRaises(ValueError):
            plugin.verify(r, "genesis", "nope")

    def test_workflow_stops_held(self):
        w = plugin.workflow(
            [("cad", ACT), ("blender", ACT),
             ("fea", ACT)],
            present={"blender": False})
        self.assertEqual(w["done"], 2)
        self.assertTrue(w["held"])
        with self.assertRaises(ValueError):
            plugin.workflow([("nope", ACT)])

    def test_bench_flags(self):
        b = plugin.bench()
        self.assertEqual((b["staged"], b["held"]),
                         (360, 40))
        self.assertEqual(b["etched"], 400)
        self.assertFalse(any(plugin.FLAGS.values()))
        self.assertEqual(plugin.JUNIOR_SVD, 0)
        self.assertEqual(plugin.bench(), b)


if __name__ == "__main__":
    unittest.main()
