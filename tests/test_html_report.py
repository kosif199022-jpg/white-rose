"""اختبارات تقرير HTML المستقل (white_rose.html_report)."""
import hashlib
import unittest

from white_rose import html_report as hr

TITLE = "تقرير إنتاج تركيبي — ليلة ممطرة"
SUMMARY = "ثلاث لقطات تركيبية لفيلم قصير؛ بلا أخطاء."
SHOTS = [
    {"name": "لقطة الافتتاح", "description": "مطر خفيف فوق سطح",
     "duration_s": 4.0, "status": "جاهزة"},
    {"name": "لقطة الوسط", "description": "مشي تحت المطر",
     "duration_s": 6.5, "status": "جاهزة"},
    {"name": "لقطة الختام", "description": "توقف المطر",
     "duration_s": 3.25, "status": "قيد المراجعة"},
]
FINDINGS = [
    {"code": "long-shot", "severity": "warning",
     "message": "لقطة الوسط أطول من المعتاد",
     "hint": "قصّها إلى 5 ثوانٍ أو أقل"},
    {"code": "audio-ok", "severity": "info",
     "message": "الصوت ضمن المستوى", "hint": ""},
]
TIMINGS = [
    {"stage": "التصيير", "seconds": 12.5},
    {"stage": "الفحص", "seconds": 1.75},
    {"stage": "التجميع", "seconds": 0.5},
]


def make_plan(**over):
    kwargs = {"title": TITLE, "shots": SHOTS, "findings": FINDINGS,
              "timings": TIMINGS, "summary": SUMMARY}
    kwargs.update(over)
    return hr.html_report_plan(**kwargs)


class PlanTests(unittest.TestCase):
    def test_plan_counts_and_total(self):
        plan = make_plan()
        self.assertEqual(plan["kind"], hr.HTML_REPORT_KIND)
        self.assertEqual(plan["shot_count"], 3)
        self.assertEqual(plan["finding_count"], 2)
        self.assertEqual(plan["timing_count"], 3)
        self.assertEqual(plan["total_seconds"], 14.75)

    def test_plan_defaults_empty_lists(self):
        plan = hr.html_report_plan("عنوان فقط")
        self.assertEqual(plan["shots"], [])
        self.assertEqual(plan["findings"], [])
        self.assertEqual(plan["timings"], [])
        self.assertEqual(plan["summary"], "")
        self.assertEqual(plan["total_seconds"], 0.0)

    def test_empty_title_rejected(self):
        with self.assertRaises(ValueError):
            hr.html_report_plan("")

    def test_non_string_title_rejected(self):
        with self.assertRaises(ValueError):
            hr.html_report_plan(42)

    def test_shot_without_name_rejected(self):
        with self.assertRaises(ValueError):
            make_plan(shots=[{"description": "بلا اسم"}])

    def test_negative_shot_duration_rejected(self):
        with self.assertRaises(ValueError):
            make_plan(shots=[{"name": "س", "duration_s": -1}])

    def test_negative_timing_rejected(self):
        with self.assertRaises(ValueError):
            make_plan(timings=[{"stage": "س", "seconds": -0.5}])

    def test_unknown_severity_rejected(self):
        with self.assertRaises(ValueError):
            make_plan(findings=[{"code": "x", "severity": "fatal",
                                 "message": "م"}])


