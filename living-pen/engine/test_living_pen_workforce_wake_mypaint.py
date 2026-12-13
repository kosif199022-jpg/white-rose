"""Contract and optional native integration checks for the libmypaint worker."""
import sys
import hashlib
import io
import os
from pathlib import Path
import tempfile
import unittest

from PIL import Image
from living_pen.frame_exchange import make_packet
from living_pen.workforce_catalog import inventory
from living_pen.unified_scene import LivingPenScene
from living_pen.workforce_proof import SPEC
from living_pen.workforce_wake_mypaint import (
    LIB, VERSION, _validate_raster, render_libmypaint,
)


class MyPaintTests(unittest.TestCase):
    def test_group_names_are_not_overwritten_by_runtime_jobs(self):
        rows = {row["name"]: row for row in inventory()["entries"]}
        self.assertEqual(rows["libmypaint"]["proposed_job"], "2D drawing and animation frameworks")
        self.assertEqual(rows["Wenyan"]["proposed_job"], "Japanese and regional drawing")
        self.assertEqual(rows["Paper.js"]["implemented_job"], "Paper.js Bezier")

    def test_unavailable_and_corrupt_profile_are_not_verified(self):
        packet = make_packet(LivingPenScene(SPEC), 6)
        with tempfile.TemporaryDirectory() as tmp:
            profile = Path(tmp)
            with self.assertRaises(FileNotFoundError):
                render_libmypaint(packet, tmp, profile)
            fake = profile / LIB
            fake.parent.mkdir(parents=True)
            fake.write_bytes(b"not a runtime")
            # Off Linux x86-64 the Debian profile is refused before the library is read.
            expected = (ValueError, "unrecognized") if sys.platform.startswith("linux") else (FileNotFoundError, "Debian amd64")
            with self.assertRaisesRegex(*expected):
                render_libmypaint(packet, tmp, profile)

    def test_blank_and_out_of_bounds_rejected(self):
        packet = make_packet(LivingPenScene(SPEC), 6)
        with self.assertRaisesRegex(ValueError, "missing native"):
            _validate_raster(Image.new("RGB", (96, 96), tuple(packet["background"])), packet)
        packet["paths"][0]["points"][0] = [-1, 2000]
        with self.assertRaisesRegex(ValueError, "outside"):
            render_libmypaint(packet, ".", None)

    @unittest.skipUnless(os.environ.get("LIVING_PEN_MYPAINT_PROFILE"), "optional Debian native profile")
    def test_native_brush_receives_scene_and_moves(self):
        profile = Path(os.environ["LIVING_PEN_MYPAINT_PROFILE"]).resolve()
        scene = LivingPenScene(SPEC)
        first = make_packet(scene, 1)
        second = make_packet(scene, 6)
        self.assertNotEqual(first["paths"], second["paths"])
        with tempfile.TemporaryDirectory() as tmp:
            a, v = render_libmypaint(first, tmp, profile)
            b, _ = render_libmypaint(second, tmp, profile)
            replay, _ = render_libmypaint(second, tmp, profile)
        self.assertEqual(v, VERSION)
        self.assertEqual(hashlib.sha256(b).hexdigest(), hashlib.sha256(replay).hexdigest())
        self.assertNotEqual(a, b)
        with Image.open(io.BytesIO(b)) as image:
            self.assertEqual(image.size, (96, 96))
            self.assertEqual(image.getpixel((0, 0)), tuple(second["background"]))
