import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from white_rose.gridforge_png import recover_png


PALETTE = {"deep": "#162A64", "gold": "#F8B73C"}


class GridForgePngTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.src, self.out = (Path(folder.name, p) for p in ("source.png", "native.png"))

    def test_recover_exact_pixels_and_transparency(self):
        native = Image.new("RGBA", (3, 2))
        native.putdata([(22, 42, 100, 255), (248, 183, 60, 255), (0, 0, 0, 0),
                        (248, 183, 60, 255), (0, 0, 0, 0), (22, 42, 100, 255)])
        native.resize((12, 8), Image.Resampling.NEAREST).save(self.src)
        proof = recover_png(self.src, self.out, PALETTE, cell=4, max_snap_error=0)
        self.assertEqual((proof["width"], proof["height"], proof["transparent_cells"]), (3, 2, 2))
        self.assertEqual(proof["sha256"], hashlib.sha256(self.out.read_bytes()).hexdigest())
        with Image.open(self.out) as decoded:
            self.assertEqual(decoded.tobytes(), native.tobytes())

    def test_does_not_crop_or_ignore_a_tolerance_failure(self):
        Image.new("RGBA", (7, 8), (255, 255, 255, 255)).save(self.src)
        with self.assertRaisesRegex(ValueError, "divisible"):
            recover_png(self.src, self.out, PALETTE, cell=4)
        Image.new("RGBA", (8, 8), (255, 255, 255, 255)).save(self.src)
        with self.assertRaisesRegex(ValueError, "palette tolerance"):
            recover_png(self.src, self.out, PALETTE, cell=4, max_quantise_distance=0)
        self.assertFalse(self.out.exists())

    def test_existing_output_is_unchanged(self):
        self.out.write_bytes(b"keep")
        with self.assertRaisesRegex(ValueError, "new PNG"):
            recover_png(self.src, self.out, PALETTE, cell=4)
        self.assertEqual(self.out.read_bytes(), b"keep")
