import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from white_rose.pixvec_apng import export_apng


def scene():
    return {
        "title": "moving spark", "duration_s": 0.6,
        "palette": {".": "transparent", "B": "#1440C0", "R": "#E82030"},
        "layers": [
            {"id": "floor", "z": 0, "rows": ["....", "BBBB"]},
            {"id": "spark", "z": 1, "opacity": 0.5, "rows": ["R...", "...."]},
        ],
        "frames": [
            {"id": "first", "at_s": 0, "duration_s": 0.1, "offsets": {}},
            {"id": "hold", "at_s": 0.1, "duration_s": 0.2, "offsets": {}},
            {"id": "shift", "at_s": 0.3, "duration_s": 0.3, "offsets": {"spark": [2, 0]}},
        ],
    }


class PixVecApngTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name, "motion.png")

    def test_apng_alpha_pixels_delays_and_holds(self):
        info = export_apng(scene(), self.path, scale=3)
        self.assertEqual(info["sha256"], hashlib.sha256(self.path.read_bytes()).hexdigest())
        self.assertEqual((info["frames"], info["duration_ms"]), (2, 600))
        with Image.open(self.path) as img:
            self.assertEqual(img.size, (12, 6))
            self.assertEqual(img.n_frames, 2)
            self.assertEqual(img.getpixel((2, 2)), (232, 32, 48, 128))
            self.assertEqual(img.info["duration"], 300)
            img.seek(1)
            self.assertEqual(img.getpixel((2, 2)), (0, 0, 0, 0))
            self.assertEqual(img.getpixel((8, 2)), (232, 32, 48, 128))
            self.assertEqual(img.getpixel((8, 5)), (20, 64, 192, 255))
            self.assertEqual(img.info["duration"], 300)

    def test_gap_or_clipping_no_output(self):
        for t, offset in ((0.35, 2), (0.3, 4)):
            job = scene()
            job["frames"][-1].update(at_s=t, duration_s=0.6-t,
                                      offsets={"spark": [offset, 0]})
            with self.assertRaises(ValueError):
                export_apng(job, self.path)
            self.assertFalse(self.path.exists())

    def test_existing_file_untouched(self):
        self.path.write_bytes(b"original")
        with self.assertRaisesRegex(ValueError, "new PNG or APNG"):
            export_apng(scene(), self.path)
        self.assertEqual(self.path.read_bytes(), b"original")
