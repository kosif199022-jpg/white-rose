import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from white_rose.video_cadence import check


class CadenceTests(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.path = Path(root.name) / "video.mp4"
        self.path.write_bytes(b"placeholder")

    def read(self, timestamps, fps="24", count=None, base="1/24000", error=b""):
        data = {"streams":[{"time_base":base}],
                "frames":[{"best_effort_timestamp":p} for p in timestamps]}
        output = subprocess.CompletedProcess([], 0, stdout=json.dumps(data).encode(), stderr=error)
        with patch("white_rose.video_cadence.shutil.which",return_value="/bin/ffprobe"), \
             patch("white_rose.video_cadence.subprocess.run",return_value=output):
            return check(self.path, fps=fps, expected_frames=count)

    def test_fractional_rate_and_nonzero_origin(self):
        report = self.read([51,1052,2053,3054], "24000/1001",4)
        self.assertTrue(report["ok"])
        self.assertEqual(report["first_pts"],51)

    def test_gap_is_not_hidden_by_same_decoded_count(self):
        report = self.read([0,1000,3000,4000],count=4)
        self.assertTrue(report["frame_count_ok"])
        self.assertEqual(report["first_bad_frame_indices"],[2,3])
        self.assertFalse(report["ok"])

    def test_rounded_tick_cadence(self):
        self.assertTrue(self.read([0,42,83,125],base="1/1000")["ok"])

    def test_repeated_or_missing_timestamps(self):
        self.assertFalse(self.read([0,1000,1000])["ok"])
        with self.assertRaises(ValueError):
            self.read([0,None,2000])

    def test_count_mismatch_and_decoder_error(self):
        self.assertFalse(self.read([0,1000,2000],count=4)["ok"])
        with self.assertRaisesRegex(ValueError,"decode"):
            self.read([0,1000],error=b"damaged frame")

    def test_reject_coarse_clock_and_invalid_fps(self):
        with self.assertRaises(ValueError):
            self.read([0,1,2],base="1/24")
        with self.assertRaises(ValueError):
            self.read([0,1,2],fps="0/1")
