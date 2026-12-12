"""اختبارات بوابة film.comicdrama (عقود دراما قصيرة).

مقطع إثبات القلم الحي نفسه (comicdrama-lantern-demo:
أربع لقطات و13 ثانية وثلاث حلقات)؛ حقائق الإثبات
معاد إنتاجها بالهاش: التجميع وإنجيل الشخصيات
وSVG والبيان وتصدير JSON بصيغة حزمة القلم
وCSV وSRT ولوحة PNG كلها مطابقة لتشغيل وحدة
القلم وملفاته المنشورة. تقرير البوابة بشكل
الوردة (by_code/coverage/facts) فيختلف هاشه عن
تقرير القلم المصغّر؛ السيئة رخصة MIT وmock
يشحن، والتحذيرية خاصة بالوردة (بلا فصول؛ القلم
لا تحذير عنده) وموثّقتان.
"""
import copy
import hashlib
import json
import unittest

from white_rose import comicdrama

GOOD_SHA = "a7e639a5dcf0ba311d8c90b339d6d431f0e6e54ee564fc00e11ee5a2ce511130"
BAD_SHA = "e4293ccd37a9bc240bb1c4a60673f90fc9f4974cffa857275ea12c935d79743b"
WARN_SHA = "9a38f85ffdf073e1bff3d4c85b221682a8b75b434a4d4514e18245d7facb7f86"
COMPILE_SHA = "b6a32f5d049d128a250e118f76bf7c92ca81a1ea4deb6c1f82cbbe31a80bda35"
BIBLE_SHA = "6bdae16fee32ffe3d691e9288ab37304800eadfc3e391f7f8a9fd4d8e67db672"
SVG_SHA = "a675c057"
MANIFEST_SHA = "22971a5f"
EXPORT_JSON_SHA = "2a22d0ba"
EXPORT_CSV_SHA = "9ba51a6d"
SRT_SHA = "a1db2f34"
PNG_SHA = "dd02a5c67179882358d8ab90326e18ba67ef7090446b6c7003238568ff62630f"


