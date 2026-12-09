"""اختبارات قائمة قفل الفترة (white_rose.period_close)."""
import unittest

from white_rose import period_close

CLEAN = {
    "period": "2026-12",
    "previous_period_closed": True,
    "trial_balance": {"rows": [
        {"account": "نقدية", "debit": "5000.00", "credit": "0"},
        {"account": "مبيعات", "debit": "0", "credit": "3000.00"},
        {"account": "رأس مال", "debit": "0", "credit": "2000.00"},
    ]},
    "reconciliation": {"left": [
        {"reference": "كشف-1", "amount": "1200.00"},
        {"reference": "كشف-2", "amount": "800.00"},
    ], "right": [
        {"reference": "كشف-1", "amount": "1200.00"},
        {"reference": "كشف-2", "amount": "800.00"},
    ]},
    "cash": [
        {"account": "نقدية", "balance": "5000.00"},
        {"account": "بنك", "balance": "0"},
    ],
    "entries": [
        {"id": "JE-001", "posted": True},
        {"id": "JE-002", "posted": True},
    ],
}


def _with(**overrides):
    import copy
    payload = copy.deepcopy(CLEAN)
    for key, value in overrides.items():
        payload[key] = value
    return payload


class CleanTests(unittest.TestCase):
    def test_clean_plan_totals(self):
        plan = period_close.period_close_plan(CLEAN)
        self.assertEqual(plan["kind"], period_close.PERIOD_CLOSE_KIND)
        self.assertEqual(plan["period"], "2026-12")
        self.assertEqual(plan["trial_balance"]["total_debit"], "5000.00")
        self.assertEqual(plan["trial_balance"]["total_credit"], "5000.00")
        self.assertTrue(plan["trial_balance"]["balanced"])
        self.assertEqual(plan["reconciliation"]["matched_reference_count"], 2)
        self.assertEqual(plan["cash_account_count"], 2)
        self.assertEqual(plan["entry_count"], 2)

    def test_clean_check_all_pass_and_close_allowed(self):
        check = period_close.period_close_check(
            period_close.period_close_plan(CLEAN))
        self.assertTrue(check["ok"])
        self.assertTrue(check["close_allowed"])
        self.assertEqual(check["passed"], 5)
        self.assertEqual(check["failed"], 0)
        self.assertEqual(check["failed_codes"], [])
        codes = [c["code"] for c in check["checks"]]
        self.assertEqual(codes, list(period_close._CHECKS))

    def test_clean_report_carries_limitation(self):
        report = period_close.period_close_report(
            period_close.period_close_plan(CLEAN))
        self.assertEqual(report["capability"], "audit.period_close")
        self.assertTrue(report["close_allowed"])
        self.assertIn("ليس قرار قفل محاسبي", report["limitation"])
        self.assertIn("يُسمَح بالإغلاق", report["text"])

    def test_handler_and_info(self):
        result = period_close.HANDLERS["audit.period_close"](CLEAN)
        self.assertTrue(result["close_allowed"])
        self.assertIn("audit.period_close", period_close.INFO)
        self.assertIn("قفل فترة",
                      period_close.INFO["audit.period_close"][0])
        self.assertIn("trial_balance",
                      period_close.INFO["audit.period_close"][1])


