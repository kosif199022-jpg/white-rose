import shutil
import tempfile
from pathlib import Path
import unittest
from PIL import Image,ImageDraw

from test_dua_background import ff
from white_rose.dua_delivery import GateError
from white_rose.dua_track import track
from white_rose.dua_background import render as background
from white_rose.dua_layers import render as overlay


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class TrackTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp=tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root=Path(tmp.name)
        cls.key=cls.root/"plate.png"
        cls.ink=Image.new("RGBA",(42,36))
        d=ImageDraw.Draw(cls.ink)
        palette=[(235,202,35,255),(255,140,25,255),(250,230,225,255),
                 (204,81,89,255),(78,219,180,255)]
        for j in range(6):
            for i in range(7):
                d.rectangle((i*6,j*6,i*6+5,j*6+5),fill=palette[(i*i+j*3+i*j)%5])
        plate=Image.new("RGBA",(1080,1920))
        plate.alpha_composite(cls.ink,(350,250))
        plate.save(cls.key)
        cls.shifts=[(-10,-8),(-6,-6),(-2,-2),(2,0),(6,4),(10,8)]
        cls.ref=cls.source("moving",[(p,) for p in cls.shifts])
        cls.duplicate=cls.source("double",[((-23,0),(23,0))]*2)
        cls.missing=cls.source("missing",[(),()])

    @classmethod
    def source(cls,name,items):
        cache=cls.root/name
        cache.mkdir()
        for i,layer in enumerate(items):
            canvas=Image.new("RGBA",(1080,1920),(17+(i%5),27,60,255))
            for x,y in layer:
                canvas.alpha_composite(cls.ink,(350+x,250+y))
            canvas.convert("RGB").save(cache/f"{i:04d}.png")
        path=cls.root/(name+".mp4")
        ff("-framerate","25","-i",str(cache/"%04d.png"),"-threads","2",
           "-c:v","libx264","-pix_fmt","yuv420p","-crf","14",path)
        return path

    def test_measures_moving_plate_in_decoded_frames(self):
        r=track(self.ref,self.key,0,6,radius=24)
        self.assertEqual(r["measured_frames"],6)
        for m,(x,y) in zip(r["layer"]["motion"],self.shifts):
            self.assertAlmostEqual(m["x"],x,delta=1)
            self.assertAlmostEqual(m["y"],y,delta=1)

    def test_track_report_drives_actual_repaint_against_a_new_background(self):
        r=track(self.ref,self.key,0,6,radius=24)
        audio=self.root/"approved.m4a"
        scene=self.root/"replacement.mp4"
        bg=self.root/"replacement-audio.mp4"
        out=self.root/"motion-repaint.mp4"
        ff("-f","lavfi","-i","sine=f=440:r=32000:d=0.24","-c:a","aac",audio)
        ff("-f","lavfi","-i","color=c=blue:s=144x256:r=25:d=0.24","-c:v","libx264",scene)
        background(audio,[scene],[6],bg)
        layer={**r["layer"],"path":self.key}
        proof=overlay(bg,[layer],out)
        self.assertTrue(proof["audio_unchanged"])
        bytes_=ff("-i",out,"-vf","crop=100:80:320:220","-pix_fmt","rgb24","-f","rawvideo","-")
        unit=100*80*3
        self.assertEqual(len(bytes_),unit*6)
        for i,(x,y) in enumerate(self.shifts):
            a=bytes_[i*unit:(i+1)*unit]
            points=[j for j in range(100*80) if a[j*3]>130 and a[j*3+1]>70]
            self.assertGreater(len(points),500)
            self.assertAlmostEqual(min(j%100 for j in points),x+30,delta=2)
            self.assertAlmostEqual(min(j//100 for j in points),y+30,delta=2)

    def test_continuous_header_beyond_old_24_frame_limit(self):
        shifts=[(i-14,((i//4)%4)*2) for i in range(30)]
        ref=self.source("continuous",[(p,) for p in shifts])
        r=track(ref,self.key,0,30,radius=21)
        self.assertEqual(r["measured_frames"],30)
        for m,(x,y) in zip(r["layer"]["motion"],shifts):
            self.assertAlmostEqual(m["x"],x,delta=1)
            self.assertAlmostEqual(m["y"],y,delta=1)
        # Reject a wide crop before decoding it, even with individually valid
        # duration, radius and footprint bounds.
        wide=self.root/"wide.png"
        plate=Image.new("RGBA",(1080,1920))
        d=ImageDraw.Draw(plate)
        d.rectangle((80,250,95,265),fill=(255,120,0,255))
        d.rectangle((954,784,969,799),fill=(190,235,240,255))
        plate.save(wide)
        with self.assertRaisesRegex(GateError,"48 MiB"):
            track(ref,wide,0,30,radius=42)
        audio=self.root/"continued.m4a"
        scene=self.root/"continued-bg.mp4"
        bg=self.root/"continued-audio.mp4"
        out=self.root/"continued-repaint.mp4"
        ff("-f","lavfi","-i","sine=f=440:r=32000:d=1.2","-c:a","aac",audio)
        ff("-f","lavfi","-i","color=c=blue:s=144x256:r=25:d=1.2","-c:v","libx264",scene)
        background(audio,[scene],[30],bg)
        proof=overlay(bg,[{**r["layer"],"path":self.key}],out)
        self.assertTrue(proof["audio_unchanged"])
        data=ff("-i",out,"-vf","crop=100:80:320:220","-pix_fmt","rgb24","-f","rawvideo","-")
        unit=100*80*3
        self.assertEqual(len(data),unit*30)
        for i,(x,y) in enumerate(shifts):
            a=data[i*unit:(i+1)*unit]
            points=[j for j in range(100*80) if a[j*3]>130 and a[j*3+1]>70]
            self.assertGreater(len(points),500)
            self.assertAlmostEqual(min(j%100 for j in points),x+30,delta=2)
            self.assertAlmostEqual(min(j//100 for j in points),y+30,delta=2)

    def test_identical_candidates_rejected_instead_of_guessing(self):
        with self.assertRaisesRegex(GateError,"ambiguous"):
            track(self.duplicate,self.key,0,2,radius=32)

    def test_absent_artwork_rejected_instead_of_matching_background(self):
        with self.assertRaisesRegex(GateError,"mismatch"):
            track(self.missing,self.key,0,2,radius=24)

    def test_excess_window_and_visible_boundary_are_rejected(self):
        for kwargs in (dict(start=0,end=73,radius=24),
                       dict(start=0,end=2,x=-360,radius=24)):
            with self.assertRaises(GateError):
                track(self.ref,self.key,**kwargs)
