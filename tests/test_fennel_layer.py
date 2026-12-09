import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from white_rose import language_layers
from white_rose.produce import produce


def spec(seed):
    return {"width":144,"height":256,"background":"#142d34",
            "layers":[{"language":"fennel","seed":seed}]}


class FennelLayerTest(unittest.TestCase):
    def test_pinned_profile_refuses_arbitrary_lua_before_running_it(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"not-the-compiler.lua"
            path.write_text('os.exit(91)')
            with patch.dict(os.environ, {"WHITE_ROSE_FENNEL_COMPILER": str(path)}):
                with self.assertRaisesRegex(ValueError, "Fennel compiler SHA-256"):
                    language_layers._fennel_profile()

    @unittest.skipUnless(os.getenv("WHITE_ROSE_FENNEL_COMPILER") and shutil.which("lua5.4"), "optional pinned Fennel profile")
    def test_native_output_repeatable_and_consumed_in_final_video(self):
        with tempfile.TemporaryDirectory() as dirname:
            root=Path(dirname)
            scene,report=language_layers.make_scene(spec(37),root)
            self.assertEqual(len(scene["strokes"]),12)
            self.assertEqual((scene,report),language_layers.make_scene(spec(37),root))
            self.assertNotEqual(report[0]["stroke_sha256"],
                                language_layers.make_scene(spec(38),root)[1][0]["stroke_sha256"])
            self.assertEqual(report[0]["runtime"],"Fennel 1.5.3 on PUC Lua 5.4")
            self.assertEqual(report[0]["compiler_sha256"],language_layers.FENNEL_SHA256)
            if not all(shutil.which(x) for x in ("ffmpeg","ffprobe")):
                self.skipTest("FFmpeg required for video")
            (root/"plant.json").write_text(json.dumps(spec(37)))
            job={"width":144,"height":256,"fps":16,"mode":"pro","sound":None,
                 "shots":[{"kind":"language","frames":48,"source":"plant.json"}]}
            (root/"project.json").write_text(json.dumps(job))
            output=root/"plant.mp4"
            proof=produce(root/"project.json",output)
            self.assertTrue(proof["decode_verified"])
            self.assertEqual(proof["shots"][0]["language_workers"],report)
            pixels=subprocess.check_output(["ffmpeg","-v","error","-i",str(output),"-f","rawvideo",
                                           "-pix_fmt","rgb24","-threads","1","-"])
            stride=144*256*3
            self.assertEqual(len(pixels),48*stride)
            self.assertGreater(sum(v>150 for v in pixels[-stride:]),
                               sum(v>150 for v in pixels[:stride])+500)
