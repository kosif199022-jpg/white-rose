import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.produce import produce


SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 128">
<rect x="8" y="15" width="30" height="30" fill="#ff6020" opacity="0.5"/>
<circle cx="72" cy="80" r="12" fill="#ffdf78"/></svg>'''


@unittest.skipUnless(all(shutil.which(c) for c in ("inkscape","ffmpeg","ffprobe")),
                     "needs Inkscape plus FFmpeg")
class VectorOverlay(unittest.TestCase):
    def make(self, p):
        subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i",
                        "color=0x2450a2:s=96x128:r=12:d=2","-c:v","libx264",
                        "-threads","1",str(p/"bg.mp4")], check=True)
        (p/"art.svg").write_text(SVG)
        shot={"kind":"clip","source":"bg.mp4","frames":24,
              "vector_overlay":{"source":"art.svg","start_frame":7,"end_frame_exclusive":19}}
        return {"mode":"pro","width":96,"height":128,"fps":12,"sound":None,"shots":[shot]}

    def run_project(self,p,d):
        (p/"job.json").write_text(json.dumps(d))
        return produce(p/"job.json",p/"out.mp4")

    def test_alpha_and_exact_frame_boundaries(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            r=self.run_project(p,self.make(p))
            v=r["shots"][0]["vector_overlay"]
            self.assertEqual((v["start_frame"],v["end_frame_exclusive"]),(7,19))
            self.assertEqual(v["shape_count"],2)
            data=subprocess.check_output(["ffmpeg","-v","error","-i",str(p/"out.mp4"),
                "-an","-f","rawvideo","-pix_fmt","rgb24","-threads","1","-"])
            self.assertEqual(len(data),24*96*128*3)
            def pixel(f,x,y):
                i=((f*128+y)*96+x)*3
                return data[i:i+3]
            self.assertLess(pixel(6,72,80)[0],55)
            self.assertGreater(pixel(7,72,80)[0],230)
            self.assertGreater(pixel(18,72,80)[0],230)
            self.assertLess(pixel(19,72,80)[0],55)
            self.assertTrue(125<pixel(11,20,30)[0]<165)
            self.assertTrue(all(abs(a-b)<5 for a,b in zip(pixel(3,50,55),pixel(11,50,55))))

    def test_rejects_out_of_range_and_external_art(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            d=self.make(p)
            overlay=d["shots"][0]["vector_overlay"]
            overlay["end_frame_exclusive"]=25
            with self.assertRaisesRegex(ValueError,"vector_overlay"):
                self.run_project(p,d)
            overlay["end_frame_exclusive"]=19
            overlay["source"]=str(p/"art.svg")
            with self.assertRaisesRegex(ValueError,"vector_overlay"):
                self.run_project(p,d)
            self.assertFalse((p/"out.mp4").exists())

    def test_rejects_unsupported_mix_and_canvas(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            d=self.make(p)
            d["shots"][0]["reading_hold_frames"]=3
            with self.assertRaisesRegex(ValueError,"vector_overlay"):
                self.run_project(p,d)
            d["shots"][0].pop("reading_hold_frames")
            d["width"]=128
            with self.assertRaisesRegex(ValueError,"match the project canvas"):
                self.run_project(p,d)
            self.assertFalse((p/"out.mp4").exists())

    def test_short_source_is_not_padded_by_the_overlay(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            d=self.make(p)
            subprocess.run(["ffmpeg","-v","error","-i",str(p/"bg.mp4"),
                "-frames:v","12","-c:v","copy",str(p/"short.mp4")],check=True)
            d["shots"][0]["source"]="short.mp4"
            with self.assertRaisesRegex(ValueError,"requested number of frames"):
                self.run_project(p,d)
            self.assertFalse((p/"out.mp4").exists())
