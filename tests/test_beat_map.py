"""اختبارات خريطة الإيقاع (white_rose.beat_map)."""
import os
import tempfile
import unittest

from white_rose import beat_map as bm


def click_wav(bpm=120.0, seconds=8.0, first_beat=0.5):
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp.close()
    truth = bm.write_click_wav(tmp.name, bpm=bpm, seconds=seconds,
                               first_beat=first_beat)
    return tmp.name, truth


def silence_wav(seconds=4.0, sr=16000):
    import wave
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp.close()
    with wave.open(tmp.name, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(sr)
        out.writeframes(b"\x00\x00" * int(seconds * sr))
    return tmp.name


class BpmTests(unittest.TestCase):
    def test_bpm_120(self):
        path, _ = click_wav(120.0)
        try:
            result = bm.analyze_audio(path)
            self.assertAlmostEqual(result["tempo_bpm"], 120.0, delta=2.0)
            self.assertAlmostEqual(result["period_s"], 0.5, delta=0.02)
        finally:
            os.unlink(path)

    def test_bpm_90(self):
        path, _ = click_wav(90.0)
        try:
            result = bm.analyze_audio(path)
            self.assertAlmostEqual(result["tempo_bpm"], 90.0, delta=2.0)
        finally:
            os.unlink(path)

    def test_bpm_180(self):
        path, _ = click_wav(180.0)
        try:
            result = bm.analyze_audio(path)
            self.assertAlmostEqual(result["tempo_bpm"], 180.0, delta=3.0)
        finally:
            os.unlink(path)

    def test_bpm_hint_pins_grid(self):
        path, _ = click_wav(120.0)
        try:
            result = bm.analyze_audio(path, bpm=120.0)
            self.assertEqual(result["tempo_bpm"], 120.0)
            self.assertGreater(len(result["beats"]), 10)
        finally:
            os.unlink(path)


class BeatGridTests(unittest.TestCase):
    def test_beats_match_clicks(self):
        path, truth = click_wav(120.0)
        try:
            result = bm.analyze_audio(path)
            self.assertEqual(len(result["beats"]), len(truth))
            for beat, true_t in zip(result["beats"], truth):
                self.assertAlmostEqual(beat, true_t, delta=0.05)
        finally:
            os.unlink(path)

    def test_grid_is_regular(self):
        path, _ = click_wav(120.0)
        try:
            result = bm.analyze_audio(path)
            beats = result["beats"]
            gaps = [beats[i + 1] - beats[i] for i in range(len(beats) - 1)]
            for gap in gaps:
                self.assertAlmostEqual(gap, 0.5, delta=0.05)
        finally:
            os.unlink(path)

    def test_first_beat_anchors_on_first_onset(self):
        path, _ = click_wav(120.0, first_beat=0.5)
        try:
            result = bm.analyze_audio(path)
            self.assertAlmostEqual(result["beats"][0], 0.5, delta=0.05)
            self.assertAlmostEqual(result["onsets"][0], 0.5, delta=0.05)
        finally:
            os.unlink(path)

    def test_bars_every_four_beats(self):
        path, _ = click_wav(120.0)
        try:
            result = bm.analyze_audio(path)
            self.assertEqual(result["bars"],
                             list(range(0, len(result["beats"]), 4)))
        finally:
            os.unlink(path)


class SilenceTests(unittest.TestCase):
    def test_silence_has_no_beats(self):
        path = silence_wav()
        try:
            result = bm.analyze_audio(path)
            self.assertEqual(result["beats"], [])
            self.assertEqual(result["onsets"], [])
            self.assertEqual(result["tempo_bpm"], 120.0)
        finally:
            os.unlink(path)

    def test_silence_plan_fails_check(self):
        path = silence_wav()
        try:
            plan = bm.beat_plan(path, scenes=["مشهد"])
            check = bm.beat_check(plan)
            self.assertFalse(check["ok"])
            self.assertTrue(any(f["code"] == "no-beats"
                                for f in check["findings"]))
            self.assertTrue(any(f["code"] == "scene-no-beats"
                                for f in check["findings"]))
        finally:
            os.unlink(path)


class TimingMapTests(unittest.TestCase):
    def test_scenes_share_beats_in_order(self):
        path, _ = click_wav(120.0)
        try:
            plan = bm.beat_plan(path, scenes=["الافتتاح", "الذروة"])
            scenes = plan["scenes"]
            self.assertEqual(len(scenes), 2)
            self.assertEqual(scenes[0]["n_beats"], 8)
            self.assertEqual(scenes[1]["n_beats"], 7)
            self.assertAlmostEqual(scenes[0]["start_beat"], 0.5, delta=0.05)
            self.assertLess(scenes[0]["end_beat"],
                            scenes[1]["start_beat"])
            self.assertAlmostEqual(scenes[0]["end_beat"],
                                   scenes[1]["start_beat"] - 0.5, delta=0.05)
        finally:
            os.unlink(path)

    def test_timing_map_covers_every_beat(self):
        path, _ = click_wav(120.0)
        try:
            plan = bm.beat_plan(path, scenes=["أ", "ب"])
            self.assertEqual(len(plan["timing_map"]), len(plan["beats"]))
            for row, beat in zip(plan["timing_map"], plan["beats"]):
                self.assertEqual(row["time"], beat)
                self.assertIn(row["scene"], ("أ", "ب"))
        finally:
            os.unlink(path)

    def test_words_land_on_beats(self):
        path, truth = click_wav(120.0)
        try:
            words = [{"w": "سلام", "start": truth[0], "end": truth[0] + 0.4},
                     {"w": "عليكم", "start": truth[2], "end": truth[2] + 0.4}]
            plan = bm.beat_plan(path, words=words)
            self.assertEqual(plan["words"][0]["beat"], 0)
            self.assertEqual(plan["words"][1]["beat"], 2)
            self.assertAlmostEqual(plan["words"][0]["off_beat_s"], 0.0,
                                   delta=0.05)
            check = bm.beat_check(plan)
            self.assertTrue(check["ok"])
        finally:
            os.unlink(path)

    def test_word_off_beat_is_warning(self):
        path, truth = click_wav(120.0)
        try:
            words = [{"w": "سلام", "start": truth[0] + 0.2,
                      "end": truth[0] + 0.6}]
            plan = bm.beat_plan(path, words=words)
            check = bm.beat_check(plan)
            self.assertTrue(check["ok"])
            self.assertTrue(any(f["code"] == "word-off-beat"
                                for f in check["findings"]))
        finally:
            os.unlink(path)

    def test_more_scenes_than_beats_is_error(self):
        path, _ = click_wav(120.0, seconds=2.0)
        try:
            plan = bm.beat_plan(path, scenes=["أ", "ب", "ج", "د", "هـ"])
            check = bm.beat_check(plan)
            self.assertFalse(check["ok"])
            self.assertTrue(any(f["code"] == "scene-no-beats"
                                for f in check["findings"]))
        finally:
            os.unlink(path)


class ValidationTests(unittest.TestCase):
    def test_missing_audio_rejected(self):
        with self.assertRaises(ValueError):
            bm.beat_plan("")

    def test_bad_bpm_rejected(self):
        path, _ = click_wav(120.0)
        try:
            with self.assertRaises(ValueError):
                bm.beat_plan(path, bpm=0)
        finally:
            os.unlink(path)

    def test_out_of_order_words_rejected(self):
        path, _ = click_wav(120.0)
        try:
            with self.assertRaises(ValueError):
                bm.beat_plan(path, words=[
                    {"w": "أ", "start": 1.0, "end": 1.5},
                    {"w": "ب", "start": 1.2, "end": 1.7}])
        finally:
            os.unlink(path)

    def test_undecodable_audio_rejected(self):
        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        tmp.write(b"not audio at all")
        tmp.close()
        try:
            with self.assertRaises(ValueError):
                bm.analyze_audio(tmp.name)
        finally:
            os.unlink(tmp.name)


class HandlerTests(unittest.TestCase):
    def test_handler_runs_and_reports(self):
        path, truth = click_wav(120.0)
        try:
            result = bm.HANDLERS["audio.beat_map"]({
                "audio": path, "scenes": ["الافتتاح", "الذروة"],
                "words": [{"w": "سلام", "start": truth[0],
                           "end": truth[0] + 0.4}]})
            self.assertEqual(result["capability"], "audio.beat_map")
            self.assertTrue(result["ok"])
            self.assertAlmostEqual(result["tempo_bpm"], 120.0, delta=2.0)
            self.assertIn("120", result["text"])
        finally:
            os.unlink(path)

    def test_handler_needs_audio(self):
        with self.assertRaises(ValueError):
            bm.HANDLERS["audio.beat_map"]({})

    def test_info_contract(self):
        self.assertIn("audio.beat_map", bm.INFO)
        purpose, inputs = bm.INFO["audio.beat_map"]
        self.assertIn("BPM", purpose)
        self.assertIn("audio", inputs)


if __name__ == "__main__":
    unittest.main()
