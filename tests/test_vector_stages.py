import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.produce import produce


STAGES=[{"frame":0,"visible_layers":1},{"frame":7,"visible_layers":2},{"frame":15,"visible_layers":3}]
SVG='''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 128">
<rect width="96" height="128" fill="#213248"/>
<g><circle cx="24" cy="36" r="13" fill="#f4a931"/><path d="M 10 65 H 37" stroke="#be9469"/></g>
<g><circle cx="69" cy="83" r="13" fill="#57d6b4"/></g></svg>'''


def export(p,stages,kind="vector"):
    (p/"scene.svg").write_text(SVG)
    j={"mode":"pro","width":96,"height":128,"fps":12,"sound":None,
       "shots":[{"kind":kind,"source":"scene.svg","frames":24,"vector_stages":stages}]}
    (p/"job.json").write_text(json.dumps(j))
    return produce(p/"job.json",p/"out.mp4")


@unittest.skipUnless(all(shutil.which(c) for c in ("inkscape","ffmpeg","ffprobe")),"needs Inkscape plus FFmpeg")
class VectorStages(unittest.TestCase):
    def test_stage_boundaries_with_native_svg_rasters_and_stable_positions(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            r=export(p,STAGES)
            v=r["shots"][0]["vector"]
            self.assertEqual([(s["start_frame"],s["end_frame_exclusive"],s["visible_layers"])
                              for s in v["stages"]],[(0,7,1),(7,15,2),(15,24,3)])
            self.assertEqual(v["raster_png_sha256"],v["stages"][-1]["png_sha256"])
            self.assertEqual(len({s["png_sha256"] for s in v["stages"]}),3)
            data=subprocess.check_output(["ffmpeg","-v","error","-i",str(p/"out.mp4"),"-an",
                                          "-f","rawvideo","-pix_fmt","rgb24","-threads","1","-"])
            self.assertEqual(len(data),24*96*128*3)
            def pixel(frame,x,y,c):
                return data[((frame*128+y)*96+x)*3+c]
            self.assertLess(pixel(6,24,36,0),50)
            self.assertGreater(pixel(7,24,36,0),225)
            self.assertLess(pixel(14,69,83,1),65)
            self.assertGreater(pixel(15,69,83,1),185)
            self.assertLess(abs(pixel(7,24,36,0)-pixel(23,24,36,0)),5)

    def test_rejects_wrong_stages_and_other_shot_kinds(self):
        cases=[(STAGES,"draw"),(STAGES[:-1],"vector"),([STAGES[1],STAGES[2]],"vector"),
               ([STAGES[0],{**STAGES[1],"frame":0},STAGES[2]],"vector"),
               ([STAGES[0],{**STAGES[1],"visible_layers":True},STAGES[2]],"vector")]
        for stages,kind in cases:
            with self.subTest(stages=stages,kind=kind),tempfile.TemporaryDirectory() as folder:
                p=Path(folder)
                with self.assertRaisesRegex(ValueError,"vector_stages"):
                    export(p,stages,kind)
                self.assertFalse((p/"out.mp4").exists())
