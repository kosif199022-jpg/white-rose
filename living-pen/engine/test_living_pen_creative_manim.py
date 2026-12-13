"""Tests for the optional Manim native runtime and bounded scene exporter."""
import argparse
import hashlib
import io
import json
import os
from contextlib import redirect_stdout
from pathlib import Path
import tempfile
import unittest

from living_pen.creative_manim import _render_data, register, render
from living_pen.unified_scene import LivingPenScene

FIXTURE = {
    "version": 1, "width": 192, "height": 128, "fps": 24, "frames": 24,
    "background": [24, 31, 45], "layers": [{"id": "math", "strokes": [
        {"id": "parabola", "points": [[24, 29], [53, 71], [96, 101], [138, 69], [168, 31]],
         "color": [252, 134, 161], "radius": 4},
        {"id": "tangent", "points": [[40, 83], [149, 37]], "color": [124, 210, 225], "radius": 4},
    ]}],
}


class ManimTest(unittest.TestCase):
    def test_packet_is_only_scene_geometry(self):
        d = _render_data(LivingPenScene(FIXTURE), 0, True)
        self.assertEqual([d["width"], d["height"]], [192, 128])
        self.assertEqual(d["paths"][1]["color"], [124, 210, 225])
        self.assertEqual(set(d["paths"][0]), {"points", "color", "opacity_permille", "width_mpx"})
        self.assertTrue(d["grid"])

    def test_output_requires_approval_and_refuses_to_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "clip.mp4"
            scene = LivingPenScene(FIXTURE)
            with self.assertRaises(PermissionError):
                render(scene, 0, file)
            file.write_bytes(b"keep")
            with self.assertRaises(FileExistsError):
                render(scene, 0, file, approved=True)
            self.assertEqual(file.read_bytes(), b"keep")

    def test_cli_parser_calls_handler(self):
        parser = argparse.ArgumentParser()
        register(parser.add_subparsers(required=True))
        args = parser.parse_args(["creative-manim", "unused.json", "--out", "unused.mp4"])
        with redirect_stdout(io.StringIO()) as std:
            self.assertEqual(args.ext_func(args), 3)
        self.assertFalse(json.loads(std.getvalue())["ok"])

    @unittest.skipUnless(os.getenv("LIVING_PEN_TEST_MANIM_PYTHON"), "requires pinned optional Manim runtime")
    def test_native_manim_reveals_geometry_and_mp4_decodes(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "clip.mp4"
            result = render(LivingPenScene(FIXTURE), 0, file, grid=True, approved=True,
                            python=os.environ["LIVING_PEN_TEST_MANIM_PYTHON"])
            self.assertEqual(result["frames"], 72)
            self.assertEqual(result["renderer"], "Manim Cairo")
            self.assertGreater(result["changed_pixels"], 60)
            self.assertEqual(result["paths"], 2)
            self.assertEqual(result["sha256"], hashlib.sha256(file.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
