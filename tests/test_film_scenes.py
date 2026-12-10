"""اختبارات مشاهد الفيلم المستخرجة (white_rose.film_scenes)."""
import json
import unittest

from white_rose import film_scenes as fs


def word_plan():
    return fs.word_timeline_plan(
        [{"scene": "s1", "say": "سلام عليكم", "start": 0, "end": 2,
          "words": [{"w": "سلام", "start": 0, "end": 1},
                    {"w": "عليكم", "start": 1, "end": 2}]},
         {"scene": "s2", "say": "يا وردة", "start": 2, "end": 4,
          "words": [{"w": "يا", "start": 2, "end": 3},
                    {"w": "وردة", "start": 3, "end": 4}]}],
        cues=[{"scene": "s2", "word_index": 1, "label": "sparkle"}])


class WordTimelineTests(unittest.TestCase):
    def test_frame_states_and_cue(self):
        frame = fs.word_timeline_frame(word_plan(), 3.5)
        self.assertTrue(frame["check"]["ok"])
        self.assertEqual(frame["scene"], "s2")
        self.assertEqual(frame["active_word"], 1)
        states = [e["state"] for e in frame["elements"]
                   if e["kind"] == "word"]
        self.assertEqual(states, ["spoken", "active"])
        self.assertIn("cue", [e["id"] for e in frame["elements"]])

    def test_seek_deterministic(self):
        plan = word_plan()
        a = fs.word_timeline_frame(plan, 1.25)
        fs.word_timeline_frame(plan, 3.9)
        self.assertEqual(a, fs.word_timeline_frame(plan, 1.25))
        json.dumps(a)

    def test_validation(self):
        with self.assertRaises(ValueError):  # فجوة بين المشاهد
            fs.word_timeline_plan(
                [{"scene": "a", "say": "x", "start": 0, "end": 1,
                  "words": [{"w": "x", "start": 0, "end": 1}]},
                 {"scene": "b", "say": "y", "start": 2, "end": 3,
                  "words": [{"w": "y", "start": 2, "end": 3}]}])
        with self.assertRaises(ValueError):  # كلمات لا تنطق السطر
            fs.word_timeline_plan(
                [{"scene": "a", "say": "x y", "start": 0, "end": 1,
                  "words": [{"w": "x", "start": 0, "end": 1}]}])

    def test_alignment_check(self):
        plan = word_plan()
        good = [{"w": w["w"], "start": w["start"]}
                for s in plan["scenes"] for w in s["words"]]
        self.assertTrue(fs.check_word_alignment(plan, good)["ok"])
        bad = [dict(r, start=r["start"] + 0.5) for r in good]
        result = fs.check_word_alignment(plan, bad)
        self.assertFalse(result["ok"])
        self.assertAlmostEqual(result["median_error_s"], 0.5)


def wire_plan():
    return fs.wireframe_reveal_plan(
        [{"id": "nav", "kind": "panel", "x": 100, "y": 60, "w": 1720,
          "h": 90, "label": "Nav"},
         {"id": "cta", "kind": "button", "x": 100, "y": 300, "w": 320,
          "h": 80, "label": "Go"},
         {"id": "bar", "kind": "progress", "x": 100, "y": 500,
          "w": 800, "h": 30}],
        draw_seconds=3.0, land_seconds=1.5, hold_seconds=2.0)


