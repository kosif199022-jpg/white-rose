"""اختبارات بوابة film.twogate (اعتمادا شكل وأنيماتيك).

مقطع إثبات القلم الحي نفسه (twogate-dua-kinetic: خمسة إيقاعات و24 ثانية
وحصة تحول 1.0 و720 إطارًا)؛ حقائق الإثبات معاد
إنتاجها بالهاش: التجميع والجيدة والسيئة (رخصة
MIT وإطارات نهائي 719) وSVG والبيان وتصدير
JSON/CSV ولوحة PNG كلها مطابقة لتشغيل وحدة
القلم وملف لوحته المنشور. التحذيرية خاصة
بالوردة (وضع sketch يتخطى الاعتمادين؛ القلم لا
تحذير عنده) وموثّقة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import twogate

GOOD_SHA = "d2343468a62c26e19b035561342d913747bfcd52bffa25061b887703661f992e"
BAD_SHA = "ee047a2b90fdbc6d9b53bc6dc39d61b850c4fddaa4c8256ac24cc47482f880e8"
WARN_SHA = "af066d7b61149c35ff6d10567a064d166985f8fcc4de7653731994df9c71caee"
COMPILE_SHA = "8f72aa1ec007d6223b4ce7eb41ec84e126eba024b6b5011af447813b74c9e582"
SVG_SHA = "8c7eb62e"
MANIFEST_SHA = "eb53b7eb"
EXPORT_JSON_SHA = "bd890e4e"
EXPORT_CSV_SHA = "e8f38b83"
PNG_SHA = "e8411b9f28d88d2d40c341db71375acf8cadbacd7a0a589ea47ce3ec8417e023"


def bundle(mutate=None):
    data = copy.deepcopy(twogate.twogate_demo_bundle())
    if mutate is not None:
        mutate(data)
    beats, session = data["beats"], data["session"]
    for frame in session["style_frames"]:
        beat = next(b for b in beats
                    if b["name"] == frame["beat"])
        frame["sha256"] = twogate.twogate_frame_hash(
            beat, frame["time_s"])
    session["model_sha256"] = twogate.twogate_model_hash(
        data["title"], beats)
    data["status"] = "completed"
    data["accepted"] = []
    data["rendered"] = twogate.twogate_compile(
        data["title"], beats, session)
    return data


def compile_args():
    data = bundle()
    return (data["title"], data["beats"], data["session"])


def report_of(data):
    return twogate.twogate_report(twogate.twogate_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class TwogateCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = twogate.twogate_compile(*compile_args())
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertEqual(out["render_sha256"], PNG_SHA)
        self.assertEqual(out["stats"]["beats"], 5)
        self.assertEqual(out["stats"]["duration_s"], 24.0)
        self.assertEqual(out["stats"]["transform_share"], 1.0)
        self.assertEqual(out["stats"]["style_frames"], 4)
        self.assertEqual(out["stats"]["frames"], 720)
        self.assertTrue(out["stats"]["twogate_ready"])

    def test_units(self):
        rows = twogate.twogate_beat_rows(
            twogate.twogate_demo_bundle()["beats"])
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[0]["carrier_to"], "crescent")
        self.assertEqual(twogate.twogate_transform_share(
            twogate.twogate_demo_bundle()["beats"]), 1.0)
        self.assertEqual(twogate.TWOGATE_MODES,
                         ("full", "sketch"))
        self.assertEqual(twogate.TWOGATE_MIN_TRANSFORM_SHARE,
                         0.7)

    def test_exports_proof(self):
        pairs = (
            (twogate.twogate_svg_text, SVG_SHA),
            (twogate.twogate_manifest_text, MANIFEST_SHA),
            (twogate.twogate_export_json_text,
             EXPORT_JSON_SHA),
            (twogate.twogate_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in pairs:
            digest = hashlib.sha256(
                fn(*compile_args()).encode()).hexdigest()
            self.assertTrue(digest.startswith(want), fn)

    def test_png_board(self):
        png = twogate.twogate_png_bytes(*compile_args())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            twogate.twogate_compile("", bundle()["beats"])
        with self.assertRaises(ValueError):
            twogate.twogate_compile("x", [])
        with self.assertRaises(ValueError):
            twogate.twogate_compile(
                "x", bundle()["beats"],
                width=100, height=100)

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data["beats"])
        twogate.twogate_compile(
            data["title"], data["beats"], data["session"])
        self.assertEqual(data["beats"], snapshot)


class TwogateGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["twogate_ready"])

        def frames(data):
            data["session"]["render"]["frames"] = 719
        bad = bundle(frames)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        def sketch(data):
            data["session"]["brief"]["mode"] = "sketch"
            data["session"]["sketch_preview"] = "preview-1"
        warn = report_of(bundle(sketch))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("twogate-sketch-mode", warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_brief_concept_block(self):
        def brief(data):
            data["session"]["brief"]["duration_s"] = 5.0
            data["session"]["brief"]["kind"] = "unknown"
        rep = report_of(bundle(brief))
        self.assertIn("twogate-brief", rep["by_code"])

        def concept(data):
            del data["session"]["concept"]["design"][
                "palette"]["why"]
        rep = report_of(bundle(concept))
        self.assertIn("twogate-concept", rep["by_code"])

    def test_beats_carrier_block(self):
        def chain(data):
            data["beats"][2]["carrier_from"] = "moon"
        rep = report_of(bundle(chain))
        self.assertIn("twogate-beats", rep["by_code"])

        def slideshow(data):
            for beat in data["beats"]:
                beat["transition"] = "slide"
                beat["transform"] = "none"
        rep = report_of(bundle(slideshow))
        self.assertIn("twogate-carrier", rep["by_code"])

    def test_gate1_animatic_gate2_block(self):
        data = bundle()
        data["session"]["style_frames"][0]["sha256"] = "0" * 64
        data["rendered"] = twogate.twogate_compile(
            data["title"], data["beats"], data["session"])
        rep = report_of(data)
        self.assertIn("twogate-gate1", rep["by_code"])

        def animatic(data):
            data["session"]["animatic"]["width"] = 400
            data["session"]["animatic"]["qa_pass"] = False
        rep = report_of(bundle(animatic))
        self.assertIn("twogate-animatic", rep["by_code"])

        def order(data):
            data["session"]["gate2"]["approved_at"] = 150
        rep = report_of(bundle(order))
        self.assertIn("twogate-gate2", rep["by_code"])

    def test_render_licence_block(self):
        def cloud(data):
            data["session"]["render"]["cloud"] = True
        rep = report_of(bundle(cloud))
        self.assertIn("twogate-render", rep["by_code"])
        data = bundle()
        data["licence"] = "MIT"
        rep = report_of(data)
        self.assertIn("twogate-licence", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["stats"]["frames"] = 721
        rep = report_of(data)
        self.assertIn("twogate-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["twogate_verified"])

    def test_accepted_waiver(self):
        def sketch(data):
            data["session"]["brief"]["mode"] = "sketch"
            data["session"]["sketch_preview"] = "preview-1"
        data = bundle(sketch)
        data["accepted"] = [{
            "code": "twogate-sketch-mode",
            "reason": "style test only"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{"code": "twogate-sketch-mode"}]
        rep = report_of(data)
        self.assertIn("twogate-accept-no-reason",
                      rep["by_code"])

    def test_coverage_ten(self):
        cov = twogate.twogate_coverage()
        self.assertEqual(cov["total"], 10)
        self.assertEqual(cov["enforced"], 10)
        self.assertEqual(cov["guarantees"], [
            "declared", "brief", "concept", "beats",
            "carrier", "gate1", "animatic", "gate2",
            "render", "ship"])

    def test_text_and_check(self):
        plan = twogate.twogate_plan(bundle())
        check = twogate.twogate_check(plan)
        self.assertTrue(check["ok"])
        text = twogate.twogate_text(plan)
        self.assertIn("twogate_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            twogate.twogate_check({})
        self.assertEqual(str(ctx.exception),
                         "not a twogate_plan dict")

    def test_handler_measure_and_declared(self):
        handler = twogate.HANDLERS["film.twogate"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["twogate_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = twogate.HANDLERS["film.twogate"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class TwogateRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.twogate", twogate.HANDLERS)
        self.assertIn("film.twogate", twogate.INFO)

    def test_factory_binding(self):
        self.assertEqual(twogate.twogate_check.__name__,
                         "twogate_check")
        self.assertEqual(twogate.twogate_check.__module__,
                         "white_rose.twogate")
        self.assertIn("twogate_plan",
                      twogate.twogate_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/twogate_demo.json",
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
            demo["sample_application"]["sha256"],
            COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["twogate_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["twogate_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["twogate_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
