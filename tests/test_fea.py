import os
import sys
import unittest

sys.path.insert(0, os.path.join(
    os.path.dirname(__file__), "..", "fea"))
import fea  # noqa: E402

NODES = [(0, 0), (1000000, 0), (1000000, 1000000),
         (0, 1000000)]
ELEMS = [(0, 1, 100000, 200000), (1, 2, 100000, 200000),
         (2, 3, 100000, 200000), (3, 0, 100000, 200000),
         (0, 2, 100000, 200000)]
FIXED = {(0, 0), (0, 1), (3, 0), (3, 1)}


class Fea(unittest.TestCase):
    def test_axial_exact(self):
        # PL/EA: 10000N*1000mm/(200000*100mm2)=0.5mm
        sol = fea.solve([(0, 0), (1000000, 0)],
                        [(0, 1, 100000, 200000)],
                        {1: (10000000, 0)},
                        {(0, 0), (0, 1), (1, 1)})
        self.assertEqual(sol["disp_micro"][2], 500000)
        self.assertEqual(sol["stress_milli_mpa"], [100000])
        self.assertEqual(sol["trits"], [1])
        self.assertEqual(sol["residual_milli_n"], 0)

    def test_compression_trit(self):
        sol = fea.solve(NODES, ELEMS,
                        {2: (0, -1000000)}, FIXED)
        self.assertIn(-1, sol["trits"])
        self.assertLessEqual(sol["residual_milli_n"], 1)

    def test_singular_refused(self):
        with self.assertRaises(ValueError):
            fea.solve([(0, 0), (1000000, 0)],
                      [(0, 1, 100000, 200000)],
                      {1: (0, -1000)}, {(0, 0)})

    def test_validate_refuses(self):
        for args in [
                (NODES, [(0, 0, 1, 1)], {}, FIXED),
                (NODES, [(0, 1, 0, 200000)], {}, FIXED),
                ([(0.5, 0), (1, 0)], ELEMS, {}, FIXED),
                (NODES, ELEMS, {}, set())]:
            with self.assertRaises(ValueError):
                fea.validate(*args)

    def test_classify(self):
        self.assertEqual(fea.classify(0, 1), "etched")
        self.assertEqual(fea.classify(0, 0), "photon")
        self.assertEqual(fea.classify(-999, 9), "passed")

    def test_plan_pore(self):
        job = fea.plan(NODES, ELEMS, {2: (0, -1000000)},
                       FIXED, set(fea.VOTES))
        self.assertEqual(job["state"], "staged")
        self.assertFalse(job["glb_claim"])
        held = fea.plan(NODES, ELEMS, {2: (0, -1000000)},
                        FIXED, set())
        self.assertEqual(held["state"], "held")

    def test_deformed(self):
        sol = fea.solve(NODES, ELEMS,
                        {2: (0, -1000000)}, FIXED)
        d = fea.deformed_milli(NODES, sol)
        self.assertEqual(d[0], [0, 0])
        self.assertLess(d[2][1], 1000000)

    def test_bench_flags(self):
        a, b = fea.bench(), fea.bench()
        self.assertEqual(a, b)
        self.assertEqual((a["staged"], a["held"]), (360, 40))
        self.assertTrue(all(
            v is False for v in fea.FLAGS.values()))
        self.assertEqual(fea.JUNIOR_SVD, 0)


if __name__ == "__main__":
    unittest.main()
