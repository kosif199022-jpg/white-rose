import json
import math
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from white_rose.produce import produce
from white_rose.native_cad import _read_projection


def run(p, edit=lambda s:None):
    options={"metal":"#e5b774","background":"#182644","stages":[
        {"frame":0,"petals":0},{"frame":8,"petals":6},{"frame":17,"petals":12}]}
    edit(options)
    (p/"stencil.json").write_text(json.dumps(options))
    (p/"project.json").write_text(json.dumps({"mode":"pro","fps":12,"width":160,"height":160,"sound":None,
        "shots":[{"kind":"cad","source":"stencil.json","frames":24}]}))
    return produce(p/"project.json",p/"stencil.mp4")


class CadStencil(unittest.TestCase):
    def test_only_fixed_program_and_bounded_assets(self):
        for edit in [
            lambda s:s.update(source="external.scad"),
            lambda s:s.update(metal="url(https://example.test/)"),
            lambda s:s["stages"][1].update(petals=True),
            lambda s:s["stages"][2].update(frame=8),
        ]:
            with TemporaryDirectory() as f:
                p=Path(f)
                with self.assertRaisesRegex(ValueError,"CAD"):
                    run(p,edit)
                self.assertFalse((p/"stencil.mp4").exists())

    def test_native_projection_parser_keeps_only_bounded_flat_paths(self):
        template='<svg xmlns="http://www.w3.org/2000/svg"><title>test</title><path d="{}"/></svg>'
        with TemporaryDirectory() as f:
            path=Path(f)/"out.svg"
            for text in [template.format("M 0,0 L 2,0 L 0,2 z").replace("<title>","<g/><title>"),
                         template.format("M 0,0 L 32,0 L 0,2 z"),
                         template.format("M 0,0 C 1,1 1,2 2,2 z"),
                         "<!-- not a native prolog -->"+template.format("M 0,0 L 2,0 L 0,2 z")]:
                path.write_text(text)
                with self.subTest(text=text),self.assertRaisesRegex(ValueError,"CAD projection"):
                    _read_projection(path,1)
            path.write_text(template.format("M 0,0 L 2,0 L 0,2 z"))
            shape,n,sha=_read_projection(path,1)
            self.assertEqual((shape,n),("M 0,0 L 2,0 L 0,2 z",3))
            self.assertEqual(len(sha),64)

    @unittest.skipUnless(all(shutil.which(x) for x in ("openscad","inkscape","ffmpeg","ffprobe")),"native CAD render")
    def test_through_holes_and_cuts_in_decoded_video(self):
        with TemporaryDirectory() as f:
            p=Path(f)
            r=run(p)["shots"][0]["cad"]
            self.assertEqual([q["holes"] for q in r["stages"]],[0,7,13])
            self.assertIn("OpenSCAD version",r["runtime"])
            raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(p/"stencil.mp4"),
                  "-f","rawvideo","-pix_fmt","rgb24","-threads","1","-"])
            self.assertEqual(len(raw),24*160*160*3)
            def red(f,x,y):
                return raw[3*((f*160+y)*160+x)]
            self.assertGreater(red(7,80,80),190)
            self.assertLess(red(8,80,80),55)
            # Radius-17 cut at 30 degrees is absent at six petals, present at twelve.
            x=round(80+34*math.cos(math.pi/6))
            y=round(80-34*math.sin(math.pi/6))
            self.assertGreater(red(16,x,y),190)
            self.assertLess(red(17,x,y),55)
            self.assertGreater(red(23,127,80),190)
