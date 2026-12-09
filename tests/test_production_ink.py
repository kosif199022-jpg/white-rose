import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.ink_sim import ink_sim_plan, ink_sim_solve
from white_rose.production_ink import canvases
from white_rose.produce import produce

SPEC = {"size": 20, "steps": 14, "diffusion": .65, "dt": .6,
        "drops": [{"x": 9, "y": 9, "radius": 1.2, "push_x": .2}],
        "strokes": [{"points": [[5, 14], [9, 14], [14, 13]],
                     "radius": 1.0, "amount": .4}]}


class InkShotTests(unittest.TestCase):

    def test_continuous_timeline_and_endpoint_match_solver(self):
        frames = list(canvases(SPEC, width=80, height=128, frames=16))
        self.assertEqual([i[0] for i in frames], [k * 14 // 15 for k in range(16)])
        self.assertEqual(frames[-1][3], ink_sim_solve(ink_sim_plan(**SPEC))["grid_sha256"])
        self.assertTrue(all(abs(f[1] - frames[0][1]) < 1e-9 for f in frames))
        self.assertTrue(all(f[2].getpixel((0, 0)) == (247, 239, 218) for f in frames))
        self.assertGreater(len({f[2].tobytes() for f in frames}), 8)
        again = list(canvases(SPEC, width=80, height=128, frames=16))
        self.assertEqual([f[2].tobytes() for f in frames], [f[2].tobytes() for f in again])

    def test_bad_sources_fail_before_render(self):
        variations = [{"drops": [], "strokes": []}, {"unknown": 3}, {"steps": 0},
                      {"steps": 200}, {"paper": [250, True, 30]},
                      {"drops": [{"x": 1e50, "y": 1, "radius": 1}]},
                      {"strokes": [{"points": [[1, 2], [3, 4]], "radius": 1e-8}]}]
        for overrides in variations:
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                list(canvases({**SPEC, **overrides}, width=80, height=128, frames=16))

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg needed for MP4 proof")
    def test_real_production_decodes_all_ink_frames(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "ink.json").write_text(json.dumps(SPEC))
            project = root / "project.json"
            project.write_text(json.dumps({"mode": "pro", "fps": 16,
                                           "width": 80, "height": 128, "sound": None,
                                           "shots": [{"kind": "ink", "source": "ink.json", "frames": 16}]}))
            out = root / "out.mp4"
            result = produce(project, out)
            self.assertTrue(result["decode_verified"])
            self.assertEqual(result["shots"][0]["ink"]["final_grid_sha256"],
                             ink_sim_solve(ink_sim_plan(**SPEC))["grid_sha256"])
            self.assertEqual(result["sha256"], hashlib.sha256(out.read_bytes()).hexdigest())
            raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(out),
                                           "-f", "framemd5", "-"], text=True)
            parts = [ln.split(",")[-1] for ln in raw.splitlines() if not ln.startswith("#")]
            self.assertEqual(len(parts), 16)
            self.assertGreater(len(set(parts)), 8)