class WireframeTests(unittest.TestCase):
    def test_outline_before_glass(self):
        plan = wire_plan()
        early = {e["id"]: e for e in
                 fs.wireframe_reveal_frame(plan, 0.5)["elements"]}
        self.assertGreater(early["nav:outline"]["draw_frac"], 0)
        self.assertLess(early["nav:outline"]["draw_frac"], 1)
        self.assertEqual(early["nav:glass"]["opacity"], 0.0)
        late = {e["id"]: e for e in
                fs.wireframe_reveal_frame(plan, 4.6)["elements"]}
        self.assertTrue(late["nav:glass"]["landed"])

    def test_hold_sweep_and_fill(self):
        frame = fs.wireframe_reveal_frame(wire_plan(), 5.5)
        self.assertEqual(frame["phase"], "hold")
        ids = [e["id"] for e in frame["elements"]]
        self.assertIn("cta:sweep", ids)
        fill = next(e for e in frame["elements"]
                    if e["id"] == "bar:fill")
        self.assertTrue(0 < fill["fill_frac"] < 1)

    def test_seek_deterministic_and_bounds(self):
        plan = wire_plan()
        for t in (0, 1.7, 3.2, 6.5):
            a = fs.wireframe_reveal_frame(plan, t)
            self.assertEqual(a, fs.wireframe_reveal_frame(plan, t))
            self.assertTrue(a["check"]["ok"])

    def test_validation(self):
        with self.assertRaises(ValueError):  # خارج الإطار
            fs.wireframe_reveal_plan(
                [{"id": "x", "x": 1900, "y": 0, "w": 100, "h": 50}])
        with self.assertRaises(ValueError):  # ثبات قصير
            fs.wireframe_reveal_plan(
                [{"id": "x", "x": 0, "y": 0, "w": 10, "h": 10}],
                hold_seconds=0.5)


def wall_plan():
    return fs.evidence_wall_plan(
        [{"text": "بدأت الحكاية هنا", "start": 0, "end": 3,
          "hero": "photo1"},
         {"text": "ثم ظهر العدد", "start": 3, "end": 6,
          "hero": "count"}],
        [{"id": "photo1", "kind": "photo", "x": 0.05, "y": 0.05,
          "w": 0.3, "h": 0.2, "label": "old", "year": 1990},
         {"id": "count", "kind": "counter", "x": 0.6, "y": 0.6,
          "w": 0.3, "h": 0.15, "value": 1200, "year": 2020},
         {"id": "stamp1", "kind": "stamp", "x": 0.65, "y": 0.1,
          "w": 0.2, "h": 0.1, "label": "OK"}],
        strings=[["photo1", "count"]])


class EvidenceWallTests(unittest.TestCase):
    def test_camera_moves_to_hero(self):
        plan = wall_plan()
        first = fs.evidence_wall_frame(plan, 1.5)
        second = fs.evidence_wall_frame(plan, 5.5)
        self.assertEqual(first["hero"], "photo1")
        self.assertEqual(second["hero"], "count")
        self.assertNotEqual(first["camera"], second["camera"])
        self.assertTrue(first["check"]["ok"])
        self.assertTrue(second["check"]["ok"])

    def test_counter_rolls_and_lands(self):
        plan = wall_plan()
        mid = next(e for e in fs.evidence_wall_frame(plan, 3.45)
                   ["elements"] if e["id"] == "count")
        done = next(e for e in fs.evidence_wall_frame(plan, 5.5)
                    ["elements"] if e["id"] == "count")
        self.assertTrue(0 < mid["counter_value"] < 1200)
        self.assertEqual(done["counter_value"], 1200)

    def test_seek_deterministic(self):
        plan = wall_plan()
        a = fs.evidence_wall_frame(plan, 3.4)
        fs.evidence_wall_frame(plan, 0.2)
        self.assertEqual(a, fs.evidence_wall_frame(plan, 3.4))

    def test_chronology_and_validation(self):
        with self.assertRaises(ValueError):  # سنوات تتراجع
            fs.evidence_wall_plan(
                [{"text": "a b", "start": 0, "end": 1, "hero": "n"},
                 {"text": "c d", "start": 1, "end": 2, "hero": "o"}],
                [{"id": "n", "kind": "card", "x": 0, "y": 0, "w": 0.2,
                  "h": 0.2, "year": 2020},
                 {"id": "o", "kind": "card", "x": 0.5, "y": 0.5,
                  "w": 0.2, "h": 0.2, "year": 1990}])
        with self.assertRaises(ValueError):  # بطل غير موجود
            fs.evidence_wall_plan(
                [{"text": "a", "start": 0, "end": 1, "hero": "ghost"}],
                [{"id": "n", "kind": "card", "x": 0, "y": 0, "w": 0.2,
                  "h": 0.2}])


