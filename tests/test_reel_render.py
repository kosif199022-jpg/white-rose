"""اختبارات رندر الريل الفعلي (white_rose.reel_render)."""
import json
import os
import tempfile
import unittest
import wave
from pathlib import Path

from white_rose import reel_assemble as ra
from white_rose import reel_render as rr

DEMO_PAYLOAD = {
    "shots": [
        {"id": "s1", "duration": 0.8,
         "description": "فجر هادئ"},
        {"id": "s2", "duration": 0.8,
         "description": "غروب دافئ"},
    ],
    "audio": {"path": "audio/demo-synthetic.wav", "duration": 2.0},
    "text_lines": [
        {"text": "صباح الورد", "start": 0.2, "end": 1.4},
        {"text": "الطمأنينة", "start": 1.0, "end": 1.9},
    ],
    "backgrounds": {"s1": "فجر وردي", "s2": "غروب دافئ"},
    "outro": {"duration": 0.4, "text": "تابعونا"},
}

SMALL = {"width": 160, "height": 284, "fps": 5}


def _sine_wav(tmp, name="audio.wav", duration=2.0, freq=440.0):
    path = os.path.join(tmp, name)
    return rr.make_sine_wav(path, duration_s=duration, freq=freq,
                            sample_rate=8000)


class PlanTests(unittest.TestCase):
    def test_plan_from_payload(self):
        plan = rr.reel_render_plan(DEMO_PAYLOAD, **SMALL)
        self.assertEqual(plan["kind"], rr.REEL_RENDER_KIND)
        self.assertEqual(plan["capability"], "render.reel_render")
        self.assertEqual(plan["shot_count"], 3)
        self.assertEqual(plan["segment_count"], 3)
        self.assertEqual(plan["text_line_count"], 2)
        self.assertEqual(plan["total_frames"], 10)
        self.assertEqual(plan["duration_s"], 2.0)
        self.assertEqual(plan["film_plan"]["shots"][0]["frames"], 4)
        self.assertEqual(plan["film_plan"]["shots"][2]["frames"], 2)
        self.assertEqual(plan["film_plan"]["shots"][2]["label"],
                         "outro")

    def test_plan_from_built_reel_plan(self):
        built = ra.reel_assemble_plan(DEMO_PAYLOAD)
        plan = rr.reel_render_plan(built, **SMALL)
        self.assertEqual(plan["total_frames"], 10)
        self.assertEqual(plan["duration_s"], 2.0)
        self.assertEqual(plan["reel_plan"], built)

    def test_plan_empty_shots_error(self):
        bad = json.loads(json.dumps(DEMO_PAYLOAD))
        bad["shots"] = []
        with self.assertRaises(ValueError) as ctx:
            rr.reel_render_plan(bad, **SMALL)
        self.assertIn("non-empty", str(ctx.exception))

    def test_plan_empty_segments_error(self):
        plan = {"kind": ra.REEL_ASSEMBLE_KIND, "segments": [],
                "audio": {"path": "a.wav", "duration": 1.0},
                "shot_ids": [], "text_lines": []}
        with self.assertRaises(ValueError) as ctx:
            rr.reel_render_plan(plan, **SMALL)
        self.assertIn("empty reel", str(ctx.exception))

    def test_plan_invalid_input_error(self):
        with self.assertRaises(ValueError):
            rr.reel_render_plan("not a plan", **SMALL)
        with self.assertRaises(ValueError):
            rr.reel_render_plan({"shots": []}, **SMALL)

    def test_plan_shots_audio_mismatch_error(self):
        bad = json.loads(json.dumps(DEMO_PAYLOAD))
        bad["audio"]["duration"] = 3.0
        with self.assertRaises(ValueError):
            rr.reel_render_plan(bad, **SMALL)

    def test_background_color_deterministic(self):
        first = rr._background_color("فجر وردي", 0)
        second = rr._background_color("فجر وردي", 0)
        other = rr._background_color("غروب دافئ", 1)
        self.assertEqual(first, second)
        self.assertNotEqual(first, other)
        self.assertRegex(first, r"^#[0-9a-f]{6}$")

    def test_background_hex_passthrough(self):
        payload = json.loads(json.dumps(DEMO_PAYLOAD))
        payload["backgrounds"] = {"s1": "#ff0000", "s2": "#00ff00"}
        plan = rr.reel_render_plan(payload, **SMALL)
        self.assertEqual(plan["film_plan"]["shots"][0]["background"],
                         "#ff0000")
        self.assertEqual(plan["film_plan"]["shots"][1]["background"],
                         "#00ff00")

    def test_text_line_split_across_shots(self):
        plan = rr.reel_render_plan(DEMO_PAYLOAD, **SMALL)
        shots = plan["film_plan"]["shots"]
        # "صباح الورد" 0.2–1.4 spans s1 (0–0.8) and s2 (0.8–1.6)
        first = [e for e in shots[0]["elements"]
                 if e["type"] == "text" and e["text"] == "صباح الورد"]
        second = [e for e in shots[1]["elements"]
                  if e["type"] == "text" and e["text"] == "صباح الورد"]
        self.assertEqual(len(first), 1)
        self.assertEqual((first[0]["start"], first[0]["end"]),
                         (0.2, 0.8))
        self.assertEqual(len(second), 1)
        self.assertEqual((second[0]["start"], second[0]["end"]),
                         (0.0, 0.6))
        # "الطمأنينة" 1.0–1.9 lives in s2 (clipped to 0.2–0.8)
        # and in the outro (clipped to 0.0–0.3)
        third = [e for e in shots[1]["elements"]
                 if e["type"] == "text" and e["text"] == "الطمأنينة"]
        self.assertEqual(len(third), 1)
        self.assertEqual((third[0]["start"], third[0]["end"]),
                         (0.2, 0.8))
        outro = [e for e in shots[2]["elements"]
                 if e["type"] == "text" and e["text"] == "الطمأنينة"]
        self.assertEqual(len(outro), 1)
        self.assertEqual((outro[0]["start"], outro[0]["end"]),
                         (0.0, 0.3))
        self.assertEqual([e for e in shots[0]["elements"]
                          if e["type"] == "text"
                          and e["text"] == "الطمأنينة"], [])

    def test_plan_dimensions_validated(self):
        with self.assertRaises(ValueError):
            rr.reel_render_plan(DEMO_PAYLOAD, width=161, height=284,
                                fps=5)
        with self.assertRaises(ValueError):
            rr.reel_render_plan(DEMO_PAYLOAD, width=160, height=284,
                                fps=0)


