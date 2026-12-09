"""Optional Japanese CLI must generate genuine drawing layers, not a Python fallback."""
import json
import math
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from white_rose.language_layers import make_scene
from white_rose.produce import produce

SPEC = {"width":180,"height":320,"layers":[{"language":"nadesiko","seed":51}]}
ENV = "WHITE_ROSE_NADESIKO_ROOT"


class NadesikoProfile(unittest.TestCase):
    @patch("white_rose.language_layers._runtime", return_value="node")
    def test_missing_profile_is_not_an_implicit_fallback(self, _runtime):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ,{ENV:""}):
            with self.assertRaisesRegex(ValueError,ENV):
                make_scene(SPEC,folder)

    @patch("white_rose.language_layers._runtime", return_value="node")
    def test_missing_or_wrong_package_version_does_not_run_cli(self, _runtime):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ,{ENV:folder}):
            package=Path(folder)/"node_modules"/"nadesiko3"
            package.mkdir(parents=True)
            (package/"package.json").write_text('{"name":"nadesiko3","version":"0.0.0"}')
            with self.assertRaisesRegex(ValueError,"3.8.12"):
                make_scene(SPEC,folder)

    @unittest.skipUnless(os.environ.get(ENV) and shutil.which("node"),"Nadesiko not configured")
    def test_native_petals_match_the_original_geometric_construction(self):
        with tempfile.TemporaryDirectory() as folder:
            scene, reports=make_scene(SPEC,folder)
            self.assertEqual(reports[0]["runtime"],"Nadesiko v3.8.12 on Node.js")
            self.assertEqual(reports[0]["strokes"],10)
            for k, stroke in enumerate(scene["strokes"]):
                self.assertEqual(len(stroke["points"]),33)
                for j, (x,y) in enumerate(stroke["points"]):
                    t=math.pi*j/32
                    angle=math.tau*k/10+(j-16)*.027+(51%72)*math.pi/36
                    radius=(38+51%23)*math.sin(t)**1.4
                    self.assertAlmostEqual(x,90+radius*math.cos(angle),places=6)
                    self.assertAlmostEqual(y,157+radius*math.sin(angle),places=6)

    @unittest.skipUnless(os.environ.get(ENV) and shutil.which("ffmpeg") and shutil.which("ffprobe"),"native video not configured")
    def test_native_scene_reaches_real_mp4(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            (p/"scene.json").write_text(json.dumps(SPEC))
            job={"mode":"pro","width":180,"height":320,"fps":12,"sound":None,
                 "shots":[{"kind":"language","source":"scene.json","frames":12}]}
            (p/"job.json").write_text(json.dumps(job))
            proof=produce(p/"job.json",p/"out.mp4")
            self.assertTrue(proof["decode_verified"])
            self.assertEqual(proof["frames"],12)
            self.assertGreater((p/"out.mp4").stat().st_size,2000)