def painting_plan():
    return fs.painting_reveal_plan(
        [{"id": "hill", "points": [[0.1, 0.7], [0.5, 0.45], [0.9, 0.7]]},
         {"id": "sun", "points": [[0.7, 0.15], [0.8, 0.1], [0.85, 0.2]]}],
        washes=[{"id": "sky", "kind": "rect", "x": 0, "y": 0, "w": 1,
                 "h": 0.5, "color": "blue"},
                {"id": "grass", "kind": "rect", "x": 0, "y": 0.6,
                 "w": 1, "h": 0.4, "color": "green"}],
        living=[{"id": "bird", "kind": "sway", "x": 0.3, "y": 0.25,
                 "r": 0.05}],
        lines=[{"text": "صباح جديد", "start": 0, "end": 4}],
        duration_s=8.0)


class PaintingTests(unittest.TestCase):
    def test_top_first_and_partial_stroke(self):
        plan = painting_plan()
        self.assertEqual(plan["strokes"][0]["id"], "sun")  # الأعلى أولًا
        frame = fs.painting_reveal_frame(plan, 0.7)
        sun = next(e for e in frame["elements"] if e["id"] == "sun")
        self.assertTrue(0 < sun["draw_frac"] < 1)
        self.assertGreaterEqual(len(sun["points"]), 2)
        self.assertEqual(frame["phase"], "pencil")

    def test_colour_rises_and_pencil_dissolves(self):
        plan = painting_plan()
        early = fs.painting_reveal_frame(plan, 3.4)   # أول اللون
        late = fs.painting_reveal_frame(plan, 5.9)    # آخر اللون
        self.assertGreater(early["waterline"], late["waterline"])
        op = lambda fr: next(e["opacity"] for e in fr["elements"]
                             if e["id"] == "hill")
        self.assertGreater(op(early), op(late))

    def test_living_moves_and_seek_deterministic(self):
        plan = painting_plan()
        a = fs.painting_reveal_frame(plan, 7.0)
        b = fs.painting_reveal_frame(plan, 7.6)
        bird = lambda fr: next(e for e in fr["elements"]
                               if e["id"] == "bird")
        self.assertNotEqual(bird(a)["x"], bird(b)["x"])
        self.assertEqual(a, fs.painting_reveal_frame(plan, 7.0))
        self.assertTrue(a["check"]["ok"])

    def test_validation(self):
        with self.assertRaises(ValueError):  # نقطة خارج اللوحة
            fs.painting_reveal_plan(
                [{"id": "s", "points": [[0, 0], [1.2, 0.5]]}])
        with self.assertRaises(ValueError):  # مراحل تلتهم الذيل الحي
            fs.painting_reveal_plan(
                [{"id": "s", "points": [[0, 0], [1, 1]]}],
                pencil_frac=0.6, colour_frac=0.5)


def pov_plan():
    return fs.pov_shot_plan(
        [{"text": "أهلًا بك هنا", "start": 0, "end": 3,
          "expression": "smile", "prop": "mug"},
         {"text": "ما هذا الصوت", "start": 3, "end": 6,
          "expression": "shock", "prop": "lantern"}],
        duration_s=6.0)


