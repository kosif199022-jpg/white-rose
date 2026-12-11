import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from white_rose.xsheet_render import export_xsheet


def fixture(root):
    for name, color, xy in (
        ("wall", (40, 90, 210, 255), (3, 3)),
        ("ink-a", (220, 70, 50, 255), (3, 3)),
        ("ink-b", (87, 235, 60, 128), (7, 3)),
    ):
        image = Image.new("RGBA", (16, 12))
        image.putpixel(xy, color)
        image.save(root / f"{name}.png")
    return {
        "title": "Two cells", "duration_s": 1, "fps": 8,
        "layers": [{"id": "bg", "drawings": ["wall"]},
                   {"id": "fg", "drawings": ["ink-a", "ink-b"]}],
        "segments": [{"id": "bg-1", "layer": "bg", "kind": "hold", "start_s": 0,
                      "end_s": 1, "drawings": ["wall"]},
                     {"id": "fg-1", "layer": "fg", "kind": "cycle", "start_s": 0,
                      "end_s": 1, "step": 2, "drawings": ["ink-a", "ink-b"]}],
        "assets": {"bg": {"wall": "wall.png"},
                   "fg": {"ink-a": "ink-a.png", "ink-b": "ink-b.png"}},
    }


@unittest.skipUnless(shutil.which("ffmpeg"), "requires FFmpeg")
class XSheetRenderTests(unittest.TestCase):
    def test_decoded_master_has_exact_order_repeats_and_alpha(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            out = root / "ink.mkv"
            result = export_xsheet(fixture(root), out, asset_root=root)
            self.assertEqual(result["frames"], 8)
            step = 16 * 12 * 4
            raw = subprocess.check_output([
                "ffmpeg", "-v", "error", "-xerror", "-i", str(out),
                "-pix_fmt", "rgba", "-f", "rawvideo", "pipe:1",
            ])
            self.assertEqual(len(raw), 8 * step)
            def pixel(i, x, y):
                start = i * step + (y * 16 + x) * 4
                return tuple(raw[start:start + 4])
            for i in range(8):
                a = i % 4 < 2
                self.assertEqual(pixel(i, 3, 3), (220, 70, 50, 255) if a else (40, 90, 210, 255))
                self.assertEqual(pixel(i, 7, 3), (0, 0, 0, 0) if a else (87, 235, 60, 128))
                self.assertEqual(pixel(i, 1, 2), (0, 0, 0, 0))

    def test_rejects_missing_asset_and_tween_without_partial_file(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            out = root / "test.mkv"
            job = fixture(root)
            job["segments"][-1]["kind"] = "tween"
            with self.assertRaisesRegex(ValueError, "tween"):
                export_xsheet(job, out, asset_root=root)
            job = fixture(root)
            del job["assets"]["fg"]["ink-b"]
            with self.assertRaisesRegex(ValueError, "asset"):
                export_xsheet(job, out, asset_root=root)
            self.assertFalse(out.exists())


class XSheetSequenceTests(unittest.TestCase):
    def test_zip_frames_preserve_order_alpha_and_fps(self):
        import io
        import json
        from zipfile import ZipFile
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            out = root / "cells.zip"
            report = export_xsheet(fixture(root), out, asset_root=root)
            names = [f"frames/frame-{i:06d}.png" for i in range(1, 9)]
            with ZipFile(out) as package:
                self.assertEqual(package.namelist(), names + ["sequence.json"])
                self.assertIsNone(package.testzip())
                manifest = json.loads(package.read("sequence.json"))
                self.assertEqual(manifest["fps"], 8)
                self.assertEqual(manifest["canvas"], [16, 12])
                self.assertEqual(manifest, report)
                for i, name in enumerate(names):
                    with Image.open(io.BytesIO(package.read(name))) as frame:
                        self.assertEqual(frame.mode, "RGBA")
                        held = i % 4 < 2
                        self.assertEqual(frame.getpixel((3, 3)), (220, 70, 50, 255) if held else (40, 90, 210, 255))
                        self.assertEqual(frame.getpixel((7, 3)), (0, 0, 0, 0) if held else (87, 235, 60, 128))
                        self.assertEqual(frame.getpixel((1, 2)), (0, 0, 0, 0))

    def test_zip_preserves_existing_output_and_rejects_invalid_job(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            job = fixture(root)
            out = root / "cells.zip"
            out.write_bytes(b"existing")
            with self.assertRaises(ValueError):
                export_xsheet(job, out, asset_root=root)
            self.assertEqual(out.read_bytes(), b"existing")
            bad = root / "bad.zip"
            job["assets"]["fg"]["ink-b"] = "../missing.png"
            with self.assertRaisesRegex(ValueError, "local PNG"):
                export_xsheet(job, bad, asset_root=root)
            self.assertFalse(bad.exists())
