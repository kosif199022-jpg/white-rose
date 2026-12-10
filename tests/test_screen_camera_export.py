import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from PIL import Image, ImageDraw
from white_rose.activeregion import activeregion_compile
from white_rose.edgesettle import edgesettle_compile
from white_rose.screen_camera_export import camera_crops, render

W,H,FPS=320,180,24

def plan(engine):
    if engine=="region":
        return activeregion_compile("two panels", [
            dict(start_s=.1,end_s=.7,x=26,y=37,w=66,h=43,label="left"),
            dict(start_s=1.1,end_s=1.8,x=240,y=102,w=65,h=46,label="right"),
        ],2,FPS,W,H,padding=16,window_s=.15,hold_s=.1,smoothing_tau_s=.1)
    return edgesettle_compile("two clicks",[
        dict(t=.1,x=54,y=49,kind="click",label="left"),
        dict(t=1.1,x=272,y=119,kind="click",label="right"),
    ],2,FPS,W,H,deadzone_px=32,settle_radius_px=16,smoothing_tau_s=.1)

class ExportTest(unittest.TestCase):
    def test_tampered_plan(self):
        p=plan("region")
        p["samples"][10]["crop"][0]=-900
        with self.assertRaisesRegex(ValueError,"hash"):
            camera_crops(p)
        del p["sha256"]
        p["sha256"]=hashlib.sha256(json.dumps(p,sort_keys=True,separators=(",",":")).encode()).hexdigest()
        with self.assertRaisesRegex(ValueError,"outside"):
            camera_crops(p)

    @unittest.skipUnless(shutil.which("ffmpeg"),"FFmpeg required")
    def test_two_real_camera_exports(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            img=Image.new("RGB",(W,H),"#1e3651")
            draw=ImageDraw.Draw(img)
            draw.rectangle((29,35,90,78),fill=(244,40,46))
            draw.rectangle((242,105,302,148),fill=(70,225,160))
            img.save(root/"board.png")
            for k in ("region","click"):
                p=plan(k)
                o=root/(k+".mp4")
                self.assertEqual(render(root/"board.png",p,o)["frames"],48)
                data=subprocess.check_output(["ffmpeg","-v","error","-i",str(o),
                                              "-pix_fmt","rgb24","-f","rawvideo","-"])
                size=W*H*3
                self.assertEqual(len(data),48*size)
                areas=[]
                for i in (14,40):
                    b=data[i*size:(i+1)*size]
                    red=sum(r>180 and g<100 for r,g in zip(b[::3],b[1::3]))
                    green=sum(r<125 and g>170 for r,g in zip(b[::3],b[1::3]))
                    areas.append((red,green))
                self.assertGreater(areas[0][0],areas[1][0]+1500)
                self.assertGreater(areas[1][1],areas[0][1]+1500)
                with self.assertRaisesRegex(ValueError,"new MP4"):
                    render(root/"board.png",p,o)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg required")
    def test_approved_aac_copies_and_compressed_picture_stays_intact(self):
        from white_rose.dua_delivery import _frame_proof, _sound
        from white_rose.screen_camera_export import _pcm_hash
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            board, audio, silent, voiced = [root/x for x in (
                "board.png","approved.m4a","silent.mp4","voiced.mp4")]
            Image.new("RGB",(W,H),"#276485").save(board)
            def tone(d,out):
                subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i",
                                f"sine=f=731:r=48000:d={d}","-c:a","aac",str(out)],
                               check=True)
            tone(2,audio)
            p=plan("click")
            render(board,p,silent)
            proof=render(board,p,voiced,audio=audio)
            self.assertIs(proof["audio_unchanged"],True)
            self.assertEqual(_sound(str(audio)),_sound(str(voiced)))
            self.assertEqual(_pcm_hash(str(audio)),_pcm_hash(str(voiced)))
            self.assertEqual(_frame_proof(str(silent),detect_black=False),
                             _frame_proof(str(voiced),detect_black=False))
            wrong=root/"wrong.m4a"
            tone(1.95,wrong)
            rejected=root/"rejected.mp4"
            with self.assertRaisesRegex(ValueError,"duration"):
                render(board,p,rejected,audio=wrong)
            self.assertFalse(rejected.exists())
