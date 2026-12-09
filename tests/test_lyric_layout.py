"""اختبارات تخطيط الكلمات الغنائية (white_rose.lyric_layout)."""
import unittest

from white_rose import lyric_layout as ll


def words(texts, start=0.0, step=0.5, dur=0.45):
    out = []
    t = start
    for w in texts:
        out.append({"w": w, "start": round(t, 3), "end": round(t + dur, 3)})
        t += step
    return out


class JustifyTests(unittest.TestCase):
    def test_line_justified_to_target(self):
        plan = ll.justify_line("يا نور الصباح", 600, 64)
        self.assertTrue(plan["justified"])
        self.assertGreaterEqual(plan["width_px"], 600)
        self.assertEqual(plan["kashida_count"], 11)
        self.assertEqual(plan["text"].replace(ll.TATWEEL, ""),
                         "يا نور الصباح")
        self.assertTrue(ll.justify_check(plan)["ok"])

    def test_stretch_spread_evenly(self):
        plan = ll.justify_line("يا نور الصباح", 600, 64)
        runs = [c for row in plan["slot_counts"] for c in row if c > 0]
        mean_run = sum(runs) / len(runs)
        self.assertLessEqual(max(runs),
                             (1.0 + ll.KASHIDA_CONTRAST) * mean_run)
        self.assertLessEqual(max(runs), ll.KASHIDA_MAX_PER_JOIN)

    def test_line_already_wide_stays_intact(self):
        plan = ll.justify_line("يا نور الصباح", 400, 64)
        self.assertFalse(plan["justified"])
        self.assertEqual(plan["reason"], "already wide enough")
        self.assertEqual(plan["kashida_count"], 0)
        self.assertEqual(plan["text"], "يا نور الصباح")
        self.assertTrue(ll.justify_check(plan)["ok"])

    def test_line_without_slots_stays_intact(self):
        plan = ll.justify_line("أراد", 600, 64)
        self.assertFalse(plan["justified"])
        self.assertEqual(plan["reason"], "no kashida slots")
        self.assertEqual(plan["text"], "أراد")
        self.assertTrue(ll.justify_check(plan)["ok"])

    def test_existing_tatweel_stripped_first(self):
        plan = ll.justify_line("يا نو\u0640ر الصباح", 600, 64)
        self.assertEqual(plan["line"], "يا نور الصباح")
        self.assertEqual(plan["kashida_count"], 11)


class ArcRingTests(unittest.TestCase):
    def test_arc_spreads_letters(self):
        plan = ll.arc_plan("يا نور الصباح", 200, 64)
        self.assertEqual(len(plan["glyphs"]), 13)
        angles = [g["angle_rad"] for g in plan["glyphs"]]
        self.assertTrue(all(b > a for a, b in zip(angles, angles[1:])))
        for g in plan["glyphs"]:
            want = g["angle_rad"] * 180.0 / 3.141592653589793 + 90.0
            self.assertAlmostEqual(g["rotation_deg"], want, places=2)
            self.assertLessEqual(g["chord_sagitta_px"],
                                 ll.ARC_CHORD_TOLERANCE_PX)
        self.assertTrue(ll.arc_check(plan)["ok"])

    def test_ring_covers_full_circle(self):
        plan = ll.ring_plan("النور", 64)
        self.assertEqual(plan["repeat_count"], 3)
        self.assertAlmostEqual(plan["gap_px"], 0.45 * 64)
        self.assertGreaterEqual(plan["final_radius_px"], 1.7 * 64)
        for ring in plan["rings"]:
            self.assertGreaterEqual(ring["repetitions"], 1)
        self.assertTrue(ll.arc_check(plan)["ok"])


