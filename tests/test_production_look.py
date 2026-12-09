"""Check actual warm and cool pixels without changing audio or the timeline."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose import look_grade, production_look
from white_rose.produce import produce


class ProductionLook(unittest.TestCase):
    def test_input_is_numeric_and_embedded_only(self):
        for config in ({"lut":"/tmp/user.cube"}, {"knobs":{"temperature":"45"}},
                       {"knobs":{"temperature":True}}, {"mood":"not-a-mood"}):
            with self.subTest(config=config), self.assertRaises(ValueError):
                production_look.compile_grade(config)
        self.assertIsNone(production_look.compile_grade({"knobs":{"contrast":0}}))
        cube, proof = production_look.compile_grade({"knobs":{"temperature":60}})
        self.assertEqual(proof["changed"], ["temperature"])
        values = cube.splitlines()
        self.assertEqual(len(values), 1+17**3)
        expected = look_grade.grade_pixel((255, 0, 0), {"temperature":60})
        self.assertEqual(values[17], " ".join(f"{x/255:.8f}" for x in expected))

    @unittest.skipUnless(all(shutil.which(x) for x in ("ffmpeg","ffprobe")), "FFmpeg tools required")
    def test_opposite_looks_in_real_video(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/"scene.json").write_text(json.dumps({
                "width":120,"height":120,"background":"#606060","paper_grain":0,"strokes":[]}))
            job={"mode":"pro","width":120,"height":160,"fps":16,"sound":"synthetic",
                 "words":[{"start_ms":250,"end_ms":1600,"text":"ثبات الكلام"}]}
            job["shots"]=[
                {"kind":"draw","source":"scene.json","frames":16,
                 "grade":{"knobs":{"temperature":80}}},
                {"kind":"draw","source":"scene.json","frames":16,
                 "grade":{"knobs":{"temperature":-80}}}]
            config=p/"project.json"; config.write_text(json.dumps(job))
            out=p/"looks.mp4"
            r=produce(config,out)
            self.assertEqual(r["frames"],32)
            self.assertTrue(r["decode_verified"])
            self.assertEqual([x["shot"] for x in r["shot_looks"]],[0,1])
            self.assertNotEqual(*[x["cube_sha256"] for x in r["shot_looks"]])
            self.assertIn("00:00:00,250 --> 00:00:01,600",out.with_suffix(".srt").read_text("utf8"))
            raw=subprocess.check_output([shutil.which("ffmpeg"),"-v","error","-i",str(out),
                 "-an","-f","rawvideo","-pix_fmt","rgb24","-threads","1","-"])
            stride=120*160*3
            self.assertEqual(len(raw),32*stride)
            def rgb(frame,x,y):
                i=frame*stride+(y*120+x)*3
                return tuple(raw[i:i+3])
            warm=rgb(8,60,80); cool=rgb(24,60,80)
            self.assertGreater(warm[0]-warm[2],18)
            self.assertGreater(cool[2]-cool[0],18)
            self.assertLess(max(rgb(8,60,4)),4)
            self.assertLess(max(rgb(24,60,4)),4)
