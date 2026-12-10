"""اختبارات بوابة جودة الخط العربي (white_rose.font_qa)."""
import copy
import hashlib
import json
import os
import unittest

from white_rose import font_qa as fq
from white_rose import font_metrics

TEXTS = ["بِسْمِ ٱللَّهِ ٱلرَّحْمَـٰنِ ٱلرَّحِيمِ",
         "ٱلْحَمْدُ لِلَّهِ رَبِّ ٱلْعَـٰلَمِينَ"]


def amiri_path():
    for font in font_metrics.list_fonts():
        if os.path.basename(font["path"]) == "Amiri-Bold.ttf":
            return font["path"]
    return None


def good_measured():
    required = fq.font_qa_required(TEXTS)
    return {"status": "completed", "family": "Amiri",
            "units_per_em": 1000, "num_glyphs": 6551,
            "ascender": 1100, "descender": -400,
            "tables": ["GDEF", "GPOS", "GSUB", "cmap", "head",
                       "hhea", "maxp", "name"],
            "features": ["ccmp", "fina", "init", "liga", "mark",
                         "medi", "mkmk", "rlig"],
            "cmap_count": 1548, "present": required, "missing": []}


def good_bundle(measured=None, accepted=None):
    return {"film": {"name": "دعاء الفجر"},
            "font": {"family": "Amiri", "path": "Amiri-Bold.ttf"},
            "texts": list(TEXTS),
            "measured": measured if measured is not None
            else good_measured(),
            "accepted": accepted or []}


def bad_bundle():
    return {"film": {}, "font": {},
            "texts": ["مُحَمَّد ﷲ"],
            "measured": {"status": "failed", "family": "Fake Arabic",
                         "units_per_em": 1000, "num_glyphs": 120,
                         "tables": ["GDEF", "cmap"],
                         "features": ["liga"], "cmap_count": 40,
                         "present": [0x20, 0x62D, 0x62F],
                         "missing": [0x645, 0x647, 0x64E, 0x64F,
                                     0x651, 0xFDF2]},
            "accepted": []}


def codes(plan):
    return [f["code"] for f in plan["findings"]]


class RequiredTests(unittest.TestCase):
    def test_required_excludes_controls_and_dedupes(self):
        self.assertEqual(fq.font_qa_required(["ب ب\n\tا"]),
                         sorted({ord("ب"), ord(" "), ord("ا")}))

    def test_required_empty(self):
        self.assertEqual(fq.font_qa_required([]), [])
        self.assertEqual(fq.font_qa_required(None), [])


class ProbeTests(unittest.TestCase):
    def test_probe_reads_real_amiri(self):
        path = amiri_path()
        if not path:
            self.skipTest("Amiri-Bold.ttf not installed locally")
        measured = fq.font_qa_probe(path, TEXTS)
        self.assertEqual(measured["family"], "Amiri")
        self.assertEqual(measured["units_per_em"], 1000)
        self.assertGreater(measured["num_glyphs"], 1000)
        self.assertEqual(measured["missing"], [])
        self.assertEqual(measured["present"],
                         fq.font_qa_required(TEXTS))
        for feature in ("init", "medi", "fina", "liga",
                        "mark", "mkmk"):
            self.assertIn(feature, measured["features"])
        self.assertIn("cmap", measured["tables"])

    def test_probe_rejects_non_font(self):
        import tempfile
        with tempfile.NamedTemporaryFile(
                "wb", suffix=".ttf", delete=False) as fh:
            fh.write(b"not a font at all........")
            path = fh.name
        try:
            with self.assertRaises(ValueError):
                fq.font_qa_probe(path, TEXTS)
        finally:
            os.unlink(path)

    def test_probe_rejects_short_file(self):
        import tempfile
        with tempfile.NamedTemporaryFile(
                "wb", suffix=".ttf", delete=False) as fh:
            fh.write(b"OTTO")
            path = fh.name
        try:
            with self.assertRaises(ValueError):
                fq.font_qa_probe(path, TEXTS)
        finally:
            os.unlink(path)


