import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose import clip_reframe
from white_rose.produce import produce


class LocalReframeTests(unittest.TestCase):
    def test_limits_and_opt_in(self):
        spec={"from":[0,.5],"to":[1,.5]}
        normal=clip_reframe.prepare(spec,144,256,32)
        self.assertEqual(normal["to"],[1,.5])
        for bad,w,h,n in ((spec,256,144,32), (spec,144,256,1),
                         ({"from":[False,.5]},144,256,32),
                         ({"from":["0:bad",.5]},144,256,32),
                         ({"from":[1.1,.5]},144,256,32)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                clip_reframe.prepare(bad,w,h,n)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg needed")
    def test_reframe_fills_output_and_pans_from_red_to_blue(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp); clip=d/"wide.mp4"
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=red:s=360x192:r=16",
                            "-vf","drawbox=x=180:y=0:w=180:h=192:color=blue:t=fill",
                            "-frames:v","32","-c:v","libx264","-threads","1",str(clip)],check=True)
            project={"width":144,"height":256,"fps":16,"mode":"pro","sound":None,
                     "shots":[{"kind":"clip","frames":32,"source":"wide.mp4",
                               "reframe_9_16":{"from":[0,.5],"to":[1,.5]}}]}
            (d/"job.json").write_text(json.dumps(project))
            out=d/"tall.mp4"
            r=produce(d/"job.json",out)
            self.assertTrue(r["decode_verified"])
            self.assertEqual(r["clip_reframes"][0]["active_frames"],32)
            self.assertEqual(r["clip_reframes"][0]["from"],[0,.5])
            pixels=subprocess.check_output(["ffmpeg","-v","error","-i",str(out),"-f","rawvideo",
                                            "-pix_fmt","rgb24","-threads","1","-"])
            size=144*256*3
            self.assertEqual(len(pixels),size*32)
            def at(n,x,y):
                k=n*size+(y*144+x)*3
                return tuple(pixels[k:k+3])
            for y in (3,253):
                self.assertGreater(at(0,72,y)[0],220)
                self.assertGreater(at(31,72,y)[2],220)
            self.assertGreater(at(16,8,128)[0],200)
            self.assertGreater(at(16,136,128)[2],200)

    def test_hold_window_does_not_extend_pan(self):
        f=clip_reframe.crop_filter(clip_reframe.prepare({"from":[0,.5],"to":[1,.5]},144,256,16))
        self.assertIn("n/15",f)
