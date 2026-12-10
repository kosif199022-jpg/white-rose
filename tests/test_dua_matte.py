from pathlib import Path
import tempfile
import unittest
import random

from PIL import Image

from white_rose.dua_matte import recover, MatteMismatch


def composite(ink, value):
    return Image.alpha_composite(Image.new("RGBA",ink.size,(value,value,value,255)),ink).convert("RGB")


class MatteTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.black,self.white,self.output=[self.root/p for p in ("on-black.png","on-white.png","plate.png")]
        r=random.Random(477)
        self.ink=Image.new("RGBA",(128,64))
        self.ink.putdata([(r.randrange(256),r.randrange(256),r.randrange(256),i%256)
                          for i in range(128*64)])
        composite(self.ink,0).save(self.black)
        composite(self.ink,255).save(self.white)

    def test_recovers_every_alpha_and_matches_both_original_composites(self):
        report=recover(self.black,self.white,self.output)
        self.assertEqual(report["pixels_checked"],8192)
        self.assertEqual(report["max_channel_error"],0)
        self.assertTrue(report["exact_recomposition"])
        with Image.open(self.output) as computed:
            self.assertEqual(computed.getchannel("A").tobytes(),self.ink.getchannel("A").tobytes())
            for n in (0,255):
                self.assertEqual(composite(computed,n).tobytes(),composite(self.ink,n).tobytes())
            for n in (64,192):
                self.assertLessEqual(max(abs(a-b) for a,b in
                    zip(composite(computed,n).tobytes(),composite(self.ink,n).tobytes())),1)

    def test_contaminated_background_rejected_with_location(self):
        altered=composite(self.ink,255)
        altered.putpixel((0,0),(167,255,255))
        altered.save(self.white)
        with self.assertRaises(MatteMismatch) as ctx:
            recover(self.black,self.white,self.output)
        self.assertEqual(ctx.exception.proof["first_failed_pixel"],[0,0])
        self.assertEqual(ctx.exception.proof["pixels_outside_tolerance"],1)
        self.assertFalse(self.output.exists())

    def test_one_level_noise_requires_explicit_tolerance(self):
        altered=composite(self.ink,255)
        altered.putpixel((0,0),(254,255,255))
        altered.save(self.white)
        with self.assertRaises(MatteMismatch):
            recover(self.black,self.white,self.output)
        report=recover(self.black,self.white,self.output,tolerance=1)
        self.assertFalse(report["exact_recomposition"])
        self.assertEqual(report["max_channel_error"],1)

    def test_rejects_mismatched_canvases_and_does_not_write(self):
        Image.new("RGB",(128,63),"white").save(self.white)
        with self.assertRaisesRegex(ValueError,"aligned"):
            recover(self.black,self.white,self.output)
        self.assertFalse(self.output.exists())