class GateTests(unittest.TestCase):
    def test_good_ready_and_verified(self):
        plan = fq.font_qa_plan(good_bundle())
        result = fq.font_qa_check(plan)
        self.assertTrue(result["ok"])
        self.assertEqual(result["errors"], 0)
        self.assertEqual(result["warnings"], 0)
        self.assertTrue(result["font_qa_ready"])
        self.assertTrue(result["font_qa_verified"])
        self.assertTrue(result["complete"])
        self.assertEqual(result["facts"]["coverage"], 1.0)
        self.assertEqual(result["facts"]["missing"], [])
        self.assertGreater(result["facts"]["marks_in_text"], 0)
        self.assertIn("SHIPS", fq.font_qa_text(plan))
        self.assertEqual(fq.font_qa_report(plan)["by_code"], {})

    def test_bad_seven_errors(self):
        plan = fq.font_qa_plan(bad_bundle())
        result = fq.font_qa_check(plan)
        self.assertFalse(result["ok"])
        self.assertEqual(result["errors"], 7)
        self.assertEqual(set(codes(plan)), {
            "font-qa-film-unnamed", "font-qa-font-undeclared",
            "font-qa-missing-glyphs",
            "font-qa-presentation-forms",
            "font-qa-shaping-features-missing",
            "font-qa-mark-features-missing",
            "font-qa-output-failed"})
        self.assertFalse(result["font_qa_ready"])
        self.assertIn("BLOCKED", fq.font_qa_text(plan))
        self.assertLess(result["facts"]["coverage"], 1.0)

    def test_warn_liga_and_family_blocks_ready_not_ok(self):
        measured = good_measured()
        measured["features"] = [f for f in measured["features"]
                                if f != "liga"]
        bundle = good_bundle(measured)
        bundle["font"] = {"family": "Amiri Bold",
                          "path": "Amiri-Bold.ttf"}
        result = fq.font_qa_check(fq.font_qa_plan(bundle))
        self.assertTrue(result["ok"])
        self.assertEqual(result["warnings"], 2)
        self.assertEqual({f["code"] for f in result["findings"]},
                         {"font-qa-no-ligatures",
                          "font-qa-family-mismatch"})
        self.assertFalse(result["font_qa_ready"])
        self.assertFalse(result["font_qa_verified"])

    def test_no_texts_and_no_arabic(self):
        bundle = good_bundle()
        bundle["texts"] = []
        self.assertIn("font-qa-no-texts",
                      codes(fq.font_qa_plan(bundle)))
        bundle = good_bundle()
        bundle["texts"] = ["hello world"]
        bundle["measured"]["present"] = fq.font_qa_required(
            bundle["texts"])
        self.assertIn("font-qa-no-arabic-text",
                      codes(fq.font_qa_plan(bundle)))

    def test_missing_glyph_judged_from_present_not_claimed(self):
        measured = good_measured()
        measured["present"] = measured["present"][:-1]
        measured["missing"] = []  # ادعاء كاذب: البوابة تشتق بنفسها
        plan = fq.font_qa_plan(good_bundle(measured))
        self.assertIn("font-qa-missing-glyphs", codes(plan))
        self.assertEqual(len(plan["facts"]["missing"]), 1)

    def test_metrics_insane_and_upem_unusual(self):
        measured = good_measured()
        measured["units_per_em"] = 0
        plan = fq.font_qa_plan(good_bundle(measured))
        self.assertIn("font-qa-metrics-insane", codes(plan))
        self.assertFalse(plan["complete"])
        measured = good_measured()
        measured["units_per_em"] = 1024
        plan = fq.font_qa_plan(good_bundle(measured))
        self.assertIn("font-qa-upem-unusual", codes(plan))
        self.assertTrue(plan["ok"])
        self.assertFalse(plan["font_qa_ready"])

    def test_no_gdef_warning_and_status_unknown(self):
        measured = good_measured()
        measured["tables"] = ["cmap", "head"]
        plan = fq.font_qa_plan(good_bundle(measured))
        self.assertIn("font-qa-no-gdef", codes(plan))
        measured = good_measured()
        measured["status"] = "running"
        plan = fq.font_qa_plan(good_bundle(measured))
        self.assertIn("font-qa-status-unknown", codes(plan))
        self.assertFalse(plan["complete"])

    def test_mark_features_only_when_tashkeel(self):
        measured = good_measured()
        measured["features"] = ["fina", "init", "liga", "medi"]
        bundle = good_bundle(measured)
        bundle["texts"] = ["بسم الله الرحمن الرحيم"]
        bundle["measured"]["present"] = fq.font_qa_required(
            bundle["texts"])
        self.assertNotIn("font-qa-mark-features-missing",
                         codes(fq.font_qa_plan(bundle)))
        bundle["texts"] = ["بِسْمِ الله"]
        bundle["measured"]["present"] = fq.font_qa_required(
            bundle["texts"])
        self.assertIn("font-qa-mark-features-missing",
                      codes(fq.font_qa_plan(bundle)))

    def test_accepted_waiver_with_reason(self):
        measured = good_measured()
        measured["features"] = [f for f in measured["features"]
                                if f != "liga"]
        bundle = good_bundle(measured, accepted=[{
            "code": "font-qa-no-ligatures",
            "reason": "لام-ألف مضبوطة يدويًا في هذا المشهد"}])
        result = fq.font_qa_check(fq.font_qa_plan(bundle))
        self.assertEqual(result["waived"], ["font-qa-no-ligatures"])
        self.assertEqual(result["warnings"], 0)
        # التحذير المعفى ما زال يسحب التحقق والجاهزية
        self.assertFalse(result["font_qa_verified"])
        self.assertFalse(result["font_qa_ready"])

    def test_accepted_without_reason_and_unknown_code(self):
        bundle = good_bundle(accepted=[{
            "code": "font-qa-no-ligatures", "reason": "  "}])
        self.assertIn("font-qa-accept-no-reason",
                      codes(fq.font_qa_plan(bundle)))
        bundle = good_bundle(accepted=[{
            "code": "font-qa-no-gdef", "reason": "سبب"}])
        self.assertIn("font-qa-accept-unknown-code",
                      codes(fq.font_qa_plan(bundle)))

    def test_check_rederives_findings(self):
        plan = fq.font_qa_plan(good_bundle())
        plan["findings"] = [{"code": "fake", "severity": "error",
                             "message": "x", "hint": "y",
                             "guarantee": "z"}]
        result = fq.font_qa_check(plan)
        self.assertEqual(result["findings"], [])
        self.assertTrue(result["font_qa_ready"])

    def test_check_rejects_non_plan(self):
        with self.assertRaises(ValueError):
            fq.font_qa_check({"kind": "other"})
        with self.assertRaises(ValueError):
            fq.font_qa_plan(["not", "a", "dict"])

    def test_coverage_six_guarantees(self):
        coverage = fq.font_qa_coverage()
        self.assertEqual(coverage["total"], 6)
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"],
                         ["declared", "coverage", "shaping",
                          "marks", "metrics", "output"])
        stages = {p["stage"]: p["status"]
                  for p in coverage["pipeline"]}
        self.assertEqual(stages["probe"], "covered")
        self.assertEqual(stages["render"], "new")


