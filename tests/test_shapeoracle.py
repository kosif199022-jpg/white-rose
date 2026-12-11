"""اختبارات بوابة وحي التشكيل (film.shapeoracle).

الحالة الجيدة والتحذيرية والسيئة بأرقام مرجع القلم
حرفيًا (دلتا 50a4f67 حتى 6744dca): الجيدة 4 حالات/
78 عنقودًا/39 مقطعًا/رابطا لام-ألف/صفر مفقود وهاش
60e0c290، التحذيرية فرق مرشح مفسَّر واحد، والسيئة
7 أخطاء بنفس الأكواد والرسائل والحقائق. القياس
الحقيقي على Amiri-Bold المثبّت محليًا يُتخطى إن غاب؛
اختبارات البوابة تعمل بقياس اصطناعي سليم البنية.
"""

import copy
import hashlib
import json
import os
import unittest

from white_rose import core, font_metrics, shapeoracle
from white_rose.shapeoracle import (
    shaping_oracle_diff, shaping_oracle_measure,
    shaping_structure)

CASES = [
    {"id": "dua-1", "text": "اللَّهُمَّ اشْرَحْ لِي صَدْرِي"},
    {"id": "shahada", "text": "لا إله إلا الله"},
    {"id": "basmala",
     "text": "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ"},
    {"id": "rabb", "text": "يَا رَبِّ ارزقني راحة البال"},
]
PEN_SHA = ("60e0c290db6031dd546a21302cdaa2bd60b8629ce"
           "08daa2648b139779090596d")
# عروض/حبر مرجع القلم على Amiri-Bold عند 64px.
PEN_ADVANCES = {"dua-1": 461.0312, "shahada": 261.9844,
                "basmala": 442.5625, "rabb": 522.2656}
PEN_BBOXES = {"dua-1": [0, -3, 461, 110],
              "shahada": [0, 0, 262, 92],
              "basmala": [0, -11, 445, 122],
              "rabb": [0, 5, 522, 110]}


def amiri_path():
    for font in font_metrics.list_fonts():
        if os.path.basename(font["path"]) == \
                "Amiri-Bold.ttf":
            return font["path"]
    return None


def synthetic_measured():
    """قياس بأرقام مرجع القلم وبنية معاد اشتقاقها
    محليًا وهاش مثبّت بنفس قانون التثبيت."""
    entries = []
    for case in CASES:
        bbox = PEN_BBOXES[case["id"]]
        entries.append({
            "id": case["id"], "text": case["text"],
            "structure": shaping_structure(case["text"]),
            "missing": [],
            "advance_px": PEN_ADVANCES[case["id"]],
            "advance_2x_px": round(
                PEN_ADVANCES[case["id"]] * 2, 4),
            "scale_ratio": 2.0,
            "ink_bbox": list(bbox),
            "ink_width_px": bbox[2] - bbox[0]})
    canon = {"cases": CASES, "size": 64,
             "entries": [[e["id"], e["advance_px"],
                          e["ink_bbox"],
                          e["structure"]["clusters"],
                          e["structure"]["segments"]]
                         for e in entries]}
    return {
        "status": "completed", "engine": "pillow-raqm",
        "size": 64, "family": "Amiri",
        "case_count": len(entries),
        "total_clusters": sum(
            e["structure"]["cluster_count"]
            for e in entries),
        "total_segments": sum(
            e["structure"]["segment_count"]
            for e in entries),
        "total_ligatures": sum(len(
            e["structure"]["ligature_opportunities"])
            for e in entries),
        "missing_count": 0, "entries": entries,
        "sha256": hashlib.sha256(json.dumps(
            canon, ensure_ascii=False,
            sort_keys=True).encode("utf-8")).hexdigest()}


