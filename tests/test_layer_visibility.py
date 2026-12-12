import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

from white_rose import silhouette_audit


class VisibilityTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.actor, self.screen = [Path(tmp.name)/x for x in ("actor", "screen")]
        self.actor.mkdir()
        self.screen.mkdir()

    def frame(self, frame, screen_alpha, actor_alpha=255):
        a = Image.new("RGBA", (20, 30))
        b = a.copy()
        ImageDraw.Draw(a).rectangle((2, 2, 11, 11), fill=(255, 0, 0, actor_alpha))
        ImageDraw.Draw(b).rectangle((2, 2, 6, 11), fill=(0, 255, 0, screen_alpha))
        a.save(self.actor / f"frame_{frame:06}.png")
        b.save(self.screen / f"frame_{frame:06}.png")

    def test_separates_partial_opacity_full_opacity_and_missing_actor(self):
        for f, opacity in enumerate((0, 128, 255, 255, 0), 10):
            self.frame(f, opacity, 0 if f == 14 else 255)
        out = silhouette_audit.scan_visibility(self.actor, self.screen, min_visible=70)
        self.assertFalse(out["passed"])
        self.assertEqual(out["occlusion_ranges"], [[12, 13]])
        self.assertEqual(out["missing_ranges"], [[14, 14]])
        f = out["samples"][1]
        self.assertEqual(f["coverage_units"], 25_500)
        self.assertEqual(f["blocked_units"], 6_400)
        self.assertAlmostEqual(f["visible_percent"], 74.9020, places=4)

    def test_accepts_exact_minimum_and_unchecked_intro(self):
        self.frame(0, 0, 0)
        self.frame(1, 255)
        self.frame(2, 255)
        out = silhouette_audit.scan_visibility(self.actor, self.screen,
                                               min_visible=50, required=[(1, 2)])
        self.assertTrue(out["passed"])
        self.assertEqual(out["worst_frame"], 1)
        self.assertEqual(len(out["samples"]), 2)

    def test_rejects_unpaired_sequences_or_empty_request(self):
        self.frame(0, 0)
        with self.assertRaisesRegex(ValueError, "nonempty"):
            silhouette_audit.scan_visibility(self.actor, self.screen, min_visible=70,
                                             required=[])
        (self.screen/"frame_000000.png").rename(self.screen/"frame_000001.png")
        with self.assertRaisesRegex(ValueError, "same frame"):
            silhouette_audit.scan_visibility(self.actor, self.screen, min_visible=70)

    def test_cutoff_byte_is_a_binary_coverage_boundary(self):
        self.frame(0, 0, 159)
        self.assertFalse(silhouette_audit.scan_visibility(self.actor, self.screen,
                                                          min_visible=100)["passed"])
        self.assertTrue(silhouette_audit.scan_visibility(self.actor, self.screen,
                                                         min_visible=100, threshold=159)["passed"])
