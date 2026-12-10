"""Verify POV masks in decoded frames and against Pillow alpha output."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from PIL import Image
from test_picture_wipe import decode
from white_rose.picture_pov import plan,render
from white_rose.produce import produce


class PicturePOV(unittest.TestCase):
    def test_guard_and_deterministic_mask(self):
        for spec in ({"shape":"eye","radius":.25},{"shape":"round","radius":True},
                     {"shape":"round","radius":.25,"center":[0,.5]},
                     {"shape":"round","radius":.25,"feather_px":19},
                     {"shape":"binocular","radius":.36},{"shape":"round","radius":float("nan")}):
            with self.subTest(spec=spec),self.assertRaises(ValueError):
                plan({"picture_pov":spec},192,256)
        p=plan({"picture_pov":{"shape":"round","radius":.24,"feather_px":4}},192,256)
        with tempfile.TemporaryDirectory() as path:
            a=Path(path)/"a.png"
            b=a.with_name("b.png")
            self.assertEqual(render(p,a),render(p,b))
            with Image.open(a) as im:
                self.assertEqual(im.getpixel((96,128)),(0,0,0,0))
                self.assertEqual(im.getpixel((0,0)),(0,0,0,255))
                self.assertIn(im.getpixel((96,82))[3], range(45,210))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"requires FFmpeg")
    def test_two_apertures_keep_motion_audio_and_cues(self):
        with tempfile.TemporaryDirectory() as path:
            root=Path(path); w,h=192,256; fps=12; stride=w*h*3
            src=root/"motion.mp4"
            subprocess.run(["ffmpeg","-v","error","-f","rawvideo","-pix_fmt","rgb24",
                            "-s",f"{w}x{h}","-r",str(fps),"-i","-","-c:v","libx264",
                            "-pix_fmt","yuv420p",str(src)],
                           input=b"".join(bytes([95+f*5])*stride for f in range(24)),check=True)
            conf={"mode":"pro","width":w,"height":h,"fps":fps,
                  "shots":[{"kind":"clip","source":src.name,"frames":12} for _ in range(2)],
                  "words":[{"text":"نظرة أقرب","start_ms":150,"end_ms":1800}]}
            config=root/"edit.json";normal=root/"normal.mp4";pov=root/"pov.mp4"
            config.write_text(json.dumps(conf))
            base=produce(config,normal)
            for shot,shape in zip(conf["shots"],["round","binocular"],strict=True):
                shot["picture_pov"]={"shape":shape,"radius":.24,"feather_px":4}
            config.write_text(json.dumps(conf))
            report=produce(config,pov)
            self.assertEqual(report["cut_ranges"],base["cut_ranges"])
            self.assertEqual(report["frames"],24)
            self.assertEqual([len(p["centers_px"]) for p in report["picture_povs"]],[1,2])
            self.assertEqual(normal.with_suffix(".srt").read_bytes(),pov.with_suffix(".srt").read_bytes())
            self.assertEqual(decode(normal,["-vn","-f","s16le"]),decode(pov,["-vn","-f","s16le"]))
            args=["-an","-pix_fmt","rgb24","-f","rawvideo"]
            x,y=decode(normal,args),decode(pov,args)
            self.assertEqual(len(y),24*stride)
            def pixel(a,f,px,py):return a[f*stride+(py*w+px)*3]
            for f in range(24):
                self.assertLess(pixel(y,f,8,8),6)
                self.assertAlmostEqual(pixel(y,f,96,128),pixel(x,f,96,128),delta=4)
            self.assertLess(pixel(y,6,29,128),8)
            self.assertGreater(pixel(y,18,29,128),105)
            self.assertGreater(pixel(y,18,155,128),105)
            self.assertIn(pixel(y,6,96,82),range(15,105))
            # Optional cadence graph must still be valid with mask and audio present.
            conf["shots"][0]["picture_retime"]=[{"frames":6,"speed":"half"},{"frames":6,"speed":"double"}]
            config.write_text(json.dumps(conf))
            combo=produce(config,root/"combined.mp4")
            self.assertEqual(combo["frames"],24)
            self.assertIn("picture_retimes",combo)