class CheckTests(unittest.TestCase):
    def test_check_ok(self):
        plan = rr.reel_render_plan(DEMO_PAYLOAD, **SMALL)
        check = rr.reel_render_check(plan)
        self.assertTrue(check["ok"])
        self.assertEqual(check["errors"], 0)

    def test_check_missing_plan_audio_warns(self):
        plan = rr.reel_render_plan(DEMO_PAYLOAD, **SMALL)
        check = rr.reel_render_check(plan)
        self.assertTrue(check["ok"])
        self.assertTrue(any(f["code"] == "audio-file-missing"
                            for f in check["findings"]))

    def test_check_arabic_without_font_is_error(self):
        plan = rr.reel_render_plan(DEMO_PAYLOAD, **SMALL)
        altered = dict(plan)
        altered["film_plan"] = dict(plan["film_plan"],
                                    arabic_font=None)
        check = rr.reel_render_check(altered)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "film-arabic-font-missing"
                            for f in check["findings"]))

    def test_report_text(self):
        plan = rr.reel_render_plan(DEMO_PAYLOAD, **SMALL)
        report = rr.reel_render_report(plan)
        self.assertEqual(report["capability"], "render.reel_render")
        self.assertTrue(report["ok"])
        self.assertIn("10 إطار", report["text"])


