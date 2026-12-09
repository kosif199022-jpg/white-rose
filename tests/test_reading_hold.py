import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose import produce, reading_hold
from white_rose.production_storyboard import compile_storyboard


def write(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


class ReadingHoldTest(unittest.TestCase):
    def test_bounds(self):
        self.assertEqual(reading_hold.frame_count(16, 32, 16), 16)
        for value in [True, -1, 2.5, 32]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                reading_hold.frame_count(value, 32, 16)

    def test_storyboard_binding_preserves_hold(self):
        plan = {"version": 1, "aspect": "9:16", "duration_seconds": 2,
                "scenes": [{"id": "intro", "start": 0, "end": 2}]}
        shots, _ = compile_storyboard(plan, {
            "intro": {"kind": "clip", "source": "art.mp4", "reading_hold_frames": 16},
        }, 16, 72, 128)
        self.assertEqual(shots[0]["frames"], 32)
        self.assertEqual(shots[0]["reading_hold_frames"], 16)

    def test_pulse_rejected_before_media_work(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write(root / "project.json", {
                "mode": "pro", "fps": 16, "audio_pulse": {},
                "shots": [{"kind": "clip", "source": "missing.mp4", "frames": 32,
                           "reading_hold_frames": 16}],
            })
            with self.assertRaisesRegex(ValueError, "reading hold cannot"):
                produce.produce(root / "project.json", root / "out.mp4")

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),
                         "FFmpeg required")
    def test_generated_visual_finishes_before_pause_and_cues_stay(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            Image.new("RGB", (72, 128), (20, 70, 160)).save(root / "blue.png")
            write(root / "project.json", {
                "mode": "pro", "fps": 16, "width": 72, "height": 128,
                "words": [{"text": "مهلة للقراءة", "start_ms": 1000, "end_ms": 2000}],
                "shots": [{"kind": "reveal", "source": "blue.png", "frames": 32,
                           "reading_hold_frames": 16}],
            })
            out = root / "out.mp4"
            result = produce.produce(root / "project.json", out)
            self.assertEqual(result["frames"], 32)
            self.assertEqual(result["cut_ranges"], [
                {"start_frame": 0, "end_frame_exclusive": 32}])
            hold = result["reading_holds"][0]
            self.assertTrue(hold["meets_one_second_reading_pause"])
            self.assertEqual(hold["source_anchor_frame"], 15)
            self.assertEqual(hold["start_frame"], 16)
            self.assertEqual(hold["end_frame_exclusive"], 32)
            self.assertIn("00:00:01,000 --> 00:00:02,000",
                          out.with_suffix(".srt").read_text())
            raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(out),
                                           "-map", "0:v", "-pix_fmt", "rgb24",
                                           "-f", "rawvideo", "-threads", "1", "-"])
            size = 72 * 128 * 3
            self.assertEqual(len(raw), 32 * size)
            frames = [raw[i:i + size] for i in range(0, len(raw), size)]
            def distance(a, b):
                return sum(abs(x - y) for x, y in zip(a, b)) / size
            self.assertGreater(distance(frames[0], frames[15]), 50)
            self.assertLess(max(distance(frames[15], f) for f in frames[16:]), 1.0)
