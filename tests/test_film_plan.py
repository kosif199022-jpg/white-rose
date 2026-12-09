"""اختبارات خطة الفيلم 9 مراحل + الموجز وبوابة الادعاءات."""
import unittest

from white_rose import film_plan as fp


def valid_brief(**overrides):
    brief = {
        "id": "dua-reel-30s",
        "mode": "narrated",
        "audience": "متابعو ريلات الدعاء",
        "message": "دعاء الصباح يشرح الصدر ويطمئن القلب",
        "duration_target_seconds": 30,
        "brand": {"name": "الوردة البيضاء"},
        "beats": [
            {"label": "دعاء الصباح يشرح الصدر", "at_seconds": 0},
            {"label": "الطمأنينة تملأ القلب", "at_seconds": 6},
            {"label": "الرزق يأتي مع الفجر", "at_seconds": 12},
            {"label": "دعاء الصباح نور وهداية", "at_seconds": 18},
            {"label": "خاتمة دعاء الصباح", "at_seconds": 24},
        ],
        "approved_claims": [
            "دعاء الصباح يشرح الصدر",
            "الطمأنينة تملأ القلب",
            "الرزق يأتي مع الفجر",
        ],
        "audio": {"narration": "دعاء الصباح بصوت المرجع",
                  "music": "", "subtitles": ["دعاء الصباح"]},
        "characters": [],
        "layers": ["text", "background"],
    }
    brief.update(overrides)
    return brief


class BriefPlanTests(unittest.TestCase):
    def test_valid_brief_gives_nine_stages_in_order(self):
        plan = fp.brief_manifest_plan(valid_brief())
        self.assertTrue(plan["ok"], plan["errors"])
        self.assertEqual(
            [s["stage"] for s in plan["stages"]], list(fp.STAGE_ORDER))
        self.assertEqual(plan["stages"][0]["stage"], "storyboard")
        self.assertEqual(plan["stages"][-1]["stage"], "export")
        self.assertEqual(len(plan["direction"]["shots"]), 5)
        self.assertEqual(plan["total_frames"], 30 * 30)
        self.assertEqual(plan["direction"]["shots"][0]["duration_s"], 6)
        self.assertEqual(plan["direction"]["shots"][-1]["duration_s"], 6)

    def test_stages_depend_on_previous(self):
        plan = fp.brief_manifest_plan(valid_brief())
        for i, stage in enumerate(plan["stages"]):
            if i == 0:
                self.assertEqual(stage["depends_on"], [])
            else:
                self.assertEqual(stage["depends_on"],
                                 [plan["stages"][i - 1]["stage"]])
            self.assertTrue(stage["artifact"])
            self.assertTrue(stage["produces"])

    def test_empty_brief_rejected(self):
        plan = fp.brief_manifest_plan({})
        self.assertFalse(plan["ok"])
        self.assertTrue(plan["errors"])
        self.assertEqual(plan["direction"], {})
        self.assertEqual(plan["stages"], [])

    def test_beats_out_of_order_rejected(self):
        brief = valid_brief()
        brief["beats"] = [
            {"label": "دعاء الصباح يشرح الصدر", "at_seconds": 6},
            {"label": "الطمأنينة تملأ القلب", "at_seconds": 0},
        ]
        plan = fp.brief_manifest_plan(brief)
        self.assertFalse(plan["ok"])
        self.assertEqual(plan["stages"], [])

    def test_narrated_without_narration_rejected(self):
        brief = valid_brief()
        brief["audio"] = {"music": ""}
        plan = fp.brief_manifest_plan(brief)
        self.assertFalse(plan["ok"])
        self.assertTrue(any("narration" in e for e in plan["errors"]))

    def test_promo_without_cta_rejected(self):
        brief = valid_brief(mode="promo")
        plan = fp.brief_manifest_plan(brief)
        self.assertFalse(plan["ok"])
        self.assertTrue(any("cta" in e for e in plan["errors"]))


