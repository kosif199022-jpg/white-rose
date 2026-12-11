import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from white_rose.layerforge_export import render_pose


def scene():
    common = {"confidence": 0.95}
    return {
        "title": "pose", "duration_s": 2,
        "canvas": {"width": 50, "height": 48},
        "parameters": [{"id": "turn", "min": 0, "max": 1, "default": 0}],
        "layers": [
            dict(common, id="face", role="face", z=0,
                 bbox=[8, 8, 20, 20], pivot=[12, 12], bindings={"turn": [8, 0, 0]}),
            dict(common, id="mouth", role="mouth", z=1,
                 bbox=[12, 12, 8, 8], pivot=[12, 12], parent="face",
                 bindings={"turn": [0, 6, 30]}),
        ],
        "poses": [{"id": "rest", "at_s": 0, "values": {}},
                  {"id": "turned", "at_s": 2, "values": {"turn": 1}}],
    }


class LayerForgeExportTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.assets = {k: self.root / f"{k}.png" for k in ("face", "mouth")}
        Image.new("RGBA", (20, 20), (16, 24, 192, 255)).save(self.assets["face"])
        mouth = Image.new("RGBA", (8, 8))
        for y in range(1, 3):
            for x in range(2, 6):
                mouth.putpixel((x, y), (244, 91, 35, 255))
        mouth.save(self.assets["mouth"])

    def test_composites_cropped_layers_with_inherited_translation(self):
        start, end = self.root / "start.png", self.root / "end.png"
        render_pose(scene(), self.assets, 0, start)
        proof = render_pose(scene(), self.assets, 2, end)
        self.assertEqual(proof["sha256"], hashlib.sha256(end.read_bytes()).hexdigest())
        with Image.open(start) as initial, Image.open(end) as turned:
            orange, blue = (244, 91, 35, 255), (16, 24, 192, 255)
            self.assertEqual(initial.getpixel((15, 13)), orange)
            self.assertGreater(turned.getpixel((22, 21))[0], 220)
            self.assertLess(turned.getpixel((22, 21))[2], 70)
            self.assertEqual(turned.getpixel((24, 19)), blue)
            self.assertEqual(turned.getpixel((9, 9))[3], 0)

    def test_bad_crop_or_missing_asset_never_writes(self):
        out = self.root / "out.png"
        for assets in ({"face": self.assets["face"]},
                       {**self.assets, "mouth": self.assets["face"]}):
            with self.assertRaises(ValueError):
                render_pose(scene(), assets, 1, out)
            self.assertFalse(out.exists())

    def test_duplicate_depth_and_existing_file_refused(self):
        out = self.root / "out.png"
        job = scene()
        job["layers"][1]["z"] = 0
        with self.assertRaisesRegex(ValueError, "diagnostics"):
            render_pose(job, self.assets, 1, out)
        out.write_bytes(b"preserve")
        with self.assertRaisesRegex(ValueError, "new PNG"):
            render_pose(scene(), self.assets, 1, out)
        self.assertEqual(out.read_bytes(), b"preserve")
