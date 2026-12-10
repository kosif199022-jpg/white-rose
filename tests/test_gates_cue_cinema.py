"""اختبارات بوابتَي الإشارات الصوتية ولقطة السينما
(white_rose.gates_cue_cinema)."""
import json
import unittest

from white_rose import gates_cue_cinema as gcc


def codes(result):
    return [f["code"] for f in result["findings"]]


def good_brief(**overrides):
    brief = {
        "name": "وردة-تفتح",
        "kind": "cinematic",
        "duration": 5.0,
        "design": "وردة بيضاء وسط الإطار، عنوان أسفل اليمين",
        "moves": [
            {"element": "camera", "action": "orbit",
             "start_s": 0.0, "end_s": 5.0, "angle_deg": 25.0,
             "parallax_depths": [0.3, 1.0]},
            {"element": "rose", "action": "unfold",
             "start_s": 1.0, "end_s": 4.0},
        ],
        "lighting": {"key": "نافذة يسار", "rim": "خلف يمين",
                     "haze": 0.2},
        "finish": {"grain": 0.03, "bloom": "edge",
                   "vignette": 0.35, "grade": "دافئ"},
        "labels": [{"x": 700, "y": 1600, "w": 300, "h": 80,
                    "x_end": 680, "y_end": 1600, "text": "الوردة",
                    "role": "callout", "face_camera": True}],
        "assets": ["rose.png"],
        "output": "rose.mp4",
    }
    brief.update(overrides)
    return brief