class HandlerTests(unittest.TestCase):
    def test_handler_declared_bundle(self):
        report = fq.HANDLERS["film.font_qa"](good_bundle())
        self.assertEqual(report["capability"], "film.font_qa")
        self.assertEqual(report["mode"], "declared")
        self.assertTrue(report["font_qa_ready"])

    def test_handler_probes_real_font_path(self):
        path = amiri_path()
        if not path:
            self.skipTest("Amiri-Bold.ttf not installed locally")
        report = fq.HANDLERS["film.font_qa"]({
            "texts": TEXTS, "font_path": path,
            "film": {"name": "دعاء الفجر"}})
        self.assertEqual(report["mode"], "probe")
        self.assertTrue(report["font_qa_ready"])
        self.assertEqual(report["facts"]["family"], "Amiri")

    def test_handler_needs_texts(self):
        with self.assertRaises(ValueError):
            fq.HANDLERS["film.font_qa"]({"font_path": "x.ttf"})
        with self.assertRaises(ValueError):
            fq.HANDLERS["film.font_qa"](["nope"])

    def test_info_registered(self):
        self.assertIn("film.font_qa", fq.INFO)
        self.assertIn("film.font_qa", fq.HANDLERS)


def demo_document():
    """وثيقة demo: نجاح بقياس حقيقي إن وُجد Amiri، وفشل وتحذير."""
    path = amiri_path()
    if path:
        measured = fq.font_qa_probe(path, TEXTS)
        source = ("real probe of locally installed Amiri-Bold.ttf "
                  "against two dua lines; failure/warning cases "
                  "synthetic")
    else:
        measured = good_measured()
        source = "synthetic measured dict (Amiri not installed)"
    success = fq.HANDLERS["film.font_qa"](good_bundle(measured))
    # عبر plan/report مباشرة: handler يملأ اسم فيلم افتراضيًا
    # فيسقط خطأ «الفيلم غير مسمى» من حالة الفشل الكاملة
    failure = fq.font_qa_report(fq.font_qa_plan(bad_bundle()))
    failure["capability"] = "film.font_qa"
    failure["mode"] = "declared"
    warn_measured = copy.deepcopy(measured)
    warn_measured["features"] = [
        f for f in warn_measured["features"] if f != "liga"]
    warn_bundle = good_bundle(warn_measured)
    warn_bundle["font"] = {"family": "Amiri Bold",
                           "path": "Amiri-Bold.ttf"}
    warning = fq.HANDLERS["film.font_qa"](warn_bundle)
    return {"capabilities": ["film.font_qa"], "source": source,
            "font_qa_success": success,
            "font_qa_failure": failure,
            "font_qa_warning": warning}


class DemoTests(unittest.TestCase):
    def test_demo_file_matches_regeneration(self):
        root = os.path.dirname(os.path.dirname(
            os.path.abspath(__file__)))
        path = os.path.join(root, "examples", "font_qa_demo.json")
        with open(path, "rb") as fh:
            raw = fh.read()
        stored = json.loads(raw.decode("utf-8"))
        self.assertEqual(stored, demo_document())
        self.assertTrue(stored["font_qa_success"]["font_qa_ready"])
        self.assertEqual(stored["font_qa_failure"]["errors"], 7)
        self.assertEqual(stored["font_qa_warning"]["warnings"], 2)
        digest = hashlib.sha256(raw).hexdigest()
        pending = os.path.join(root, "pending_registration",
                               "font_qa.json")
        with open(pending, encoding="utf-8") as fh:
            record = json.load(fh)
        self.assertEqual(record["demo_sha256"], digest)


if __name__ == "__main__":
    unittest.main()
