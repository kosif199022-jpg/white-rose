"""Test the bounded native Pyxel receipt and its independent pixel oracle."""
from copy import deepcopy
import io
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from living_pen.frame_exchange import make_packet
from living_pen.unified_scene import LivingPenScene
from living_pen.workforce_proof import SPEC
from living_pen.workforce_dec4_art import PYXEL_VERSION, _validated, _verify_raster, render_pyxel


class PyxelProofTests(unittest.TestCase):
    def setUp(self):
        self.scene = LivingPenScene(SPEC)

    def test_validation_fails_closed(self):
        packet = make_packet(self.scene, 6)
        with self.assertRaises(FileNotFoundError):
            render_pyxel(packet, None, None)
        faulty = deepcopy(packet)
        faulty["paths"][0]["points"][0] = [10**9, 0]
        with self.assertRaisesRegex(ValueError, "coordinates"):
            _validated(faulty)

    def test_rejects_blank_or_unrelated_raster(self):
        packet = make_packet(self.scene, 6)
        spec = _validated(packet)
        image = Image.new("RGB", (96, 96), spec[0])
        for label in ("blank", "unrelated"):
            if label == "unrelated":
                image.paste(spec[1][0][-1], (2, 2, 20, 20))
            raw = io.BytesIO()
            image.save(raw, format="PNG")
            with self.assertRaises(ValueError):
                _verify_raster(raw.getvalue(), spec)

    @unittest.skipUnless(os.getenv("LIVING_PEN_PYXEL_PROFILE"), "requires optional pinned Pyxel binary")
    def test_actual_pyxel_artifact_changes_with_scene_frame(self):
        profile = Path(os.environ["LIVING_PEN_PYXEL_PROFILE"])
        frame1, frame2 = [make_packet(self.scene, frame) for frame in (2, 9)]
        with TemporaryDirectory() as tmp:
            one, version = render_pyxel(frame1, tmp, profile)
            two, _ = render_pyxel(frame2, tmp, profile)
            repeat, _ = render_pyxel(frame2, tmp, profile)
        self.assertEqual(version, PYXEL_VERSION)
        self.assertNotEqual(one, two)
        self.assertEqual(two, repeat)


class LoveProofTests(unittest.TestCase):
    def setUp(self):
        self.scene = LivingPenScene(SPEC)

    def test_profile_required(self):
        from living_pen.workforce_dec4_art import render_love
        packet = make_packet(self.scene, 6)
        with self.assertRaises(FileNotFoundError):
            render_love(packet, None, None)

    @unittest.skipUnless(os.getenv("LIVING_PEN_LOVE_PROFILE"), "requires pinned Debian LÖVE and Mesa")
    def test_native_software_canvas_changes_with_frame(self):
        from living_pen.workforce_dec4_art import LOVE_VERSION, render_love
        profile = Path(os.environ["LIVING_PEN_LOVE_PROFILE"])
        frame1, frame2 = [make_packet(self.scene, frame) for frame in (2, 9)]
        with TemporaryDirectory() as tmp:
            one, version = render_love(frame1, tmp, profile)
            two, _ = render_love(frame2, tmp, profile)
            repeat, _ = render_love(frame2, tmp, profile)
        self.assertEqual(version, LOVE_VERSION)
        self.assertNotEqual(one, two)
        self.assertEqual(two, repeat)
