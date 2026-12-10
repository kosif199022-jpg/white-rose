import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose import aac_preserve, produce, stroke_overlay


def spec():
    return {"strokes":[[[16,30,.4,0],[78,30,1.5,1]]],
            "source":{"engine":"authored test","licence":"own","weights_licence":"none-used"},
            "params":{"smoothing_window":1},"ink":"#fffaaa"}


class OverlayTests(unittest.TestCase):
    def test_rejects_paper_bad_provenance_or_out_of_shot(self):
        for change in ({"paper":"#ffffff"},{"source":{"engine":"unknown"}},
                       {"strokes":[[[10,10,0],[80,80,3.0]]]}):
            with self.subTest(change=change),self.assertRaises(ValueError):
                stroke_overlay.prepare({**spec(),**change},96,96,12,24)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg required")
    def test_motion_ink_and_aac_end_to_end(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            def ff(*args):
                return subprocess.check_output(["ffmpeg","-v","error","-nostdin",*map(str,args)])
            ff("-f","lavfi","-i","testsrc2=size=96x96:rate=12:duration=2","-c:v","libx264",root/"plate.mp4")
            ff("-f","lavfi","-i","sine=frequency=330:sample_rate=48000:duration=2","-c:a","aac",root/"sound.m4a")
            (root/"ink.json").write_text(json.dumps(spec()))
            project={"mode":"pro","width":96,"height":96,"fps":12,"sound":"sound.m4a",
                     "shots":[{"source":"plate.mp4","kind":"clip","frames":24}]}
            def run(name):
                p=root/"project.json"; p.write_text(json.dumps(project))
                return produce.produce(p,root/name)
            run("before.mp4")
            project["shots"][0]["stroke_overlay"]="ink.json"
            result=run("after.mp4")
            metadata=result["shots"][0]["stroke_overlay"]
            self.assertEqual(metadata["first_visible_frame"],5)
            self.assertGreater(metadata["distinct_alpha_frames"],10)
            self.assertEqual(aac_preserve._packet_values(aac_preserve._probe(shutil.which("ffprobe"),root/"sound.m4a",packets=True)),
                             aac_preserve._packet_values(aac_preserve._probe(shutil.which("ffprobe"),root/"after.mp4",packets=True)))
            def luma(name):
                return ff("-i",root/name,"-an","-f","rawvideo","-pix_fmt","gray","-threads",1,"-")
            before,after=luma("before.mp4"),luma("after.mp4")
            self.assertEqual(len(after),24*96*96)
            def sample(raw,f,x,y): return raw[f*96*96+y*96+x]
            for f in (0,6,18,23):
                for x,y in ((5,5),(85,80),(20,62)):
                    self.assertLess(abs(sample(before,f,x,y)-sample(after,f,x,y)),16)
            self.assertLess(abs(sample(before,0,72,30)-sample(after,0,72,30)),16)
            self.assertGreater(sample(after,23,72,30)-sample(before,23,72,30),35)
            project["shots"][0]["picture_retime"]=[]
            with self.assertRaisesRegex(ValueError,"stroke_overlay|picture_retime"):
                run("reject.mp4")
