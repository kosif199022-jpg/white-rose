import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.produce import produce


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class DrawingExposureTest(unittest.TestCase):
    def render(self, d, exposure, name="out"):
        scene = {"width": 96, "height": 96, "background": "#131c25", "paper_grain": 0,
                 "strokes": [{"points": [[8, 72], [88, 72]], "radius": 3, "end": 1, "color": "#fb6286"}],
                 "spark_burst": {"x":48,"y":23,"frame":2,"duration":16,
                                 "count":25,"seed":302,"spread":22,"color":"#57bcff"}}
        if exposure is not None:
            scene["drawing_exposure"] = exposure
        project = {"width": 96, "height": 96, "fps": 24, "mode": "pro", "sound": "synthetic",
                   "shots": [{"kind": "draw", "source": "scene.json", "frames": 24}]}
        (d / "scene.json").write_text(json.dumps(scene))
        (d / "project.json").write_text(json.dumps(project))
        end = d / (name + ".mp4")
        report = produce(d / "project.json", end)
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(end),
                                       "-f", "rawvideo", "-pix_fmt", "rgb24", "-threads", "1", "-"])
        stride = 96 * 96 * 3
        self.assertEqual(len(raw), 24 * stride)
        return report, [raw[i:i+stride] for i in range(0, len(raw), stride)]

    def test_holds_only_the_drawing_and_leaves_runtime_and_effects_intact(self):
        spec = [{"frame":0,"step":3},{"frame":12,"step":1}]
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            result, frames = self.render(d, spec)
            normal, baseline = self.render(d, None, "normal")
        self.assertTrue(result["decode_verified"])
        self.assertEqual(result["shots"][0].get("drawing_exposure"),
                         {"segments":spec,"drawing_updates":16,"video_frames":24})
        self.assertNotIn("drawing_exposure", normal["shots"][0])
        def edge(frame):
            return max(x for x in range(96) if frame[(72*96+x)*3] > 170)
        self.assertEqual([edge(f) for f in frames[3:6]], [edge(baseline[3])]*3)
        self.assertGreater(edge(frames[6]), edge(frames[5]))
        self.assertGreater(edge(frames[13]), edge(frames[12]))
        self.assertEqual(edge(frames[-1]), edge(baseline[-1]))
        self.assertNotEqual(frames[9][:96*50*3], frames[10][:96*50*3])

    def test_bad_schedule_fails_without_delivering_video(self):
        invalid = [[], [{"frame":1,"step":3}], [{"frame":0,"step":True}],
                   [{"frame":0,"step":2},{"frame":0,"step":3}],
                   [{"frame":0,"step":1},{"frame":24,"step":3}]]
        for spec in invalid:
            with self.subTest(spec=spec), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                with self.assertRaisesRegex(ValueError, "drawing_exposure"):
                    self.render(d, spec)
                self.assertFalse((d/"out.mp4").exists())
