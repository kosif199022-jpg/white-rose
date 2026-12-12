"""اختبارات بوابة film.glyphmorph (تحويل كلمة كاملة).

كلمات إثبات القلم الحي نفسها (الرحمن->الرحيم جيدة،
نور->الرحمن تحذيرية)؛ قاموس التقرير وهاشاته معاد إنتاجها
حرفيًا: الجيدة sha ‏ccbc6857… والتحذيرية 5681d0af…
والسيئة 4 أخطاء بنفس الأكواد والرسائل والحقائق. القياس
الحقيقي على Amiri-Bold المحلي يُتخطى إن غاب؛ اختبارات
التحقق من الكلمات تعمل بلا خط.
"""
import copy
import hashlib
import json
import os
import unittest

from white_rose import core, font_metrics, glyphmorph

PEN_GOOD_SHA = ("ccbc685769d97217c67db1a62340207a2dc6f2e"
                "676e4800a2e1a7d186eb4fe1a")
PEN_WARN_SHA = ("5681d0af8475360f64e4e5e831ada3bbd9a2a79"
                "493e737b6fc26da56e71744ba")


def amiri_present():
    return any(os.path.basename(f["path"]) ==
               "Amiri-Bold.ttf"
               for f in font_metrics.list_fonts())


HAS_FONT = amiri_present()
_CACHE = {}


def frames(words):
    key = tuple(words)
    if key not in _CACHE:
        _CACHE[key] = glyphmorph.glyphmorph_frames(words)
    return copy.deepcopy(_CACHE[key])


def bundle(words=("الرحمن", "الرحيم"), rendered=None,
           film=None, source=None, status=None, **extra):
    words = list(words)
    if rendered is None:
        rendered = frames(words)
    out = {"film": ({"name": "dua-v1"} if film is None
                    else film),
           "source": ("basmala line" if source is None
                      else source),
           "words": words, "rendered": rendered,
           "status": (rendered.get("status")
                      if status is None else status)}
    out.update(extra)
    return out


def codes(report):
    return [f["code"] for f in report["findings"]]


class ValidationTests(unittest.TestCase):
    def test_same_word_refused(self):
        with self.assertRaises(ValueError):
            glyphmorph.glyphmorph_frames(["نور", "نور"])

    def test_whitespace_refused_never_split(self):
        with self.assertRaises(ValueError):
            glyphmorph.glyphmorph_frames(
                ["بسم الله", "الرحمن"])

    def test_word_count_and_length(self):
        for bad in (["نور"], ["أ", "ب", "ج"], ["", "نور"],
                    ["ا" * 25, "نور"], "نور", None):
            with self.assertRaises(ValueError):
                glyphmorph.glyphmorph_frames(bad)

    def test_points_budget(self):
        for bad in (15, 257, True, 64.0):
            with self.assertRaises(ValueError):
                glyphmorph.glyphmorph_frames(
                    ["نور", "قمر"], points=bad)

    def test_size_budget(self):
        for bad in (47, 321, False):
            with self.assertRaises(ValueError):
                glyphmorph.glyphmorph_frames(
                    ["نور", "قمر"], size=bad)

    def test_ks_budget(self):
        for bad in ((0.0,), (0.1, 1.0), (0.0, 0.9),
                    (0.0, 0.5, 0.5, 1.0), (0.0, "x", 1.0),
                    tuple(i / 21 for i in range(22))):
            with self.assertRaises(ValueError):
                glyphmorph.glyphmorph_frames(
                    ["نور", "قمر"], ks=bad)


