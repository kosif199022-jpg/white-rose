from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from white_rose.spookygroup_clip import render_clip


def scene():
    return {
        "title": "Two moving tiles", "fps": 8, "duration_s": 2,
        "parts": [{"id": "red", "pivot": [20, 27]},
                  {"id": "blue", "parent": "red", "pivot": [44, 27]}],
        "groups": [{"id": "rise", "kind": "bob", "target": "red",
                    "amplitude": 10, "period_s": 2}],
    }


class SpookyGroupClipTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.output = self.root / "clip.mp4"
        self.assets = {}
        for key, origin, rgba in [
            ("red", [14, 21], (245, 24, 22, 255)),
            ("blue", [38, 21], (24, 72, 248, 255)),
        ]:
            path = self.root / f"{key}.png"
            Image.new("RGBA", (12, 12), rgba).save(path)
            self.assets[key] = {"path": path, "origin": origin}

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
    def test_parent_motion_visible_in_exact_number_of_frames(self):
        info = render_clip(scene(), self.assets, self.output, size=(64, 64))
        self.assertEqual((info["frames"], info["fps"]), (16, 8))
        raw = subprocess.check_output([
            "ffmpeg", "-v", "error", "-i", str(self.output),
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-threads", "1", "-",
        ], timeout=20)
        frame_bytes = 64 * 64 * 3
        self.assertEqual(len(raw), frame_bytes * 16)
        def center(i, channel):
            p = raw[i*frame_bytes:(i+1)*frame_bytes]
            ys = [y for y in range(64) for x in range(64)
                  if p[(y*64+x)*3+channel] > 180
                  and p[(y*64+x)*3+1] < 150]
            return sum(ys)/len(ys)
        for channel in (0, 2):
            self.assertAlmostEqual(center(0, channel), 26.5, delta=1)
            self.assertAlmostEqual(center(4, channel)-center(0, channel), 10, delta=1)
            self.assertAlmostEqual(center(12, channel)-center(0, channel), -10, delta=1)

    def test_conflicting_groups_refused(self):
        data = scene()
        data["groups"].append(dict(data["groups"][0], id="conflict"))
        with self.assertRaisesRegex(ValueError, "diagnostics"):
            render_clip(data, self.assets, self.output, size=(64, 64))
        self.assertFalse(self.output.exists())

    def test_incomplete_assets_and_existing_destination_refused(self):
        with self.assertRaisesRegex(ValueError, "one asset"):
            render_clip(scene(), {}, self.output, size=(64, 64))
        self.output.write_bytes(b"safe")
        with self.assertRaisesRegex(ValueError, "new MP4"):
            render_clip(scene(), self.assets, self.output, size=(64, 64))
        self.assertEqual(self.output.read_bytes(), b"safe")
