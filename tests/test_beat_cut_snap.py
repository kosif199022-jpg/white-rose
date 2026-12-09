import json
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest
import wave
from white_rose.beat_cut_snap import choose
from white_rose.produce import produce


class BeatCutSnapTests(unittest.TestCase):
    def test_global_bounds_and_duration(self):
        self.assertEqual(choose([16,19,29],[48,48,48],[16,32,40],3),(16,32,64))
        self.assertEqual(choose([16,19,29],[16,19,29],[16,32,40],3),(16,35,64))
        self.assertEqual(choose([15,13,20],[20,15,25],[16,26],2),(16,28,48))
        self.assertEqual(choose([16,19,29],[48,48,48],[],3),(16,35,64))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
    def test_moves_the_real_cut_but_keeps_movie_length(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            for c in ("red","green","blue"):
                subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i",
                    f"color=c={c}:s=72x128:r=16:d=3","-c:v","libx264","-threads","1",
                    str(folder/f"{c}.mp4")],check=True)
            rate=16000
            samples=bytearray(4*rate*2)
            for j in range(1,8):
                at=j*rate//2
                for i in range(420):
                    struct.pack_into("<h",samples,2*(at+i),
                                     round(17000*(1-i/420)*(1 if i%20<10 else -1)))
            with wave.open(str(folder/"click.wav"),"wb") as w:
                w.setparams((1,2,rate,0,"NONE","not compressed"))
                w.writeframes(samples)
            project=folder/"project.json"
            project.write_text(json.dumps(dict(mode="pro",fps=16,width=72,height=128,
                sound="click.wav",beat_cut_snap={"bpm":120},
                shots=[dict(kind="clip",source=f"{c}.mp4",frames=n)
                       for c,n in zip(("red","green","blue"),(16,19,29))])))
            out=folder/"out.mp4"
            result=produce(project,out)
            self.assertEqual(result["frames"],64)
            self.assertEqual(result["beat_cut_review"]["aligned_count"],2)
            self.assertEqual(result["beat_cut_snap"]["cuts"][1],
                             {"original_frame":35,"new_frame":32,"delta_frames":-3})
            raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(out),"-vf",
                   "select=eq(n\\,31)+eq(n\\,32),scale=2:2","-fps_mode","passthrough",
                   "-pix_fmt","rgb24","-f","rawvideo","-threads","1","-"])
            self.assertEqual(len(raw),24)
            self.assertGreater(raw[1],raw[2])
            self.assertGreater(raw[14],raw[13])
