"""اختبارات الكلمات الغنائية الحركية (white_rose.kinetic_words)."""
import unittest

from white_rose import core
from white_rose import kinetic_words as kw


def plan(lines, **kw_args):
    return kw.kinetic_words_plan(lines, **kw_args)


def words(texts, start=0.0, step=0.5, dur=0.45):
    out = []
    t = start
    for w in texts:
        out.append({"w": w, "start": round(t, 3), "end": round(t + dur, 3)})
        t += step
    return out


class MotionLookupTests(unittest.TestCase):
    def test_fall_arabic(self):
        p = plan([{"line": "يسقط المطر", "words": words(["يسقط", "المطر"])}])
        self.assertEqual(p["words"][0]["motion"], "fall")
        self.assertEqual(p["words"][1]["motion"], "hold")

    def test_spin_with_prefix(self):
        p = plan([{"line": "ويدور", "words": words(["ويدور"])}])
        self.assertEqual(p["words"][0]["motion"], "spin")

    def test_grow_and_freeze(self):
        p = plan([{"line": "يكبر يتوقف",
                   "words": words(["يكبر", "يتوقف"])}])
        self.assertEqual(p["words"][0]["motion"], "grow")
        self.assertEqual(p["words"][1]["motion"], "freeze")
        self.assertEqual(p["words"][1]["hold_s"], 1.0)

    def test_explicit_motion_override(self):
        p = plan([{"line": "سلام",
                   "words": [{"w": "سلام", "start": 0.0, "end": 0.5,
                              "motion": "glow"}]}])
        self.assertEqual(p["words"][0]["motion"], "glow")

    def test_unknown_motion_rejected(self):
        with self.assertRaises(ValueError):
            plan([{"line": "سلام",
                   "words": [{"w": "سلام", "start": 0.0, "end": 0.5,
                              "motion": "teleport"}]}])

    def test_out_of_order_rejected(self):
        with self.assertRaises(ValueError):
            plan([{"line": "أ ب",
                   "words": [{"w": "أ", "start": 1.0, "end": 1.5},
                             {"w": "ب", "start": 1.2, "end": 1.7}]}])

    def test_freeze_blocks_next_word(self):
        with self.assertRaises(ValueError):
            plan([{"line": "يتوقف سلام",
                   "words": [{"w": "يتوقف", "start": 0.0, "end": 0.5},
                             {"w": "سلام", "start": 0.6, "end": 1.1}]}])
        ok = plan([{"line": "يتوقف سلام",
                    "words": [{"w": "يتوقف", "start": 0.0, "end": 0.5},
                              {"w": "سلام", "start": 1.5, "end": 2.0}]}])
        self.assertEqual(ok["duration_s"], 2.0)


class CheckTests(unittest.TestCase):
    def test_clean_plan_ships(self):
        p = plan([{"line": "يسقط المطر",
                   "words": words(["يسقط", "المطر"])}])
        check = kw.kinetic_words_check(p)
        self.assertTrue(check["ok"])
        self.assertEqual(check["errors"], 0)

    def test_freeze_hold_short_is_error(self):
        p = plan([{"line": "قف",
                   "words": [{"w": "قف", "start": 0.0, "end": 0.5,
                              "hold_s": 0.4}]}])
        check = kw.kinetic_words_check(p)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "freeze-hold-short"
                            for f in check["findings"]))

    def test_motion_too_fast_is_error(self):
        p = plan([{"line": "يسقط",
                   "words": [{"w": "يسقط", "start": 0.0, "end": 0.1}]}])
        check = kw.kinetic_words_check(p)
        self.assertTrue(any(f["code"] == "motion-too-fast"
                            for f in check["findings"]))

    def test_repeat_too_short_is_error(self):
        p = plan([{"line": "يتكرر",
                   "words": [{"w": "يتكرر", "start": 0.0, "end": 0.3}]}])
        check = kw.kinetic_words_check(p)
        self.assertTrue(any(f["code"] == "repeat-too-short"
                            for f in check["findings"]))

    def test_static_line_is_warning_only(self):
        p = plan([{"line": "سلام عليكم",
                   "words": words(["سلام", "عليكم"])}])
        check = kw.kinetic_words_check(p)
        self.assertTrue(check["ok"])
        self.assertTrue(any(f["code"] == "static-line"
                            for f in check["findings"]))

    def test_off_beat_warning(self):
        p = plan([{"line": "يسقط",
                   "words": [{"w": "يسقط", "start": 0.13, "end": 0.6}]}],
                 bpm=120)
        check = kw.kinetic_words_check(p)
        self.assertTrue(any(f["code"] == "off-beat"
                            for f in check["findings"]))

    def test_on_beat_clean(self):
        p = plan([{"line": "يسقط",
                   "words": [{"w": "يسقط", "start": 0.5, "end": 1.0}]}],
                 bpm=120)
        check = kw.kinetic_words_check(p)
        self.assertFalse(any(f["code"] == "off-beat"
                             for f in check["findings"]))


