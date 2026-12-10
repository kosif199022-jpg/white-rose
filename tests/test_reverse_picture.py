"""Validate reversal from real exported RGB pixels and audible timeline."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.local_edit import edit
from white_rose.produce import produce
from white_rose.reverse_picture import enabled
from test_picture_wipe import decode


class ReversePicture(unittest.TestCase):
    def test_window_validation(self):
        for flag, width, height, frames, hold in [(1,96,96,16,0),(True,96,96,16,3),
                                                   (True,96,96,1,0),(True,1080,1920,96,0)]:
            with self.subTest(flag=flag, frames=frames, hold=hold), self.assertRaises(ValueError):
                enabled({"reverse_picture":flag},width,height,frames,hold)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"requires FFmpeg")
    def test_production_audio_and_caption_timing_and_local_selected_trim(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            w=h=96
            # A constant but distinct gray level in each synthetic source frame.
            raw = bytes(v for frame in range(36) for v in [28+frame*5]*(w*h*3))
            source=root/"gradient.mp4"
            subprocess.run(["ffmpeg","-v","error","-f","rawvideo","-pix_fmt","rgb24",
                            "-s","96x96","-r","12","-i","-","-an","-c:v","libx264",
                            "-pix_fmt","yuv420p",str(source)],input=raw,check=True)
            cfg={"mode":"pro","width":96,"height":96,"fps":12,
                 "shots":[{"kind":"clip","source":source.name,"frames":18},
                          {"kind":"clip","source":source.name,"frames":18}],
                 "words":[{"text":"المشهد الثاني","start_ms":1600,"end_ms":2400}]}
            job=root/"job.json"
            job.write_text(json.dumps(cfg))
            a=root/"regular.mp4"
            b=root/"reversed.mp4"
            produce(job,a)
            cfg["shots"][0]["reverse_picture"]=True
            job.write_text(json.dumps(cfg))
            report=produce(job,b)
            self.assertEqual(report["frames"],36)
            self.assertEqual(report["picture_reversals"],
                             [{"shot":1,"source_start_ms":0,"start_frame":0,"end_frame_exclusive":18,
                               "direction":"reverse"}])
            self.assertEqual(a.with_suffix(".srt").read_bytes(),b.with_suffix(".srt").read_bytes())
            self.assertEqual(decode(a,["-vn","-f","s16le"]),decode(b,["-vn","-f","s16le"]))
            def levels(p):
                data=decode(p,["-an","-pix_fmt","rgb24","-f","rawvideo"])
                return [data[i+3*(48*96+48)] for i in range(0,len(data),96*96*3)]
            old,new=levels(a),levels(b)
            self.assertGreater(old[17]-old[0],75)
            self.assertEqual(len(new),36)
            for x,y in zip(old[:18][::-1]+old[18:],new,strict=True):
                self.assertAlmostEqual(x,y,delta=3)
            local=root/"local.json"
            local.write_text(json.dumps({"width":96,"height":96,"fps":12,
                                          "clips":[{"file":source.name,"start_ms":500,
                                                    "frames":18,"reverse_picture":True}]}))
            out=root/"trim.mp4"
            edit(local,out)
            trim=levels(out)
            self.assertEqual(len(trim),18)
            for v,f in zip(trim,range(23,5,-1),strict=True):
                self.assertAlmostEqual(v,28+f*5,delta=4)
