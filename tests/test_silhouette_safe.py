import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw
from white_rose import silhouette_audit as audit


class SafeZoneTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def frame(self, i, box=None, alpha=255, size=(40, 60)):
        out = Image.new("RGBA", size)
        if box:
            ImageDraw.Draw(out).rectangle(box, fill=(230, 180, 85, alpha))
        out.save(self.folder / f"frame_{i:06}.png")

    def test_reports_exact_intrusions_and_empty_range(self):
        self.frame(41, (5, 6, 34, 49))
        self.frame(42, (3, 6, 34, 52))
        self.frame(43, (5, 4, 34, 49))
        self.frame(44)
        out = audit.scan_safe_zone(self.folder, (5, 6, 35, 50))
        self.assertFalse(out["passed"])
        self.assertEqual(out["intrusion_ranges"], [[42, 43]])
        self.assertEqual(out["missing_ranges"], [[44, 44]])
        self.assertEqual(out["violations"][0]["outside_pixels"], 184)
        self.assertEqual(out["violations"][0]["overshoot_ltrb"], [2, 0, 0, 3])

    def test_accepts_boundary_and_ignores_low_alpha(self):
        self.frame(0, (5, 6, 34, 49))
        self.frame(1, (0, 0, 39, 59), alpha=120)
        out = audit.scan_safe_zone(self.folder, (5, 6, 35, 50), require_visible=[(0, 0)])
        self.assertTrue(out["passed"])
        self.assertEqual(out["visible_frames"], 1)

    def test_zero_visible_frames_never_pass(self):
        self.frame(10)
        self.assertFalse(audit.scan_safe_zone(self.folder, (1, 1, 30, 30))["passed"])

    def test_refuses_unmatched_canvas_and_outside_zone(self):
        self.frame(0, (1, 2, 3, 4))
        with self.assertRaisesRegex(ValueError, "safe zone"):
            audit.scan_safe_zone(self.folder, (1, 1, 41, 60))
        self.frame(1, (1, 2, 3, 4), size=(41, 60))
        with self.assertRaisesRegex(ValueError, "same canvas"):
            audit.scan_safe_zone(self.folder, (1, 1, 30, 30))