class FailureTests(unittest.TestCase):
    def test_unbalanced_trial_balance_blocks_close(self):
        payload = _with(trial_balance={"rows": [
            {"account": "نقدية", "debit": "5000.00", "credit": "0"},
            {"account": "مبيعات", "debit": "0", "credit": "2999.99"},
        ]})
        check = period_close.period_close_check(
            period_close.period_close_plan(payload))
        self.assertFalse(check["close_allowed"])
        self.assertIn("trial-balance-balanced", check["failed_codes"])
        failed = [c for c in check["checks"]
                  if c["code"] == "trial-balance-balanced"][0]
        self.assertEqual(failed["evidence"]["difference"], "2000.01")

    def test_unmatched_reconciliation_blocks_close(self):
        payload = _with(reconciliation={"left": [
            {"reference": "كشف-1", "amount": "1200.00"},
            {"reference": "كشف-9", "amount": "100.00"},
        ], "right": [
            {"reference": "كشف-1", "amount": "1199.00"},
        ]})
        check = period_close.period_close_check(
            period_close.period_close_plan(payload))
        self.assertFalse(check["close_allowed"])
        self.assertIn("no-unmatched-items", check["failed_codes"])
        failed = [c for c in check["checks"]
                  if c["code"] == "no-unmatched-items"][0]
        self.assertEqual(failed["evidence"]["left_only"], ["كشف-9"])
        self.assertEqual(len(failed["evidence"]["amount_mismatches"]), 1)

    def test_negative_cash_blocks_close(self):
        payload = _with(cash=[
            {"account": "نقدية", "balance": "-150.25"},
        ])
        check = period_close.period_close_check(
            period_close.period_close_plan(payload))
        self.assertFalse(check["close_allowed"])
        self.assertIn("no-negative-cash", check["failed_codes"])
        failed = [c for c in check["checks"]
                  if c["code"] == "no-negative-cash"][0]
        self.assertEqual(failed["evidence"]["negative_cash_accounts"],
                         ["نقدية"])

    def test_unposted_entry_blocks_close(self):
        payload = _with(entries=[
            {"id": "JE-001", "posted": True},
            {"id": "JE-002", "posted": False},
        ])
        check = period_close.period_close_check(
            period_close.period_close_plan(payload))
        self.assertFalse(check["close_allowed"])
        self.assertIn("all-entries-posted", check["failed_codes"])
        failed = [c for c in check["checks"]
                  if c["code"] == "all-entries-posted"][0]
        self.assertEqual(failed["evidence"]["unposted_entry_ids"],
                         ["JE-002"])

    def test_previous_period_open_blocks_close(self):
        payload = _with(previous_period_closed=False)
        check = period_close.period_close_check(
            period_close.period_close_plan(payload))
        self.assertFalse(check["close_allowed"])
        self.assertIn("previous-period-closed", check["failed_codes"])

    def test_all_five_fail_together(self):
        payload = _with(
            previous_period_closed=False,
            trial_balance={"rows": [
                {"account": "نقدية", "debit": "100.00", "credit": "0"},
            ]},
            reconciliation={"left": [{"reference": "أ", "amount": "1"}],
                            "right": []},
            cash=[{"account": "نقدية", "balance": "-1"}],
            entries=[{"id": "JE-1", "posted": False}])
        check = period_close.period_close_check(
            period_close.period_close_plan(payload))
        self.assertEqual(check["passed"], 0)
        self.assertEqual(check["failed"], 5)
        self.assertFalse(check["close_allowed"])


class ValidationTests(unittest.TestCase):
    def test_missing_period_rejected(self):
        payload = _with()
        del payload["period"]
        with self.assertRaises(ValueError):
            period_close.period_close_plan(payload)

    def test_non_boolean_previous_flag_rejected(self):
        with self.assertRaises(ValueError):
            period_close.period_close_plan(
                _with(previous_period_closed="yes"))

    def test_bad_amount_rejected(self):
        payload = _with(trial_balance={"rows": [
            {"account": "نقدية", "debit": "12.3456789", "credit": "0"},
        ]})
        with self.assertRaises(ValueError):
            period_close.period_close_plan(payload)

    def test_negative_trial_balance_amount_rejected(self):
        payload = _with(trial_balance={"rows": [
            {"account": "نقدية", "debit": "-5", "credit": "0"},
        ]})
        with self.assertRaises(ValueError):
            period_close.period_close_plan(payload)

    def test_non_boolean_posted_rejected(self):
        with self.assertRaises(ValueError):
            period_close.period_close_plan(
                _with(entries=[{"id": "JE-1", "posted": "yes"}]))

    def test_wrong_plan_rejected_by_check(self):
        with self.assertRaises(ValueError):
            period_close.period_close_check({"kind": "other"})

    def test_empty_cash_and_entries_allowed(self):
        payload = _with(cash=[], entries=[])
        check = period_close.period_close_check(
            period_close.period_close_plan(payload))
        self.assertTrue(check["close_allowed"])


if __name__ == "__main__":
    unittest.main()
