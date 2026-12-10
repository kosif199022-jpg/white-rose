"""Test a timed freeze on decoded production frames, not merely an edit plan."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from test_picture_wipe import decode
from white_rose.local_edit import edit
from white_rose.picture_freeze import window
from white_rose.produce import produce


class PictureFreeze(unittest.TestCase):
    def test_strict_bounded_window(self):
        for spec in (None, {"at_frame":True,"frames":3}, {"at_frame":0,"frames":1},
                     {"at_frame":9,"frames":4}, {"at_frame":0,"frames":91},
                     {"at_frame":0,"frames":2,"filter":"unsafe"}):
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                window({"picture_freeze":spec},12)
        spec = {"picture_freeze":{"at_frame":3,"frames":5}}
        self.assertEqual(window(spec,12),(3,8))
        for conflict in ({"hold":2},{"backwards":True}):
            with self.assertRaises(ValueError):
                window(spec,12,**conflict)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"requires FFmpeg")
    def test_freeze_then_resume_picture_without_moving_audio_or_cues(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            dim=96
            stride=dim**2*3
            raw=b"".join(bytes([28+frame*5])*stride for frame in range(36))
            source=root/"motion.mp4"
            subprocess.run(["ffmpeg","-v","error","-f","rawvideo","-pix_fmt","rgb24",
                            "-s","96x96","-r","12","-i","-","-an","-c:v","libx264",
                            "-pix_fmt","yuv420p",str(source)],input=raw,check=True)
            cfg={"mode":"pro","width":dim,"height":dim,"fps":12,
                 "shots":[{"kind":"clip","source":source.name,"frames":18} for _ in range(2)],
                 "words":[{"text":"لحظة صامتة","start_ms":1800,"end_ms":2700}]}
            job=root/"job.json"
            job.write_text(json.dumps(cfg))
            normal=root/"normal.mp4"
            frozen=root/"frozen.mp4"
            baseline=produce(job,normal)
            spec={"at_frame":3,"frames":6}
            cfg["shots"][1]["picture_freeze"]=spec
            job.write_text(json.dumps(cfg))
            report=produce(job,frozen)
            self.assertEqual(report["frames"],36)
            self.assertEqual(report["cut_ranges"],baseline["cut_ranges"])
            self.assertEqual(report["picture_freezes"],
                             [{"shot":2,"source_start_ms":0,"anchor_frame":21,
                               "start_frame":21,"end_frame_exclusive":27}])
            self.assertEqual(normal.with_suffix(".srt").read_bytes(),
                             frozen.with_suffix(".srt").read_bytes())
            audio=["-vn","-f","s16le"]
            self.assertEqual(decode(normal,audio),decode(frozen,audio))
            def levels(p):
                pixels=decode(p,["-an","-pix_fmt","rgb24","-f","rawvideo"])
                return [pixels[i+stride//2] for i in range(0,len(pixels),stride)]
            plain,actual=levels(normal),levels(frozen)
            self.assertGreater(plain[26]-plain[21],15)
            for observed,want in zip(actual,plain[:21]+[plain[21]]*6+plain[27:],strict=True):
                self.assertAlmostEqual(observed,want,delta=3)
            local=root/"local.json"
            local.write_text(json.dumps({"width":dim,"height":dim,"fps":12,
                           "clips":[{"file":source.name,"start_ms":500,"frames":18,
                                     "picture_freeze":spec}]}))
            trim=root/"trim.mp4"
            edit(local,trim)
            for i,v in enumerate(levels(trim)):
                self.assertAlmostEqual(v,28+(6+(3 if 3<=i<9 else i))*5,delta=4)
            cfg["transitions"]=[{"after_shot":1,"type":"dissolve","frames":7}]
            job.write_text(json.dumps(cfg))
            with self.assertRaisesRegex(ValueError,"picture_freeze cannot overlap"):
                produce(job,root/"overlap.mp4")
            self.assertFalse((root/"overlap.mp4").exists())
