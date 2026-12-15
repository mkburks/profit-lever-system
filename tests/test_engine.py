"""Run: python -m unittest discover tests"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/profit-lever-system/scripts"))
import profit_engine as pe  # noqa: E402

EXAMPLE = json.loads((ROOT / "examples/brightpath-design.json").read_text())
BASE = {"leads": 200, "conversion": 0.1, "transactions": 2, "avg_sale": 5000, "margin": 0.25}


class ChainTests(unittest.TestCase):
    def test_chain_matches_spreadsheet_template(self):
        r = pe.chain(BASE)
        self.assertAlmostEqual(r["clients"], 20)
        self.assertAlmostEqual(r["revenue"], 200_000)
        self.assertAlmostEqual(r["profit"], 50_000)

    def test_ten_percent_on_all_five_compounds_to_61_percent(self):
        growth = pe.chain(pe.uniform(BASE, 0.10))["profit"] / pe.chain(BASE)["profit"] - 1
        self.assertAlmostEqual(growth, 1.1 ** 5 - 1)
        self.assertAlmostEqual(growth, 0.61051, places=5)

    def test_each_lever_moves_profit_equally(self):
        base = pe.chain(BASE)["profit"]
        for k in pe.LEVERS:
            self.assertAlmostEqual(pe.chain(pe.lift(BASE, {k: 0.1}))["profit"] / base, 1.1)

    def test_required_uniform_lift_hits_target(self):
        needed = pe.required_uniform_lift(BASE, 100_000)
        self.assertAlmostEqual(pe.chain(pe.uniform(BASE, needed))["profit"], 100_000)

    def test_conversion_and_margin_are_capped(self):
        out = pe.lift({**BASE, "conversion": 0.9, "margin": 0.9}, {"conversion": 0.5, "margin": 0.5})
        self.assertEqual(out["conversion"], 1.0)
        self.assertEqual(out["margin"], 0.95)


class ValidationTests(unittest.TestCase):
    def test_rejects_percent_entered_as_whole_number(self):
        self.assertTrue(pe.validate({**BASE, "conversion": 25}))

    def test_rejects_missing_lever(self):
        self.assertIn("missing: margin", pe.validate({k: v for k, v in BASE.items() if k != "margin"}))

    def test_reconcile_flags_big_revenue_gap(self):
        self.assertFalse(pe.reconcile(BASE, 300_000)["ok"])
        self.assertTrue(pe.reconcile(BASE, 205_000)["ok"])


class DiagnosisTests(unittest.TestCase):
    def test_full_capacity_turns_off_lead_growth(self):
        room = pe.headroom(BASE, "agency", {"capacity_used": 0.95})
        self.assertEqual(room["leads"]["room"], 0.0)
        self.assertNotIn("leads", pe.focus_levers(room))

    def test_weak_conversion_becomes_a_focus_lever(self):
        lv = {**BASE, "conversion": 0.08}
        self.assertIn("conversion", pe.focus_levers(pe.headroom(lv, "agency", {})))

    def test_stale_prices_get_more_room(self):
        old = pe.headroom(BASE, "agency", {"months_since_price_increase": 24})["avg_sale"]["room"]
        new = pe.headroom(BASE, "agency", {"months_since_price_increase": 3})["avg_sale"]["room"]
        self.assertGreater(old, new)

    def test_unknown_model_falls_back_to_other(self):
        self.assertEqual(pe.benchmarks_for("space_tourism")["label"], "Other service business")


class CapacityTests(unittest.TestCase):
    def test_volume_lifts_scale_back_to_fit_capacity(self):
        lifts = {"leads": 0.3, "conversion": 0.3, "transactions": 0.2, "avg_sale": 0.1, "margin": 0.2}
        fitted = pe.fit_to_capacity(lifts, 0.8)
        load = 0.8 * (1 + fitted["leads"]) * (1 + fitted["conversion"]) * (1 + fitted["transactions"])
        self.assertLessEqual(load, 0.95 + 1e-6)
        self.assertEqual(fitted["avg_sale"], 0.1)
        self.assertEqual(fitted["margin"], 0.2)

    def test_default_plan_stays_under_capacity(self):
        data = {**EXAMPLE}
        data.pop("plan_lifts")
        r = pe.analyze(data)
        self.assertTrue(r["capacity"]["ok"])


class StrategyTests(unittest.TestCase):
    def test_library_is_complete_and_unique(self):
        lib = pe.load_json("strategies.json")["strategies"]
        self.assertGreaterEqual(len(lib), 90)
        self.assertEqual(len({s["id"] for s in lib}), len(lib))
        for lever in pe.LEVERS:
            self.assertGreaterEqual(sum(s["lever"] == lever for s in lib), 15)

    def test_picks_respect_model_budget_and_exclusions(self):
        picks = pe.pick_strategies("personal_care", ["leads", "conversion"], "$", exclude=["C01"])
        self.assertTrue(picks)
        for s in picks:
            self.assertTrue("all" in s["fits"] or "personal_care" in s["fits"])
            self.assertEqual(s["cost"], "$")
            self.assertNotEqual(s["id"], "C01")


class FileTests(unittest.TestCase):
    def test_example_files_reference_real_strategies(self):
        ids = {s["id"] for s in pe.load_json("strategies.json")["strategies"]}
        for f in [ROOT / "examples/brightpath-design.json", ROOT / "skills/profit-lever-system/assets/example-input.json"]:
            data = json.loads(f.read_text())
            self.assertTrue(set(data["strategies"]) <= ids, f)
            self.assertFalse(pe.validate({k: float(v) for k, v in data["levers"].items()}))

    def test_benchmarks_are_ordered(self):
        for name, m in pe.load_json("benchmarks.json")["models"].items():
            for k in pe.BENCHMARKED:
                self.assertLess(m[k]["low"], m[k]["typical"], name)
                self.assertLess(m[k]["typical"], m[k]["strong"], name)


class ReportTests(unittest.TestCase):
    def test_example_report(self):
        r = pe.analyze(EXAMPLE)
        self.assertAlmostEqual(r["current"]["revenue"], 351_000)
        self.assertTrue(r["reconcile"]["ok"])
        self.assertEqual(r["benchmarks"]["conversion"]["position"], "under typical")
        self.assertIn("conversion", r["focus"])
        self.assertGreater(r["plan"]["profit"], r["current"]["profit"])
        self.assertTrue(r["capacity"]["ok"])
        self.assertEqual(r["goal"]["plan_hits_target"], True)
        self.assertEqual([s["id"] for s in r["strategies"]][:2], ["C01", "C05"])
        self.assertEqual(len(r["roadmap"]), 3)

    def test_dashboard_embeds_report(self):
        with tempfile.TemporaryDirectory() as d:
            out = pe.build_dashboard(pe.analyze(EXAMPLE), Path(d) / "x.html")
            html = out.read_text()
            self.assertIn("Brightpath Design Co.", html)
            self.assertNotIn("/*__REPORT__*/null", html)


if __name__ == "__main__":
    unittest.main()
