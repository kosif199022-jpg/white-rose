import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.local_draw import render
from white_rose.produce import produce


SCENE = {"width":96,"height":128,"background":"#c8b090","paper_grain":0,"strokes":[]}
LOOK = {"center":[.70,.40],"clear_radius":[.15,.18],"feather":2,"strength":.65}


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
class EdgeVignette(unittest.TestCase):
    def test_export_preserves_subject_and_darkens_opposite_edges(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            job = {"mode":"pro","width":96,"height":128,"fps":12,"sound":"synthetic",
                   "shots":[{"kind":"draw","source":"scene.json","frames":12}]}
            (p/"job.json").write_text(json.dumps(job))
            def export(name, strength):
                (p/"scene.json").write_text(json.dumps({**SCENE,"edge_vignette":{**LOOK,"strength":strength}}))
                out=p/(name+".mp4")
                proof=produce(p/"job.json",out)
                data=subprocess.check_output(["ffmpeg","-v","error","-i",str(out),"-an",
                                              "-frames:v","1","-pix_fmt","rgb24","-threads","1",
                                              "-f","rawvideo","-"])
                return proof,data
            proof,fx=export("look",.65)
            _,ref=export("plain",0)
            self.assertEqual(len(fx),96*128*3)
            self.assertEqual(proof["shots"][0]["edge_vignette"]["center"],[.7,.4])
            self.assertEqual(proof["frames"],12)
            def red(buf,x,y):
                return buf[(y*96+x)*3]
            self.assertLessEqual(abs(red(ref,67,51)-red(fx,67,51)),3)
            self.assertGreater(red(ref,3,51)-red(fx,3,51),95)
            self.assertGreater(red(fx,88,51)-red(fx,3,51),72)

    def test_rejects_invalid_optics_before_export(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            src,out=p/"scene.json",p/"out.mp4"
            for bad in ({"center":[1.1,.4]},{"strength":True},{"clear_radius":[0,.4]},
                        {"feather":0},{"unknown":1}):
                with self.subTest(bad=bad):
                    src.write_text(json.dumps({**SCENE,"edge_vignette":{**LOOK,**bad}}))
                    with self.assertRaisesRegex(ValueError,"edge_vignette"):
                        render(src,out)
                    self.assertFalse(out.exists())