@unittest.skipUnless(HAS_FONT, "Amiri-Bold not installed")
class FramesTests(unittest.TestCase):
    def test_pen_good_facts_exact(self):
        f = frames(["الرحمن", "الرحيم"])
        self.assertEqual(f["sha256"], PEN_GOOD_SHA)
        self.assertEqual(f["endpoint_iou"],
                         [0.9549, 0.9581])
        self.assertEqual(f["ink_areas"],
                         [9697, 9297, 8423, 9537, 10048])
        self.assertEqual(f["max_point_travel"], 0.1915)
        self.assertEqual(f["centroid_travel"], 0.0497)
        self.assertEqual((f["paired"], f["unpaired"]),
                         (4, 1))
        self.assertEqual(f["contours_from"],
                         {"outer": 4, "hole": 1})
        self.assertEqual(f["contours_to"],
                         {"outer": 4, "hole": 0})
        self.assertEqual(f["canvas"], [352, 270])
        self.assertEqual(f["area_ratio_min"], 0.8383)
        self.assertEqual(f["status"], "completed")

    def test_frames_shape(self):
        f = frames(["الرحمن", "الرحيم"])
        self.assertEqual([fr["k"] for fr in f["frames"]],
                         [0.0, 0.25, 0.5, 0.75, 1.0])
        for fr in f["frames"]:
            self.assertEqual(len(fr["contours"]), 5)
            for c in fr["contours"]:
                self.assertEqual(len(c["points"]), 64)
                self.assertIn(c["kind"], ("outer", "hole"))

    def test_pen_warn_facts_exact(self):
        f = frames(["نور", "الرحمن"])
        self.assertEqual(f["sha256"], PEN_WARN_SHA)
        self.assertEqual(f["endpoint_iou"],
                         [0.9711, 0.9549])
        self.assertEqual(f["ink_areas"],
                         [4342, 5257, 7042, 8815, 9697])
        self.assertEqual(f["max_point_travel"], 0.2659)

    def test_deterministic_small(self):
        a = glyphmorph.glyphmorph_frames(
            ["نور", "قمر"], points=16, size=48)
        b = glyphmorph.glyphmorph_frames(
            ["نور", "قمر"], points=16, size=48)
        self.assertEqual(a["sha256"], b["sha256"])
        self.assertEqual(a["frames"], b["frames"])

    def test_png_strip(self):
        png = glyphmorph.glyphmorph_png_bytes(
            ["نور", "قمر"], points=16, size=48)
        self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertGreater(len(png), 500)


