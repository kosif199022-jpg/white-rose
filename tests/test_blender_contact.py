import importlib.util
import unittest
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "tools/blender_export_contact.py"
spec = importlib.util.spec_from_file_location("blender_export_contact", path)
export = importlib.util.module_from_spec(spec)
spec.loader.exec_module(export)


class ProjectedContactTests(unittest.TestCase):
    def test_top_left_pixel_coordinates(self):
        self.assertEqual(export.to_pixels((0.25, 0.75, 5), 800, 400, .1, 10), [200, 100])

    def test_missing_for_clipping_outside_image_and_nonfinite(self):
        for ndc in ((0.5, .5, .05), (.5, .5, 11), (1, .5, 5), (.5, 0, 5),
                    (.5, -.01, 5), (.5, .5, float("nan")), (.5, .5, -2)):
            with self.subTest(ndc=ndc):
                self.assertIsNone(export.to_pixels(ndc, 800, 400, .1, 10))

    def test_valid_borders_and_resolution(self):
        self.assertEqual(export.to_pixels((0, 1, 5), 801, 403, .1, 10), [0, 0])
        self.assertEqual(export.pixel_size(1921, 1081, 50), (960, 540))
        with self.assertRaises(ValueError):
            export.pixel_size(4, 4, 1)
