"""Decode actual output: eased picture dissolve with exact audio/caption sync."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from white_rose.produce import produce
from white_rose.transitions import compile_picture
from test_picture_wipe import decode, job


class PictureDissolve(unittest.TestCase):
    spec = {"after_shot": 1, "type": "dissolve", "frames": 9}

    def test_schema(self):
        for spec, lengths in [
                ([{**self.spec, "direction": "from_left"}], [12, 12]),
                ([{**self.spec, "frames": True}], [12, 12]),
                ([self.spec], [12, 9]),
                ([self.spec, {"after_shot": 2, "type": "dip_black", "frames": 3}], [12, 12, 12])]:
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                compile_picture(spec, lengths)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
    def test_decoded_dissolve_curve_and_timing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            job(root, None)
            plan = root / "job.json"
            original = root / "cut.mp4"
            produce(plan, original)
            settings = json.loads(plan.read_text())
            settings["transitions"] = [self.spec]
            plan.write_text(json.dumps(settings))
            output = root / "dissolve.mp4"
            report = produce(plan, output)
            self.assertEqual(report["frames"], 24)
            proof = report["transitions"][0]
            self.assertEqual((proof["type"], proof["start_frame"], proof["end_frame_exclusive"],
                              proof["outgoing_plate_frame"]), ("dissolve", 12, 21, 11))
            self.assertEqual(decode(original, ["-vn", "-f", "s16le"]),
                             decode(output, ["-vn", "-f", "s16le"]))
            self.assertEqual(original.with_suffix(".srt").read_bytes(), output.with_suffix(".srt").read_bytes())
            raw = decode(output, ["-an", "-f", "rawvideo", "-pix_fmt", "rgb24"])
            def rgb(i, x, y):
                n = ((i * 128 + y) * 96 + x) * 3
                return raw[n:n+3]
            for x, y in [(10, 16), (80, 108)]:
                before, after = rgb(11, x, y), rgb(21, x, y)
                self.assertGreater(abs(before[0]-after[0]), 120)
                for offset in range(9):
                    t = offset/8
                    ratio = t*t*(3-2*t)
                    for got, a, b in zip(rgb(12+offset, x, y), before, after, strict=True):
                        self.assertAlmostEqual(got, a*(1-ratio)+b*ratio, delta=7)
