import io
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from PIL import Image

from white_rose import toontime_render


def sample(root):
    sprite = Image.new("RGBA", (24, 16))
    sprite.putpixel((2, 3), (211, 129, 31, 170))
    sprite.save(root / "lantern.png")
    return {
        "title": "Lantern", "duration_s": 1.25, "fps": 8,
        "actions": [{
            "id": "cross", "actor": "lantern", "label": "Crossing",
            "start_frame": 1, "end_frame": 9, "exposure": "twos",
            "phases": {"anticipation": 1, "action": 5, "settle": 2},
            "from_xy": [0, 0], "to_xy": [14, 0], "easing": "linear",
        }],
        "sprites": {"lantern": "lantern.png"},
    }


class ToonTimeRenderTests(unittest.TestCase):
    def test_linear_twos_are_held_and_inactive_frames_are_clear(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertTrue(hasattr(toontime_render, "export_toon_timing"))
            root = Path(d)
            out = root / "cross.zip"
            result = toontime_render.export_toon_timing(sample(root), out, asset_root=root)
            self.assertEqual(result["frames"], 10)
            self.assertEqual(result["fps"], 8)
            with ZipFile(out) as archive:
                self.assertIsNone(archive.testzip())
                self.assertEqual(json.loads(archive.read("sequence.json"))["fps"], 8)
                for i, x in enumerate([None, 2, 2, 6, 6, 10, 10, 14, 14, None], 1):
                    frame = Image.open(io.BytesIO(archive.read(f"frames/frame-{i:06d}.png")))
                    expected = Image.new("RGBA", (24, 16))
                    if x is not None:
                        expected.putpixel((x, 3), (211, 129, 31, 170))
                    self.assertEqual(frame.tobytes(), expected.tobytes(), i)

    def test_invalid_action_and_unsupported_effect_leave_no_output(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            out = root / "cross.zip"
            for patch, msg in (
                ({"end_frame": 20}, "frame interval"),
                ({"squash": 0.2}, "squash"),
                ({"start_frame": 1.5}, "frame interval"),
                ({"exposure": "bogus"}, "invalid timing"),
            ):
                with self.subTest(patch=patch):
                    job = sample(root)
                    job["actions"][0].update(patch)
                    with self.assertRaisesRegex(ValueError, msg):
                        toontime_render.export_toon_timing(job, out, asset_root=root)
                    self.assertFalse(out.exists())

    def test_order_is_explicit_when_two_sprites_share_the_same_pixel(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            job = sample(root)
            second = Image.new("RGBA", (24, 16))
            second.putpixel((2, 3), (5, 20, 209, 255))
            second.save(root / "front.png")
            job["sprites"]["front"] = "front.png"
            job["actions"].append({**job["actions"][0], "id": "front", "actor": "front"})
            out = root / "front.zip"
            toontime_render.export_toon_timing(job, out, asset_root=root)
            with ZipFile(out) as archive:
                frame = Image.open(io.BytesIO(archive.read("frames/frame-000002.png")))
                self.assertEqual(frame.getpixel((2, 3)), (5, 20, 209, 255))

    def test_moving_hold_translates_the_same_drawing_on_every_frame(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            out = root / "move.zip"
            job = sample(root)
            job["actions"][0]["moving_hold"] = True
            report = toontime_render.export_toon_timing(job, out, asset_root=root)
            self.assertEqual(report["frames"], 10)
            with ZipFile(out) as archive:
                for i, x in enumerate([None, 2, 4, 6, 8, 10, 12, 14, 16, None], 1):
                    with Image.open(io.BytesIO(archive.read(f"frames/frame-{i:06d}.png"))) as frame:
                        expected = Image.new("RGBA", (24, 16))
                        if x is not None:
                            expected.putpixel((x, 3), (211, 129, 31, 170))
                        self.assertEqual(frame.tobytes(), expected.tobytes(), i)