class PovTests(unittest.TestCase):
    def test_reaction_on_word_and_prop(self):
        plan = pov_plan()
        self.assertEqual(fs.pov_shot_frame(plan, 0.05)["expression"],
                         "neutral")
        frame = fs.pov_shot_frame(plan, 4.0)
        self.assertEqual(frame["expression"], "shock")
        self.assertEqual(frame["prop"], "lantern")
        self.assertTrue(frame["check"]["ok"])

    def test_hands_grip_and_caption(self):
        frame = fs.pov_shot_frame(pov_plan(), 1.5)
        hands = [e for e in frame["elements"] if e["kind"] == "hand"]
        self.assertEqual(len(hands), 2)
        self.assertTrue(all(e["gripping"] == "prop" for e in hands))
        words = [e for e in frame["elements"] if e["kind"] == "word"]
        self.assertEqual(words[0]["state"], "spoken")
        self.assertEqual(words[1]["state"], "active")

    def test_seek_deterministic(self):
        plan = pov_plan()
        a = fs.pov_shot_frame(plan, 2.2)
        fs.pov_shot_frame(plan, 5.0)
        self.assertEqual(a, fs.pov_shot_frame(plan, 2.2))

    def test_safe_area_validation(self):
        with self.assertRaises(ValueError):  # خارج منطقة الأمان
            fs.safe_area_check(
                [{"id": "h", "kind": "head", "x": 0.01, "y": 0.5}], [])
        with self.assertRaises(ValueError):  # يد بعيدة عن غرضها
            fs.safe_area_check(
                [{"id": "hand", "kind": "hand", "x": 0.1, "y": 0.9},
                 {"id": "prop", "kind": "prop", "x": 0.9, "y": 0.9}],
                [("hand", "prop", 0.2)])
        with self.assertRaises(ValueError):  # تعبير مجهول
            fs.pov_shot_plan(
                [{"text": "x", "start": 0, "end": 1,
                  "expression": "meh"}], duration_s=2)


def board_plan():
    return fs.storyboard_core_plan(
        [{"shot_id": "open", "description": "باب يفتح", "duration": 2.0,
          "transition": "crossfade", "poster": True,
          "camera": {"kind": "push-in"}},
         {"shot_id": "mid", "description": "وجه قريب", "duration": 1.04,
          "transition": "wipe-left"},
         {"shot_id": "end", "description": "غروب", "duration": 3.0}],
        title="demo", fps=24)


class StoryboardTests(unittest.TestCase):
    def test_exact_frames(self):
        plan = board_plan()
        self.assertEqual(sum(s["frames"] for s in plan["shots"]),
                         plan["total_frames"])
        self.assertEqual(plan["total_frames"],
                         round(6.04 * 24))
        self.assertEqual(plan["shots"][1]["start_frame"],
                         plan["shots"][0]["end_frame"])

    def test_frame_and_crossfade(self):
        plan = board_plan()
        frame = fs.storyboard_core_frame(plan, 1.8)
        self.assertEqual(frame["shot_id"], "open")
        nxt = next(e for e in frame["elements"]
                   if e["id"] == "next:mid")
        self.assertTrue(0 < nxt["opacity"] < 1)
        self.assertTrue(frame["check"]["ok"])

    def test_wipe_and_seek_deterministic(self):
        plan = board_plan()
        a = fs.storyboard_core_frame(plan, 2.85)
        wipe = next(e for e in a["elements"] if e["id"] == "next:end")
        self.assertTrue(0 < wipe["wipe_frac"] < 1)
        self.assertEqual(a, fs.storyboard_core_frame(plan, 2.85))

    def test_validation(self):
        with self.assertRaises(ValueError):  # انتقال مجهول
            fs.storyboard_core_plan(
                [{"shot_id": "a", "description": "x", "duration": 1,
                  "transition": "spin"}])
        with self.assertRaises(ValueError):  # معرف مكرر
            fs.storyboard_core_plan(
                [{"shot_id": "a", "description": "x", "duration": 1},
                 {"shot_id": "a", "description": "y", "duration": 1}])


class RegistryTests(unittest.TestCase):
    def test_handlers_and_info_cover_six(self):
        expected = {"edit.word_timeline", "visual.wireframe_reveal",
                    "visual.evidence_wall", "visual.painting_reveal",
                    "direct.pov_shot", "direct.storyboard_core"}
        self.assertEqual(set(fs.HANDLERS), expected)
        self.assertEqual(set(fs.INFO), expected)
        out = fs.HANDLERS["direct.storyboard_core"](
            {"shots": [{"shot_id": "a", "description": "x",
                        "duration": 2}], "t": 1.0})
        self.assertTrue(out["frame"]["check"]["ok"])
        json.dumps(out)


if __name__ == "__main__":
    unittest.main()
