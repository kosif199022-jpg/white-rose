"""اختبارات تعيين دليل الحسابات (white_rose.coa_map)."""
import unittest

from white_rose import coa_map


def _plan(accounts, allowlist=None):
    payload = {"accounts": accounts}
    if allowlist is not None:
        payload["allowlist"] = allowlist
    return coa_map.coa_map_plan(payload)


def _one(code, name):
    return {"code": code, "name": name}


class NormalizeTests(unittest.TestCase):
    def test_strips_tashkeel(self):
        self.assertEqual(coa_map.normalize_name("النَّقْدِيَّةُ"),
                         "النقدية")

    def test_unifies_alef_forms(self):
        self.assertEqual(coa_map.normalize_name("إيرادات أصول"),
                         "ايرادات اصول")

    def test_strips_tatweel_and_collapses_spaces(self):
        self.assertEqual(coa_map.normalize_name("مخـزون   بضاعة"),
                         "مخزون بضاعة")

    def test_lowercases_english(self):
        self.assertEqual(coa_map.normalize_name("Cash On Hand"),
                         "cash on hand")

    def test_non_string_raises(self):
        with self.assertRaises(ValueError):
            coa_map.normalize_name(42)


class MatchTests(unittest.TestCase):
    def test_exact_arabic_name(self):
        plan = _plan([_one("101", "النقدية والصندوق")])
        self.assertEqual(plan["matched"][0]["standard_code"], "AST-CASH")
        self.assertEqual(plan["matched"][0]["score"], 1.0)
        self.assertEqual(plan["matched"][0]["method"], "exact")
        self.assertEqual(plan["matched"][0]["group"], "أصول")

    def test_tashkeel_and_alef_variant_matches(self):
        plan = _plan([_one("401", "إِيرَادَاتُ خَدَمَاتٍ")])
        self.assertEqual(plan["matched"][0]["standard_code"],
                         "REV-SERVICE")

    def test_alias_matches(self):
        plan = _plan([_one("102", "الصندوق")])
        self.assertEqual(plan["matched"][0]["standard_code"], "AST-CASH")

    def test_english_name_matches(self):
        plan = _plan([_one("201", "Accounts Payable")])
        self.assertEqual(plan["matched"][0]["standard_code"], "LIA-PAY")

    def test_token_containment_matches(self):
        plan = _plan([_one("130", "مخزون البضاعة")])
        self.assertEqual(plan["matched"][0]["standard_code"], "AST-INV")
        self.assertEqual(plan["matched"][0]["method"],
                         "token-containment")

    def test_token_overlap_matches(self):
        plan = _plan([_one("330", "قروض الأجل الطويل بفوائد")])
        self.assertEqual(plan["matched"][0]["standard_code"],
                         "LIA-LOAN-LT")
        self.assertEqual(plan["matched"][0]["method"], "token-overlap")
        self.assertEqual(plan["matched"][0]["score"], 0.667)


class UnmatchedTests(unittest.TestCase):
    def test_unmatched_with_suggestions(self):
        plan = _plan([_one("999", "فوائد الأجل الطويل")])
        self.assertEqual(plan["matched_count"], 0)
        self.assertEqual(plan["unmatched_count"], 1)
        codes = [s["standard_code"]
                 for s in plan["unmatched"][0]["suggestions"]]
        self.assertIn("LIA-LOAN-LT", codes)

    def test_unmatched_without_any_shared_token(self):
        plan = _plan([_one("998", "حساب غامض تماما")])
        self.assertEqual(plan["unmatched"][0]["suggestions"], [])

    def test_unmatched_is_warning_not_error(self):
        plan = _plan([_one("998", "حساب غامض تماما")])
        check = coa_map.coa_map_check(plan)
        self.assertTrue(check["ok"])
        self.assertEqual(check["errors"], 0)
        self.assertEqual(check["warnings"], 1)
        self.assertEqual(check["findings"][0]["code"],
                         "unmatched-account")


class CheckTests(unittest.TestCase):
    def test_duplicate_standard_is_error(self):
        plan = _plan([_one("101", "الصندوق"),
                      _one("102", "نقدية")])
        check = coa_map.coa_map_check(plan)
        self.assertFalse(check["ok"])
        self.assertEqual(check["errors"], 1)
        self.assertEqual(check["findings"][0]["code"],
                         "duplicate-standard")

    def test_duplicate_allowed_by_allowlist(self):
        plan = _plan([_one("101", "الصندوق"),
                      _one("102", "نقدية")],
                     allowlist=["AST-CASH"])
        check = coa_map.coa_map_check(plan)
        self.assertTrue(check["ok"])
        self.assertEqual(check["errors"], 0)

    def test_empty_name_raises(self):
        with self.assertRaises(ValueError):
            _plan([_one("101", "   ")])

    def test_empty_accounts_is_error(self):
        plan = _plan([])
        check = coa_map.coa_map_check(plan)
        self.assertFalse(check["ok"])
        self.assertEqual(check["findings"][0]["code"], "no-accounts")

    def test_non_dict_payload_raises(self):
        with self.assertRaises(ValueError):
            coa_map.coa_map_plan("not a dict")

    def test_bad_plan_raises(self):
        with self.assertRaises(ValueError):
            coa_map.coa_map_check({"kind": "wrong"})


class ReportTests(unittest.TestCase):
    def test_report_counts_and_groups(self):
        plan = _plan([_one("101", "الصندوق"),
                      _one("201", "مبيعات"),
                      _one("998", "حساب غامض تماما")])
        report = coa_map.coa_map_report(plan)
        self.assertEqual(report["capability"], "audit.coa_map")
        self.assertEqual(report["account_count"], 3)
        self.assertEqual(report["matched_count"], 2)
        self.assertEqual(report["unmatched_count"], 1)
        self.assertEqual(report["matched_by_group"],
                         {"أصول": 1, "إيرادات": 1})
        self.assertTrue(report["ok"])
        self.assertIn("تعيين دليل حسابات", report["text"])

    def test_handler_and_info(self):
        result = coa_map.HANDLERS["audit.coa_map"](
            {"accounts": [_one("101", "الصندوق")]})
        self.assertEqual(result["matched_count"], 1)
        self.assertIn("audit.coa_map", coa_map.INFO)
        self.assertEqual(coa_map.INFO["audit.coa_map"][1], "accounts")
        with self.assertRaises(ValueError):
            coa_map.HANDLERS["audit.coa_map"]({"nope": []})

    def test_standard_chart_is_complete(self):
        chart = coa_map.standard_chart()
        self.assertEqual(len(chart), 28)
        groups = {item["group"] for item in chart}
        self.assertEqual(groups, {"أصول", "خصوم", "حقوق ملكية",
                                  "إيرادات", "مصروفات"})


if __name__ == "__main__":
    unittest.main()
