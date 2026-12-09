import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.language_layers import make_scene
from white_rose.produce import produce


BASE={"width":96,"height":128,"background":"#88aacc","layers":[{"language":"python","seed":20}]}
LOOK={
    "camera_roll":[{"frame":0,"degrees":0},{"frame":5,"degrees":7},{"frame":11,"degrees":0}],
    "focus_light":{"center":[.5,.43],"radii":[.3,.3],"dim":.08},
    "focus_rack":{"from":[.4,.4],"to":[.6,.6],"radius":[.12,.12],"start_frame":2,"end_frame":9,"blur_px":3},
    "highlight_glow":{"strength":.45,"threshold":.65,"radius_px":2},
    "edge_vignette":{"center":[.5,.45],"clear_radius":[.18,.2],"feather":2,"strength":.5},
    "iris_aperture":{"mode":"open","center":[.5,.45],"start_frame":0,"end_frame":3,
                     "matte":"#211612","feather_px":2},
}


class NativeFinish(unittest.TestCase):
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"needs FFmpeg")
    def test_production_applies_finish_without_changing_native_geometry(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            (p/"job.json").write_text(json.dumps({"mode":"pro","width":96,"height":128,
                "fps":12,"sound":None,"shots":[{"kind":"language","source":"scene.json","frames":12}]}))
            def check(tag, look):
                (p/"scene.json").write_text(json.dumps({**BASE,**look}))
                f=p/(tag+".mp4")
                proof=produce(p/"job.json",f)
                raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(f),"-an","-f","rawvideo",
                    "-pix_fmt","rgb24","-threads","1","-"])
                self.assertEqual(len(raw),12*96*128*3)
                return proof["shots"][0], raw
            clean,c=check("clean",{})
            look,l=check("finished",LOOK)
            for key in LOOK:
                self.assertIn(key,look)
            self.assertEqual(look["language_workers"],clean["language_workers"])
            self.assertLess(l[0],60)
            offset=(11*96*128+2*96+2)*3
            self.assertGreater(c[offset+2]-l[offset+2],60)

    def test_arbitrary_drawing_fields_are_not_forwarded(self):
        with tempfile.TemporaryDirectory() as folder:
            for k,v in (("strokes",[]),("file","not-a-worker"),("paper_grain",0),("script","arbitrary")):
                with self.subTest(key=k), self.assertRaisesRegex(ValueError,"language scene keys"):
                    make_scene({**BASE,k:v},folder)
