import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.local_draw import render
from white_rose.produce import produce


W,H=96,144
SCENE={"width":W,"height":H,"background":"#366599","paper_grain":0,
       "strokes":[{"points":[[5,72],[90,72]],"color":"#ffae35","radius":2.5}]}
ROLL=[{"frame":0,"degrees":0},{"frame":6,"degrees":10},{"frame":11,"degrees":0}]


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"needs FFmpeg")
class CameraRoll(unittest.TestCase):
    def test_deliberate_roll_returns_to_level_without_blank_edges(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            scene={**SCENE,"camera_roll":ROLL}
            (p/"scene.json").write_text(json.dumps(scene))
            (p/"job.json").write_text(json.dumps({"mode":"pro","width":W,"height":H,"fps":12,"sound":"synthetic",
                "shots":[{"kind":"draw","source":"scene.json","frames":12}]}))
            dest=p/"out.mp4"
            proof=produce(p/"job.json",dest)
            self.assertEqual(proof["shots"][0]["camera_roll"]["max_abs_degrees"],10)
            buf=subprocess.check_output(["ffmpeg","-v","error","-i",str(dest),"-an","-f","rawvideo","-pix_fmt",
                                         "rgb24","-threads","1","-"])
            self.assertEqual(len(buf),12*W*H*3)
            def rgb(frame,x,y):
                at=(frame*W*H+y*W+x)*3
                return buf[at:at+3]
            def y_of_line(frame,col):
                ys=[y for y in range(45,100) if rgb(frame,col,y)[0]>180 and rgb(frame,col,y)[2]<105]
                self.assertTrue(ys)
                return sum(ys)/len(ys)
            for f in range(12):
                for x,y in [(1,1),(W-2,1),(1,H-2),(W-2,H-2)]:
                    self.assertGreater(rgb(f,x,y)[2],110)
            self.assertAlmostEqual(y_of_line(0,74),y_of_line(0,22),delta=1)
            self.assertAlmostEqual(y_of_line(6,74)-y_of_line(6,22),52*math.tan(math.radians(10)),delta=1.4)
            self.assertAlmostEqual(y_of_line(11,74),y_of_line(11,22),delta=1)

    def test_invalid_timeline_is_rejected_without_export(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            src=p/"in.json"
            for i,keys in enumerate((ROLL[:-1], [{**ROLL[0],"degrees":True},*ROLL[1:]],
               [ROLL[0],{**ROLL[1],"degrees":13},ROLL[2]],
               [ROLL[0],{**ROLL[1],"frame":0},ROLL[2]])):
                out=p/(str(i)+".mp4")
                src.write_text(json.dumps({**SCENE,"frames":12,"camera_roll":keys}))
                with self.assertRaisesRegex(ValueError,"camera_roll"):
                    render(src,out)
                self.assertFalse(out.exists())
