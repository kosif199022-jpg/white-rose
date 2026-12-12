import io
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from white_rose.moviebarcode_video import sample_video, render_video_barcode


@unittest.skipUnless(shutil.which("ffmpeg"), "requires FFmpeg")
class MovieBarcodeVideoTests(unittest.TestCase):
    def test_decoded_frames_supply_real_samples_and_chart(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "blocks.mkv"
            data = b"".join(bytes(rgb) * (32 * 32) * 24
                            for rgb in ((225, 19, 27), (22, 39, 218)))
            subprocess.run([
                "ffmpeg", "-v", "error", "-f", "rawvideo", "-pixel_format",
                "rgb24", "-video_size", "32x32", "-framerate", "24",
                "-i", "pipe:0", "-c:v", "ffv1", "-pix_fmt", "bgr0", str(source),
            ], input=data, check=True, capture_output=True)
            before = source.read_bytes()
            report, png = render_video_barcode(source, title="Two paints", rate=4)
            samples = report["barcode"]["samples"]
            self.assertEqual([s["color"] for s in samples], ["#E1131B"] * 4 + ["#1627DA"] * 4)
            self.assertEqual([s["start_s"] for s in samples], [i / 4 for i in range(8)])
            self.assertEqual([x for x in report["barcode"]["transitions"] if x["abrupt"]][0]["at_s"], 1.0)
            with Image.open(io.BytesIO(png)) as img:
                self.assertEqual(img.size, (1100, 560))
                self.assertEqual(img.getpixel((120, 100)), (225, 19, 27))
                self.assertEqual(img.getpixel((900, 100)), (22, 39, 218))
            self.assertEqual(source.read_bytes(), before)

    def test_rejects_invalid_rate_missing_and_nonvideo(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "not-a-video.mkv"
            for rate in (0, 9, True):
                with self.assertRaisesRegex(ValueError, "rate"):
                    sample_video(source, rate=rate)
            with self.assertRaisesRegex(ValueError, "local video"):
                sample_video(source)
            source.write_text("not a video", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "decode"):
                sample_video(source)