def bundle(measured=None, film=None, source=None,
           font=None, candidate=None, diff_reasons=None,
           cases=None, accepted=None):
    measured = synthetic_measured() \
        if measured is None else measured
    return {"film": ({"name": "dua-reel-v1"}
                     if film is None else film),
            "source": ("dua corpus 2026-12-10"
                       if source is None else source),
            "font": font or {"family": "Amiri Bold",
                             "path": "fonts/Amiri-Bold.ttf"},
            "cases": CASES if cases is None else cases,
            "measured": measured,
            "candidate": candidate,
            "diff_reasons": diff_reasons or {},
            "status": measured.get("status"),
            "accepted": accepted or []}


def candidate_with(delta):
    return [{"id": e["id"],
             "advance_px": e["advance_px"] + (
                 delta if e["id"] == "dua-1" else 0.0)}
            for e in synthetic_measured()["entries"]]


def bad_bundle():
    measured = copy.deepcopy(synthetic_measured())
    measured["entries"][0]["structure"][
        "segment_count"] = 1
    measured["sha256"] = "0" * 64
    measured["status"] = "failed"
    return bundle(measured=measured, film={"name": ""},
                  source="",
                  font={"family": "", "path": ""},
                  candidate=candidate_with(12.0))


def warn_bundle():
    return bundle(
        candidate=candidate_with(3.5),
        diff_reasons={"dua-1": "candidate shaper hints "
                               "at 64px; structure same"})


def codes(result):
    return [f["code"] for f in result["findings"]]


class StructureTests(unittest.TestCase):
    def test_pen_totals(self):
        structs = [shaping_structure(c["text"])
                   for c in CASES]
        self.assertEqual(
            sum(s["cluster_count"] for s in structs), 78)
        self.assertEqual(
            sum(s["segment_count"] for s in structs), 39)
        self.assertEqual(
            sum(len(s["ligature_opportunities"])
                for s in structs), 2)

    def test_clusters_keep_marks_with_base(self):
        s = shaping_structure("بِسْمِ")
        self.assertEqual(s["clusters"], ["بِ", "سْ", "مِ"])
        self.assertEqual(s["mark_count"], 3)
        self.assertEqual(s["direction"], "rtl")

    def test_break_after_right_joining_and_dagger(self):
        s = shaping_structure(CASES[2]["text"])
        self.assertIn("حْمَٰ", s["segments"])
        self.assertIn("نِ", s["segments"])

    def test_lam_alef_and_presentation_forms(self):
        s = shaping_structure("لا ﷲ")
        self.assertEqual(s["ligature_opportunities"],
                         ["لا"])
        self.assertEqual(s["presentation_forms"],
                         ["U+FDF2"])

    def test_ltr_direction(self):
        self.assertEqual(
            shaping_structure("hello")["direction"],
            "ltr")


class MeasureTests(unittest.TestCase):
    def test_real_amiri_matches_pen_reference(self):
        path = amiri_path()
        if not path:
            self.skipTest(
                "Amiri-Bold.ttf not installed locally")
        m = shaping_oracle_measure(path, CASES)
        self.assertEqual(m["sha256"], PEN_SHA)
        self.assertEqual(
            (m["case_count"], m["total_clusters"],
             m["total_segments"], m["total_ligatures"],
             m["missing_count"], m["engine"],
             m["family"]),
            (4, 78, 39, 2, 0, "pillow-raqm", "Amiri"))
        for e in m["entries"]:
            self.assertEqual(e["advance_px"],
                             PEN_ADVANCES[e["id"]])
            self.assertEqual(e["ink_bbox"],
                             PEN_BBOXES[e["id"]])

    def test_synthetic_pin_equals_pen_sha(self):
        self.assertEqual(synthetic_measured()["sha256"],
                         PEN_SHA)

    def test_budgets_refuse_never_truncate(self):
        path = amiri_path() or "unused.ttf"
        with self.assertRaises(ValueError):
            shaping_oracle_measure(
                path, [{"id": "c%d" % i, "text": "ب"}
                       for i in range(65)])
        with self.assertRaises(ValueError):
            shaping_oracle_measure(
                path, [{"id": "x", "text": "ب" * 513}])
        with self.assertRaises(ValueError):
            shaping_oracle_measure(path, [
                {"id": "x", "text": "ب"},
                {"id": "x", "text": "ت"}])
        with self.assertRaises(ValueError):
            shaping_oracle_measure(path, [])
        with self.assertRaises(ValueError):
            shaping_oracle_measure(path, CASES, size=4)