class RenderTests(unittest.TestCase):
    def test_all_sections_present(self):
        rendered = hr.render_html(make_plan())
        for section in ("id=\"title\"", "id=\"summary\"",
                        "id=\"shots\"", "id=\"findings\"",
                        "id=\"timings\""):
            self.assertIn(section, rendered)
        self.assertIn("الملخص", rendered)
        self.assertIn("جدول اللقطات", rendered)
        self.assertIn("نتائج الفحص", rendered)
        self.assertIn("التوقيتات", rendered)
        self.assertIn(TITLE, rendered)
        self.assertIn(SUMMARY, rendered)
        for shot in SHOTS:
            self.assertIn(shot["name"], rendered)
        self.assertIn("14.750", rendered)  # إجمالي التوقيتات

    def test_escaping_of_angle_and_ampersand(self):
        nasty = "عنوان <مهم> & \"مقتبس\" 'نص'"
        plan = hr.html_report_plan(
            nasty, summary="ملخص <خطر> & نص",
            shots=[{"name": "لقطة <أ> & ب",
                    "description": "<script>alert(1)</script>"}],
            findings=[{"code": "x<y", "severity": "info",
                       "message": "رسالة & <وسم>"}])
        rendered = hr.render_html(plan)
        self.assertNotIn("<مهم>", rendered)
        self.assertNotIn("<script>alert(1)</script>", rendered)
        self.assertNotIn("رسالة & <وسم>", rendered)
        self.assertIn("&lt;مهم&gt;", rendered)
        self.assertIn("&amp;", rendered)
        self.assertIn("&quot;مقتبس&quot;", rendered)
        self.assertIn("&#x27;نص&#x27;", rendered)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;",
                      rendered)

    def test_no_external_links_or_assets(self):
        rendered = hr.render_html(make_plan())
        self.assertNotIn("http://", rendered)
        self.assertNotIn("https://", rendered)
        self.assertNotIn("<link", rendered)
        self.assertNotIn("<script", rendered)
        self.assertNotIn("<img", rendered)
        self.assertNotIn("url(", rendered)

    def test_empty_report_does_not_break(self):
        rendered = hr.render_html(hr.html_report_plan("تقرير فارغ"))
        for section in ("id=\"title\"", "id=\"summary\"",
                        "id=\"shots\"", "id=\"findings\"",
                        "id=\"timings\""):
            self.assertIn(section, rendered)
        self.assertIn("تقرير فارغ", rendered)
        self.assertIn("لا توجد بيانات", rendered)
        check = hr.html_report_check(hr.html_report_plan("تقرير فارغ"))
        self.assertTrue(check["ok"])  # تحذير فقط، لا خطأ
        self.assertTrue(any(f["code"] == "empty-shots"
                            for f in check["findings"]))

    def test_deterministic_render_same_hash(self):
        first = hr.render_html(make_plan())
        second = hr.render_html(make_plan())
        self.assertEqual(first, second)
        self.assertEqual(
            hashlib.sha256(first.encode("utf-8")).hexdigest(),
            hashlib.sha256(second.encode("utf-8")).hexdigest())

    def test_shot_without_duration_shows_dash(self):
        plan = hr.html_report_plan("ت",
                                   shots=[{"name": "بلا مدة"}])
        self.assertIn("بلا مدة", hr.render_html(plan))
        self.assertIn("—", hr.render_html(plan))

    def test_arabic_diacritics_preserved(self):
        plan = hr.html_report_plan("تقرير", summary="يَا رَبِّ اغْفِرْ")
        self.assertIn("يَا رَبِّ اغْفِرْ", hr.render_html(plan))


class CheckReportTests(unittest.TestCase):
    def test_error_finding_blocks_delivery(self):
        plan = make_plan(findings=[
            {"code": "bad-audio", "severity": "error",
             "message": "الصوت مقطوع", "hint": "أعد التسجيل"}])
        check = hr.html_report_check(plan)
        self.assertFalse(check["ok"])
        self.assertEqual(check["errors"], 1)
        report = hr.html_report_report(plan)
        self.assertFalse(report["ok"])
        self.assertIn("ممنوع التسليم", report["text"])

    def test_clean_report_ships_with_hash(self):
        report = hr.html_report_report(make_plan())
        self.assertEqual(report["capability"], "edit.html_report")
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["shot_count"], 3)
        self.assertEqual(report["total_seconds"], 14.75)
        self.assertEqual(report["html_sha256"],
                         hashlib.sha256(
                             report["html"].encode("utf-8")
                         ).hexdigest())
        self.assertEqual(report["html_chars"], len(report["html"]))
        self.assertIn("3 لقطة", report["text"])

    def test_wrong_plan_rejected(self):
        with self.assertRaises(ValueError):
            hr.html_report_check({"kind": "other"})
        with self.assertRaises(ValueError):
            hr.render_html({"kind": "other"})


class HandlerTests(unittest.TestCase):
    def test_handler_registered_and_runs(self):
        result = hr.HANDLERS["edit.html_report"](
            {"title": TITLE, "shots": SHOTS, "findings": FINDINGS,
             "timings": TIMINGS, "summary": SUMMARY})
        self.assertEqual(result["capability"], "edit.html_report")
        self.assertTrue(result["ok"])
        self.assertEqual(result["shot_count"], 3)
        self.assertIn("<!DOCTYPE html>", result["html"])

    def test_handler_bad_payload_rejected(self):
        with self.assertRaises(ValueError):
            hr.HANDLERS["edit.html_report"]({})
        with self.assertRaises(ValueError):
            hr.HANDLERS["edit.html_report"]({"title": 42})

    def test_info_names_capability(self):
        self.assertIn("edit.html_report", hr.INFO)
        purpose, inputs = hr.INFO["edit.html_report"]
        self.assertIn("HTML", purpose)
        self.assertEqual(inputs, "title")


if __name__ == "__main__":
    unittest.main()
