from pathlib import Path
import shutil
import struct
import tempfile
import unittest
import zlib

from test_dua_background import ff
from white_rose.dua_background import render as backgrounds
from white_rose.dua_layers import GateError, render


def write_plate(path, pixel, *, alpha=True):
    w,h=1080,1920
    def chunk(tag, data):
        return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data))
    color = 6 if alpha else 2
    cols = 4 if alpha else 3
    # 100x100 swatch on the transparent full-size artwork.
    row = bytes(pixel[:cols])*100 + bytes(cols*(w-100))
    raw = (b"\0"+row)*100 + ((b"\0")+bytes(cols*w))*(h-100)
    header = struct.pack(">IIBBBBB",w,h,8,color,0,0,0)
    path.write_bytes(bytes.fromhex("89504e470d0a1a0a")+chunk(b"IHDR",header)
                     +chunk(b"IDAT",zlib.compress(raw))+chunk(b"IEND",b""))


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class OverlayTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root=Path(tmp.name)
        audio,scene,cls.track = [cls.root/x for x in ("audio.m4a","scene.mp4","bg.mp4")]
        ff("-f","lavfi","-i","sine=f=500:r=32000:d=0.48","-c:a","aac",audio)
        ff("-f","lavfi","-i","color=c=blue:s=144x256:r=25:d=0.48","-c:v","libx264",scene)
        backgrounds(audio,[scene],[12],cls.track)
        cls.red,cls.green,cls.opaque = [cls.root/x for x in ("red.png","green.png","opaque.png")]
        write_plate(cls.red,(255,0,0,255))
        write_plate(cls.green,(0,255,0,255))
        write_plate(cls.opaque,(0,255,0,255),alpha=False)

    def test_rendered_ranges_and_order_with_unchanged_audio(self):
        out=self.root/"finished.mp4"
        result=render(self.track,[{"path":self.red,"start_frame":0,"end_frame":4},
                                  {"path":self.green,"start_frame":2,"end_frame":6}],out)
        self.assertTrue(result["audio_unchanged"])
        self.assertEqual(result["frames"],12)
        raw=ff("-i",out,"-vf","crop=2:2:12:12","-pix_fmt","rgb24","-f","rawvideo","-")
        self.assertEqual(len(raw),12*12)
        actual=[max(range(3),key=lambda c:raw[i*12+c]) for i in range(12)]
        self.assertEqual(actual,[0,0,1,1,1,1,2,2,2,2,2,2])
        clear=ff("-i",out,"-vf","crop=2:2:500:500","-pix_fmt","rgb24","-f","rawvideo","-")
        self.assertEqual([max(range(3),key=lambda c:clear[i*12+c]) for i in range(12)],[2]*12)

    def test_reject_wrong_frame_window(self):
        out=self.root/"late.mp4"
        with self.assertRaisesRegex(GateError,"window"):
            render(self.track,[{"path":self.red,"start_frame":3,"end_frame":13}],out)
        self.assertFalse(out.exists())

    def test_reject_missing_alpha(self):
        out=self.root/"opaque.mp4"
        with self.assertRaisesRegex(GateError,"RGBA"):
            render(self.track,[{"path":self.opaque,"start_frame":0,"end_frame":3}],out)
        self.assertFalse(out.exists())