class DiffTests(unittest.TestCase):
    def test_no_diff_within_tolerance(self):
        d = shaping_oracle_diff(
            synthetic_measured(), candidate_with(0.5))
        self.assertEqual(d["diff_count"], 0)

    def test_advance_drift_is_a_diff(self):
        d = shaping_oracle_diff(
            synthetic_measured(), candidate_with(3.5))
        self.assertEqual(d["diff_count"], 1)
        self.assertEqual(d["diffs"][0]["field"],
                         "advance_px")
        self.assertEqual(d["diffs"][0]["delta"], 3.5)

    def test_missing_extra_and_count_diffs(self):
        cand = candidate_with(0.0)[:3] + [
            {"id": "extra", "advance_px": 10.0}]
        cand[0]["cluster_count"] = 99
        d = shaping_oracle_diff(synthetic_measured(), cand)
        fields = {(x["id"], x["field"])
                  for x in d["diffs"]}
        self.assertIn(("rabb", "case"), fields)
        self.assertIn(("extra", "case"), fields)
        self.assertIn(("dua-1", "cluster_count"), fields)


class GateTests(unittest.TestCase):
    def test_good_ships_verified(self):
        plan = shapeoracle.shapeoracle_plan(bundle())
        self.assertTrue(plan["ok"])
        self.assertTrue(plan["shapeoracle_ready"])
        self.assertTrue(plan["shapeoracle_verified"])
        self.assertEqual(plan["facts"], {
            "case_count": 4, "total_clusters": 78,
            "total_segments": 39, "total_ligatures": 2,
            "missing_count": 0, "engine": "pillow-raqm",
            "family": "Amiri", "diff_count": 0,
            "sha256": PEN_SHA})

    def test_warn_explained_diff_not_ready(self):
        plan = shapeoracle.shapeoracle_plan(warn_bundle())
        self.assertTrue(plan["ok"])
        self.assertFalse(plan["shapeoracle_ready"])
        self.assertEqual(codes(plan),
                         ["shapeoracle-diff-explained"])
        self.assertEqual(plan["facts"]["diff_count"], 1)

    def test_bad_seven_errors_pen_codes(self):
        plan = shapeoracle.shapeoracle_plan(bad_bundle())
        self.assertFalse(plan["ok"])
        self.assertEqual(plan["errors"], 7)
        self.assertEqual(plan["warnings"], 0)
        self.assertEqual(codes(plan), [
            "shapeoracle-film-undeclared",
            "shapeoracle-source-undeclared",
            "shapeoracle-font-undeclared",
            "shapeoracle-measured-mismatch",
            "shapeoracle-diff-unexplained",
            "shapeoracle-sha-mismatch",
            "shapeoracle-output-failed"])
        self.assertEqual(plan["facts"]["sha256"], "0" * 64)

    def test_too_few_cases(self):
        b = bundle(cases=CASES[:2])
        self.assertIn("shapeoracle-too-few-cases",
                      codes(shapeoracle.shapeoracle_plan(b)))

    def test_missing_glyphs_and_presentation(self):
        measured = copy.deepcopy(synthetic_measured())
        measured["entries"][1]["missing"] = ["U+0627"]
        measured["entries"][1]["structure"][
            "presentation_forms"] = ["U+FDF2"]
        found = codes(shapeoracle.shapeoracle_plan(
            bundle(measured=measured)))
        self.assertIn("shapeoracle-missing-glyphs", found)
        self.assertIn("shapeoracle-presentation-forms",
                      found)

    def test_insane_measure_and_non_raqm(self):
        measured = copy.deepcopy(synthetic_measured())
        measured["entries"][0]["scale_ratio"] = 1.2
        measured["engine"] = "pillow-basic"
        plan = shapeoracle.shapeoracle_plan(
            bundle(measured=measured))
        self.assertIn("shapeoracle-measure-insane",
                      codes(plan))
        self.assertIn("shapeoracle-engine-not-raqm",
                      codes(plan))
        self.assertFalse(plan["shapeoracle_ready"])

    def test_invalid_cases_and_unknown_status(self):
        b = bundle(cases=[{"id": "x", "text": ""}])
        b["status"] = "running"
        b["measured"]["status"] = "running"
        found = codes(shapeoracle.shapeoracle_plan(b))
        self.assertIn("shapeoracle-invalid-input", found)
        self.assertIn("shapeoracle-status-unknown", found)

    def test_accepted_waiver_rules(self):
        b = warn_bundle()
        b["accepted"] = [{
            "code": "shapeoracle-diff-explained",
            "reason": "hinting documented"}]
        plan = shapeoracle.shapeoracle_plan(b)
        self.assertEqual(plan["findings"], [])
        self.assertEqual(
            plan["waived"],
            ["shapeoracle-diff-explained"])
        # التحذير المعفى يسحب التحقق والجاهزية معًا.
        self.assertFalse(plan["shapeoracle_ready"])
        b["accepted"] = [{"code": "nope", "reason": "x"},
                         {"code": "shapeoracle-diff-"
                                  "explained"}]
        found = codes(shapeoracle.shapeoracle_plan(b))
        self.assertIn("shapeoracle-accept-unknown-code",
                      found)
        self.assertIn("shapeoracle-accept-no-reason",
                      found)

    def test_check_rejects_non_plan(self):
        with self.assertRaises(ValueError):
            shapeoracle.shapeoracle_check(
                {"kind": "other"})
        with self.assertRaises(ValueError):
            shapeoracle.shapeoracle_plan("nope")

    def test_coverage_six_guarantees(self):
        c = shapeoracle.shapeoracle_coverage()
        self.assertEqual((c["total"], c["enforced"]),
                         (6, 6))
        self.assertEqual(
            c["guarantees"],
            ["declared", "structure", "coverage",
             "measure", "diff", "output"])

    def test_report_and_text(self):
        rep = shapeoracle.shapeoracle_report(
            shapeoracle.shapeoracle_plan(bundle()))
        self.assertEqual(rep["by_code"], {})
        self.assertIn("SHIPS", rep["text"])
        bad = shapeoracle.shapeoracle_report(
            shapeoracle.shapeoracle_plan(bad_bundle()))
        self.assertIn("BLOCKED", bad["text"])
        self.assertEqual(
            bad["by_code"]["shapeoracle-sha-mismatch"], 1)


class HandlerTests(unittest.TestCase):
    def test_registered_in_core(self):
        self.assertIn("film.shapeoracle", core.HANDLERS)
        self.assertIn("film.shapeoracle", core.INFO)
        self.assertEqual(len(core.HANDLERS), 255)

    def test_handler_measure_mode(self):
        path = amiri_path()
        if not path:
            self.skipTest(
                "Amiri-Bold.ttf not installed locally")
        r = core.HANDLERS["film.shapeoracle"]({
            "film": {"name": "dua-reel-v1"},
            "source": "dua corpus 2026-12-10",
            "font_path": path, "cases": CASES})
        self.assertEqual(r["mode"], "measure")
        self.assertTrue(r["shapeoracle_ready"])
        self.assertEqual(r["measured"]["sha256"], PEN_SHA)

    def test_handler_declared_mode(self):
        r = core.HANDLERS["film.shapeoracle"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("measured", r)
        self.assertTrue(r["shapeoracle_ready"])

    def test_handler_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.shapeoracle"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/shapeoracle_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 169)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
            separators=(",", ":")).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"], PEN_SHA)


if __name__ == "__main__":
    unittest.main()
