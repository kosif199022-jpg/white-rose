"""Production-level proof of bounded handheld picture motion."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from PIL import Image, ImageDraw
from test_picture_wipe import decode
from white_rose.picture_handheld import plan
from white_rose.produce import produce


class Handheld(unittest.TestCase):
    def test_only_bounded_settings_and_compatible_timing(self):
        for bad in [None, {}, {"strength": True}, {"strength": float("nan")},
                    {"strength": .12}, {"strength": .02, "pace": "custom"},
                    {"strength": .02, "expression": "unsafe"}]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                plan({"picture_handheld": bad}, 192, 256, 12)
        for effect,value in [("picture_freeze",{}),("picture_retime",[]),
                             ("reverse_picture",True),("reading_hold_frames",5)]:
            with self.assertRaisesRegex(ValueError,"picture timing"):
                plan({"picture_handheld":{"strength":.02},effect:value},192,256,12)
        x = plan({"picture_handheld":{"strength":.02}},192,256,12)
        self.assertEqual((x["pace"],x["margin_px"]),("calm",[4,6]))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"requires FFmpeg")
    def test_static_plate_becomes_motion_without_changing_sound_or_text(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); w,h,fps=192,256,12
            image=Image.new("RGB",(w,h),(36,50,82))
            ImageDraw.Draw(image).ellipse((84,116,107,139),fill=(244,244,244))
            image.save(root/"plate.png")
            subprocess.run(["ffmpeg","-v","error","-loop","1","-framerate",str(fps),
                            "-i",str(root/"plate.png"),"-frames:v","24","-c:v","libx264",
                            "-pix_fmt","yuv420p",str(root/"plate.mp4")],check=True)
            cfg={"mode":"pro","width":w,"height":h,"fps":fps,"sound":"synthetic",
                 "shots":[{"kind":"clip","source":"plate.mp4","frames":24}],
                 "words":[{"text":"من يد ثابتة إلى حركة طبيعية","start_ms":100,"end_ms":1840}]}
            job=root/"job.json"
            job.write_text(json.dumps(cfg)); control=root/"control.mp4"; produce(job,control)
            cfg["shots"][0]["picture_handheld"]={"strength":.04,"pace":"active"}
            job.write_text(json.dumps(cfg))
            handheld=root/"handheld.mp4"; repeated=root/"repeat.mp4"
            out=produce(job,handheld); again=produce(job,repeated)
            self.assertEqual(out["frames"],24)
            self.assertEqual(out["sha256"],again["sha256"])
            arc=out["picture_handheld"][0]
            self.assertEqual((arc["start_frame"],arc["end_frame_exclusive"],arc["pace"]),(0,24,"active"))
            self.assertEqual(control.with_suffix(".srt").read_bytes(),handheld.with_suffix(".srt").read_bytes())
            raw=lambda f,a: decode(f,a)
            self.assertTrue(raw(control,["-vn","-f","s16le"]))
            self.assertEqual(raw(control,["-vn","-f","s16le"]),raw(handheld,["-vn","-f","s16le"]))
            v=raw(handheld,["-an","-pix_fmt","gray","-f","rawvideo"])
            positions=[]
            for f in range(24):
                frame=v[f*w*h:(f+1)*w*h]
                self.assertGreater(min(frame[:w]+frame[-w:]+frame[::w]+frame[w-1::w]),25)
                pts=[(i%w,i//w) for i,q in enumerate(frame) if q>200]
                positions.append(tuple(round(sum(p[a] for p in pts)/len(pts)) for a in (0,1)))
            self.assertGreaterEqual(len(set(positions)),12)
            self.assertTrue(all(abs(x-w/2)<10 and abs(y-h/2)<13 for x,y in positions))
