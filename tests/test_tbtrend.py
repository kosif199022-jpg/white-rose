"""اختبارات بوابة audit.tbtrend (التحليل المركب
لميزان المراجعة): تدفق مشروح، نسب لكل فترة،
بنفورد للرقم الأول، وإعفاءات بكود دقيق + سبب."""
import copy
import unittest

import white_rose.tbtrend as tbtrend


def accounts():
    rows = [
        ("cash", "asset", [100, 110, 121]),
        ("receivables", "asset", [200, 210, 300]),
        ("inventory", "asset", [300, 320, 330]),
        ("prepaid", "asset", [40, 45, 50]),
        ("fixed", "asset", [900, 880, 860]),
        ("payables", "liability", [150, 160, 170]),
        ("loans", "liability", [400, 380, 360]),
        ("accrued", "liability", [60, 65, 70]),
        ("capital", "equity", [500, 500, 500]),
        ("retained", "equity", [430, 510, 611]),
        ("revenue", "revenue", [1000, 1100, 1250]),
        ("other-income", "revenue", [20, 25, 29]),
        ("cogs", "expense", [600, 660, 760]),
        ("opex", "expense", [250, 260, 270]),
        ("depreciation", "expense", [90, 90, 90]),
        ("interest", "expense", [35, 33, 31]),
        ("tax", "expense", [45, 52, 60]),
        ("rent", "expense", [120, 120, 132]),
    ]
    out = [{"code": c, "category": k,
            "balances": b} for c, k, b in rows]
    for row in out:
        if row["code"] == "receivables":
            row["explanation"] = (
                "new wholesale customer, terms "
                "extended in Q4")
    return out


def bundle(**over):
    data = {"board": {"name": "tbtrend-demo"},
            "licence": "contract-only",
            "periods": ["2023", "2024", "2025"],
            "accounts": accounts()}
    data.update(over)
    if "rendered" not in over:
        data["rendered"] = tbtrend.tbtrend_compile(
            data["periods"], data["accounts"],
            threshold_pct=data.get(
                "threshold_pct", 20.0),
            materiality=data.get("materiality"))
    return data


