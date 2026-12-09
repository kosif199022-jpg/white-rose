import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.produce import produce


OPTIONS = {"center_y":47,"amplitude":10,"wavelength":48,"cycles":2,
           "spacing":14,"colors":["#30f992","#9c55fd"],"opacity":1,"thickness":3}


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class MotionWaveTest(unittest.TestCase):
    def run_project(self, root, options):
        scene = {"width":96,"height":96,"background":"#182039","paper_grain":0,
                 "strokes":[{"points":[[7,13]],"radius":5,"color":"#ffcb7c"}],
                 "drawing_exposure":[{"frame":0,"step":6}],"motion_wave":options}
        project = {"width":96,"height":96,"fps":24,"mode":"pro","sound":None,
                   "shots":[{"kind":"draw","source":"draw.json","frames":24}]}
        (root/"draw.json").write_text(json.dumps(scene))
        (root/"project.json").write_text(json.dumps(project))
        out = root/"test.mp4"
        return out, produce(root/"project.json", out)

    def test_live_waves_move_over_a_held_drawing_and_complete_two_cycles(self):
        with tempfile.TemporaryDirectory() as tmp:
            p, report = self.run_project(Path(tmp), OPTIONS)
            self.assertTrue(report["decode_verified"])
            self.assertEqual(report["shots"][0].get("motion_wave",{}).get("cycles"),2)
            self.assertEqual(report["shots"][0]["drawing_exposure"]["drawing_updates"],4)
            raw = subprocess.check_output(["ffmpeg","-v","error","-i",str(p),"-f","rawvideo",
                                           "-pix_fmt","rgb24","-threads","1","-"])
        self.assertEqual(len(raw),24*96*96*3)
        def rgb(i,x,y):
            j=(i*96*96+y*96+x)*3
            return raw[j:j+3]
        def center(i,x):
            ys=[y for y in range(18,76) if rgb(i,x,y)[1]-rgb(i,x,y)[0]>90]
            self.assertTrue(ys)
            return sum(ys)/len(ys)
        self.assertAlmostEqual(center(0,48), center(12,48), delta=1)
        self.assertGreater(abs(center(3,48)-center(0,48)),7)
        self.assertLess(abs(center(23,48)-center(0,48)),6)
        for i in range(24):
            self.assertGreater(rgb(i,7,13)[0],170)

    def test_out_of_bounds_and_malformed_options_do_not_publish(self):
        for edit in ({"center_y":3},{"cycles":True},{"colors":[]},{"opacity":float("nan")},
                     {"wavelength":0},{"extra":1}):
            with self.subTest(edit=edit), tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp)
                with self.assertRaisesRegex(ValueError,"motion_wave"):
                    self.run_project(root,{**OPTIONS,**edit})
                self.assertFalse((root/"test.mp4").exists())
