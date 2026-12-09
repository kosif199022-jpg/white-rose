import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from PIL import Image
from white_rose.produce import produce


def run(p,change=None):
    im=Image.new("RGB",(96,128))
    im.putdata([(55+x,40+y,95) for y in range(128) for x in range(96)])
    im.save(p/"image.png")
    d={"image":"image.png","stages":[{"frame":0,"palette":None},
         {"frame":5,"palette":["#303050","#e8b974"]},
         {"frame":17,"palette":["#17324b","#62dbbd"]}]}
    if change:
        change(p,d)
    (p/"poster.json").write_text(json.dumps(d))
    (p/"project.json").write_text(json.dumps({"mode":"pro","width":96,"height":128,"fps":12,
        "sound":None,"shots":[{"kind":"poster","source":"poster.json","frames":24}]}))
    return produce(p/"project.json",p/"out.mp4")


class PosterContract(unittest.TestCase):
    def test_bad_contracts_do_not_export(self):
        cases=[lambda p,d:d.update(image=str(p/"image.png")),
               lambda p,d:d["stages"][1].update(frame=0),
               lambda p,d:d["stages"][1].update(palette=["#303050","-write"]),
               lambda p,d:d["stages"][1].update(palette=["#abcdef","#ABCDEF"])]
        for change in cases:
            with tempfile.TemporaryDirectory() as folder:
                p=Path(folder)
                with self.assertRaisesRegex(ValueError,"poster"):
                    run(p,change)
                self.assertFalse((p/"out.mp4").exists())


@unittest.skipUnless(shutil.which("magick") and shutil.which("ffmpeg") and shutil.which("ffprobe"),
                     "optional ImageMagick 7 and FFmpeg")
class PosterProduction(unittest.TestCase):
    def test_native_palette_and_frame_boundaries(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            item=run(p)["shots"][0]["poster"]
            self.assertIn("ImageMagick 7",item["renderer"])
            self.assertEqual([r["start_frame"] for r in item["stages"]],[0,5,17])
            self.assertGreater(item["stages"][0]["colors_used"],200)
            self.assertEqual(item["stages"][1]["colors_used"],2)
            self.assertEqual(item["stages"][2]["colors_used"],2)
            data=subprocess.check_output(["ffmpeg","-v","error","-i",str(p/"out.mp4"),
                  "-f","rawvideo","-pix_fmt","rgb24","-threads","1","-"])
            self.assertEqual(len(data),24*96*128*3)
            def px(f,x,y):
                k=3*((f*128+y)*96+x)
                return tuple(data[k:k+3])
            self.assertTrue(all(abs(a-b)<10 for a,b in zip(px(4,5,11),(60,51,95))))
            self.assertTrue(all(abs(a-b)<10 for a,b in zip(px(5,5,11),(48,48,80))))
            self.assertTrue(all(abs(a-b)<12 for a,b in zip(px(16,92,120),(232,185,116))))
            self.assertTrue(all(abs(a-b)<12 for a,b in zip(px(17,92,120),(98,219,189))))