def bundle(mutate=None):
    data = copy.deepcopy(comicdrama.comicdrama_demo_bundle())
    if mutate is not None:
        mutate(data)
    compiled = comicdrama._comicdrama_compile_bundle(data)
    data["bible_hash"] = compiled["bible_hash"]
    data["handoff"] = compiled["handoff"]
    data["voices"] = compiled["voices"]
    data["episodes"] = compiled["episodes"]
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def report_of(data):
    return comicdrama.comicdrama_report(
        comicdrama.comicdrama_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class ComicdramaCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        data = bundle()
        out = data["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["bible_hash"], BIBLE_SHA)
        self.assertEqual(out["shots"], 4)
        self.assertEqual(out["duration_s"], 13.0)
        self.assertEqual(len(out["episodes"]), 3)
        self.assertEqual(out["drift"]["max_drift"], 0.0)
        self.assertTrue(out["audit"]["ok"])

    def test_units(self):
        data = bundle()
        self.assertEqual(
            comicdrama.comicdrama_season_split(
                data["chapters"], 7000),
            [{"chapters": ["ch1"], "words": 3200},
             {"chapters": ["ch2", "ch3"], "words": 6900},
             {"chapters": ["ch4"], "words": 3900}])
        self.assertEqual(
            comicdrama.comicdrama_budget(
                data["scenes"], 4, 1.5)["ok"], True)
        voices = data["voices"]
        self.assertEqual(voices["girl"]["question_share"], 0.5)
        self.assertEqual(len(comicdrama.COMICDRAMA_ROLES), 10)

    def test_exports_proof(self):
        data = bundle()
        pen = {k: v for k, v in data.items()
               if k not in ("board", "licence",
                            "rendered_frame", "rendered",
                            "status", "accepted")}
        pen["rendered"] = [1080, 1920]
        pairs = (
            (comicdrama.comicdrama_svg_text(data), SVG_SHA),
            (comicdrama.comicdrama_manifest_text(data),
             MANIFEST_SHA),
            (comicdrama.comicdrama_export_json_text(pen),
             EXPORT_JSON_SHA),
            (comicdrama.comicdrama_export_csv_text(
                data["shots"]), EXPORT_CSV_SHA),
            (comicdrama.comicdrama_srt(data["shots"]),
             SRT_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)

    def test_png_board(self):
        png = comicdrama.comicdrama_png_bytes(bundle())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        data = bundle()
        with self.assertRaises(ValueError):
            comicdrama.comicdrama_compile(
                "", "p", data["cast"], data["scenes"],
                data["shots"])
        with self.assertRaises(ValueError):
            comicdrama.comicdrama_season_split(
                data["chapters"], 0)

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data["shots"])
        comicdrama._comicdrama_compile_bundle(data)
        self.assertEqual(data["shots"], snapshot)


class ComicdramaGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["comicdrama_ready"])

        def mock(data):
            data["mock"] = True
            data["label"] = "mock"
        bad = bundle(mock)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        def no_chapters(data):
            data["chapters"] = []
        warn = report_of(bundle(no_chapters))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("comicdrama-no-chapters",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_handoff_bible_block(self):
        def roles(data):
            data["stages"] = [
                {"role": role, "provider": "local",
                 "summary": role}
                for role in reversed(
                    comicdrama.COMICDRAMA_ROLES)]
        rep = report_of(bundle(roles))
        self.assertIn("comicdrama-handoff", rep["by_code"])

        def drift(data):
            data["shots"][0]["characters"]["girl"] = [
                "long-brown-braid"]
        rep = report_of(bundle(drift))
        self.assertIn("comicdrama-bible", rep["by_code"])

    def test_audit_mock_frame_block(self):
        def audit(data):
            data["shots"][0]["audit_score"] = 40
            data["shots"][0]["attempts"] = 3
        rep = report_of(bundle(audit))
        self.assertIn("comicdrama-audit", rep["by_code"])

        def frame(data):
            data["rendered_frame"] = [720, 1280]
        rep = report_of(bundle(frame))
        self.assertIn("comicdrama-frame", rep["by_code"])

    def test_voice_budget_season_local_block(self):
        def budget(data):
            data["total_shots"] = 5
        rep = report_of(bundle(budget))
        self.assertIn("comicdrama-budget", rep["by_code"])

        def cloud(data):
            data["stages"] = [
                {"role": role,
                 "provider": "cloud" if role == "video"
                 else "local",
                 "summary": role}
                for role in comicdrama.COMICDRAMA_ROLES]
        rep = report_of(bundle(cloud))
        self.assertIn("comicdrama-local", rep["by_code"])

        data = bundle()
        data["episodes"] = []
        rep = report_of(data)
        self.assertIn("comicdrama-season", rep["by_code"])

    def test_licence_block(self):
        data = bundle()
        data["licence"] = "MIT"
        rep = report_of(data)
        self.assertIn("comicdrama-licence", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["shots"] = 5
        rep = report_of(data)
        self.assertIn("comicdrama-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["comicdrama_verified"])

    def test_accepted_waiver(self):
        def no_chapters(data):
            data["chapters"] = []
        data = bundle(no_chapters)
        data["accepted"] = [{
            "code": "comicdrama-no-chapters",
            "reason": "single piece accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [
            {"code": "comicdrama-no-chapters"}]
        rep = report_of(data)
        self.assertIn("comicdrama-accept-no-reason",
                      rep["by_code"])

    def test_coverage_ten(self):
        cov = comicdrama.comicdrama_coverage()
        self.assertEqual(cov["total"], 10)
        self.assertEqual(cov["enforced"], 10)
        self.assertEqual(cov["guarantees"], [
            "handoff", "bible", "audit", "mock", "frame",
            "voice", "budget", "season", "local", "ship"])

    def test_text_and_check(self):
        plan = comicdrama.comicdrama_plan(bundle())
        check = comicdrama.comicdrama_check(plan)
        self.assertTrue(check["ok"])
        text = comicdrama.comicdrama_text(plan)
        self.assertIn("comicdrama_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            comicdrama.comicdrama_check({})
        self.assertEqual(str(ctx.exception),
                         "not a comicdrama_plan dict")

    def test_handler_measure_and_declared(self):
        handler = comicdrama.HANDLERS["film.comicdrama"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["comicdrama_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        wrapped = handler({"bundle": bundle()})
        self.assertTrue(wrapped["ok"])

    def test_handler_rejects(self):
        handler = comicdrama.HANDLERS["film.comicdrama"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class ComicdramaRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.comicdrama", comicdrama.HANDLERS)
        self.assertIn("film.comicdrama", comicdrama.INFO)

    def test_factory_binding(self):
        self.assertEqual(
            comicdrama.comicdrama_check.__name__,
            "comicdrama_check")
        self.assertEqual(
            comicdrama.comicdrama_check.__module__,
            "white_rose.comicdrama")
        self.assertIn("comicdrama_plan",
                      comicdrama.comicdrama_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/comicdrama_demo.json",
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
            report_sha(demo["comicdrama_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["comicdrama_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["comicdrama_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
