"""اختبارات الأهمية النسبية (white_rose.materiality)."""
import json
import unittest

from white_rose import materiality as mat

ROWS = [
    {"account": "نقدية", "amount": "120000"},
    {"account": "عملاء", "amount": "310000"},
    {"account": "مخزون", "amount": "540000"},
    {"account": "مصروفات مدفوعة مقدمًا", "amount": "15000"},
]

PRIOR = [
    {"account": "نقدية", "amount": "100000"},
    {"account": "عملاء", "amount": "200000"},
    {"account": "مخزون", "amount": "500000"},
    {"account": "مصروفات مدفوعة مقدمًا", "amount": "15000"},
]

PAYLOAD = {"rows": ROWS, "prior_rows": PRIOR,
           "basis": "revenue", "basis_amount": "2400000"}


def _by_account(plan, name):
    return next(a for a in plan["accounts"] if a["account"] == name)


class ThresholdTests(unittest.TestCase):
    def test_defaults_revenue_basis(self):
        plan = mat.materiality_plan(PAYLOAD)
        self.assertEqual(plan["overall_materiality"], "120000")
        self.assertEqual(plan["performance_materiality"], "90000")
        self.assertEqual(plan["overall_pct"], "5")
        self.assertEqual(plan["performance_pct"], "75")
        self.assertEqual(plan["row_count"], 4)
        self.assertTrue(plan["has_prior"])

    def test_assets_basis_custom_pcts(self):
        plan = mat.materiality_plan({
            "rows": ROWS, "basis": "assets",
            "basis_amount": "10000000",
            "overall_pct": "1", "performance_pct": "50"})
        self.assertEqual(plan["overall_materiality"], "100000")
        self.assertEqual(plan["performance_materiality"], "50000")

    def test_fractional_thresholds_exact(self):
        plan = mat.materiality_plan({
            "rows": [{"account": "أ", "amount": "1"}],
            "basis": "revenue", "basis_amount": "333333",
            "overall_pct": "2.5"})
        self.assertEqual(plan["overall_materiality"], "8333.325")
        self.assertEqual(plan["performance_materiality"],
                         "6249.99375")

    def test_flags_above_thresholds(self):
        plan = mat.materiality_plan(PAYLOAD)
        self.assertEqual(plan["above_overall_accounts"],
                         ["عملاء", "مخزون", "نقدية"])
        self.assertEqual(plan["flagged_accounts"],
                         ["عملاء", "مخزون", "نقدية"])
        self.assertTrue(_by_account(plan, "مخزون")["above_overall"])
        self.assertTrue(_by_account(plan, "نقدية")["above_performance"])
        self.assertFalse(
            _by_account(plan, "مصروفات مدفوعة مقدمًا")
            ["above_performance"])


class RiskTests(unittest.TestCase):
    def test_risk_from_size_and_change(self):
        plan = mat.materiality_plan(PAYLOAD)
        # نقدية 120000 = الأهمية الكلية تمامًا → فوق الكلية (≥) → مرتفع
        self.assertEqual(_by_account(plan, "عملاء")["risk"], "high")
        self.assertEqual(_by_account(plan, "مخزون")["risk"], "high")
        self.assertEqual(_by_account(plan, "نقدية")["risk"], "high")
        self.assertEqual(
            _by_account(plan, "مصروفات مدفوعة مقدمًا")["risk"], "low")
        self.assertEqual(plan["overall_risk"], "high")
        self.assertEqual(plan["risk_counts"],
                         {"low": 1, "medium": 0, "high": 3})

    def test_big_change_alone_is_high_risk(self):
        plan = mat.materiality_plan({
            "rows": [{"account": "أ", "amount": "10000"}],
            "prior_rows": [{"account": "أ", "amount": "4000"}],
            "basis": "revenue", "basis_amount": "2400000"})
        account = plan["accounts"][0]
        self.assertEqual(account["change"], "6000")
        self.assertEqual(account["change_pct"], "150.00")
        self.assertEqual(account["risk"], "high")
        self.assertEqual(plan["overall_risk"], "high")

    def test_no_prior_means_size_only_risk(self):
        plan = mat.materiality_plan({
            "rows": [{"account": "أ", "amount": "10000"}],
            "basis": "revenue", "basis_amount": "2400000"})
        self.assertFalse(plan["has_prior"])
        self.assertIsNone(plan["accounts"][0]["prior_amount"])
        self.assertIsNone(plan["accounts"][0]["change_pct"])
        self.assertEqual(plan["accounts"][0]["risk"], "low")
        check = mat.materiality_check(plan)
        self.assertTrue(any(f["code"] == "no-prior-period"
                            for f in check["findings"]))

    def test_new_account_has_undefined_change(self):
        plan = mat.materiality_plan({
            "rows": [{"account": "جديد", "amount": "5000"}],
            "prior_rows": [{"account": "قديم", "amount": "7000"}],
            "basis": "revenue", "basis_amount": "2400000"})
        self.assertEqual(plan["new_accounts"], ["جديد"])
        self.assertEqual(plan["vanished_accounts"], ["قديم"])
        self.assertIsNone(plan["accounts"][0]["change_pct"])
        self.assertIsNone(plan["accounts"][0]["change"])

    def test_zero_prior_balance_is_undefined_change(self):
        plan = mat.materiality_plan({
            "rows": [{"account": "أ", "amount": "5000"}],
            "prior_rows": [{"account": "أ", "amount": "0"}],
            "basis": "revenue", "basis_amount": "2400000"})
        self.assertEqual(plan["accounts"][0]["change"], "5000")
        self.assertIsNone(plan["accounts"][0]["change_pct"])


