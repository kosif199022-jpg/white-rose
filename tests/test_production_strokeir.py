import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose import production_strokeir as pressure, produce


def example():
    return {"strokes":[[[20,25,.25,0],[80,25,1.,0]],
                       [[20,60,1.5,1],[80,60,2.5,1]]],
            "source":{"engine":"own test","licence":"own","weights_licence":"none-used"},
            "params":{"smoothing_window":1},"paper":"#ffffff","ink":"#000000"}


class TestTimedInk(unittest.TestCase):
    def test_samples_local_clock_and_pressure(self):
        ir, colors = pressure.prepare(example(), 96, 96, 3)
        frames = list(pressure.canvases(ir,colors,96,96,12,37))
        ink=lambda f,x,y: frames[f].getpixel((x,y))[0]<150
        self.assertFalse(ink(2,20,25))
        self.assertTrue(ink(3,20,25))
        self.assertTrue(ink(6,37,25))
        self.assertFalse(ink(6,50,25))
        self.assertEqual(frames[12].tobytes(),frames[17].tobytes())
        self.assertFalse(ink(17,20,60))
        self.assertTrue(ink(18,20,60))
        self.assertTrue(ink(30,40,64))
        self.assertFalse(ink(30,40,29))
        self.assertEqual(frames[30].tobytes(),frames[36].tobytes())

    def test_pen_up_does_not_form_a_bridge(self):
        spec=example()
        spec["strokes"]=[spec["strokes"][0]+[{"x":80,"y":25,"t":1.1,"pen_down":False}]+spec["strokes"][1]]
        ir,colors=pressure.prepare(spec,96,96,3)
        self.assertEqual(ir["pen_up_points"],1)
        frames=list(pressure.canvases(ir,colors,96,96,12,37))
        self.assertEqual(frames[-1].getpixel((50,42)),(255,255,255))

    def test_rejects_bad_provenance_time_and_extent(self):
        for mode in ("licence","time","extent","nonfinite"):
            with self.subTest(mode=mode):
                s=example()
                if mode=="licence": s["source"]["weights_licence"]="unknown"
                if mode=="time": s["strokes"][1][1][2]=9
                if mode=="extent": s["strokes"][1][1][0]=96
                if mode=="nonfinite": s["strokes"][1][1][0]=float("nan")
                with self.assertRaises(ValueError):
                    pressure.prepare(s,96,96,3)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg required")
    def test_end_to_end_feather(self):
        project=Path(__file__).resolve().parents[1]/"examples/stroke_ir/project.json"
        with tempfile.TemporaryDirectory() as tmp:
            movie=Path(tmp)/"test.mp4"
            result=produce.produce(project,movie)
            p=result["shots"][0]["stroke_ir"]
            self.assertEqual(p["width_mode"],"pressure")
            self.assertEqual((p["first_contact_frame"],p["last_contact_frame"]),(5,90))
            self.assertGreater(p["unique_source_canvases"],65)
            raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(movie),"-an",
                "-f","rawvideo","-pix_fmt","gray","-threads","1","-"])
            stride=360*540
            self.assertEqual(len(raw)//stride,96)
            self.assertGreater(len({hashlib.sha256(raw[i:i+stride]).digest() for i in range(0,len(raw),stride)}),65)