class SineWavTests(unittest.TestCase):
    def test_make_sine_wav_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = _sine_wav(tmp, "a.wav")
            second = _sine_wav(tmp, "b.wav")
            self.assertEqual(first["sha256"], second["sha256"])
            self.assertEqual(first["duration_s"], 2.0)
            self.assertEqual(first["sample_rate"], 8000)
            self.assertEqual(first["sample_count"], 16000)
            with wave.open(first["path"], "rb") as wav:
                self.assertEqual(wav.getnchannels(), 1)
                self.assertEqual(wav.getsampwidth(), 2)
                self.assertEqual(wav.getframerate(), 8000)
                self.assertEqual(wav.getnframes(), 16000)

    def test_make_sine_wav_rejects_bad_args(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                rr.make_sine_wav(os.path.join(tmp, "x.wav"),
                                 duration_s=0)
            with self.assertRaises(ValueError):
                rr.make_sine_wav(os.path.join(tmp, "x.wav"), freq=0)
            with self.assertRaises(ValueError):
                rr.make_sine_wav(os.path.join(tmp, "x.wav"),
                                 amplitude=0)


class RenderTests(unittest.TestCase):
    def test_render_silent(self):
        plan = rr.reel_render_plan(DEMO_PAYLOAD, **SMALL)
        with tempfile.TemporaryDirectory() as tmp:
            mp4 = os.path.join(tmp, "reel.mp4")
            result = rr.render_reel(plan, mp4, **SMALL)
            self.assertTrue(os.path.isfile(mp4))
            self.assertEqual(result["frames"]["frame_count"], 10)
            self.assertIsNone(result["audio"])
            probe = result["probe"]
            self.assertEqual(probe["video"]["codec"], "h264")
            self.assertEqual((probe["video"]["width"],
                              probe["video"]["height"]), (160, 284))
            self.assertAlmostEqual(probe["video"]["fps"], 5.0)
            self.assertEqual(probe["video"]["frames"], 10)
            self.assertIsNone(probe["audio"])
            self.assertEqual(len(result["render_data_sha256"]), 64)

    def test_render_with_audio_stream_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            wav = _sine_wav(tmp)
            source = rr.audio_info(wav["path"])
            self.assertEqual(source["codec"], "pcm_s16le")
            self.assertEqual(source["sample_rate"], 8000)
            plan = rr.reel_render_plan(DEMO_PAYLOAD, **SMALL)
            mp4 = os.path.join(tmp, "reel.mp4")
            result = rr.render_reel(plan, mp4, audio_path=wav["path"],
                                    **SMALL)
            probe = result["probe"]
            self.assertIsNotNone(probe["audio"])
            # codec in the output matches the source codec exactly
            self.assertEqual(probe["audio"]["codec"],
                             source["codec"])
            self.assertEqual(probe["audio"]["sample_rate"], 8000)
            self.assertEqual(probe["audio"]["channels"], 1)
            self.assertAlmostEqual(probe["audio"]["duration_s"], 2.0,
                                   delta=0.06)
            audio = result["audio"]
            self.assertTrue(audio["copied"])
            self.assertTrue(audio["payload_match"])
            self.assertEqual(audio["output_payload_sha256"],
                             audio["payload_sha256"])
            self.assertEqual(audio["payload_sha256"],
                             rr.audio_payload_sha256(wav["path"]))

    def test_render_uses_plan_audio_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            wav = _sine_wav(tmp)
            payload = json.loads(json.dumps(DEMO_PAYLOAD))
            payload["audio"]["path"] = wav["path"]
            plan = rr.reel_render_plan(payload, **SMALL)
            mp4 = os.path.join(tmp, "reel.mp4")
            result = rr.render_reel(plan, mp4, **SMALL)
            self.assertIsNotNone(result["probe"]["audio"])
            self.assertTrue(result["audio"]["payload_match"])

    def test_render_deterministic(self):
        plan = rr.reel_render_plan(DEMO_PAYLOAD, **SMALL)
        with tempfile.TemporaryDirectory() as tmp:
            first = rr.render_reel(plan, os.path.join(tmp, "a.mp4"),
                                   **SMALL)
            second = rr.render_reel(plan, os.path.join(tmp, "b.mp4"),
                                    **SMALL)
            self.assertEqual(first["render_data_sha256"],
                             second["render_data_sha256"])
            self.assertEqual(first["frames"]["frame_sha256"],
                             second["frames"]["frame_sha256"])

    def test_probe_matches_output(self):
        plan = rr.reel_render_plan(DEMO_PAYLOAD, **SMALL)
        with tempfile.TemporaryDirectory() as tmp:
            mp4 = os.path.join(tmp, "reel.mp4")
            result = rr.render_reel(plan, mp4, **SMALL)
            probe = rr.probe_reel_mp4(mp4)
            self.assertEqual(probe, result["probe"])
            self.assertAlmostEqual(probe["duration_s"], 2.0, delta=0.1)
            self.assertEqual(probe["stream_count"], 1)

    def test_render_audio_duration_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            wav = _sine_wav(tmp, duration=1.0)
            plan = rr.reel_render_plan(DEMO_PAYLOAD, **SMALL)
            with self.assertRaises(ValueError) as ctx:
                rr.render_reel(plan, os.path.join(tmp, "reel.mp4"),
                               audio_path=wav["path"], **SMALL)
            self.assertIn("audio lasts", str(ctx.exception))

    def test_render_missing_audio_file(self):
        plan = rr.reel_render_plan(DEMO_PAYLOAD, **SMALL)
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError) as ctx:
                rr.render_reel(plan, os.path.join(tmp, "reel.mp4"),
                               audio_path=os.path.join(tmp, "no.wav"),
                               **SMALL)
            self.assertIn("audio file not found", str(ctx.exception))

    def test_render_output_must_be_new(self):
        plan = rr.reel_render_plan(DEMO_PAYLOAD, **SMALL)
        with tempfile.TemporaryDirectory() as tmp:
            mp4 = os.path.join(tmp, "reel.mp4")
            Path(mp4).write_bytes(b"existing")
            with self.assertRaises(ValueError):
                rr.render_reel(plan, mp4, **SMALL)

    def test_handler(self):
        self.assertIn("render.reel_render", rr.HANDLERS)
        self.assertIn("render.reel_render", rr.INFO)
        with tempfile.TemporaryDirectory() as tmp:
            result = rr.HANDLERS["render.reel_render"](
                {"plan": DEMO_PAYLOAD,
                 "out_mp4": os.path.join(tmp, "reel.mp4"),
                 "width": 160, "height": 284, "fps": 5})
            self.assertEqual(result["probe"]["video"]["frames"], 10)
        with self.assertRaises(ValueError):
            rr.HANDLERS["render.reel_render"]({"plan": DEMO_PAYLOAD})


if __name__ == "__main__":
    unittest.main()
