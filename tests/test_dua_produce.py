from pathlib import Path
import shutil
import tempfile
import unittest

from test_dua_background import ff
from test_dua_layers import write_plate
from white_rose.dua_produce import produce, GateError
from white_rose.dua_delivery import _sound


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class ProduceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp=tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root=Path(tmp.name)
        cls.audio,cls.blue,cls.red,cls.outro = [cls.root/p for p in
                                               ("audio.m4a","blue.mp4","red.mp4","outro.mp4")]
        ff("-f","lavfi","-i","sine=f=804:r=32000:d=0.48","-c:a","aac",cls.audio)
        for color,path in (("blue",cls.blue),("red",cls.red)):
            ff("-f","lavfi","-i",f"color=c={color}:s=144x256:r=25:d=0.24",
               "-c:v","libx264","-threads","2",path)
        ff("-f","lavfi","-i","color=c=green:s=1080x1920:r=25:d=0.16",
           "-pix_fmt","yuv420p","-c:v","libx264","-threads","2",cls.outro)
        cls.plate=cls.root/"approved.png"
        write_plate(cls.plate,(255,255,0,255))
        cls.layers=[{"path":cls.plate,"start_frame":2,"end_frame":9}]

    def test_end_to_end_preserves_body_tail_and_all_original_audio(self):
        out=self.root/"final.mp4"
        proof=produce(self.audio,[self.blue,self.red],[6,6],self.layers,self.outro,out,page_copy=True)
        self.assertEqual([proof["delivery"][x] for x in ("body_frames","final_frames","outro_frames")],
                         [12,16,4])
        self.assertEqual(len(proof["background"]["shots"]),2)
        self.assertTrue(all(proof["delivery"]["checks"].values()),proof["delivery"])
        self.assertEqual(_sound(str(self.audio)),_sound(str(out)))
        pix=ff("-i",out,"-vf","crop=2:2:12:12","-pix_fmt","rgb24","-f","rawvideo","-")
        self.assertEqual(len(pix),16*12)
        colors=[tuple(pix[i*12:i*12+3]) for i in range(16)]
        self.assertGreater(colors[0][2],180)
        self.assertTrue(colors[2][0]>180 and colors[2][1]>180)
        self.assertGreater(colors[9][0],180)
        self.assertGreater(colors[12][1],100)

    def test_incompatible_outro_does_not_save_any_result(self):
        out=self.root/"incompatible.mp4"
        with self.assertRaisesRegex(GateError,"1080x1920"):
            produce(self.audio,[self.blue,self.red],[6,6],self.layers,self.red,out)
        self.assertFalse(out.exists())

    def test_alternate_frame_rates_keep_frame_clock(self):
        for fps in (24,30):
            with self.subTest(fps=fps):
                src=self.root/f"source{fps}.mp4"
                tail=self.root/f"tail{fps}.mp4"
                snd=self.root/f"sound{fps}.m4a"
                out=self.root/f"full{fps}.mp4"
                ff("-f","lavfi","-i",f"color=c=blue:s=144x256:r={fps}:d=0.5",
                   "-c:v","libx264","-threads","2",src)
                ff("-f","lavfi","-i",f"color=c=green:s=1080x1920:r={fps}:d=0.3",
                   "-pix_fmt","yuv420p","-c:v","libx264","-threads","2",tail)
                ff("-f","lavfi","-i","sine=f=723:r=32000:d=0.5","-c:a","aac",snd)
                r=produce(snd,[src],[fps//2],self.layers,tail,out,fps=fps)
                self.assertEqual(r["delivery"]["body_frames"],fps//2)
                self.assertTrue(r["delivery"]["ok"])
