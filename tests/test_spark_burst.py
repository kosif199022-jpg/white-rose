import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose import spark_burst
from white_rose.produce import produce


SPEC = {"x": 48, "y": 45, "frame": 4, "duration": 16, "count": 22,
        "seed": 302, "spread": 30, "color": "#6ccaff"}


class SparkBurstTest(unittest.TestCase):
    def test_replay_is_frame_addressable_and_additive(self):
        before = bytes([23, 28, 35]) * (96 * 96)
        specs = [spark_burst.prepare(SPEC, 96, 96, 24),
                 spark_burst.prepare(SPEC, 96, 96, 24),
                 spark_burst.prepare({**SPEC, "seed": 303}, 96, 96, 24)]
        def sample(frame, spec):
            return spark_burst.apply(before, 96, 96, frame, spec)
        self.assertIs(sample(3, specs[0]), before)
        self.assertIs(sample(20, specs[0]), before)
        one = sample(9, specs[0])
        self.assertEqual(one, sample(9, specs[1]))
        self.assertNotEqual(one, sample(9, specs[2]))
        self.assertTrue(all(a <= b for a, b in zip(before, one)))
        self.assertGreater(sum(b > a for a, b in zip(before, one)), 40)
        self.assertNotEqual(one, sample(10, specs[0]))
        self.assertEqual(one, sample(9, specs[0]))

    def test_bounds_reject_invalid_color_count_and_timing(self):
        for edit in ({"frame": 9}, {"duration": 0}, {"seed": True},
                     {"x": 96}, {"spread": float("inf")},
                     {"color": "purple"}, {"count": 65}, {"hidden": True}):
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                spark_burst.prepare({**SPEC, **edit}, 96, 96, 24)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
    def test_final_media_burst_is_visible_then_disappears(self):
        scene = {"width": 96, "height": 96, "fps": 16, "frames": 24,
                 "background": "#141e28", "grain": 0,
                 "strokes": [{"points": [[2, 2]], "radius": 1, "color": "#34414d"}],
                 "spark_burst": SPEC}
        project = {"width": 96, "height": 96, "fps": 16, "mode": "pro",
                   "sound": None, "shots": [{"kind": "draw", "source": "scene.json", "frames": 24}]}
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "scene.json").write_text(json.dumps(scene))
            (d / "project.json").write_text(json.dumps(project))
            p = d / "out.mp4"
            result = produce(d / "project.json", p)
            self.assertTrue(result["decode_verified"])
            self.assertEqual(result["shots"][0]["spark_burst"]["seed"], 302)
            raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(p),
                                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-threads", "1", "-"])
            stride = 96 * 96 * 3
            self.assertEqual(len(raw), 24 * stride)
            bright = lambda i: sum(c > 100 for c in raw[i*stride+2:(i+1)*stride:3])
            self.assertEqual(bright(0), 0)
            self.assertGreater(bright(8), 8)
            self.assertEqual(bright(23), 0)
