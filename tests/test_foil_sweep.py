"""Prove an actual moving highlight without lighting adjacent objects."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from PIL import Image
from white_rose.foil_sweep import apply, prepare
from white_rose.produce import produce

SPEC = dict(region=[.15,.20,.85,.62],start_frame=4,end_frame=28,
            angle_deg=0,half_band=.12,luma_floor=.35,strength=.80)


@unittest.skipUnless(importlib.util.find_spec("numpy"), "requires NumPy")
class FoilSweep(unittest.TestCase):
    def test_guards_and_exact_unlit_regions(self):
        for change in [{"region":[0,0,.03,.2]}, {"angle_deg":181},
                       {"strength":True}, {"end_frame":7}, {"luma_floor":float("nan")}]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                prepare({**SPEC, **change},100,100,30)
        fx=prepare(SPEC,100,100,30)
        plate=Image.new("RGB",(100,100),(155,112,65))
        plate.paste((30,40,50),(48,35,52,46))
        raw=plate.tobytes()
        self.assertEqual(apply(raw,100,100,4,fx),raw)
        self.assertEqual(apply(raw,100,100,28,fx),raw)
        processed=Image.frombytes("RGB",(100,100),apply(raw,100,100,16,fx))
        self.assertGreater(processed.getpixel((49,50))[1],190)
        self.assertEqual(processed.getpixel((49,40)),plate.getpixel((49,40)))
        self.assertEqual(processed.getpixel((49,70)),plate.getpixel((49,70)))
        self.assertEqual(processed.getpixel((95,50)),plate.getpixel((95,50)))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
    def test_real_output_moves_left_to_right(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)
            strokes=[dict(points=[[20,y],[79,y]],radius=8,color="#a87947") for y in (39,75)]
            scene=dict(width=100,height=100,frames=32,fps=16,background="#141c24",
                       grain=0,strokes=strokes,foil_sweep=SPEC)
            plan=dict(mode="pro",width=100,height=100,fps=16,sound=None,
                      shots=[dict(kind="draw",source="shot.json",frames=32)])
            (p/"shot.json").write_text(json.dumps(scene))
            (p/"job.json").write_text(json.dumps(plan))
            out=p/"foil.mp4"
            report=produce(p/"job.json",out)
            self.assertEqual(report["frames"],32)
            self.assertEqual(report["shots"][0]["foil_sweep"]["mode"],"localized_foil_reflection")
            data=subprocess.check_output(["ffmpeg","-v","error","-i",str(out),"-an",
                                          "-pix_fmt","rgb24","-f","rawvideo","-"])
            self.assertEqual(len(data),32*100*100*3)
            def green(frame,x,y):
                return data[3*(frame*10000+y*100+x)+1]
            for f,x,unlit in [(11,31,68),(21,68,31)]:
                self.assertGreater(green(f,x,39)-green(2,x,39),48)
                self.assertLess(abs(green(f,unlit,39)-green(2,unlit,39)),9)
                self.assertLess(abs(green(f,x,75)-green(2,x,75)),9)
            self.assertLess(abs(green(31,31,39)-green(2,31,39)),9)
