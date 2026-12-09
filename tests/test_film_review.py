import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from white_rose.film_review import create, points


class FilmReviewTests(unittest.TestCase):
    def test_exact_boundaries_and_bad_cuts(self):
        plan={"frames":16,"fps":16,
              "cut_ranges":[{"start_frame":0,"end_frame_exclusive":8},
                            {"start_frame":8,"end_frame_exclusive":16}]}
        self.assertEqual([p["frame"] for p in points(plan)], [0,3,7,8,11,15])
        for bad in [[], [{"start_frame":1,"end_frame_exclusive":16}],
                    [{"start_frame":0,"end_frame_exclusive":15}]]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                points({**plan,"cut_ranges":bad})

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
    def test_real_pixels_and_digest_guard(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for i in range(16):
                Image.new("RGB",(64,64),(10*i+32,40,70)).save(root/f"f{i:02}.png")
            mp4=root/"input.mp4"
            subprocess.run(["ffmpeg","-v","error","-framerate","16","-i",str(root/"f%02d.png"),
                            "-c:v","libx264","-pix_fmt","yuv420p","-threads","1",str(mp4)],check=True)
            proof=root/"input.receipt.json"
            plan={"decode_verified":True,"width":64,"height":64,"frames":16,"fps":16,
                  "cut_ranges":[{"start_frame":0,"end_frame_exclusive":8},
                                {"start_frame":8,"end_frame_exclusive":16}]}
            proof.write_text(json.dumps({**plan,"sha256":"incorrect"}))
            out=root/"sheet.png"
            with self.assertRaisesRegex(ValueError,"does not match"):
                create(mp4,proof,out)
            self.assertFalse(out.exists())
            proof.write_text(json.dumps({**plan,"sha256":hashlib.sha256(mp4.read_bytes()).hexdigest()}))
            result=create(mp4,proof,out)
            self.assertEqual(result["review_status"],"human_review_required")
            self.assertEqual(len({p["tile_sha256"] for p in result["samples"]}),6)
            self.assertEqual(json.loads(out.with_suffix(".qa.json").read_text()),result)
            with Image.open(out) as sheet:
                for i,f in enumerate([0,3,7,8,11,15]):
                    x=88+(i%3)*168
                    y=138+(i//3)*225
                    self.assertLessEqual(abs(sheet.getpixel((x,y))[0]-(10*f+32)),5)
            with self.assertRaisesRegex(ValueError,"must be new"):
                create(mp4,proof,out)