class CueAuditTests(unittest.TestCase):
    def test_clean_audit_dict_marks_and_dict_cues(self):
        result = gcc.HANDLERS["film.cue_mark_audit"]({
            "marks": {"فتح": 1.0, "إغلاق": 3.0},
            "beats": [{"start": 0.0, "end": 2.0},
                      {"start": 2.0, "end": 4.0}],
            "cues": [{"t": 0.0}, {"t": 1.0}, {"t": 2.0}, {"t": 3.0}],
            "fps": 30})
        self.assertTrue(result["ok"], result["findings"])
        self.assertTrue(result["cue_verified"])
        self.assertEqual(result["orphans"], [])
        self.assertEqual(result["silent"], [])
        self.assertEqual(result["counts"]["cues"], 4)
        self.assertEqual(result["counts"]["anchors"], 6)
        json.dumps(result, ensure_ascii=False)

    def test_one_frame_boundary_is_inclusive(self):
        # إطار واحد بالضبط عند 25fps = 0.04s: داخل التسامح لا يتيمة
        plan = gcc.cue_audit_plan({
            "marks": [1.0], "beats": [{"start": 1.0, "end": 2.0}],
            "cues": [1.04], "fps": 25})
        self.assertEqual(plan["orphans"], [])
        self.assertEqual(plan["silent"], [])
        self.assertTrue(plan["ok"], plan["findings"])
        # أبعد بشعرة من إطار: يتيمة وصامت معًا
        late = gcc.cue_audit_plan({
            "marks": [1.0], "beats": [{"start": 1.0, "end": 2.0}],
            "cues": [1.041], "fps": 25})
        self.assertEqual(late["orphans"], [1.041])
        self.assertEqual(late["silent"], [1.0])
        self.assertFalse(late["ok"])

    def test_orphan_and_silent_cut_reported(self):
        result = gcc.HANDLERS["film.cue_mark_audit"]({
            "marks": {"بداية": 0.0},
            "beats": [{"start": 0.0, "end": 2.0},
                      {"start": 2.0, "end": 4.0}],
            "cues": [0.0, 1.5], "fps": 30})
        self.assertFalse(result["ok"])
        self.assertEqual(result["orphans"], [1.5])
        self.assertEqual(result["silent"], [2.0])
        self.assertIn("cue-orphan", codes(result))
        self.assertIn("cue-silent-cut", codes(result))
        self.assertEqual(result["counts"]["orphans"], 1)
        self.assertEqual(result["counts"]["silent"], 1)

    def test_allowed_silent_excuses_only_that_cut(self):
        result = gcc.HANDLERS["film.cue_mark_audit"]({
            "marks": [],
            "beats": [{"start": 0.0, "end": 2.0},
                      {"start": 2.0, "end": 4.0}],
            "cues": [0.0], "fps": 30, "allowed_silent": [2.0]})
        self.assertTrue(result["ok"], result["findings"])
        self.assertEqual(result["silent"], [])
        # إعلان بعيد عن بداية الـbeat لا يعفيها
        far = gcc.cue_audit_plan({
            "beats": [{"start": 2.0, "end": 4.0}], "cues": [],
            "allowed_silent": [2.5], "fps": 30})
        self.assertEqual(far["silent"], [2.0])

    def test_cue_on_beat_end_is_anchored(self):
        plan = gcc.cue_audit_plan({
            "marks": [], "beats": [(0.0, 2.0)],
            "cues": [0.0, 2.0], "fps": 30})
        self.assertTrue(plan["ok"], plan["findings"])
        self.assertEqual(plan["orphans"], [])

    def test_no_anchors_every_cue_orphan(self):
        plan = gcc.cue_audit_plan({"cues": [0.5, 1.5], "fps": 30})
        self.assertEqual(plan["orphans"], [0.5, 1.5])
        self.assertFalse(plan["cue_verified"])

    def test_bad_inputs_are_errors_not_crashes(self):
        plan = gcc.cue_audit_plan({
            "marks": {"أ": -1.0, "ب": "x"},
            "beats": [{"start": 3.0, "end": 2.0}],
            "cues": [0.0, -0.5, {"t": "y"}], "fps": 0})
        self.assertFalse(plan["ok"])
        for code in ("cue-bad-fps", "cue-bad-marks", "cue-bad-beats",
                     "cue-bad-cues"):
            self.assertIn(code, codes(plan))
        self.assertGreaterEqual(plan["counts"]["bad_inputs"], 4)

    def test_accepted_waiver_rules(self):
        base = {"marks": [], "beats": [{"start": 0.0, "end": 2.0}],
                "cues": [1.0], "fps": 30}
        waived = gcc.cue_audit_plan(dict(base, accepted=[
            {"code": "cue-orphan", "reason": "صوت توقّع مقصود"},
            {"code": "cue-silent-cut", "reason": "صمت افتتاحي"}]))
        self.assertTrue(waived["ok"], waived["findings"])
        self.assertEqual(sorted(waived["waived"]),
                         ["cue-orphan", "cue-silent-cut"])
        # الإعفاء لا يمحو الحقيقة المقاسة
        self.assertEqual(waived["orphans"], [1.0])
        self.assertFalse(waived["cue_verified"])
        no_reason = gcc.cue_audit_plan(dict(base, accepted=[
            {"code": "cue-orphan"}]))
        self.assertIn("cue-accept-no-reason", codes(no_reason))
        unknown = gcc.cue_audit_plan(dict(base, accepted=[
            {"code": "cue-nope", "reason": "تجربة"}]))
        self.assertIn("cue-accept-unknown-code", codes(unknown))

    def test_check_rederives_and_coverage(self):
        plan = gcc.cue_audit_plan({
            "marks": [0.0], "beats": [{"start": 0.0, "end": 1.0}],
            "cues": [0.0], "fps": 30})
        plan["findings"] = [{"code": "كاذب", "severity": "error",
                             "message": "x", "hint": "y",
                             "guarantee": "z"}]
        plan["cues"] = [0.9]  # عبث بعد التخطيط: الحكم يُعاد اشتقاقه
        check = gcc.cue_audit_check(plan)
        self.assertFalse(check["ok"])
        self.assertIn("cue-orphan", codes(check))
        cov = gcc.cue_coverage()
        self.assertEqual(cov["total"], cov["enforced"])
        self.assertIn("يتيمة", gcc.cue_audit_text(
            gcc.cue_audit_plan({"cues": [1.0]})))
        with self.assertRaises(ValueError):
            gcc.cue_audit_check({"kind": "other"})
        with self.assertRaises(ValueError):
            gcc.HANDLERS["film.cue_mark_audit"]([1, 2])