class KaraokeGapTests(unittest.TestCase):
    def test_each_word_timed(self):
        ws = [{"w": "يا", "start": 0.0, "end": 0.4},
              {"w": "نور", "start": 0.45, "end": 0.9},
              {"w": "الصباح", "start": 0.95, "end": 1.6}]
        plan = ll.karaoke_plan(ws)
        self.assertEqual(plan["word_count"], 3)
        self.assertEqual(plan["words"][0]["start_ms"], 0)
        self.assertEqual(plan["words"][0]["end_ms"], 400)
        self.assertEqual(plan["words"][2]["end_ms"], 1600)
        self.assertEqual(plan["words"][1]["key"], "نور@450")
        self.assertTrue(ll.karaoke_check(plan)["ok"])

    def test_long_gap_is_silence_not_a_word(self):
        ws = [{"w": "يا", "start": 0.0, "end": 0.4},
              {"w": "نور", "start": 0.45, "end": 0.9},
              {"w": "الصباح", "start": 0.95, "end": 1.6},
              {"w": "غنّي", "start": 1.65, "end": 2.2},
              {"w": "للفجر", "start": 3.5, "end": 4.1},
              {"w": "الجديد", "start": 4.15, "end": 4.9}]
        plan = ll.karaoke_plan(ws)
        self.assertEqual(plan["word_count"], 6)
        self.assertEqual(len(plan["silences"]), 1)
        self.assertEqual(plan["silences"][0]["gap_s"], 1.3)
        self.assertEqual(plan["silences"][0]["kind"], "silence")
        self.assertEqual(plan["page_count"], 2)
        self.assertEqual(plan["pages"][0],
                         ["يا@0", "نور@450", "الصباح@950", "غنّي@1650"])
        self.assertEqual(plan["pages"][1], ["للفجر@3500", "الجديد@4150"])
        export = ll.ass_export(plan)
        self.assertEqual(export["dialogue_count"], 2)
        self.assertEqual(export["word_count"], 6)
        self.assertLessEqual(export["max_drift_ms"], ll.ASS_MAX_DRIFT_MS)
        self.assertEqual(export["ass_text"].count("{\\k"), 6)

    def test_page_breaks_at_four_words(self):
        plan = ll.karaoke_plan(words(["أ", "ب", "ج", "د", "هـ"]))
        self.assertEqual(plan["page_count"], 2)
        self.assertEqual(len(plan["pages"][0]), 4)

    def test_even_split_is_error(self):
        ws = words(["يا", "نور", "الصباح"], dur=0.5)
        plan = ll.karaoke_plan(ws)
        check = ll.karaoke_check(plan)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "even-split"
                            for f in check["findings"]))

    def test_overlap_and_zero_duration_rejected(self):
        with self.assertRaises(ValueError):
            ll.karaoke_plan([{"w": "يا", "start": 0.0, "end": 0.5},
                             {"w": "نور", "start": 0.4, "end": 0.9}])
        with self.assertRaises(ValueError):
            ll.karaoke_plan([{"w": "يا", "start": 0.5, "end": 0.5}])


class WordPassTests(unittest.TestCase):
    def test_active_word_and_silence(self):
        ws = [{"w": "يا", "start": 0.0, "end": 0.4},
              {"w": "نور", "start": 0.45, "end": 0.9},
              {"w": "الصباح", "start": 2.2, "end": 2.9}]
        at_word = ll.word_pass(ws, 0.6)
        self.assertEqual(at_word["active"], 1)
        self.assertFalse(at_word["silence"])
        self.assertEqual(at_word["words"][0]["state"], "done")
        self.assertEqual(at_word["words"][1]["state"], "active")
        self.assertEqual(at_word["words"][2]["state"], "upcoming")
        self.assertEqual(at_word["words"][2]["opacity"], 0.0)
        in_gap = ll.word_pass(ws, 1.5)
        self.assertIsNone(in_gap["active"])
        self.assertTrue(in_gap["silence"])
        self.assertEqual(in_gap["words"][1]["state"], "done")

    def test_word_fades_in(self):
        ws = [{"w": "يا", "start": 1.0, "end": 1.5}]
        early = ll.word_pass(ws, 1.0)
        self.assertAlmostEqual(early["words"][0]["opacity"],
                               ll.WORD_FADE_FROM)
        late = ll.word_pass(ws, 1.3)
        self.assertEqual(late["words"][0]["opacity"], 1.0)


class FullPlanTests(unittest.TestCase):
    def test_full_plan_and_handler(self):
        ws = [{"w": "يا", "start": 0.0, "end": 0.4},
              {"w": "نور", "start": 0.45, "end": 0.9},
              {"w": "الصباح", "start": 0.95, "end": 1.6},
              {"w": "غنّي", "start": 1.65, "end": 2.2},
              {"w": "للفجر", "start": 3.5, "end": 4.1},
              {"w": "الجديد", "start": 4.15, "end": 4.9}]
        plan = ll.lyric_layout_plan(ws, width_px=1400, font_px=64,
                                    shape="arc",
                                    shape_params={"radius_px": 300})
        self.assertEqual(plan["kind"], "lyric_layout")
        self.assertTrue(plan["justify"]["justified"])
        self.assertEqual(plan["shape_plan"]["kind"], "arc")
        self.assertEqual(plan["karaoke"]["word_count"], 6)
        self.assertEqual(plan["duration_s"], 4.9)
        report = ll.lyric_layout_report(plan)
        self.assertTrue(report["ok"])
        self.assertEqual(report["capability"], "text.lyric_layout")
        self.assertEqual(report["silences"], 1)

    def test_handler_contract(self):
        self.assertIn("text.lyric_layout", ll.HANDLERS)
        self.assertIn("text.lyric_layout", ll.INFO)
        payload = {"words": [{"w": "يا", "start": 0.0, "end": 0.4},
                             {"w": "نور", "start": 0.45, "end": 0.95}],
                   "width_px": 600}
        result = ll.HANDLERS["text.lyric_layout"](payload)
        self.assertEqual(result["capability"], "text.lyric_layout")
        self.assertTrue(result["ok"])
        with self.assertRaises(ValueError):
            ll.HANDLERS["text.lyric_layout"]({"width_px": 600})

    def test_bad_shape_rejected(self):
        with self.assertRaises(ValueError):
            ll.lyric_layout_plan(words(["يا", "نور"]), shape="spiral")


if __name__ == "__main__":
    unittest.main()
