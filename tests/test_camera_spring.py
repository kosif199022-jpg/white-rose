import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.camera_2d import track
from white_rose.produce import produce


SPRING = {"easing": "spring", "spring": {"damping": .44, "cycles": 1.5}}
KEYS = [{"frame": 0, "x": .50, "y": .50, "scale": .80},
        {"frame": 47, "x": .58, "y": .49, "scale": .46}]


class CameraSpringTest(unittest.TestCase):
    def test_overshoot_settles_into_exact_endpoints(self):
        spec = {**SPRING, "keyframes": KEYS}
        boxes, proof = track(spec, 48, 160, 240)
        plain, _ = track({"keyframes": KEYS}, 48, 160, 240)
        self.assertEqual((boxes[0], boxes[-1]), (plain[0], plain[-1]))
        widths = [r-l for l, _, r, _ in boxes]
        self.assertGreater(widths[-1] - min(widths), 8)
        self.assertGreater(widths[30], min(widths))
        self.assertLess(abs(widths[-2]-widths[-1]), .05)
        self.assertEqual(proof["spring"]["rule"], "remotion:8")
        for l, t, r, b in boxes:
            self.assertAlmostEqual((r-l)/160, (b-t)/240)

    def test_rejects_overreach_short_segments_and_unused_config(self):
        variants = [
            {**SPRING, "keyframes": [KEYS[0], {**KEYS[1], "scale": .26}]},
            {**SPRING, "keyframes": [KEYS[0], {**KEYS[1], "frame": 3}, KEYS[1]]},
            {"keyframes": KEYS, "spring": {"damping": .45, "cycles": 1.5}},
            {**SPRING, "keyframes": KEYS, "spring": {"damping": float("nan"), "cycles": 1.5}},
        ]
        for spec in variants:
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                track(spec, 48, 144, 256)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
    def test_exported_subject_overshoots_and_settles(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = Path(tmp)
            scene = {"width": 144, "height": 256, "fps": 16, "frames": 48,
                     "background": "#152033", "grain": 0,
                     "camera_2d": {**SPRING, "keyframes": KEYS},
                     "strokes": [{"points": [[80, 125]], "radius": 13, "color": "#ffcf72"}]}
            job = {"mode": "pro", "fps": 16, "width": 144, "height": 256, "sound": None,
                   "shots": [{"kind": "draw", "source": "scene.json", "frames": 48}]}
            (paths/"scene.json").write_text(json.dumps(scene))
            (paths/"job.json").write_text(json.dumps(job))
            out = paths/"spring.mp4"
            result = produce(paths/"job.json", out)
            self.assertTrue(result["decode_verified"])
            self.assertEqual(result["shots"][0]["camera_2d"]["easing"], "spring")
            pixels = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(out), "-f", "rawvideo",
                                              "-pix_fmt", "rgb24", "-threads", "1", "-"])
            stride = 144*256*3
            self.assertEqual(len(pixels), 48*stride)
            counts = [sum(a > 190 and b > 150 and c < 160
                          for a,b,c in zip(pixels[i:i+stride:3],pixels[i+1:i+stride:3],pixels[i+2:i+stride:3]))
                      for i in range(0, len(pixels), stride)]
            self.assertGreater(counts[-1], counts[0] * 2)
            self.assertGreater(max(counts[10:22]), counts[-1] * 1.12)
