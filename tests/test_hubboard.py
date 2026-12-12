"""اختبارات بوابة film.hubboard (سبورة محور وأطراف).

مقطع إثبات القلم الحي نفسه (hubboard-lantern-demo:
13 مدخل سبورة وثلاث مراحل منجزة واستئناف audio)؛
حقائق الإثبات معاد إنتاجها بالهاش: التجميع
واللقطة وSVG والبيان وتصدير JSON بصيغة حزمة
القلم وCSV ولوحة PNG كلها مطابقة لتشغيل وحدة
القلم وملفاته المنشورة. تقرير البوابة بشكل
الوردة؛ السيئة رخصة MIT ورسالة طرف مباشرة،
والتحذيرية خاصة بالوردة (بلا مراحل منجزة؛
القلم لا تحذير عنده) وموثّقتان. هبط run228
أثناء دفعة النقل فضُمّ بالترتيب.
"""
import copy
import hashlib
import json
import unittest

from white_rose import hubboard

GOOD_SHA = "bac793d99c93b01dfc9d63f183952724c9f281b257cd2c82eaca41a95031b816"
BAD_SHA = "51fa0f1ab0c261a38897300145bf088525d728c426c5ffc659d0bc87ca17a28b"
WARN_SHA = "bbbfbdd40a13fdbfda70781766fe6fb91b1677b39b4a57d14839919dc69beeb5"
COMPILE_SHA = "4b0d404f0e4fcc7b3cf9a6d57ff34413a279c4e3418366b0b05f41b0f0276774"
SNAPSHOT_SHA = "34521a5ba08e5ed914bf088219256c1a17eb837b3a124512349d4a7751d41afb"
SVG_SHA = "f44e6277"
MANIFEST_SHA = "95818b05"
EXPORT_JSON_SHA = "2b9b614b"
EXPORT_CSV_SHA = "fd8c1aee"
PNG_SHA = "050a0be2190382f42dcdcad04983e68b3e06be8d3812a65b45f058972079c678"


def bundle(mutate=None):
    data = copy.deepcopy(hubboard.hubboard_demo_bundle())
    if mutate is not None:
        mutate(data)
    compiled = hubboard._hubboard_compile_bundle(data)
    data["board_chain"] = compiled["board"]
    data["snapshot"] = compiled["snapshot"]
    data["resume"] = compiled["resume"]
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def report_of(data):
    return hubboard.hubboard_report(
        hubboard.hubboard_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class HubboardCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["snapshot"]["hash"],
                         SNAPSHOT_SHA)
        self.assertEqual(len(out["board"]), 13)
        self.assertEqual(out["resume"], "audio")
        self.assertEqual(out["completed"],
                         ["ingestion", "character",
                          "storyboard"])

    def test_units(self):
        self.assertEqual(
            hubboard.hubboard_resume_point([]), "ingestion")
        self.assertEqual(
            hubboard.hubboard_resume_point(
                list(hubboard.HUBBOARD_STAGES)), None)
        self.assertEqual(
            hubboard.hubboard_secret_scan(
                {"a": "hello"}), [])
        self.assertEqual(len(hubboard.HUBBOARD_STAGES), 5)

    def test_exports_proof(self):
        data = bundle()
        pen = {k: v for k, v in data.items()
               if k not in ("board", "licence",
                            "board_chain", "rendered",
                            "status", "accepted")}
        pen["board"] = data["board_chain"]
        pairs = (
            (hubboard.hubboard_svg_text(data), SVG_SHA),
            (hubboard.hubboard_manifest_text(data),
             MANIFEST_SHA),
            (hubboard.hubboard_export_json_text(pen),
             EXPORT_JSON_SHA),
            (hubboard.hubboard_export_csv_text(
                data["entries"]), EXPORT_CSV_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)

    def test_png_board(self):
        png = hubboard.hubboard_png_bytes(bundle())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        data = bundle()
        with self.assertRaises(ValueError):
            hubboard.hubboard_compile(
                "", "novel", data["spokes"],
                data["entries"])
        with self.assertRaises(ValueError):
            hubboard.hubboard_compile(
                "x", "poem", data["spokes"],
                data["entries"])

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data["entries"])
        hubboard._hubboard_compile_bundle(data)
        self.assertEqual(data["entries"], snapshot)


class HubboardGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["hubboard_ready"])

        def direct(data):
            data["messages"].append(
                {"from": "agent-audio",
                 "to": "agent-render", "via": "direct"})
        bad = bundle(direct)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        def fresh(data):
            data["completed"] = []
            data["entries"] = [
                e for e in data["entries"]
                if e["kind"] != "approve"]
        warn = report_of(bundle(fresh))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("hubboard-no-completed",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_hub_namespace_reads_block(self):
        def hub(data):
            data["hub"] = "second-hub"
        rep = report_of(bundle(hub))
        self.assertIn("hubboard-hub", rep["by_code"])

        def namespace(data):
            for entry in data["entries"]:
                if entry["namespace"] == "audio" and \
                        entry["kind"] == "result":
                    entry["author"] = "agent-render"
        rep = report_of(bundle(namespace))
        self.assertIn("hubboard-namespace", rep["by_code"])

        def reads(data):
            for entry in data["entries"]:
                if entry["namespace"] == "audio" and \
                        entry["kind"] == "result":
                    entry["reads"] = ["render"]
        rep = report_of(bundle(reads))
        self.assertIn("hubboard-reads", rep["by_code"])

    def test_secret_local_block(self):
        def secret(data):
            data["credentials"] = ["plain-value"]
        rep = report_of(bundle(secret))
        self.assertIn("hubboard-secret", rep["by_code"])

        def local(data):
            data["project_dir"] = "/tmp/lantern"
            data["providers"]["render"] = "cloud"
        rep = report_of(bundle(local))
        self.assertIn("hubboard-local", rep["by_code"])

    def test_resume_board_block(self):
        def rerun(data):
            data["rerun"] = ["ingestion"]
        rep = report_of(bundle(rerun))
        self.assertIn("hubboard-resume", rep["by_code"])

        data = bundle()
        data["board_chain"] = []
        rep = report_of(data)
        self.assertIn("hubboard-board", rep["by_code"])

    def test_licence_block(self):
        data = bundle()
        data["licence"] = "MIT"
        rep = report_of(data)
        self.assertIn("hubboard-licence", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["messages"] = 99
        rep = report_of(data)
        self.assertIn("hubboard-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["hubboard_verified"])

    def test_accepted_waiver(self):
        def fresh(data):
            data["completed"] = []
            data["entries"] = [
                e for e in data["entries"]
                if e["kind"] != "approve"]
        data = bundle(fresh)
        data["accepted"] = [{
            "code": "hubboard-no-completed",
            "reason": "fresh start accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{"code": "hubboard-no-completed"}]
        rep = report_of(data)
        self.assertIn("hubboard-accept-no-reason",
                      rep["by_code"])

    def test_coverage_nine(self):
        cov = hubboard.hubboard_coverage()
        self.assertEqual(cov["total"], 9)
        self.assertEqual(cov["enforced"], 9)
        self.assertEqual(cov["guarantees"], [
            "hub", "board", "namespace", "spoke", "reads",
            "secret", "local", "resume", "ship"])

    def test_text_and_check(self):
        plan = hubboard.hubboard_plan(bundle())
        check = hubboard.hubboard_check(plan)
        self.assertTrue(check["ok"])
        text = hubboard.hubboard_text(plan)
        self.assertIn("hubboard_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            hubboard.hubboard_check({})
        self.assertEqual(str(ctx.exception),
                         "not a hubboard_plan dict")

    def test_handler_measure_and_declared(self):
        handler = hubboard.HANDLERS["film.hubboard"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["hubboard_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = hubboard.HANDLERS["film.hubboard"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class HubboardRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.hubboard", hubboard.HANDLERS)
        self.assertIn("film.hubboard", hubboard.INFO)

    def test_factory_binding(self):
        self.assertEqual(hubboard.hubboard_check.__name__,
                         "hubboard_check")
        self.assertEqual(hubboard.hubboard_check.__module__,
                         "white_rose.hubboard")
        self.assertIn("hubboard_plan",
                      hubboard.hubboard_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/hubboard_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 367)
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
            report_sha(demo["hubboard_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["hubboard_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["hubboard_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