class CinemaShotTests(unittest.TestCase):
    def test_good_brief_passes_clean(self):
        result = gcc.HANDLERS["film.cinema_shot"]({"brief": good_brief()})
        self.assertTrue(result["ok"], result["findings"])
        self.assertEqual(result["errors"], 0)
        self.assertEqual(result["warnings"], 0, result["findings"])
        self.assertEqual(result["plan"]["frames"], 150)
        self.assertEqual(result["plan"]["kind"], "cinematic")
        self.assertIn("وردة-تفتح", result["text"])
        json.dumps(result, ensure_ascii=False)

    def test_handler_accepts_bare_brief_and_duration_s(self):
        brief = good_brief()
        brief["duration_s"] = brief.pop("duration")
        result = gcc.HANDLERS["film.cinema_shot"](brief)
        self.assertTrue(result["ok"], result["findings"])

    def test_no_camera_move_is_error(self):
        brief = good_brief(moves=[
            {"element": "rose", "action": "unfold",
             "start_s": 0.0, "end_s": 5.0}])
        result = gcc.HANDLERS["film.cinema_shot"](brief)
        self.assertFalse(result["ok"])
        self.assertIn("cinema-no-camera", codes(result))

    def test_unknown_camera_kind_and_move_times(self):
        brief = good_brief(moves=[
            {"element": "camera", "action": "whip-pan",
             "start_s": 0.0, "end_s": 9.0,
             "parallax_depths": [0.3, 1.0]}])
        result = gcc.HANDLERS["film.cinema_shot"](brief)
        self.assertFalse(result["ok"])
        self.assertIn("cinema-camera-kind", codes(result))
        self.assertIn("cinema-move-times", codes(result))

    def test_orbit_range_and_speed_warnings(self):
        wide = good_brief()
        wide["moves"][0]["angle_deg"] = 55.0
        result = gcc.HANDLERS["film.cinema_shot"](wide)
        self.assertTrue(result["ok"])  # تحذير لا خطأ
        self.assertIn("cinema-orbit-range", codes(result))
        # حدّا النطاق مقبولان
        for angle in (10.0, 40.0):
            edge = good_brief()
            edge["moves"][0]["angle_deg"] = angle
            edge["moves"][0]["end_s"] = 5.0
            self.assertNotIn(
                "cinema-orbit-range",
                codes(gcc.HANDLERS["film.cinema_shot"](edge)))
        fast = good_brief()
        fast["moves"][0].update({"angle_deg": 30.0, "end_s": 1.5})
        self.assertIn("cinema-camera-fast",
                      codes(gcc.HANDLERS["film.cinema_shot"](fast)))
        missing = good_brief()
        del missing["moves"][0]["angle_deg"]
        self.assertIn("cinema-orbit-angle-missing",
                      codes(gcc.HANDLERS["film.cinema_shot"](missing)))

    def test_duration_ranges_per_kind(self):
        for kind, good, bad in (("widget", 3.0, 5.0),
                                ("cinematic", 5.0, 3.0),
                                ("slow_reveal", 8.0, 5.0)):
            ok_brief = good_brief(kind=kind, duration=good)
            ok_brief["moves"][0]["end_s"] = good
            ok_brief["moves"][1]["end_s"] = min(4.0, good)
            self.assertNotIn(
                "cinema-duration-range",
                codes(gcc.HANDLERS["film.cinema_shot"](ok_brief)), kind)
            bad_brief = good_brief(kind=kind, duration=bad)
            bad_brief["moves"][0]["end_s"] = bad
            bad_brief["moves"][1]["end_s"] = min(4.0, bad)
            self.assertIn(
                "cinema-duration-range",
                codes(gcc.HANDLERS["film.cinema_shot"](bad_brief)), kind)
        unknown = gcc.HANDLERS["film.cinema_shot"](
            good_brief(kind="epic"))
        self.assertFalse(unknown["ok"])
        self.assertIn("cinema-bad-kind", codes(unknown))

    def test_lighting_and_finish_house_rules(self):
        brief = good_brief(
            lighting={"haze": 0.0},
            finish={"grain": 0.2, "bloom": "flat", "vignette": 0.3})
        result = gcc.HANDLERS["film.cinema_shot"](brief)
        self.assertFalse(result["ok"])  # لا ضوء رئيسي = خطأ
        for code in ("cinema-no-key-light", "cinema-no-haze",
                     "cinema-grain", "cinema-bloom-flat"):
            self.assertIn(code, codes(result))
        # grain عند الحد بالضبط مقبول
        edge = good_brief(finish={"grain": 0.05, "bloom": "thin",
                                  "vignette": 0.35})
        self.assertNotIn("cinema-grain",
                         codes(gcc.HANDLERS["film.cinema_shot"](edge)))
        # ضوء رئيسي وحده: تحذير فقط
        key_only = good_brief(lighting={"key": "شمس", "haze": 0.2})
        result = gcc.HANDLERS["film.cinema_shot"](key_only)
        self.assertTrue(result["ok"])
        self.assertIn("cinema-key-only", codes(result))

    def test_label_leaving_frame_during_move(self):
        brief = good_brief(labels=[{
            "x": 900, "y": 100, "w": 300, "h": 80,
            "x_end": 850, "y_end": 100, "text": "عنوان",
            "role": "label", "face_camera": True}])
        result = gcc.HANDLERS["film.cinema_shot"](brief)
        self.assertFalse(result["ok"])
        self.assertIn("cinema-label-out-of-frame", codes(result))
        bad_box = good_brief(labels=[{"x": 0, "y": 0, "w": 0, "h": 10}])
        self.assertIn("cinema-bad-label",
                      codes(gcc.HANDLERS["film.cinema_shot"](bad_box)))

    def test_brief_declaration_errors(self):
        result = gcc.HANDLERS["film.cinema_shot"]({
            "name": "", "duration": -1, "design": "", "moves": []})
        self.assertFalse(result["ok"])
        for code in ("cinema-no-name", "cinema-no-design",
                     "cinema-bad-duration", "cinema-no-moves"):
            self.assertIn(code, codes(result))

    def test_parallax_and_one_idea_warnings(self):
        brief = good_brief(moves=[
            {"element": "camera", "action": "push_in",
             "start_s": 0.0, "end_s": 5.0},
            {"element": "a", "action": "reveal",
             "start_s": 1.0, "end_s": 2.0},
            {"element": "b", "action": "pop-in",
             "start_s": 1.0, "end_s": 2.0}])
        result = gcc.HANDLERS["film.cinema_shot"](brief)
        self.assertTrue(result["ok"], result["findings"])
        self.assertIn("cinema-parallax", codes(result))
        self.assertIn("cinema-one-idea", codes(result))
        # push_in بشرطة سفلية اسم معروف بعد التوحيد
        self.assertNotIn("cinema-camera-kind", codes(result))

    def test_accepted_waiver_and_check_rederives(self):
        brief = good_brief(finish={"grain": 0.2, "bloom": "edge",
                                   "vignette": 0.35},
                           accepted=[{"code": "cinema-grain",
                                      "reason": "حبيبات فيلم مقصودة"}])
        result = gcc.HANDLERS["film.cinema_shot"](brief)
        self.assertEqual(result["waived"], ["cinema-grain"])
        self.assertNotIn("cinema-grain", codes(result))
        plan = gcc.cinema_shot_plan(good_brief())
        plan["findings"] = []
        plan["lighting"] = {}  # عبث: لا ضوء رئيسي الآن
        check = gcc.cinema_house_check(plan)
        self.assertFalse(check["ok"])
        self.assertIn("cinema-no-key-light", codes(check))
        cov = gcc.cinema_coverage()
        self.assertEqual(cov["total"], cov["enforced"])
        with self.assertRaises(ValueError):
            gcc.cinema_house_check({"kind": "other"})
        with self.assertRaises(ValueError):
            gcc.HANDLERS["film.cinema_shot"]("nope")

    def test_registry_shape(self):
        self.assertEqual(set(gcc.HANDLERS),
                         {"film.cue_mark_audit", "film.cinema_shot"})
        for cap in gcc.HANDLERS:
            purpose, inputs = gcc.INFO[cap]
            self.assertTrue(purpose and inputs)


if __name__ == "__main__":
    unittest.main()
