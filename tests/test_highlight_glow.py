import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.local_draw import render
from white_rose.produce import produce

SCENE={"width":96,"height":128,"background":"#14142c","paper_grain":0,"strokes":[
    {"points":[[26,45]],"color":"#ffefb2","radius":9},
    {"points":[[69,91]],"color":"#666666","radius":9}]}
GLOW={"threshold":.55,"strength":1,"radius_px":5}


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"needs FFmpeg")
class HighlightGlow(unittest.TestCase):
    def test_production_glows_near_bright_strokes_only(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            for name,scene in (("off",SCENE),("on",{**SCENE,"highlight_glow":GLOW})):
                (root/f"{name}.json").write_text(json.dumps(scene))
            job={"mode":"pro","width":96,"height":128,"fps":12,"sound":None,
                 "shots":[{"kind":"draw","source":f"{n}.json","frames":12} for n in ("off","on")]}
            (root/"job.json").write_text(json.dumps(job))
            out=root/"out.mp4"
            proof=produce(root/"job.json",out)
            self.assertEqual(proof["shots"][1]["highlight_glow"]["radius_px"],5)
            self.assertNotIn("highlight_glow",proof["shots"][0])
            self.assertEqual(proof["frames"],24)
            raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(out),"-an","-f","rawvideo",
                                         "-pix_fmt","rgb24","-threads","1","-"])
            self.assertEqual(len(raw),24*96*128*3)
            def delta(x,y):
                i=(y*96+x)*3
                j=12*96*128*3+i
                return [raw[j+k]-raw[i+k] for k in range(3)]
            warm=delta(37,45)
            self.assertGreater(warm[0],9)
            self.assertGreater(warm[0],warm[2])
            self.assertLessEqual(max(map(abs,delta(80,91))),3)
            self.assertLessEqual(max(map(abs,delta(92,8))),3)

    def test_invalid_authored_glow_does_not_render(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            for config in ({**GLOW,"radius_px":True},{**GLOW,"threshold":1},{**GLOW,"strength":-1},
                           {**GLOW,"mask":"anything"},None):
                with self.subTest(config=config):
                    src=root/"bad.json";out=root/"bad.mp4"
                    src.write_text(json.dumps({**SCENE,"highlight_glow":config}))
                    with self.assertRaisesRegex(ValueError,"highlight_glow"):
                        render(src,out)
                    self.assertFalse(out.exists())
