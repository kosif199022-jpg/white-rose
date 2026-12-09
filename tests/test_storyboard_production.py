import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.produce import produce


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
class StoryboardProductionTests(unittest.TestCase):
    def prepare(self, folder, gap=False):
        root = Path(folder)
        plan = {"version": 1, "aspect": "9:16", "duration_seconds": 3.2,
                "scenes": [{"id": "a", "start": 0, "end": 1.066, "title": "افتتاحية"},
                           {"id": "b", "start": 1.08 if gap else 1.066, "end": 2.133},
                           {"id": "c", "start": 2.133, "end": 3.2}]}
        bindings = {key: {"kind": "clip", "source": f"{key}.mp4"} for key in "abc"}
        manifest = {"mode": "pro", "width": 72, "height": 128, "fps": 15, "sound": None,
                    "storyboard_file": "storyboard.json", "scene_sources": bindings}
        for name, obj in [("storyboard", plan), ("project", manifest)]:
            (root / (name + ".json")).write_text(json.dumps(obj), encoding="utf-8")
        return root

    def test_storyboard_cuts_render_at_the_snapped_frames(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self.prepare(folder)
            for key, color in zip("abc", ("red", "green", "blue")):
                subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-f", "lavfi",
                                "-i", f"color={color}:s=72x128:r=15:d=1.2", "-pix_fmt",
                                "yuv420p", "-c:v", "libx264", str(root / f"{key}.mp4")],
                               check=True)
            output = root / "out.mp4"
            report = produce(root / "project.json", output)
            self.assertEqual(report["frames"], 48)
            self.assertEqual([s["start_frame"] for s in report["shots"]], [0, 16, 32])
            self.assertEqual([s["scene_id"] for s in report["shots"]], list("abc"))
            self.assertTrue(report["decode_verified"])
            frames = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(output),
                                              "-vf", "scale=1:1", "-pix_fmt", "rgb24",
                                              "-f", "rawvideo", "-"])
            for at, channel in [(15, 0), (16, 1), (31, 1), (32, 2)]:
                rgb = frames[at * 3:at * 3 + 3]
                self.assertEqual(rgb.index(max(rgb)), channel)

    def test_storyboard_gap_fails_before_any_render(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self.prepare(folder, gap=True)
            with self.assertRaisesRegex(ValueError, "contiguous"):
                produce(root / "project.json", root / "out.mp4")
            self.assertFalse((root / "out.mp4").exists())