class FrameTests(unittest.TestCase):
    def test_frame_before_word_is_invisible(self):
        p = plan([{"line": "يسقط",
                   "words": [{"w": "يسقط", "start": 1.0, "end": 1.5}]}])
        frame = kw.kinetic_words_frame(p, 0.5)
        self.assertEqual(frame["words"][0]["transform"]["opacity"], 0.0)

    def test_fall_lands_at_identity(self):
        p = plan([{"line": "يسقط",
                   "words": [{"w": "يسقط", "start": 0.0, "end": 1.0}]}])
        frame = kw.kinetic_words_frame(p, 1.0)
        tr = frame["words"][0]["transform"]
        self.assertEqual(tr["offset_y"], 0.0)
        self.assertEqual(tr["scale_y"], 1.0)

    def test_spin_completes_full_turn(self):
        p = plan([{"line": "يدور",
                   "words": [{"w": "يدور", "start": 0.0, "end": 1.0}]}])
        frame = kw.kinetic_words_frame(p, 1.0)
        self.assertEqual(frame["words"][0]["transform"]["rotation_deg"],
                         360.0)

    def test_frame_is_deterministic(self):
        p = plan([{"line": "يسقط يكبر",
                   "words": words(["يسقط", "يكبر"])}])
        self.assertEqual(kw.kinetic_words_frame(p, 0.37),
                         kw.kinetic_words_frame(p, 0.37))

    def test_freeze_holds_frozen_flag(self):
        p = plan([{"line": "قف",
                   "words": [{"w": "قف", "start": 0.0, "end": 0.5}]}])
        frame = kw.kinetic_words_frame(p, 0.9)
        self.assertTrue(frame["words"][0]["transform"].get("frozen"))


class FinishGateTests(unittest.TestCase):
    def test_lively_plan_passes_finish(self):
        p = plan([{"line": "يسقط يكبر يدور",
                   "words": words(["يسقط", "يكبر", "يدور"],
                                  step=0.6, dur=0.55)}])
        finish = kw.kinetic_words_finish(p)
        self.assertTrue(finish["ok"])
        self.assertGreaterEqual(finish["motion_coverage"], 0.40)

    def test_all_static_fails_finish(self):
        p = plan([{"line": "سلام عليكم",
                   "words": words(["سلام", "عليكم"], step=0.6, dur=0.55)}])
        finish = kw.kinetic_words_finish(p)
        self.assertFalse(finish["ok"])
        self.assertLess(finish["motion_coverage"], 0.40)


class RegistryTests(unittest.TestCase):
    def test_handler_registered_and_runs(self):
        result = core.execute("text.kinetic_words", {
            "lines": [{"line": "يسقط يكبر يدور",
                       "words": words(["يسقط", "يكبر", "يدور"],
                                      step=0.6, dur=0.55)}]})
        self.assertEqual(result["capability"], "text.kinetic_words")
        self.assertTrue(result["result"]["ok"])

    def test_plan_selects_capability(self):
        picked = core.plan("اعمل كلمات حركية تسقط وتدور على الأغنية")
        ids = [s["id"] for s in picked["steps"]]
        self.assertIn("text.kinetic_words", ids)


if __name__ == "__main__":
    unittest.main()