class ValidationTests(unittest.TestCase):
    def test_empty_rows_rejected(self):
        with self.assertRaises(ValueError):
            mat.materiality_plan({"rows": [],
                                  "basis_amount": "1000"})

    def test_bad_basis_rejected(self):
        with self.assertRaises(ValueError):
            mat.materiality_plan({"rows": ROWS, "basis": "profit",
                                  "basis_amount": "1000"})

    def test_zero_basis_amount_rejected(self):
        with self.assertRaises(ValueError):
            mat.materiality_plan({"rows": ROWS, "basis_amount": "0"})

    def test_pct_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            mat.materiality_plan({"rows": ROWS, "basis_amount": "1000",
                                  "overall_pct": "0"})
        with self.assertRaises(ValueError):
            mat.materiality_plan({"rows": ROWS, "basis_amount": "1000",
                                  "performance_pct": "101"})

    def test_bad_amount_rejected(self):
        with self.assertRaises(ValueError):
            mat.materiality_plan(
                {"rows": [{"account": "أ", "amount": "-5"}],
                 "basis_amount": "1000"})
        with self.assertRaises(ValueError):
            mat.materiality_plan(
                {"rows": [{"account": "أ", "amount": "1.2345678"}],
                 "basis_amount": "1000"})

    def test_duplicate_accounts_summed_and_flagged(self):
        plan = mat.materiality_plan({
            "rows": [{"account": "أ", "amount": "100"},
                     {"account": "أ", "amount": "50"}],
            "basis_amount": "100000"})
        self.assertEqual(len(plan["accounts"]), 1)
        self.assertEqual(plan["accounts"][0]["amount"], "150")
        self.assertEqual(plan["duplicate_accounts"], ["أ"])


class ReportTests(unittest.TestCase):
    def test_handler_end_to_end(self):
        report = mat.HANDLERS["audit.materiality"](PAYLOAD)
        self.assertEqual(report["capability"], "audit.materiality")
        self.assertEqual(report["overall_materiality"], "120000")
        self.assertEqual(report["overall_risk"], "high")
        self.assertTrue(report["ok"])
        self.assertIn("limitation", report)
        self.assertIn("ليس قرار مراجعة", report["limitation"])
        self.assertIn("أهمية نسبية", report["text"])
        self.assertIn("audit.materiality", mat.INFO)

    def test_check_flags_warnings_not_errors(self):
        check = mat.materiality_check(mat.materiality_plan(PAYLOAD))
        self.assertTrue(check["ok"])
        self.assertEqual(check["errors"], 0)
        codes = {f["code"] for f in check["findings"]}
        self.assertIn("above-overall", codes)
        # حساب بين الأداء والكلية يأخذ إشارة above-performance وحدها
        mid = mat.materiality_plan({
            "rows": [{"account": "أ", "amount": "100000"}],
            "basis_amount": "2400000"})
        mid_check = mat.materiality_check(mid)
        mid_codes = {f["code"] for f in mid_check["findings"]}
        self.assertIn("above-performance", mid_codes)
        self.assertNotIn("above-overall", mid_codes)

    def test_deterministic_report(self):
        first = json.dumps(
            mat.HANDLERS["audit.materiality"](PAYLOAD),
            sort_keys=True, ensure_ascii=False)
        second = json.dumps(
            mat.HANDLERS["audit.materiality"](PAYLOAD),
            sort_keys=True, ensure_ascii=False)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
