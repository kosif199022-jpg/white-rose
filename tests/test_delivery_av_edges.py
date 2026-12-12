from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.delivery_check import _stream_edges, delivery_check_plan


class DeliveryTickTest(unittest.TestCase):
    def test_does_not_guess_from_container_duration(self):
        self.assertIsNone(_stream_edges({'start_time': '0', 'duration': '2'}))
        self.assertIsNone(_stream_edges({'start_pts': 0, 'duration_ts': 96000,
                                         'time_base': '1/0'}))

    def test_invalid_edge_limit_rejected_before_file_open(self):
        for limit in (True, -1, 6, float('nan'), '0.05'):
            with self.subTest(limit=limit), self.assertRaisesRegex(ValueError, 'av_edge_tolerance_s'):
                delivery_check_plan('not-probed.mp4', {'av_edge_tolerance_s': limit})


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class DeliveryEdgesTest(unittest.TestCase):
    def test_detects_late_start_and_tail_on_equal_duration_tracks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            aligned, delayed, short = (root/f"{name}.mp4" for name in ("ok", "late", "short"))
            for file, offset, length in [(aligned, "0", "2"), (delayed, "0.25", "2"),
                                         (short, "0", "1.5")]:
                subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                    "color=c=orange:s=128x96:r=24:d=2", "-itsoffset", offset,
                    "-f", "lavfi", "-i", f"sine=frequency=400:sample_rate=48000:duration={length}",
                    "-c:v", "mpeg4", "-c:a", "aac", str(file)], check=True)

            target = {"codec": "mpeg4", "loudness_tol": 40, "av_edge_tolerance_s": .05}
            a, b, c = (delivery_check_plan(str(file), target) for file in (aligned, delayed, short))
            self.assertIn("av_edges", a["measured"])
            self.assertTrue(a["ok"], a)
            self.assertEqual({e["code"] for e in b["findings"]},
                             {"av-start-offset", "av-end-offset"})
            self.assertAlmostEqual(b["measured"]["av_edges"]["start_offset_s"], .25, delta=.025)
            self.assertAlmostEqual(b["measured"]["av_edges"]["end_offset_s"], .25, delta=.025)
            self.assertEqual({e["code"] for e in c["findings"]}, {"av-end-offset"})
            self.assertAlmostEqual(c["measured"]["av_edges"]["end_offset_s"], -.5, delta=.025)
            no_gate = delivery_check_plan(str(delayed), {"codec": "mpeg4", "loudness_tol": 40})
            self.assertNotIn("av_edges", no_gate["measured"])
            self.assertTrue(no_gate["ok"], no_gate)


    def test_required_audio_cannot_pass_when_absent(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"silent.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                "color=c=orange:s=128x96:r=24:d=1", "-c:v", "mpeg4", str(path)], check=True)
            report = delivery_check_plan(str(path), {"codec": "mpeg4", "av_edge_tolerance_s": .05})
            self.assertFalse(report["ok"])
            self.assertIsNone(report["measured"]["av_edges"])
            self.assertIn("av-audio-missing", [f["code"] for f in report["findings"]])
