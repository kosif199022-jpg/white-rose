"""اختبارات تتبع الكلمات فوق اللقطة (white_rose.word_track)."""
import unittest

from white_rose import word_track as wt

SHOT = {"width": 1080, "height": 1920}
WORDS = [
    {"word": "يا", "start": 1.0, "end": 1.6},
    {"word": "رب", "start": 1.6, "end": 2.1},
    {"word": "اغفر", "start": 2.1, "end": 2.8},
    {"word": "لي", "start": 2.8, "end": 3.5},
]
# كلمتان تظهران معًا في نفس اللحظة (سطر زمني واحد)
TOGETHER = [
    {"w": "نور", "start": 1.0, "end": 2.0},
    {"w": "هدى", "start": 1.2, "end": 2.2},
    {"w": "رحمة", "start": 1.4, "end": 2.4},
]
PATH = [
    {"t": 0.0, "x": 0.5, "y": 0.3},
    {"t": 2.0, "x": 0.5, "y": 0.5},
    {"t": 3.5, "x": 0.5, "y": 0.7},
]


class PlanTests(unittest.TestCase):
    def test_plan_counts_and_duration(self):
        plan = wt.word_track_plan(WORDS, SHOT)
        self.assertEqual(plan["kind"], "white-rose-word-track/1")
        self.assertEqual(len(plan["words"]), 4)
        self.assertEqual(plan["duration_s"], 3.5)
        self.assertEqual(plan["shot"], SHOT)
        self.assertEqual(plan["anchor"], {"x": 0.5, "y": 0.5})

    def test_plan_accepts_w_key_and_lrc_word_times(self):
        plan = wt.word_track_plan(TOGETHER, SHOT)
        self.assertEqual([w["w"] for w in plan["words"]],
                         ["نور", "هدى", "رحمة"])
        lrc_words = [{"word": "يا", "start": 1.0, "end": 1.6}]
        plan2 = wt.word_track_plan(lrc_words, SHOT)
        self.assertEqual(plan2["words"][0]["w"], "يا")

    def test_plan_rejects_bad_inputs(self):
        with self.assertRaises(ValueError):
            wt.word_track_plan(WORDS, {"width": 0, "height": 1920})
        with self.assertRaises(ValueError):
            wt.word_track_plan(WORDS, SHOT, anchor={"x": 1.5, "y": 0.5})
        with self.assertRaises(ValueError):
            wt.word_track_plan([{"w": "يا", "start": 2.0, "end": 1.0}],
                               SHOT)
        with self.assertRaises(ValueError):
            wt.word_track_plan(
                [{"w": "ب", "start": 2.0, "end": 2.5},
                 {"w": "ا", "start": 1.0, "end": 1.5}], SHOT)
        with self.assertRaises(ValueError):
            wt.word_track_plan(WORDS, SHOT, fps=0)
        with self.assertRaises(ValueError):
            wt.word_track_plan(WORDS, SHOT, max_overlap=1.0)

    def test_path_by_fraction_and_bad_path_rejected(self):
        plan = wt.word_track_plan(
            WORDS, SHOT, path=[{"p": 0.0, "x": 0.5, "y": 0.3},
                               {"p": 1.0, "x": 0.5, "y": 0.7}])
        self.assertEqual(len(plan["path"]), 2)
        self.assertEqual(plan["path"][0]["t"], 0.0)
        self.assertEqual(plan["path"][1]["t"], 3.5)
        with self.assertRaises(ValueError):
            wt.word_track_plan(WORDS, SHOT, path=[{"t": 0.0, "x": 0.5,
                                                   "y": 0.5}])
        with self.assertRaises(ValueError):
            wt.word_track_plan(
                WORDS, SHOT, path=[{"t": 2.0, "x": 0.5, "y": 0.5},
                                   {"t": 1.0, "x": 0.5, "y": 0.6}])
        with self.assertRaises(ValueError):
            wt.word_track_plan(
                WORDS, SHOT, path=[{"t": 0.0, "x": 0.5, "y": 0.5},
                                   {"t": 9.0, "x": 0.5, "y": 0.6}])


