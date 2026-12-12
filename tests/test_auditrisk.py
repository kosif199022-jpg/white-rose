"""اختبارات بوابة audit.riskmodel (نموذج مخاطر
المراجعة): RMM = IR x CR، وحل مخاطر الاكتشاف
المطلوبة من الهدف 0.05، ووحدات تأكيد ‎-ln(DR)‎،
وإجراءات استجابة، وإعفاءات بكود دقيق + سبب."""
import copy
import hashlib
import unittest

import white_rose.auditrisk as auditrisk


def areas():
    return [
        {"id": "revenue-existence",
         "assertion": "existence",
         "inherent": "high", "control": "medium",
         "planned_detection": 0.09,
         "procedures": [{"kind": "substantive"},
                        {"kind": "analytical"}]},
        {"id": "cash-completeness",
         "assertion": "completeness",
         "inherent": "low", "control": "low",
         "procedures": ["substantive"]},
        {"id": "inventory-valuation",
         "assertion": "valuation",
         "inherent": 0.8, "control": 0.8,
         "procedures": ["substantive", "controls"]}]


def bundle(**over):
    data = {"board": {"name": "auditrisk-demo"},
            "licence": "contract-only",
            "areas": areas()}
    data.update(over)
    if "rendered" not in over:
        data["rendered"] = auditrisk.auditrisk_compile(
            data["areas"],
            target_audit_risk=data.get(
                "target_audit_risk", 0.05))
    return data


class AuditriskTest(unittest.TestCase):
    def test_compile_numbers(self):
        c = auditrisk.auditrisk_compile(areas())
        by_id = {r["id"]: r for r in c["areas"]}
        self.assertEqual(
            by_id["revenue-existence"]["rmm"], 0.54)
        self.assertEqual(
            by_id["revenue-existence"]
            ["required_detection"], 0.092593)
        self.assertEqual(
            by_id["revenue-existence"]
            ["achieved_audit_risk"], 0.0486)
        self.assertEqual(
            by_id["inventory-valuation"]
            ["required_detection"], 0.078125)
        self.assertEqual(c["stats"]["max_rmm"], 0.64)
        self.assertEqual(
            c["stats"]["total_assurance_units"],
            5.516778)
        self.assertEqual(
            c["sha256"],
            "bd87d732b44832ad0419b1dddcb5d7c542673f"
            "ba25870fc040831408595ce745")

    def test_good_bundle_ready(self):
        report = auditrisk.auditrisk_report(
            auditrisk.auditrisk_plan(bundle()))
        self.assertTrue(report["ok"])
        self.assertTrue(report["auditrisk_ready"])
        self.assertEqual(report["errors"], 0)
        self.assertIn("auditrisk_ready=True",
                      report["text"])

    def test_over_target_blocks(self):
        bad = areas()
        bad[0]["planned_detection"] = 0.5
        report = auditrisk.auditrisk_report(
            auditrisk.auditrisk_plan(
                bundle(areas=bad)))
        self.assertFalse(report["ok"])
        self.assertIn("auditrisk-over-target",
                      report["by_code"])

    def test_unanswered_and_high_rmm(self):
        bad = areas()
        bad[1]["procedures"] = []
        bad[2]["procedures"] = ["analytical"]
        report = auditrisk.auditrisk_report(
            auditrisk.auditrisk_plan(
                bundle(areas=bad)))
        self.assertIn("auditrisk-unanswered",
                      report["by_code"])
        self.assertIn(
            "auditrisk-high-rmm-response",
            report["by_code"])

    def test_bad_area_and_duplicate(self):
        bad = areas() + [
            {"id": "cash-completeness",
             "inherent": 0.5, "control": 0.5,
             "procedures": ["substantive"]},
            {"id": "broken", "inherent": "extreme",
             "control": 2, "procedures": ["magic"]}]
        report = auditrisk.auditrisk_report(
            auditrisk.auditrisk_plan(
                bundle(areas=bad)))
        self.assertIn("auditrisk-duplicate-area",
                      report["by_code"])
        self.assertIn("auditrisk-bad-area",
                      report["by_code"])

    def test_target_range_and_licence(self):
        report = auditrisk.auditrisk_report(
            auditrisk.auditrisk_plan(bundle(
                target_audit_risk=1.5,
                licence="MIT")))
        self.assertIn("auditrisk-target-range",
                      report["by_code"])
        self.assertIn("auditrisk-licence",
                      report["by_code"])

    def test_required_detection_capped(self):
        c = auditrisk.auditrisk_compile(
            [{"id": "tiny", "inherent": 0.1,
              "control": 0.1,
              "procedures": ["analytical"]}])
        self.assertEqual(
            c["areas"][0]["required_detection"], 1.0)
        self.assertEqual(
            c["areas"][0]["assurance_units"], 0.0)

    def test_waiver_needs_exact_code_and_reason(self):
        bad = areas()
        bad[1]["procedures"] = []
        waived = auditrisk.auditrisk_report(
            auditrisk.auditrisk_plan(bundle(
                areas=bad, accepted=[{
                    "code": "auditrisk-unanswered",
                    "reason": "cash confirmed by bank "
                              "letter, filed"}])))
        self.assertTrue(waived["ok"])
        self.assertEqual(waived["waived"],
                         ["auditrisk-unanswered"])
        no_reason = auditrisk.auditrisk_report(
            auditrisk.auditrisk_plan(bundle(
                areas=bad, accepted=[{
                    "code": "auditrisk-unanswered"}])))
        self.assertFalse(no_reason["ok"])
        self.assertIn("auditrisk-accept-no-reason",
                      no_reason["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(
            data["rendered"])
        data["rendered"]["stats"]["areas"] = 99
        report = auditrisk.auditrisk_report(
            auditrisk.auditrisk_plan(data))
        self.assertIn("auditrisk-rendered-mismatch",
                      report["by_code"])
        self.assertFalse(report["auditrisk_ready"])

    def test_exports_deterministic(self):
        c = auditrisk.auditrisk_compile(areas())
        js = auditrisk.auditrisk_export_json_text(c)
        csv_text = auditrisk.auditrisk_export_csv_text(c)
        self.assertEqual(
            js, auditrisk.auditrisk_export_json_text(
                auditrisk.auditrisk_compile(areas())))
        self.assertTrue(csv_text.startswith(
            "id,assertion,inherent,control,rmm,"))
        self.assertEqual(
            hashlib.sha256(csv_text.encode())
            .hexdigest(),
            hashlib.sha256(
                auditrisk.auditrisk_export_csv_text(c)
                .encode()).hexdigest())

    def test_handler_measure_mode(self):
        report = auditrisk.HANDLERS[
            "audit.riskmodel"]({
                "board": {"name": "x"},
                "licence": "contract-only",
                "areas": areas()})
        self.assertEqual(report["mode"], "measure")
        self.assertTrue(report["auditrisk_ready"])
        self.assertIn("audit.riskmodel",
                      auditrisk.INFO)

    def test_coverage_and_shape(self):
        cov = auditrisk.auditrisk_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        with self.assertRaises(ValueError):
            auditrisk.auditrisk_compile("nope")
        with self.assertRaises(ValueError):
            auditrisk.auditrisk_check({"kind": "x"})


if __name__ == "__main__":
    unittest.main()
