import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from white_rose.temporal_review import review, handle


class TemporalReview(unittest.TestCase):
    def test_gradual(self):
        self.assertEqual(review((i/25, bytes([i*3])) for i in range(60))["events"], [])

    def test_variable_time(self):
        samples = [(9, b'a'), (9.12, b'a'), (9.6, b'a')]
        self.assertEqual(review(samples)["events"][0]["last_seconds"], 0.6)
        self.assertFalse(review(samples, 0.7)["events"])

    def test_invalid(self):
        for rows in ([], [(0, b'a')], [(1, b'a'), (1, b'b')]):
            with self.assertRaises(ValueError):
                review(rows)

    @unittest.skipUnless(shutil.which("ffmpeg"), "optional FFmpeg")
    def test_decode(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp)/"sample.mkv")
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                            "color=black:s=128x128:r=25:d=1,drawbox=color=white:"
                            "t=fill:enable='eq(n,5)+gte(n,21)'", "-c:v", "ffv1", path],
                           check=True)
            result = handle({"path": path})
            self.assertEqual(result["frames"], 25)
            self.assertEqual([(e["kind"], e["frame"], e["last_frame"]) for e in result["events"]],
                             [("single_frame_flash", 5, 5), ("possible_freeze", 6, 20),
                              ("possible_cut", 21, 21)])
