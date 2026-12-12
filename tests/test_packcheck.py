"""اختبارات بوابة film.packcheck (حزم مهارات موشن).

مقطع إثبات القلم الحي نفسه (packcheck-lantern-demo:
3 حزم و5 مهارات و4 مثبتة و3 حقائق)؛ حقائق
الإثبات معاد إنتاجها بالهاش: التجميع وSVG
والبيان وتصدير JSON بصيغة حزمة القلم وCSV
ولوحة PNG كلها مطابقة لتشغيل وحدة القلم وملفاته
المنشورة. السيئة رخصة MIT ووقت تشغيل مدفوع،
والتحذيرية خاصة بالوردة (كل الحزم مختارة؛ القلم
لا تحذير عنده) وموثّقتان. run230 بعد 95e56e2.
"""
import copy
import hashlib
import json
import unittest

from white_rose import packcheck

GOOD_SHA = "f237dd84ca44f0e36d4dc66a121e205efd6bea76c2fc514aabfa5116caf34786"
BAD_SHA = "b5cc57c2422944ef6ae402f5757d81d992787a1a488fa072b58729eb7508896d"
WARN_SHA = "9d6da1fb26f4a0418605dbe5b66d68a3e60ae1f46e9eeb9d3b705751703cc586"
COMPILE_SHA = "be2af1d4eb85de960e23f6ea0865e33b3bea367bca1e75131e6dc3cbc5718ef3"
SVG_SHA = "58cc13c8"
MANIFEST_SHA = "7349f7bd"
EXPORT_JSON_SHA = "0a164d42"
EXPORT_CSV_SHA = "0949537f"
PNG_SHA = "d02b53576d951f1191e0416abd8e6e5f7bbc862a2a5120302bdbcc91bfd932f0"


def bundle(mutate=None):
    data = copy.deepcopy(packcheck.packcheck_demo_bundle())
    if mutate is not None:
        mutate(data)
    data["install_set"] = \
        packcheck.packcheck_install_set(data)
    compiled = packcheck._packcheck_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def report_of(data):
    return packcheck.packcheck_report(
        packcheck.packcheck_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class PackcheckCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["total_skills"], 5)
        self.assertEqual(len(out["install_set"]), 4)
        self.assertEqual(out["facts"], 3)

    def test_units(self):
        data = bundle()
        self.assertEqual(
            packcheck.packcheck_install_set(data),
            ["beat-cuts", "caption-pop", "chart-exact",
             "counter-cards"])
        row = data["chart"]["rows"][0]
        self.assertEqual(
            packcheck.packcheck_chart_value(row, 0.5), 600.0)
        self.assertEqual(
            packcheck.packcheck_contact_tiles(24.0, 2.0), 12)
        self.assertEqual(
            packcheck.PACKCHECK_SELFCHECK_TOOLS,
            ("freeze", "contact", "probe"))

    def test_exports_proof(self):
        data = bundle()
        pen = {k: v for k, v in data.items()
               if k not in ("board", "licence", "rendered",
                            "status", "accepted")}
        pairs = (
            (packcheck.packcheck_svg_text(data), SVG_SHA),
            (packcheck.packcheck_manifest_text(data),
             MANIFEST_SHA),
            (packcheck.packcheck_export_json_text(pen),
             EXPORT_JSON_SHA),
            (packcheck.packcheck_export_csv_text(data),
             EXPORT_CSV_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)

    def test_png_board(self):
        png = packcheck.packcheck_png_bytes(bundle())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            packcheck.packcheck_compile("", {})

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data["packs"])
        packcheck._packcheck_compile_bundle(data)
        self.assertEqual(data["packs"], snapshot)


class PackcheckGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["packcheck_ready"])

        def paid(data):
            data["skills"][0]["runtime"] = "paid-hosted"
        bad = bundle(paid)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        def allsel(data):
            data["selected_packs"] = [
                "shortform", "data", "explainer"]
        warn = report_of(bundle(allsel))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("packcheck-all-selected",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_packs_select_folder_block(self):
        def dup(data):
            data["packs"][1]["skills"].append("beat-cuts")
        rep = report_of(bundle(dup))
        self.assertIn("packcheck-packs", rep["by_code"])

        def select(data):
            data["install_set"] = ["beat-cuts"]
        data = bundle()
        select(data)
        rep = report_of(data)
        self.assertIn("packcheck-select", rep["by_code"])

        def folder(data):
            data["skills"][0]["files"]["references"] = ""
            data["skills"][0]["selfcheck_tools"] = ["freeze"]
        rep = report_of(bundle(folder))
        self.assertIn("packcheck-folder", rep["by_code"])

    def test_facts_chart_handover_block(self):
        def fact(data):
            data["facts"][0]["value"] = "99"
        rep = report_of(bundle(fact))
        self.assertIn("packcheck-facts", rep["by_code"])

        def chart(data):
            data["chart"]["frames"][1]["values"][0] = 9999
        rep = report_of(bundle(chart))
        self.assertIn("packcheck-chart", rep["by_code"])

        def hand(data):
            data["handover"]["contact_tiles"] = 3
        rep = report_of(bundle(hand))
        self.assertIn("packcheck-handover", rep["by_code"])

    def test_licence_block(self):
        data = bundle()
        data["licence"] = "MIT"
        rep = report_of(data)
        self.assertIn("packcheck-licence", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["total_skills"] = 99
        rep = report_of(data)
        self.assertIn("packcheck-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["packcheck_verified"])

    def test_accepted_waiver(self):
        def allsel(data):
            data["selected_packs"] = [
                "shortform", "data", "explainer"]
        data = bundle(allsel)
        data["accepted"] = [{
            "code": "packcheck-all-selected",
            "reason": "all packs accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [
            {"code": "packcheck-all-selected"}]
        rep = report_of(data)
        self.assertIn("packcheck-accept-no-reason",
                      rep["by_code"])

    def test_coverage_eight(self):
        cov = packcheck.packcheck_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"], [
            "packs", "select", "folder", "facts", "chart",
            "handover", "local", "ship"])

    def test_text_and_check(self):
        plan = packcheck.packcheck_plan(bundle())
        check = packcheck.packcheck_check(plan)
        self.assertTrue(check["ok"])
        text = packcheck.packcheck_text(plan)
        self.assertIn("packcheck_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            packcheck.packcheck_check({})
        self.assertEqual(str(ctx.exception),
                         "not a packcheck_plan dict")

    def test_handler_measure_and_declared(self):
        handler = packcheck.HANDLERS["film.packcheck"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["packcheck_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = packcheck.HANDLERS["film.packcheck"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class PackcheckRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.packcheck", packcheck.HANDLERS)
        self.assertIn("film.packcheck", packcheck.INFO)

    def test_factory_binding(self):
        self.assertEqual(packcheck.packcheck_check.__name__,
                         "packcheck_check")
        self.assertEqual(packcheck.packcheck_check.__module__,
                         "white_rose.packcheck")
        self.assertIn("packcheck_plan",
                      packcheck.packcheck_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/packcheck_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 369)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["compile_hash"],
            COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["packcheck_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["packcheck_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["packcheck_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
