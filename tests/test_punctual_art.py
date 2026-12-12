from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree

from PIL import Image, ImageDraw

from white_rose import browser_art, punctual_art


class PunctualArtTests(unittest.TestCase):
    def test_punctual_dispatch_requires_an_approved_profile(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(FileNotFoundError):
                browser_art.render_art("punctual", root, root/"out.svg")
            self.assertFalse((root/"out.svg").exists())

    def test_synthesized_boundary_must_match_each_declared_color_and_position(self):
        image = Image.new("RGB", (256, 256))
        with self.assertRaisesRegex(ValueError, "shape"):
            punctual_art.boundaries(image)
        draw = ImageDraw.Draw(image)
        for color, (x, y) in punctual_art.TARGETS:
            draw.ellipse((x-26, y-26, x+26, y+26), fill=color)
        contours = punctual_art.boundaries(image)
        svg = ElementTree.fromstring(punctual_art.to_svg(contours))
        paths = list(svg)
        self.assertEqual(len(paths), 3)
        self.assertEqual({p.attrib["fill"] for p in paths}, {"#e64c1a", "#26ccbf", "#d1a329"})
        self.assertTrue(all(p.attrib["d"].endswith("Z") for p in paths))
        draw.rectangle((24,28,51,54),fill=(230,76,26))
        with self.assertRaisesRegex(ValueError,"shape"):
            punctual_art.boundaries(image)
