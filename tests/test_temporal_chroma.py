import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from white_rose.temporal_review import analyze


@unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg required")
class TemporalChromaTest(unittest.TestCase):
    def test_equal_luma_cut_measured_on_decoded_video(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "equal-luma.mkv"
            frame = lambda u, v: bytes([112])*4096 + bytes([u])*4096 + bytes([v])*4096
            subprocess.run([
                "ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "yuv444p",
                "-s", "64x64", "-r", "24", "-i", "-", "-c:v", "ffv1", str(path)
            ], input=frame(90, 180)*24 + frame(168, 72)*24, check=True)
            self.assertEqual(analyze(path)["peak_mean_delta"], 0)
            self.assertFalse(any(e["kind"] == "possible_cut" for e in analyze(path)["events"]))
            try:
                report = analyze(path, planned_cuts=[24], chroma=True)
            except TypeError as exc:
                self.fail(f"optional chroma mode is not available: {exc}")
            self.assertEqual(report["planned_cuts_not_detected"], [])
            self.assertEqual(
                [(e["kind"], e["frame"]) for e in report["events"] if "cut" in e["kind"]],
                [("planned_cut_detected", 24)],
            )
            self.assertEqual(report["peak_mean_delta"], 0)
            self.assertGreater(report["peak_chroma_delta"], 30)
            self.assertFalse(any(e["kind"] == "single_frame_flash" for e in report["events"]))
            result = analyze(path, hold=1.5, chroma=True)
            self.assertFalse(any(e["kind"] == "possible_freeze" for e in result["events"]))