@unittest.skipUnless(HAS_FONT, "Amiri-Bold not installed")
class GateTests(unittest.TestCase):
    def test_good_report_exact(self):
        rep = glyphmorph.glyphmorph_report(
            glyphmorph.glyphmorph_plan(bundle()))
        self.assertTrue(rep["ok"])
        self.assertTrue(rep["glyphmorph_ready"])
        self.assertTrue(rep["glyphmorph_verified"])
        self.assertTrue(rep["complete"])
        self.assertEqual((rep["errors"], rep["warnings"]),
                         (0, 0))
        self.assertEqual(rep["by_code"], {})
        self.assertEqual(
            rep["text"],
            "glyphmorph: 0 error(s), 0 warning(s), "
            "glyphmorph_ready=True — SHIPS")
        self.assertEqual(rep["facts"]["sha256"],
                         PEN_GOOD_SHA)

    def test_warn_report_exact(self):
        rep = glyphmorph.glyphmorph_report(
            glyphmorph.glyphmorph_plan(
                bundle(words=("نور", "الرحمن"))))
        self.assertTrue(rep["ok"])
        self.assertFalse(rep["glyphmorph_ready"])
        self.assertFalse(rep["glyphmorph_verified"])
        self.assertEqual(codes(rep),
                         ["glyphmorph-area-swing"])
        self.assertEqual(
            rep["findings"][0]["message"],
            "thinnest frame keeps 45% of the endpoint ink")
        self.assertEqual(rep["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_bad_report_exact(self):
        rendered = frames(["الرحمن", "الرحيم"])
        rendered["sha256"] = "0" * 64
        rendered["status"] = "failed"
        rep = glyphmorph.glyphmorph_report(
            glyphmorph.glyphmorph_plan(bundle(
                rendered=rendered, film={}, source="",
                status="failed")))
        self.assertFalse(rep["ok"])
        self.assertEqual(rep["errors"], 4)
        self.assertEqual(codes(rep), [
            "glyphmorph-film-undeclared",
            "glyphmorph-source-undeclared",
            "glyphmorph-rendered-mismatch",
            "glyphmorph-output-failed"])
        self.assertTrue(rep["text"].splitlines()[0]
                        .endswith("BLOCKED"))

    def test_words_undeclared(self):
        b = bundle()
        b["words"] = ["نور"]
        rep = glyphmorph.glyphmorph_report(
            glyphmorph.glyphmorph_plan(b))
        self.assertIn("glyphmorph-words-undeclared",
                      codes(rep))

    def test_same_word_code(self):
        b = bundle()
        b["words"] = ["نور", "نور"]
        rep = glyphmorph.glyphmorph_report(
            glyphmorph.glyphmorph_plan(b))
        self.assertIn("glyphmorph-same-word", codes(rep))

    def test_word_invalid_code(self):
        b = bundle()
        b["words"] = ["بسم الله", "الرحمن"]
        rep = glyphmorph.glyphmorph_report(
            glyphmorph.glyphmorph_plan(b))
        self.assertIn("glyphmorph-word-invalid", codes(rep))

    def test_invalid_input_code(self):
        rep = glyphmorph.glyphmorph_report(
            glyphmorph.glyphmorph_plan(
                bundle(points=8)))
        self.assertIn("glyphmorph-invalid-input",
                      codes(rep))

    def test_status_unknown(self):
        rep = glyphmorph.glyphmorph_report(
            glyphmorph.glyphmorph_plan(
                bundle(status="running")))
        self.assertIn("glyphmorph-status-unknown",
                      codes(rep))

    def test_source_dict_label(self):
        rep = glyphmorph.glyphmorph_report(
            glyphmorph.glyphmorph_plan(
                bundle(source={"label": "basmala"})))
        self.assertTrue(rep["glyphmorph_ready"])

    def test_accepted_waives_but_not_ready(self):
        rep = glyphmorph.glyphmorph_report(
            glyphmorph.glyphmorph_plan(bundle(
                words=("نور", "الرحمن"),
                accepted=[{
                    "code": "glyphmorph-area-swing",
                    "reason": "checked k=0.5 by eye"}])))
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(rep["waived"],
                         ["glyphmorph-area-swing"])
        self.assertFalse(rep["glyphmorph_ready"])

    def test_accept_errors(self):
        rep = glyphmorph.glyphmorph_report(
            glyphmorph.glyphmorph_plan(bundle(accepted=[
                {"code": "glyphmorph-area-swing",
                 "reason": ""},
                {"code": "glyphmorph-nope",
                 "reason": "x"}])))
        self.assertIn("glyphmorph-accept-no-reason",
                      codes(rep))
        self.assertIn("glyphmorph-accept-unknown-code",
                      codes(rep))

    def test_check_rejects_foreign_plan(self):
        with self.assertRaises(ValueError):
            glyphmorph.glyphmorph_check({"kind": "retake"})

    def test_coverage_six_guarantees(self):
        c = glyphmorph.glyphmorph_coverage()
        self.assertEqual((c["total"], c["enforced"]),
                         (6, 6))
        self.assertEqual(
            c["guarantees"],
            ["declared", "words", "contours", "endpoints",
             "motion", "output"])

    def test_plan_not_dict(self):
        with self.assertRaises(ValueError):
            glyphmorph.glyphmorph_plan("nope")


@unittest.skipUnless(HAS_FONT, "Amiri-Bold not installed")
class HandlerTests(unittest.TestCase):
    def test_registered_in_core(self):
        self.assertIn("film.glyphmorph", core.HANDLERS)
        self.assertIn("film.glyphmorph", core.INFO)
        self.assertEqual(len(core.HANDLERS), 347)

    def test_handler_measure_mode(self):
        r = core.HANDLERS["film.glyphmorph"]({
            "film": {"name": "dua-v1"},
            "source": "basmala line",
            "words": ["الرحمن", "الرحيم"]})
        self.assertEqual(r["mode"], "measure")
        self.assertTrue(r["glyphmorph_ready"])
        self.assertEqual(r["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_handler_declared_mode(self):
        r = core.HANDLERS["film.glyphmorph"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("rendered", r)
        self.assertTrue(r["glyphmorph_ready"])

    def test_handler_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.glyphmorph"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/glyphmorph_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 173)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
            separators=(",", ":")).encode(
                "utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_GOOD_SHA)


if __name__ == "__main__":
    unittest.main()
