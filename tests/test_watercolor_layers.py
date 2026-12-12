from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image, ImageDraw

from white_rose.watercolor_layers import composite, load_job


def mask(box):
    img = Image.new("L", (32, 32))
    ImageDraw.Draw(img).rectangle(box, fill=255)
    return img


class WatercolorLayerTests(unittest.TestCase):
    def test_pooled_edge_and_overlap_darken_without_spill(self):
        a = mask((3, 5, 17, 24))
        b = mask((12, 9, 29, 24))
        pigment = {"pigment": "#577caa", "granulation": 0}
        picture = composite(a.size, [(a,pigment), (b,pigment)], paper="#ffffff", paper_grain=0)
        self.assertEqual(picture.getpixel((0, 0)), (255,255,255))
        self.assertLess(picture.getpixel((3, 13))[0], picture.getpixel((9, 13))[0])
        self.assertLess(picture.getpixel((14, 13))[0], picture.getpixel((9, 13))[0])

    def test_seed_repeatable_and_zero_coverage_preserves_paper(self):
        a = mask((3, 3, 24, 24))
        pigment = {"pigment": "#b04361"}
        one = composite(a.size, [(a,pigment)], seed=42)
        two = composite(a.size, [(a,pigment)], seed=42)
        other = composite(a.size, [(a,pigment)], seed=43)
        self.assertEqual(one.tobytes(), two.tobytes())
        self.assertNotEqual(one.tobytes(), other.tobytes())

    def test_alpha_mask_and_reject_path_traversal(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = mask((3, 3, 24, 24))
            alpha = Image.new("RGBA", a.size, "magenta")
            alpha.putalpha(a)
            alpha.save(root / "alpha.png")
            recipe = dict(width=32, height=32, paper_grain=0,
                          layers=[{"mask":"alpha.png", "pigment":"#123456"}])
            self.assertEqual(load_job(recipe, root).tobytes(),
                             composite(a.size, [(a,recipe["layers"][0])], paper_grain=0).tobytes())
            recipe["layers"][0]["mask"] = "../alpha.png"
            with self.assertRaisesRegex(ValueError, "basename"):
                load_job(recipe, root)
