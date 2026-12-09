import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.camera_2d import track
from white_rose.produce import produce

SPEC = {"keyframes":[{"frame":0,"x":.50,"y":.50,"scale":.80},
                     {"frame":47,"x":.58,"y":.49,"scale":.46}],
        "anticipation":{"frames":8,"ratio":.16}}


class CameraAnticipationTest(unittest.TestCase):
    def test_reverses_then_reaches_original_target(self):
        windows, proof=track(SPEC,48,100,200)
        plain,_=track({"keyframes":SPEC["keyframes"]},48,100,200)
        self.assertEqual(windows[0],plain[0])
        self.assertEqual(windows[-1],plain[-1])
        width=lambda b:b[2]-b[0]
        self.assertGreater(width(windows[8]),width(windows[0]))
        self.assertLess(width(windows[20]),width(windows[8]))
        self.assertEqual(proof["anticipation"]["frame"],8)
        self.assertEqual(proof["anticipation"]["rule"],"video-shotcraft:5")

    def test_rejects_off_canvas_premovement(self):
        bad={**SPEC,"keyframes":[{**SPEC["keyframes"][0],"scale":1},SPEC["keyframes"][1]]}
        with self.assertRaisesRegex(ValueError,"leaves the drawing"):
            track(bad,48,100,200)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),
                         "FFmpeg required")
    def test_production_contains_a_real_reverse_zoom(self):
        example=Path(__file__).resolve().parents[1]/"examples"/"camera-anticipation"
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"camera.mp4"
            r=produce(example/"project.json",out)
            self.assertEqual(r["shots"][0]["camera_2d"]["anticipation"]["frame"],8)
            self.assertTrue(r["decode_verified"])
            raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(out),
                                         "-f","rawvideo","-pix_fmt","rgb24","-threads","1","-"])
            stride=144*256*3
            self.assertEqual(len(raw),48*stride)
            def count_gold(frame):
                pix=raw[frame*stride:(frame+1)*stride]
                return sum(1 for a,b,c in zip(pix[::3],pix[1::3],pix[2::3])
                           if a>160 and b>110 and c<105)
            self.assertLess(count_gold(8),count_gold(0))
            self.assertGreater(count_gold(47),count_gold(0))
