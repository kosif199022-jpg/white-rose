import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from PIL import Image
from white_rose.produce import produce
from white_rose.photo_camera import _decode


def movie(p, patch=lambda spec: None):
    # Wider than the canvas: stretch vs centered cover gives different RGB values.
    image = Image.new("RGB", (192,160))
    image.putdata([(20+x,32+y,81) for y in range(160) for x in range(192)])
    image.save(p/"plate.png")
    spec = {"image":"plate.png","camera":{"keyframes":[
        {"frame":0,"x":.5,"y":.5,"scale":1},
        {"frame":12,"x":.63,"y":.60,"scale":.72},
        {"frame":23,"x":.58,"y":.56,"scale":.64},
    ]}}
    patch(spec)
    (p/"photo.json").write_text(json.dumps(spec))
    (p/"project.json").write_text(json.dumps({"mode":"pro","width":96,"height":128,"fps":12,
        "sound":None,"shots":[{"kind":"photo","source":"photo.json","frames":24}]}))
    return produce(p/"project.json",p/"out.mp4")


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
class PhotoCamera(unittest.TestCase):
    def test_pixels_follow_authored_camera_exactly_on_keyframes(self):
        with TemporaryDirectory() as folder:
            p=Path(folder)
            proof=movie(p)["shots"][0]["photo"]
            self.assertEqual(proof["source_size"],[192,160])
            self.assertEqual(proof["cover_window"],[36.,0.,156.,160.])
            self.assertEqual(len(proof["trajectory_sha256"]),64)
            raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(p/"out.mp4"),
                  "-f","rawvideo","-pix_fmt","rgb24","-threads","1","-"])
            self.assertEqual(len(raw),24*96*128*3)
            def px(f,x,y):
                k=3*((f*128+y)*96+x)
                return tuple(raw[k:k+3])
            for f,cx,cy,scale in [(0,.5,.5,1),(3,.5+(.63-.5)*.15625,.5+(.60-.5)*.15625,1+(.72-1)*.15625),
                                    (12,.63,.60,.72),(23,.58,.56,.64)]:
                for x,y in [(7,11),(87,111)]:
                    rgb=(20+36+120*(cx+scale*((x+.5)/96-.5)),
                         32+160*(cy+scale*((y+.5)/128-.5)),81)
                    self.assertTrue(all(abs(a-b)<6 for a,b in zip(px(f,x,y),rgb)),(f,x,y,px(f,x,y),rgb))
            with Image.open(p/"plate.png") as source:
                self.assertEqual(source.size,(192,160))

    def test_rejects_outside_paths_and_invalid_camera(self):
        for patch, error in [
            (lambda d:d.update(image="../plate.png"),"project-local"),
            (lambda d:d["camera"]["keyframes"][1].update(x=.99),"falls outside"),
            (lambda d:d["camera"]["keyframes"][-1].update(frame=22),"first and last"),
        ]:
            with TemporaryDirectory() as folder:
                p=Path(folder)
                with self.assertRaisesRegex(ValueError,error):
                    movie(p,patch)
                self.assertFalse((p/"out.mp4").exists())

    def test_oriented_jpeg_and_rejected_alpha(self):
        with TemporaryDirectory() as folder:
            p=Path(folder)
            exif=Image.Exif()
            exif[274]=6
            Image.new("RGB",(100,80),(200,1,1)).save(p/"photo.jpg",exif=exif)
            im,sha=_decode(p/"photo.jpg")
            self.assertEqual(im.size,(80,100))
            self.assertEqual(len(sha),64)
            Image.new("RGBA",(96,128)).save(p/"alpha.png")
            with self.assertRaisesRegex(ValueError,"opaque"):
                _decode(p/"alpha.png")