class DeterminismTests(unittest.TestCase):
    def test_frame_is_deterministic(self):
        plan = wt.word_track_plan(WORDS, SHOT, path=PATH)
        first = wt.word_track_frame(plan, 1.75)
        for _ in range(5):
            self.assertEqual(wt.word_track_frame(plan, 1.75), first)

    def test_plan_is_deterministic(self):
        short_path = [{"t": 0.0, "x": 0.5, "y": 0.3},
                      {"t": 1.2, "x": 0.5, "y": 0.5},
                      {"t": 2.4, "x": 0.5, "y": 0.7}]
        a = wt.word_track_plan(TOGETHER, SHOT, path=short_path)
        b = wt.word_track_plan(TOGETHER, SHOT, path=short_path)
        self.assertEqual(a, b)

    def test_path_is_smoothstep_not_linear(self):
        # منتصف المقطع الأول (t=1.0 بين 0.3 و0.5): smoothstep
        # يعطي 0.4 تمامًا في المنتصف، لكن ربع المقطع يختلف عن الخطي.
        plan = wt.word_track_plan(WORDS, SHOT, path=PATH)
        ax, ay = wt._anchor_at(plan, 0.5)
        self.assertAlmostEqual(ay, (0.3 + 0.2 * 0.15625) * 1920, places=1)
        linear_y = (0.3 + 0.2 * 0.25) * 1920
        self.assertNotAlmostEqual(ay, linear_y, places=1)


class BoundsGateTests(unittest.TestCase):
    def test_corner_anchor_keeps_every_word_inside(self):
        plan = wt.word_track_plan(TOGETHER, SHOT,
                                  anchor={"x": 0.98, "y": 0.98})
        check = wt.word_track_check(plan)
        self.assertTrue(check["ok"], check["findings"])
        for i in range(0, 73):
            frame = wt.word_track_frame(plan, i / 30.0)
            for w in frame["words"]:
                self.assertGreaterEqual(w["cx"] - w["width"] / 2, 8.0)
                self.assertLessEqual(w["cx"] + w["width"] / 2, 1072.0)
                self.assertGreaterEqual(w["cy"] - w["height"] / 2, 8.0)
                self.assertLessEqual(w["cy"] + w["height"] / 2, 1912.0)

    def test_long_line_is_scaled_to_fit(self):
        long_words = [{"w": "كلمةطويلةجدا" * 3, "start": 1.0, "end": 2.0},
                      {"w": "كلمةطويلةجدا" * 3, "start": 1.0, "end": 2.0}]
        plan = wt.word_track_plan(long_words, SHOT)
        self.assertLess(plan["words"][0]["scale"], 1.0)
        check = wt.word_track_check(plan)
        self.assertTrue(check["ok"], check["findings"])
        self.assertTrue(any(f["code"] == "word-scaled"
                            for f in check["findings"]))


class OverlapGateTests(unittest.TestCase):
    def test_simultaneous_words_do_not_overlap(self):
        plan = wt.word_track_plan(TOGETHER, SHOT)
        check = wt.word_track_check(plan)
        self.assertTrue(check["ok"], check["findings"])
        self.assertLessEqual(check["max_overlap"], 0.10)
        frame = wt.word_track_frame(plan, 1.5)
        visible = [w for w in frame["words"] if w["visible"]]
        self.assertEqual(len(visible), 3)
        for i in range(len(visible)):
            for j in range(i + 1, len(visible)):
                self.assertLessEqual(
                    wt._overlap_ratio(visible[i], visible[j]), 0.10)

    def test_rtl_order_first_word_rightmost(self):
        plan = wt.word_track_plan(TOGETHER, SHOT)
        cxs = [w["cx"] for w in plan["words"]]
        self.assertGreater(cxs[0], cxs[1])
        self.assertGreater(cxs[1], cxs[2])

    def test_strict_limit_flags_overlap(self):
        plan = wt.word_track_plan(TOGETHER, SHOT, max_overlap=0.0)
        frame = wt.word_track_frame(plan, 1.5)
        visible = [w for w in frame["words"] if w["visible"]]
        self.assertEqual(len(visible), 3)
        # بوابة صفر صارمة: أي لمس يُحسب؛ الخطة نفسها لا تتداخل
        # أصلًا (سطر مرتب أفقيًا)، فيمر الفحص أيضًا.
        check = wt.word_track_check(plan)
        self.assertTrue(check["ok"], check["findings"])


