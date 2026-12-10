"""Verify the two physical-style ink plates through the photo renderer."""
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from PIL import Image, ImageDraw
from test_picture_wipe import decode
from white_rose.photo_risograph import render, plan
from white_rose.produce import produce


class Risograph(unittest.TestCase):
    def test_plate_pixels_are_repeatable_and_react_to_registration(self):
        im=Image.new("RGB",(108,96),"white")
        dr=ImageDraw.Draw(im)
        dr.rectangle((0,0,35,95),fill=(102,102,102))
        dr.rectangle((36,0,69,95),fill=(40,40,40))
        a,p=render(im,{"misregister_px":0})
        b,q=render(im,{"misregister_px":0})
        c,r=render(im,{"misregister_px":3})
        self.assertEqual(a.tobytes(),b.tobytes())
        self.assertEqual(p,q)
        self.assertEqual(p["angles_deg"],[75,15])
        self.assertGreater(p["overprint_pixels"],100)
        self.assertNotEqual(p["print_rgb_sha256"],r["print_rgb_sha256"])
        self.assertEqual(a.crop((85,0,108,96)).tobytes(),c.crop((85,0,108,96)).tobytes())
        self.assertGreater(min(a.getpixel((94,44))),210)

    def test_rejects_invalid_specs_and_limits(self):
        for bad in (0,{"inks":["blue","blue"]},{"inks":["bad","blue"]}, {"seed":True},
                    {"pitch_px":1},{"misregister_px":5},{"paper":"custom"}):
            with self.subTest(bad=bad),self.assertRaises(ValueError):plan(bad,(100,100))
        with self.assertRaisesRegex(ValueError,"megapixels"):plan({},(3000,3000))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"requires FFmpeg")
    def test_camera_and_audio_survive_the_print_in_export(self):
        with TemporaryDirectory() as folder:
            p=Path(folder)
            im=Image.new("RGB",(128,192),"white")
            ImageDraw.Draw(im).ellipse((8,28,110,160),fill=(110,110,110))
            im.save(p/"plate.png")
            shot={"image":"plate.png","camera":{"keyframes":[
                {"frame":0,"x":.5,"y":.5,"scale":1},
                {"frame":23,"x":.57,"y":.53,"scale":.76}]}}
            (p/"project.json").write_text(json.dumps({"mode":"pro","width":128,"height":192,
                "fps":12,"sound":"synthetic","words":[{"text":"طباعة بحبرين","start_ms":0,"end_ms":1800}],
                "shots":[{"kind":"photo","source":"shot.json","frames":24}]}))
            (p/"shot.json").write_text(json.dumps(shot))
            a=p/"before.mp4"; orig=produce(p/"project.json",a)
            shot["risograph"]={"pitch_px":7}
            (p/"shot.json").write_text(json.dumps(shot))
            b=p/"print.mp4"; styled=produce(p/"project.json",b)
            self.assertEqual(orig["frames"],styled["frames"])
            x,y=(t["shots"][0]["photo"] for t in (orig,styled))
            self.assertEqual(x["trajectory_sha256"],y["trajectory_sha256"])
            self.assertEqual(x["source_sha256"],y["source_sha256"])
            self.assertGreater(y["risograph"]["overprint_pixels"],0)
            opt=["-vn","-f","s16le"]
            self.assertTrue(decode(a,opt))
            self.assertEqual(decode(a,opt),decode(b,opt))
            self.assertEqual(a.with_suffix(".srt").read_bytes(),b.with_suffix(".srt").read_bytes())
            opt=["-an","-pix_fmt","rgb24","-f","rawvideo"]
            src,out=decode(a,opt),decode(b,opt)
            self.assertEqual(len(src),len(out))
            self.assertNotEqual(src,out)
            stride=128*192*3
            self.assertNotEqual(out[:stride],out[-stride:])
