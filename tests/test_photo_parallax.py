"""Production checks for depth motion and transparent compositing."""
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from PIL import Image, ImageDraw
from white_rose.produce import produce


def render(p, edit=lambda p,s:None):
    base=Image.new("RGB",(128,128))
    ImageDraw.Draw(base).rectangle((59,0,68,127),fill=(10,240,10))
    base.save(p/"base.png")
    front=Image.new("RGBA",(128,128),(252,0,255,0))
    ImageDraw.Draw(front).rectangle((59,49,68,74),fill=(255,50,15,255))
    front.save(p/"front.png")
    spec={"image":"base.png","camera":{"easing":"linear","keyframes":[
        {"frame":0,"x":.5,"y":.5,"scale":.82},
        {"frame":23,"x":.59,"y":.5,"scale":.82}]},
        "layers":[{"image":"front.png","depth":1.65}]}
    edit(p,spec)
    (p/"shot.json").write_text(json.dumps(spec))
    (p/"project.json").write_text(json.dumps({"mode":"pro","fps":12,"width":128,"height":128,
        "sound":None,"shots":[{"kind":"photo","source":"shot.json","frames":24}]}))
    return produce(p/"project.json",p/"out.mp4")["shots"][0]["photo"]


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
class Parallax(unittest.TestCase):
    def test_near_plane_moves_faster_and_preserves_background(self):
        with TemporaryDirectory() as folder:
            p=Path(folder)
            proof=render(p)
            self.assertEqual(proof["layers"][0]["depth"],1.65)
            self.assertNotEqual(proof["layers"][0]["trajectory_sha256"],proof["trajectory_sha256"])
            raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(p/"out.mp4"),
                  "-f","rawvideo","-pix_fmt","rgb24","-threads","1","-"])
            self.assertEqual(len(raw),24*128*128*3)
            def center(f,y,channel):
                xs=[]
                for x in range(128):
                    k=3*((128*f+y)*128+x)
                    if raw[k+channel]>175:
                        xs.append(x)
                return sum(xs)/len(xs)
            far_shift=center(0,22,1)-center(23,22,1)
            near_shift=center(0,63,0)-center(23,63,0)
            self.assertAlmostEqual(far_shift,128*.09/.82,delta=2)
            self.assertAlmostEqual(near_shift,128*.09*1.65/(1-.18*1.65),delta=2)
            for f in range(24):
                self.assertLess(max(raw[3*((f*128+61)*128+110):3*((f*128+61)*128+110)+3]),12)

    def test_half_transparent_second_layer_composites_on_top(self):
        def layered(p,s):
            top=Image.new("RGBA",(128,128))
            ImageDraw.Draw(top).rectangle((59,49,68,74),fill=(15,60,235,128))
            top.save(p/"top.png")
            s["layers"].append({"image":"top.png","depth":1.65})
        with TemporaryDirectory() as folder:
            p=Path(folder)
            self.assertEqual(len(render(p,layered)["layers"]),2)
            raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(p/"out.mp4"),
                  "-frames:v","1","-f","rawvideo","-pix_fmt","rgb24","-threads","1","-"])
            k=3*(63*128+64)
            self.assertTrue(all(abs(a-b)<9 for a,b in zip(raw[k:k+3],(135,55,125))))

    def test_rejects_malformed_and_overzoomed_layers(self):
        def wrong_size(p,s):
            Image.new("RGBA",(96,128)).save(p/"front.png")
        def opaque_layer(p,s):
            shutil.copyfile(p/"base.png",p/"front.png")
        def overzoom(p,s):
            for key in s["camera"]["keyframes"]:
                key.update(x=.5,scale=.5)
            s["layers"][0]["depth"]=2
        cases=[(wrong_size,"dimensions"),(overzoom,"window"),
               (lambda p,s:s["layers"][0].update(depth=True),"depth"),
               (opaque_layer,"RGBA"),
               (lambda p,s:s["layers"][0].update(image="../front.png"),"project-local")]
        for edit,error in cases:
            with TemporaryDirectory() as folder:
                p=Path(folder)
                with self.assertRaisesRegex(ValueError,error):
                    render(p,edit)
                self.assertFalse((p/"out.mp4").exists())
