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

    def test_dark_cut_deduplicates_adjacent_motion(self):
        frames = (bytes([0]*8), bytes([52]*4+[0]*4), bytes([24]*4+[0]*4),
                  bytes([24]*4+[0]*4))
        r = review([(i/24,f) for i,f in enumerate(frames)], planned_cuts=[1,3])
        self.assertEqual([(e["kind"],e["frame"]) for e in r["events"]],[("planned_cut_detected",1)])
        self.assertEqual(r["planned_cuts_not_detected"],[3])

    def test_slow_ramp_is_not_a_freeze(self):
        frames = [bytes([i]*3+[0]*5) for i in range(60)]
        self.assertFalse(review([(i/24,f) for i,f in enumerate(frames)])["events"])

    def test_invalid_planned_frames(self):
        frames = [(0,b"a"), (1,b"a")]
        for cuts in ([0], [2], ["1"], [True]):
            with self.subTest(cuts=cuts), self.assertRaises(ValueError):
                review(frames, planned_cuts=cuts)
