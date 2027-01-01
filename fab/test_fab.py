# SPDX-License-Identifier: MIT
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fab as F

class Fab(unittest.TestCase):
    def test_catalog_boundaries(self):
        d = {x["node"]: x for x in F.describe()}
        self.assertTrue(d["cad_ops"]["vendorable_mit"])
        self.assertFalse(d["moonraker"]["vendorable_mit"])
        self.assertEqual(d["ros2_plan"]["license"], "apache")
        self.assertEqual(d["vendor_cloud"]["process"], "cloud")
        self.assertFalse(any(d["msla_usb"]["flags"].values()))

    def test_msla_template_etches_packet_only(self):
        rec, _ = F.run(F.WORKFLOWS["msla_ir"], "t1")
        self.assertEqual(rec["decision"], "etched")
        self.assertEqual(rec["edge_mw"], 21000)
        self.assertEqual(rec["machine_mw"], 72000)
        self.assertEqual(rec["machine_domain"],
                         "operator_mains_labelled")
        self.assertFalse(rec["flags"]["print_start"])
        self.assertTrue(F.verify(rec))

    def test_absent_plane_null(self):
        rec, _ = F.run(F.WORKFLOWS["robot_cell"], "t2")
        self.assertIsNone(rec["scores"][3])  # media absent
        self.assertFalse(rec["present_mask"] >> 3 & 1)

    def test_cloud_held(self):
        steps = [dict(s) for s in F.WORKFLOWS["msla_ir"]]
        steps.append({"node": "vendor_cloud",
                      "fmt_in": "receipt",
                      "fmt_out": "receipt", "checks": 5})
        self.assertEqual(F.summary(steps, "t3")["decision"],
                         "held")

    def test_glb_not_direct_print(self):
        steps = [{"node": "sceneforge", "fmt_in": "glb",
                  "fmt_out": "resin_slice", "checks": 5}]
        self.assertEqual(F.summary(steps, "t4")["decision"],
                         "held")

    def test_edge_watts_deny_machine_labelled(self):
        steps = [dict(s) for s in F.WORKFLOWS["msla_ir"]]
        steps[0]["edge_mw"] = 60000
        out = F.summary(steps, "t5")
        self.assertEqual(out["decision"], "held")
        self.assertEqual(out["machine_mw"], 72000)

    def test_servo_jitter_held(self):
        steps = [dict(s) for s in F.WORKFLOWS["robot_cell"]]
        steps[1]["jitter_us"] = 500
        self.assertEqual(F.summary(steps, "t6")["decision"],
                         "held")

    def test_ros2_not_servo(self):
        steps = [dict(s) for s in F.WORKFLOWS["robot_cell"]]
        steps[0]["cycle_us"] = 1000
        self.assertEqual(F.summary(steps, "t7")["decision"],
                         "held")

    def test_physical_held_even_checked(self):
        steps = [dict(s) for s in F.WORKFLOWS["msla_ir"]]
        steps.append({"node": "wash_cure",
                      "fmt_in": "receipt",
                      "fmt_out": "receipt", "checks": 5})
        self.assertEqual(F.summary(steps, "t8")["decision"],
                         "held")

    def test_protect_and_probe(self):
        self.assertEqual(F.protect("print_start")["class"],
                         "held")
        self.assertEqual(F.protect("plan")["class"], "etched")
        self.assertEqual(F.protect("plan", {"email": "x"})
                         ["class"], "held")
        self.assertEqual(F.probe("ethercat")["state"],
                         "skip_absent")
        with self.assertRaises(ValueError):
            F.strand("mce")

    def test_refusals(self):
        with self.assertRaises(ValueError):
            F.step({"node": "cad_ops", "edge_mw": 1.5})
        with self.assertRaises(ValueError):
            F.step({"node": "cad_ops", "edge_mw": True})
        with self.assertRaises(ValueError):
            F.run(F.WORKFLOWS["msla_ir"], "")
        with self.assertRaises(ValueError):
            F.variables({"gate": 0})
        with self.assertRaises(ValueError):
            F.step({"node": "nope"})

    def test_pack_gaia_ms(self):
        pos, neg = 0b1010, 0b0101
        self.assertNotEqual(F.pack(pos, neg),
                            F.pack(pos, neg, True))
        # [0,+1,-1,0] low nibble: gaia 0x24, ms 0x49
        self.assertEqual(F.pack(0b0010, 0b0100)[:2], "24")
        self.assertEqual(F.pack(0b0010, 0b0100, True)[:2],
                         "49")

    def test_summary_not_record_and_bench(self):
        out = F.summary(F.WORKFLOWS["fdm_ir"], "t9")
        self.assertIsNone(out["close"])
        self.assertFalse(out["record"])
        b1, b2 = F.bench(), F.bench()
        self.assertEqual(b1, b2)
        self.assertEqual(b1["denominator"], 400)
        self.assertEqual(b1["etched"] + b1["photon"] +
                         b1["passed"] + b1["held"], 400)

if __name__ == "__main__":
    unittest.main()