class ClaimsGateTests(unittest.TestCase):
    def test_unapproved_claim_in_beat_rejected(self):
        brief = valid_brief()
        brief["beats"] = list(brief["beats"])
        brief["beats"][3] = {"label": "الشفاء يأتي مع الدعاء",
                             "at_seconds": 18}
        check = fp.brief_claims_check(brief)
        self.assertFalse(check["ok"])
        self.assertIn("الشفاء يأتي مع الدعاء",
                      check["uncovered_beats"])
        plan = fp.brief_manifest_plan(brief)
        self.assertFalse(plan["ok"])

    def test_approved_claim_never_stated_is_uncovered(self):
        brief = valid_brief()
        brief["approved_claims"] = list(brief["approved_claims"])
        brief["approved_claims"].append("الصبر مفتاح الفرج")
        check = fp.brief_claims_check(brief)
        self.assertFalse(check["ok"])
        self.assertIn("الصبر مفتاح الفرج", check["uncovered_claims"])

    def test_visual_beat_states_nothing_and_passes(self):
        brief = valid_brief()
        brief["beats"] = list(brief["beats"])
        brief["beats"].append({"label": "انتقال ضبابي",
                              "at_seconds": 28, "kind": "visual"})
        # اللقطة الأخيرة تصبح ثانيتين؛ عدّل زمن اللقطة السابقة
        # ضمنيًا عبر at_seconds — الخطة تحسب المدد من الأزمنة.
        plan = fp.brief_manifest_plan(brief)
        self.assertTrue(plan["ok"], plan["errors"])
        self.assertEqual(plan["direction"]["shots"][-1]["duration_s"], 2)

    def test_brand_name_alone_does_not_cover_claim(self):
        brief = valid_brief()
        brief["approved_claims"] = ["الوردة البيضاء تقدم دعاء الصباح"]
        check = fp.brief_claims_check(brief)
        # «دعاء الصباح» كلمتان من الرسالة تغطيان الادعاء؛
        # اسم العلامة وحده لا يكفي — أثبت ذلك بموجز بلا دعاء.
        brief2 = valid_brief(message="الوردة البيضاء ترحب بكم",
                             beats=[{"label": "الوردة البيضاء ترحب",
                                     "at_seconds": 0}],
                             approved_claims=[
                                 "الوردة البيضاء تقدم دعاء الصباح"])
        check2 = fp.brief_claims_check(brief2)
        self.assertFalse(check2["ok"])
        self.assertIn("الوردة البيضاء تقدم دعاء الصباح",
                      check2["uncovered_claims"])


class StageCheckTests(unittest.TestCase):
    def test_missing_inputs_reported_not_invented(self):
        built = fp.film_plan(
            [{"label": "دعاء الصباح", "start_s": 0, "duration_s": 6}],
            fps=30, duration_s=6, inputs={})
        check = fp.stage_check(built)
        self.assertFalse(check["ok"])
        codes = {f["code"] for f in check["findings"]}
        self.assertIn("stage-inputs-missing", codes)
        self.assertIn("storyboard", check["missing"])
        self.assertIn("shots", check["missing"]["storyboard"])

    def test_full_inputs_pass(self):
        plan = fp.brief_manifest_plan(valid_brief())
        check = fp.stage_check(plan)
        self.assertTrue(check["ok"], check["findings"])
        self.assertEqual(check["stages"], 9)
        self.assertEqual(check["missing"], {})

    def test_broken_stage_order_reported(self):
        plan = fp.brief_manifest_plan(valid_brief())
        plan["stages"] = list(reversed(plan["stages"]))
        check = fp.stage_check(plan)
        self.assertFalse(check["ok"])
        self.assertIn("stage-order",
                      {f["code"] for f in check["findings"]})

    def test_film_plan_frames_sum_to_duration(self):
        built = fp.film_plan(
            [{"label": "أ", "duration_s": 2},
             {"label": "ب", "duration_s": 3}],
            fps=24, duration_s=5,
            inputs={"shots": [], "message": "م", "audience": "ج",
                    "fps": 24, "duration_s": 5, "characters": [],
                    "palette": [], "mood": "هادئ", "outputs": [],
                    "layers": [], "audio": {}})
        self.assertEqual(built["total_frames"], 120)
        self.assertEqual(built["shots"][0]["frames"], 48)

    def test_empty_shots_rejected(self):
        with self.assertRaises(ValueError):
            fp.film_plan([])


class ReportAndHandlerTests(unittest.TestCase):
    def test_report_ok_for_valid_brief(self):
        report = fp.film_report(fp.brief_manifest_plan(valid_brief()))
        self.assertTrue(report["ok"])
        self.assertEqual(report["capability"], "direct.film_plan")
        self.assertEqual(report["stages"], 9)
        self.assertIn("جاهزة", report["text"])

    def test_handler_needs_brief(self):
        with self.assertRaises(ValueError):
            fp.HANDLERS["direct.film_plan"]({})
        report = fp.HANDLERS["direct.film_plan"](
            {"brief": valid_brief()})
        self.assertTrue(report["ok"])
        self.assertEqual(report["capability"], "direct.film_plan")

    def test_info_contract(self):
        self.assertEqual(set(fp.HANDLERS), set(fp.INFO))
        self.assertIn("direct.film_plan", fp.INFO)
        self.assertIn("brief", fp.INFO["direct.film_plan"][1])


if __name__ == "__main__":
    unittest.main()