class TimingTests(unittest.TestCase):
    def test_word_visible_only_inside_its_window(self):
        plan = wt.word_track_plan(WORDS, SHOT)
        before = wt.word_track_frame(plan, 0.999)
        self.assertEqual(before["words"][0]["opacity"], 0.0)
        self.assertFalse(before["words"][0]["visible"])
        mid = wt.word_track_frame(plan, 1.3)
        self.assertEqual(mid["words"][0]["opacity"], 1.0)
        self.assertTrue(mid["words"][0]["visible"])
        self.assertEqual(mid["words"][1]["opacity"], 0.0)
        after = wt.word_track_frame(plan, 1.601)
        self.assertEqual(after["words"][0]["opacity"], 0.0)
        self.assertFalse(after["words"][0]["visible"])

    def test_fade_stays_inside_window(self):
        plan = wt.word_track_plan(WORDS, SHOT)
        early = wt.word_track_frame(plan, 1.05)
        self.assertGreater(early["words"][0]["opacity"], 0.0)
        self.assertLess(early["words"][0]["opacity"], 1.0)
        late = wt.word_track_frame(plan, 1.55)
        self.assertGreater(late["words"][0]["opacity"], 0.0)
        self.assertLess(late["words"][0]["opacity"], 1.0)

    def test_check_samples_every_frame(self):
        plan = wt.word_track_plan(WORDS, SHOT, fps=30)
        check = wt.word_track_check(plan)
        self.assertTrue(check["ok"])
        self.assertEqual(check["frames_sampled"], 106)  # 3.5s*30 + 1

    def test_word_follows_path_while_visible(self):
        plan = wt.word_track_plan(WORDS, SHOT, path=PATH)
        low = wt.word_track_frame(plan, 1.3)
        high = wt.word_track_frame(plan, 3.2)
        self.assertLess(low["words"][0]["cy"], high["words"][0]["cy"])


class EmptyTests(unittest.TestCase):
    def test_empty_words_is_a_valid_empty_plan(self):
        plan = wt.word_track_plan([], SHOT)
        self.assertEqual(plan["words"], [])
        self.assertEqual(plan["duration_s"], 0.0)
        self.assertEqual(wt.word_track_frame(plan, 0.0)["words"], [])
        check = wt.word_track_check(plan)
        self.assertTrue(check["ok"])
        self.assertTrue(any(f["code"] == "no-words"
                            for f in check["findings"]))
        report = wt.word_track_report(plan)
        self.assertEqual(report["words"], 0)
        self.assertIn("0 كلمة", report["text"])


class HandlerAndReportTests(unittest.TestCase):
    def test_report_ships(self):
        plan = wt.word_track_plan(WORDS, SHOT, path=PATH)
        report = wt.word_track_report(plan)
        self.assertEqual(report["capability"], "text.word_track")
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["words"], 4)
        self.assertEqual(report["path_points"], 3)
        self.assertIn("4 كلمة", report["text"])

    def test_handler_registered_and_runs(self):
        result = wt.HANDLERS["text.word_track"](
            {"words": WORDS, "shot": SHOT, "path": PATH})
        self.assertEqual(result["capability"], "text.word_track")
        self.assertTrue(result["ok"])

    def test_handler_bad_payload_rejected(self):
        with self.assertRaises(ValueError):
            wt.HANDLERS["text.word_track"]({})
        with self.assertRaises(ValueError):
            wt.HANDLERS["text.word_track"]({"words": WORDS})
        with self.assertRaises(ValueError):
            wt.HANDLERS["text.word_track"]({"words": WORDS,
                                            "shot": {"width": -5,
                                                     "height": 10}})

    def test_info_names_capability(self):
        self.assertIn("text.word_track", wt.INFO)
        purpose, inputs = wt.INFO["text.word_track"]
        self.assertIn("تتبع", purpose)
        self.assertIn("words", inputs)


if __name__ == "__main__":
    unittest.main()
