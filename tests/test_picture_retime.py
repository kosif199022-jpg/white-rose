"""Exercise variable picture cadence against decoded frames and parallel audio."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from test_picture_wipe import decode
from white_rose.local_edit import edit
from white_rose.picture_retime import plan
from white_rose.produce import produce


class PictureRetime(unittest.TestCase):
    def test_rejects_ambiguous_or_overbudget_plans(self):
        for row in ({"frames":True,"speed":"half"}, {"frames":18,"speed":2},
                    {"frames":17,"speed":"half"}, {"frames":18,"speed":"normal"},
                    {"frames":18,"speed":"half","note":"unknown"}):
            with self.subTest(row=row), self.assertRaises(ValueError):
                plan({"picture_retime":[row]},18,96,96)
        base={"picture_retime":[{"frames":96,"speed":"double"}]}
        with self.assertRaisesRegex(ValueError,"smaller"):
            plan(base,96,1080,1920)
        for conflict in ({"picture_freeze":{}},{"reframe_9_16":{}},{"vector_overlay":{}},
                         {"grade":{"auto":{}}},{"reverse_picture":True},{"reading_hold_frames":2}):
            with self.subTest(conflict=conflict), self.assertRaisesRegex(ValueError,"conflict"):
                plan({**base,**conflict},96,96,96)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"requires FFmpeg")
    def test_production_retime_changes_only_picture_sampling(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); dim=96; stride=dim*dim*3
            src=root/"motion.mp4"
            subprocess.run(["ffmpeg","-v","error","-f","rawvideo","-pix_fmt","rgb24",
                            "-s","96x96","-r","12","-i","-","-an","-c:v","libx264",
                            "-pix_fmt","yuv420p",str(src)],
                           input=b"".join(bytes([28+f*5])*stride for f in range(38)),check=True)
            cfg={"mode":"pro","width":dim,"height":dim,"fps":12,
                 "shots":[{"kind":"clip","source":src.name,"frames":18} for _ in range(2)],
                 "words":[{"text":"لحظة ثم انطلاق","start_ms":400,"end_ms":2200}]}
            path=root/"project.json"; baseline=root/"baseline.mp4"; output=root/"ramp.mp4"
            path.write_text(json.dumps(cfg))
            original=produce(path,baseline)
            spans=[{"frames":4,"speed":"normal"},{"frames":5,"speed":"half"},{"frames":9,"speed":"double"}]
            cfg["shots"][0]["picture_retime"]=spans
            path.write_text(json.dumps(cfg))
            report=produce(path,output)
            self.assertEqual(report["cut_ranges"],original["cut_ranges"])
            self.assertEqual(report["frames"],36)
            self.assertEqual([s["source_start_frame"] for s in report["picture_retimes"][0]["segments"]],[0,4,7])
            self.assertEqual([s["source_end_frame_exclusive"] for s in report["picture_retimes"][0]["segments"]],[4,7,25])
            self.assertEqual(output.with_suffix(".srt").read_bytes(),baseline.with_suffix(".srt").read_bytes())
            audio=["-vn","-f","s16le"]
            self.assertEqual(decode(output,audio),decode(baseline,audio))
            def values(p):
                b=decode(p,["-an","-pix_fmt","rgb24","-f","rawvideo"])
                return [b[i+stride//2] for i in range(0,len(b),stride)]
            seq=[0,1,2,3,4,4,5,5,6,*range(7,25,2)]
            for v,sample in zip(values(output),seq+list(range(18)),strict=True):
                self.assertAlmostEqual(v,28+sample*5,delta=4)
            local=root/"local.json"; out=root/"trim.mp4"
            conf={"width":96,"height":96,"fps":12,"clips":[{"file":src.name,"frames":18,
                   "start_ms":500,"picture_retime":spans}]}
            local.write_text(json.dumps(conf))
            edit(local,out)
            for v,sample in zip(values(out),seq,strict=True):
                self.assertAlmostEqual(v,28+(6+sample)*5,delta=4)
            # At exactly the end of the source, the final slow frame is doubled.
            conf["clips"][0].update(start_ms=3000,frames=4,picture_retime=[{"frames":4,"speed":"half"}])
            local.write_text(json.dumps(conf))
            tail=root/"tail.mp4"
            edit(local,tail)
            for v,sample in zip(values(tail),[36,36,37,37],strict=True):
                self.assertAlmostEqual(v,28+sample*5,delta=4)
            conf["clips"][0].update(start_ms=1500,frames=18,picture_retime=spans)
            local.write_text(json.dumps(conf))
            with self.assertRaisesRegex(ValueError,"exceeds source duration"):
                edit(local,root/"too-short.mp4")