class TbtrendTest(unittest.TestCase):
    def test_compile_numbers(self):
        c = tbtrend.tbtrend_compile(
            ["2023", "2024", "2025"], accounts())
        by_code = {r["code"]: r
                   for r in c["accounts"]}
        recv = by_code["receivables"]
        self.assertEqual(recv["change"], 90.0)
        self.assertAlmostEqual(
            recv["change_pct"], 42.857143, places=5)
        self.assertTrue(recv["flagged"])
        self.assertTrue(recv["explained"])
        self.assertEqual(recv["direction"], "up")
        self.assertEqual(
            by_code["loans"]["direction"], "down")
        self.assertEqual(
            by_code["capital"]["direction"], "flat")
        self.assertEqual(c["stats"]["accounts"], 18)
        self.assertEqual(c["stats"]["benford_n"], 54)
        ratios = {r["period"]: r
                  for r in c["ratios"]}
        self.assertIsNotNone(
            ratios["2025"]["debt_ratio"])
        self.assertIsNotNone(
            ratios["2025"]["net_margin"])

    def test_good_bundle_ready(self):
        report = tbtrend.tbtrend_report(
            tbtrend.tbtrend_plan(bundle()))
        self.assertTrue(report["ok"], report["text"])
        self.assertTrue(report["tbtrend_ready"])

    def test_unexplained_flux_blocks(self):
        bad = accounts()
        for row in bad:
            row.pop("explanation", None)
        report = tbtrend.tbtrend_report(
            tbtrend.tbtrend_plan(
                bundle(accounts=bad)))
        self.assertFalse(report["ok"])
        self.assertIn("tbtrend-flux-unexplained",
                      report["by_code"])

    def test_materiality_floor_unflags(self):
        c = tbtrend.tbtrend_compile(
            ["2023", "2024", "2025"], accounts(),
            materiality=1000)
        self.assertEqual(c["stats"]["flagged"], [])

    def test_bad_periods_and_accounts(self):
        bad = accounts() + [
            {"code": "cash", "category": "asset",
             "balances": [1, 2, 3]},
            {"code": "broken", "category": "magic",
             "balances": [1, 2]},
            {"code": "short", "category": "asset",
             "balances": [1, 2]}]
        report = tbtrend.tbtrend_report(
            tbtrend.tbtrend_plan(
                bundle(accounts=bad)))
        self.assertIn("tbtrend-duplicate-account",
                      report["by_code"])
        self.assertIn("tbtrend-bad-account",
                      report["by_code"])
        one = tbtrend.tbtrend_report(
            tbtrend.tbtrend_plan(bundle(
                periods=["2025"],
                accounts=[{"code": "a",
                           "category": "asset",
                           "balances": [1]}])))
        self.assertIn("tbtrend-periods",
                      one["by_code"])

    def test_zero_denominator_named(self):
        rows = [
            {"code": "loans", "category": "liability",
             "balances": [10, 10]},
            {"code": "revenue", "category": "revenue",
             "balances": [0, 5]}]
        c = tbtrend.tbtrend_compile(
            ["2024", "2025"], rows)
        self.assertIn("debt_ratio@2024",
                      c["stats"]["bad_ratios"])
        self.assertIsNone(
            c["ratios"][0]["debt_ratio"])

    def test_benford_thin_sample_warns(self):
        rows = [{"code": "a", "category": "asset",
                 "balances": [10, 20]}]
        report = tbtrend.tbtrend_report(
            tbtrend.tbtrend_plan(bundle(
                periods=["2024", "2025"],
                accounts=rows)))
        self.assertIn("tbtrend-benford-thin",
                      report["by_code"])

    def test_new_account_flagged(self):
        rows = accounts() + [{
            "code": "new-line", "category": "revenue",
            "balances": [0, 0, 500]}]
        c = tbtrend.tbtrend_compile(
            ["2023", "2024", "2025"], rows)
        self.assertIn("new-line",
                      c["stats"]["unexplained"])

    def test_waiver(self):
        bad = accounts()
        for row in bad:
            row.pop("explanation", None)
        report = tbtrend.tbtrend_report(
            tbtrend.tbtrend_plan(bundle(
                accounts=bad, accepted=[{
                    "code":
                        "tbtrend-flux-unexplained",
                    "reason": "explained in board "
                              "minutes, filed"}])))
        self.assertTrue(report["ok"])
        self.assertEqual(
            report["waived"],
            ["tbtrend-flux-unexplained"])

    def test_rendered_mismatch_and_licence(self):
        data = bundle(licence="MIT")
        data["rendered"] = copy.deepcopy(
            data["rendered"])
        data["rendered"]["stats"]["accounts"] = 1
        report = tbtrend.tbtrend_report(
            tbtrend.tbtrend_plan(data))
        self.assertIn("tbtrend-licence",
                      report["by_code"])
        self.assertIn("tbtrend-rendered-mismatch",
                      report["by_code"])

    def test_exports_and_handler(self):
        c = tbtrend.tbtrend_compile(
            ["2023", "2024", "2025"], accounts())
        self.assertEqual(
            tbtrend.tbtrend_export_json_text(c),
            tbtrend.tbtrend_export_json_text(
                tbtrend.tbtrend_compile(
                    ["2023", "2024", "2025"],
                    accounts())))
        self.assertTrue(
            tbtrend.tbtrend_export_csv_text(c)
            .startswith("code,category,change,"))
        report = tbtrend.HANDLERS["audit.tbtrend"]({
            "board": {"name": "x"},
            "licence": "contract-only",
            "periods": ["2023", "2024", "2025"],
            "accounts": accounts()})
        self.assertEqual(report["mode"], "measure")
        self.assertTrue(report["tbtrend_ready"])

    def test_coverage_and_shape(self):
        cov = tbtrend.tbtrend_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        with self.assertRaises(ValueError):
            tbtrend.tbtrend_compile("x", [])
        with self.assertRaises(ValueError):
            tbtrend.tbtrend_check({"kind": "x"})


if __name__ == "__main__":
    unittest.main()
