"""اختبارات بوابة audit.acctree (شجرة دليل
الحسابات والتجميع): يتيم/دورة/ترحيل على غير
ورقة، تجميع Decimal حتى الجذور، توازن إجمالي،
وإعفاءات بكود دقيق + سبب."""
import copy
import unittest

import white_rose.acctree as accttree


def accounts():
    return [
        {"code": "1000", "type": "asset"},
        {"code": "1100", "parent": "1000",
         "type": "asset"},
        {"code": "1110", "parent": "1100",
         "type": "asset"},
        {"code": "1120", "parent": "1100",
         "type": "asset"},
        {"code": "2000", "type": "liability"},
        {"code": "2100", "parent": "2000",
         "type": "liability"},
        {"code": "3000", "type": "equity"},
        {"code": "3100", "parent": "3000",
         "type": "equity"},
        {"code": "4000", "type": "revenue"},
        {"code": "4100", "parent": "4000",
         "type": "revenue"},
        {"code": "5000", "type": "expense"},
        {"code": "5100", "parent": "5000",
         "type": "expense"},
        {"code": "5200", "parent": "5000",
         "type": "expense"},
    ]


def postings():
    return [
        {"code": "1110", "debit": "1000.00"},
        {"code": "1120", "debit": "500"},
        {"code": "2100", "credit": "300"},
        {"code": "3100", "credit": "800"},
        {"code": "4100", "credit": "900"},
        {"code": "5100", "debit": "400"},
        {"code": "5200", "debit": "100"},
    ]


def bundle(**over):
    data = {"board": {"name": "accttree-demo"},
            "licence": "contract-only",
            "accounts": accounts(),
            "postings": postings()}
    data.update(over)
    if "rendered" not in over:
        data["rendered"] = accttree.accttree_compile(
            data["accounts"], data.get("postings"))
    return data


