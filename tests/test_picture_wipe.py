import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from PIL import Image
from white_rose.produce import produce
from white_rose.transitions import compile_picture

PALETTE=("#be222d","#1241ba")


def job(root,direction):
    for i,bg in enumerate(PALETTE):
        (root/f"scene{i}.json").write_text(json.dumps(
            {"width":96,"height":128,"background":bg,"paper_grain":0,"strokes":[]}))
    plan={"mode":"pro","width":96,"height":128,"fps":12,
          "shots":[{"kind":"draw","source":f"scene{i}.json","frames":12} for i in range(2)],
          "words":[{"start_ms":1000,"end_ms":1750,"text":"اللقطة الثانية"}]}
    if direction:
        plan["transitions"]=[{"after_shot":1,"type":"wipe","frames":7,"direction":direction}]
    (root/"job.json").write_text(json.dumps(plan))


def decode(out,args):
    return subprocess.check_output(["ffmpeg","-v","error","-i",str(out),*args,"-"])


class PictureWipe(unittest.TestCase):
    def test_strict_direction_no_duplicate_or_consumed_shot(self):
        spec={"after_shot":1,"type":"wipe","frames":7,"direction":"from_left"}
        for plan, lengths in [([spec],[12,7]),([spec,{**spec,"type":"dip_black"}],[12,12,12]),
                              ([{**spec,"direction":"sideways"}],[12,12]),
                              ([spec,{"after_shot":2,"type":"dip_black","frames":5}],[12]*3)]:
            with self.subTest(plan=plan):
                with self.assertRaises(ValueError):
                    compile_picture(plan,lengths)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"requires FFmpeg")
    def test_all_directions_reveal_correct_side_and_keep_audio_and_caption_timing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            job(root,None)
            baseline=root/"base.mp4"
            produce(root/"job.json",baseline)
            audio=decode(baseline,["-vn","-f","s16le"])
            srt=baseline.with_suffix(".srt").read_bytes()
            self.assertIn(b"00:00:01,000 --> 00:00:01,750",srt)
            for direction,left,right in [
                    ("from_left",(12,64),(84,64)),("from_right",(84,64),(12,64)),
                    ("from_top",(48,12),(48,116)),("from_bottom",(48,116),(48,12))]:
                with self.subTest(direction=direction):
                    job(root,direction)
                    out=root/f"{direction}.mp4"
                    result=produce(root/"job.json",out)
                    self.assertEqual(result["frames"],24)
                    proof=result["transitions"][0]
                    self.assertEqual((proof["start_frame"],proof["end_frame_exclusive"]),(12,19))
                    self.assertEqual(proof["outgoing_plate_frame"],11)
                    self.assertEqual(decode(out,["-vn","-f","s16le"]),audio)
                    self.assertEqual(out.with_suffix(".srt").read_bytes(),srt)
                    raw=decode(out,["-an","-f","rawvideo","-pix_fmt","rgb24"])
                    n=96*128*3
                    def photo(i):return Image.frombytes("RGB",(96,128),raw[i*n:(i+1)*n])
                    def blue(im,xy):
                        red,_,blue=im.getpixel(xy)
                        return blue>red+60
                    self.assertFalse(blue(photo(12),left))
                    self.assertFalse(blue(photo(12),right))
                    self.assertTrue(blue(photo(15),left))
                    self.assertFalse(blue(photo(15),right))
                    self.assertTrue(blue(photo(18),left))
                    self.assertTrue(blue(photo(18),right))
