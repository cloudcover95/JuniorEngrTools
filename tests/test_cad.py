import os
import sys
import unittest

sys.path.insert(0, os.path.join(
    os.path.dirname(__file__), "..", "cad"))
import cad  # noqa: E402

OPS = [{"op": "box", "x": 0, "y": 0, "z": 0,
        "dx": 10000, "dy": 8000, "dz": 4000},
       {"op": "cut_cyl", "x": 5000, "y": 4000,
        "z": -1000, "r": 1500, "h": 6000}]


class Cad(unittest.TestCase):
    def test_mm_exact(self):
        self.assertEqual(cad.mm(12345), "12.345")
        self.assertEqual(cad.mm(-1000), "-1.000")
        self.assertEqual(cad.mm(0), "0.000")

    def test_validate_refuses(self):
        for bad in ([], [{"op": "mesh"}],
                    [{"op": "box", "x": 0.5, "y": 0,
                      "z": 0, "dx": 1, "dy": 1, "dz": 1}],
                    [{"op": "sphere", "x": 0, "y": 0,
                      "z": 0, "r": 0}],
                    [{"op": "cut_box", "x": 0, "y": 0,
                      "z": 0, "dx": 1, "dy": 1, "dz": 1}]):
            with self.assertRaises(ValueError):
                cad.validate(bad)

    def test_scad_deterministic(self):
        a, b = cad.emit_scad(OPS), cad.emit_scad(OPS)
        self.assertEqual(a, b)
        self.assertIn("difference(){", a)
        self.assertIn("cube([10.000,8.000,4.000])", a)
        self.assertIn("cylinder(r=1.500,h=6.000", a)

    def test_blender_text_only(self):
        t = cad.emit_blender(OPS)
        self.assertIn("import bpy", t)
        self.assertIn("cad189.glb", t)
        self.assertNotIn("bpy", sys.modules)

    def test_plan_pore(self):
        job = cad.plan(OPS, set(cad.VOTES))
        self.assertEqual(job["state"], "staged")
        self.assertFalse(job["spawn"])
        self.assertFalse(job["glb_claim"])
        held = cad.plan(OPS, set(cad.VOTES)
                        - {"v3_tool_present"})
        self.assertEqual(held["state"], "held")
        self.assertEqual(held["render"], "skip_absent")

    def test_watts_deny(self):
        job = cad.plan(OPS, set(cad.VOTES), watts_mw=46000)
        self.assertFalse(job["votes"]["v4_within_watts"])
        self.assertEqual(job["state"], "held")

    def test_verify(self):
        job = cad.plan(OPS, set(cad.VOTES))
        rec = cad.verify(job, "a" * 64)
        self.assertTrue(rec["glb_claim"])
        with self.assertRaises(ValueError):
            cad.verify(job, "nope")
        job["ops"] = []
        with self.assertRaises(ValueError):
            cad.verify(job, "a" * 64)

    def test_bench_flags(self):
        a, b = cad.bench(), cad.bench()
        self.assertEqual(a, b)
        self.assertEqual((a["staged"], a["held"]), (360, 40))
        self.assertTrue(all(
            v is False for v in cad.FLAGS.values()))
        self.assertEqual(cad.JUNIOR_SVD, 0)


if __name__ == "__main__":
    unittest.main()