class AcctreeTest(unittest.TestCase):
    def test_rollup_numbers(self):
        c = accttree.accttree_compile(accounts(),
                                     postings())
        by_code = {r["code"]: r
                   for r in c["accounts"]}
        self.assertEqual(by_code["1100"]["debit"],
                         "1500")
        self.assertEqual(by_code["1000"]["balance"],
                         "1500")
        self.assertEqual(by_code["4000"]["balance"],
                         "900")
        self.assertEqual(by_code["1110"]["depth"], 2)
        self.assertTrue(by_code["1110"]["leaf"])
        self.assertFalse(by_code["1100"]["leaf"])
        self.assertEqual(c["stats"]["total_debit"],
                         "2000")
        self.assertEqual(c["stats"]["total_credit"],
                         "2000")
        self.assertTrue(c["stats"]["balanced"])
        self.assertEqual(c["stats"]["roots"],
                         ["1000", "2000", "3000",
                          "4000", "5000"])
        self.assertEqual(c["stats"]["max_depth"], 2)

    def test_good_bundle_ready(self):
        report = accttree.accttree_report(
            accttree.accttree_plan(bundle()))
        self.assertTrue(report["ok"], report["text"])
        self.assertTrue(report["accttree_ready"])

    def test_unbalanced_blocks(self):
        bad = postings() + [
            {"code": "1110", "debit": "1"}]
        report = accttree.accttree_report(
            accttree.accttree_plan(
                bundle(postings=bad)))
        self.assertIn("accttree-unbalanced",
                      report["by_code"])

    def test_orphan_and_cycle(self):
        bad = accounts() + [
            {"code": "9000", "parent": "missing",
             "type": "asset"},
            {"code": "9100", "parent": "9200",
             "type": "asset"},
            {"code": "9200", "parent": "9100",
             "type": "asset"}]
        report = accttree.accttree_report(
            accttree.accttree_plan(
                bundle(accounts=bad)))
        self.assertIn("accttree-orphan",
                      report["by_code"])
        self.assertIn("accttree-cycle",
                      report["by_code"])

    def test_posting_rules(self):
        bad_accounts = accounts()
        bad_accounts[3]["active"] = False
        bad = postings() + [
            {"code": "1100", "debit": "5"},
            {"code": "1120", "debit": "5"},
            {"code": "7777", "debit": "5"},
            {"code": "1110", "debit": "-5"}]
        report = accttree.accttree_report(
            accttree.accttree_plan(bundle(
                accounts=bad_accounts, postings=bad)))
        self.assertIn("accttree-non-leaf-posting",
                      report["by_code"])
        self.assertIn("accttree-inactive-posting",
                      report["by_code"])
        self.assertIn("accttree-unknown-posting",
                      report["by_code"])
        self.assertIn("accttree-bad-posting",
                      report["by_code"])

    def test_duplicate_and_bad_account(self):
        bad = accounts() + [
            {"code": "1110", "type": "asset"},
            {"code": "6000", "type": "magic"}]
        report = accttree.accttree_report(
            accttree.accttree_plan(
                bundle(accounts=bad)))
        self.assertIn("accttree-duplicate-account",
                      report["by_code"])
        self.assertIn("accttree-bad-account",
                      report["by_code"])

    def test_type_mismatch_warns(self):
        bad = accounts() + [
            {"code": "1130", "parent": "1100",
             "type": "expense"}]
        report = accttree.accttree_report(
            accttree.accttree_plan(
                bundle(accounts=bad)))
        self.assertIn("accttree-type-mismatch",
                      report["by_code"])
        self.assertTrue(report["ok"])

    def test_decimal_exactness(self):
        rows = [{"code": "1", "type": "asset"},
                {"code": "2", "type": "equity"}]
        posts = [{"code": "1", "debit": "0.1"},
                 {"code": "1", "debit": "0.2"},
                 {"code": "2", "credit": "0.3"}]
        c = accttree.accttree_compile(rows, posts)
        self.assertTrue(c["stats"]["balanced"])
        self.assertEqual(c["stats"]["total_debit"],
                         "0.3")

    def test_waiver(self):
        bad = postings() + [
            {"code": "1110", "debit": "1"}]
        report = accttree.accttree_report(
            accttree.accttree_plan(bundle(
                postings=bad, accepted=[{
                    "code": "accttree-unbalanced",
                    "reason": "suspense entry pending "
                              "bank statement"}])))
        self.assertTrue(report["ok"])
        self.assertEqual(report["waived"],
                         ["accttree-unbalanced"])

    def test_rendered_mismatch_and_licence(self):
        data = bundle(licence="MIT")
        data["rendered"] = copy.deepcopy(
            data["rendered"])
        data["rendered"]["stats"]["accounts"] = 1
        report = accttree.accttree_report(
            accttree.accttree_plan(data))
        self.assertIn("accttree-licence",
                      report["by_code"])
        self.assertIn("accttree-rendered-mismatch",
                      report["by_code"])

    def test_exports_and_handler(self):
        c = accttree.accttree_compile(accounts(),
                                     postings())
        self.assertEqual(
            accttree.accttree_export_json_text(c),
            accttree.accttree_export_json_text(
                accttree.accttree_compile(
                    accounts(), postings())))
        self.assertTrue(
            accttree.accttree_export_csv_text(c)
            .startswith("code,parent,type,"))
        report = accttree.HANDLERS["audit.acctree"]({
            "board": {"name": "x"},
            "licence": "contract-only",
            "accounts": accounts(),
            "postings": postings()})
        self.assertEqual(report["mode"], "measure")
        self.assertTrue(report["accttree_ready"])

    def test_coverage_and_shape(self):
        cov = accttree.accttree_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        with self.assertRaises(ValueError):
            accttree.accttree_compile("nope")
        with self.assertRaises(ValueError):
            accttree.accttree_check({"kind": "x"})


if __name__ == "__main__":
    unittest.main()
