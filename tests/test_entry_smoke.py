"""Entry/import + calculator/FEA/inventory smoke, exact values.

Run from the repos/ parent:  python3 -m unittest JuniorEngrTools.tests.test_entry_smoke -v
"""
import math
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import JuniorEngrTools as pkg
from JuniorEngrTools.calculators.bolt_analysis import BoltAnalysisCalculator
from JuniorEngrTools.calculators.structural import StructuralCalculator
from JuniorEngrTools.core.parquet_engineering_schema import ENGINEERING_SCHEMA_V3
from JuniorEngrTools.fea.basic_fea import BasicFEA
from JuniorEngrTools.inventory import bom_manager
from JuniorEngrTools.inventory.bom_manager import BOMManager


class TestEntry(unittest.TestCase):
    def test_package_constants(self):
        self.assertEqual(pkg.PROTOCOL, "goldend-osai-omega/1")
        self.assertEqual(pkg.RATE, 0.05)
        self.assertEqual(pkg.BIND_HOST, "127.0.0.1")
        self.assertFalse(any(pkg.FLAGS.values()))

    def test_pyarrow_optional(self):
        # Import above must succeed with or without pyarrow.
        if bom_manager.pa is None:
            self.assertIsNone(ENGINEERING_SCHEMA_V3)


class TestCalculators(unittest.TestCase):
    def test_bolt_preload_exact(self):
        r = BoltAnalysisCalculator().preload_calc(12, 276)
        self.assertEqual(r["stress_MPa"], 138.0)
        self.assertAlmostEqual(r["preload_N"], 276 * math.pi * 36 / 2, places=9)
        self.assertAlmostEqual(r["preload_N"], 15607.432303034093, places=9)

    def test_bolt_fatigue_exact(self):
        r = BoltAnalysisCalculator().fatigue_check(1500, 3500, 310)
        self.assertEqual(r["safety_factor"], 310 / 5000)  # 0.062

    def test_bolt_full_analysis_structure_no_writes(self):
        with tempfile.TemporaryDirectory() as d:
            cwd = os.getcwd(); os.chdir(d)
            try:
                r = BoltAnalysisCalculator().full_analysis(12, 5000, [2700, 276, 310])
                self.assertEqual(sorted(r), ["fatigue", "long_horizon_plan",
                                             "preload", "smart_optimization"])
                self.assertEqual(r["long_horizon_plan"]["status"], "not_wired")
                self.assertFalse(os.path.exists("02_Assets"))
            finally:
                os.chdir(cwd)

    def test_structural_exact(self):
        s = StructuralCalculator()
        self.assertEqual(s.beam_max_stress(1000, 100), 10.0)
        self.assertAlmostEqual(s.moment_of_inertia_rect(10, 20), 80000 / 12, places=9)


class TestFEA(unittest.TestCase):
    def test_beam_fea_fixed_free_exact(self):
        # u1 = F*L/(E*A) = 1000*1000/(200000*100) = 0.05; u0 fixed.
        r = BasicFEA().beam_fea(1000, [0, 1000], None, [200000, 100])
        self.assertEqual(r["displacements"], [0.0, 0.05])

    def test_beam_fea_rejects_zero(self):
        with self.assertRaises(ValueError):
            BasicFEA().beam_fea(0, [0, 1], None, [200000, 100])

    def test_basic_3d_stress_exact(self):
        r = BasicFEA().basic_3d_stress(None, [1000, 500], [200000, 276])
        self.assertEqual(r["max_stress"], 15.0)
        self.assertAlmostEqual(r["safety_factor"], 276 / 15, places=9)  # 18.4


class TestInventory(unittest.TestCase):
    def test_create_bom_in_memory_no_default_write(self):
        with tempfile.TemporaryDirectory() as d:
            cwd = os.getcwd(); os.chdir(d)
            try:
                r = BOMManager().create_bom("proj1", ["bolt", "plate"], version=2)
                self.assertEqual(r, {"project_id": "proj1",
                                     "parts": ["bolt", "plate"],
                                     "version": 2, "written": None})
                self.assertEqual(os.listdir(d), [])  # no ./02_Assets, no parquet
            finally:
                os.chdir(cwd)

    def test_parquet_explicit_only(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "bom.parquet")
            if bom_manager.pa is None:
                with self.assertRaises(RuntimeError):
                    BOMManager().create_bom("p", [], out_path=out)
            else:
                r = BOMManager().create_bom("p", ["x"], out_path=out)
                self.assertEqual(r["written"], out)
                self.assertTrue(os.path.exists(out))

    def test_export_to_obsidian_exact(self):
        self.assertEqual(
            BOMManager().export_to_obsidian("proj1"),
            "---\ntags: [bom, engineering]\n---\n# BOM for proj1\n"
            "- Versioned and flattened available in Parquet")


if __name__ == "__main__":
    unittest.main()
