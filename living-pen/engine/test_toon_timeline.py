"""Tests for engine/toon_timeline.py (Xsheet-style animation timeline)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import toon_timeline as tt
from PIL import Image


class TestEasing(unittest.TestCase):
    def test_all_easings_span_zero_to_one(self):
        for name in tt.EASINGS:
            self.assertAlmostEqual(tt.ease(name, 0.0), 0.0, places=9)
            self.assertAlmostEqual(tt.ease(name, 1.0), 1.0, places=9)

    def test_unknown_easing_rejected(self):
        with self.assertRaises(ValueError):
            tt.ease("nope", 0.5)

    def test_smooth_is_slow_at_both_ends(self):
        # smoothstep derivative is 0 at both ends: near t=0 it barely moves.
        self.assertLess(tt.ease("smooth", 0.1), tt.ease("linear", 0.1))
        self.assertGreater(tt.ease("smooth", 0.9), tt.ease("linear", 0.9))


class TestTrack(unittest.TestCase):
    def test_sample_hold_and_linear(self):
        tr = tt.Track("x", 0.0)
        tr.add_key(0, 0.0, interp="linear")
        tr.add_key(10, 100.0, interp="linear")
        tr.add_key(20, 100.0, interp="hold")
        self.assertEqual(tr.sample(5), 50.0)
        self.assertEqual(tr.sample(15), 100.0)  # hold: frozen at left value
        self.assertEqual(tr.sample(20), 100.0)

    def test_duplicate_key_rejected(self):
        tr = tt.Track("x")
        tr.add_key(0, 0.0)
        with self.assertRaises(ValueError):
            tr.add_key(0, 1.0)

    def test_empty_track_returns_default(self):
        self.assertEqual(tt.Track("x", 7.5).sample(3), 7.5)


class TestTimeline(unittest.TestCase):
    def test_demo_passes(self):
        tl, frames = tt.demo()
        self.assertEqual(len(frames), 48)
        self.assertEqual(frames[0].size, (640, 360))

    def test_cel_hold_semantics(self):
        tl = tt.Timeline(width=100, height=100, frames=10)
        layer = tl.add_cel_layer("c")
        red = Image.new("RGBA", (100, 100), (255, 0, 0, 255))
        blue = Image.new("RGBA", (100, 100), (0, 0, 255, 255))
        layer.add_cel(0, red)
        layer.add_cel(5, blue)
        self.assertEqual(tl.render_frame(4).getpixel((50, 50)), (255, 0, 0))
        self.assertEqual(tl.render_frame(5).getpixel((50, 50)), (0, 0, 255))
        self.assertEqual(tl.render_frame(9).getpixel((50, 50)), (0, 0, 255))

    def test_onion_skin_ghosts_previous_frame(self):
        tl = tt.Timeline(width=100, height=100, frames=4)
        ball = tl.add_shape_layer("b", shape="circle", color=(255, 255, 255), size=20)
        ball.add_key("x", 0, 20.0, interp="linear")
        ball.add_key("x", 3, 80.0, interp="linear")
        ball.add_key("y", 0, 50.0, interp="linear")
        plain = tl.render_frame(3)
        ghosted = tl.render_frame(3, onion_skin=True)
        # Previous ball position (x=60 at frame 2) shows faintly only with onion skin.
        self.assertEqual(plain.getpixel((60, 50)), (16, 18, 28))
        self.assertNotEqual(ghosted.getpixel((60, 50)), (16, 18, 28))

    def test_frame_out_of_range(self):
        tl = tt.Timeline(frames=4)
        with self.assertRaises(ValueError):
            tl.render_frame(4)

    def test_xsheet_table(self):
        tl = tt.Timeline(width=50, height=50, frames=3)
        tl.add_shape_layer("a", shape="circle")
        table = tl.xsheet_table()
        self.assertIn("frame | a", table)
        self.assertEqual(len(table.splitlines()), 5)  # header + rule + 3 frames


if __name__ == "__main__":
    unittest.main(verbosity=2)
