import tempfile
from pathlib import Path
import unittest

from PIL import Image, ImageDraw
from white_rose.silhouette_audit import scan


class SilhouetteAuditTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.a=Path(tmp.name)/"a"
        self.b=Path(tmp.name)/"b"
        self.a.mkdir()
        self.b.mkdir()

    def mask(self, folder, number, box=None, alpha=255, size=(32,24), rgba=True):
        image=Image.new("RGBA" if rgba else "RGB",size)
        if box is not None:
            ImageDraw.Draw(image).rectangle(box,fill=(250,180,120,alpha))
        image.save(folder/f"frame_{number:06}.png")

    def test_true_overlap_counts_and_range(self):
        for number in range(4):
            self.mask(self.a,number,(4,3,10,8))
            self.mask(self.b,number,(8,6,16,11) if number in (1,2) else (12,6,16,11))
        out=scan(self.a,self.b)
        self.assertFalse(out["clear"])
        self.assertEqual(out["fail_ranges"],[[1,2]])
        self.assertEqual(out["max_overlap_pixels"],9)
        self.assertEqual(out["violations"][0]["bbox_xyxy"],[8,6,11,9])
        self.assertTrue(scan(self.a,self.b,allowed_overlap=9)["clear"])

    def test_alpha_threshold_and_empty_layers(self):
        self.mask(self.a,0,(3,3,10,10))
        self.mask(self.b,0,(5,6,11,13),alpha=150)
        self.mask(self.a,1,(3,3,10,10))
        self.mask(self.b,1)
        self.mask(self.a,2,(3,3,10,10))
        self.mask(self.b,2,(12,3,20,10))
        out=scan(self.a,self.b,threshold=160)
        self.assertTrue(out["clear"])
        self.assertEqual(out["frames_with_both"],1)
        self.assertFalse(scan(self.a,self.b,threshold=150)["clear"])

    def test_no_shared_visible_frame_is_not_a_pass(self):
        self.mask(self.a,0)
        self.mask(self.b,0)
        out=scan(self.a,self.b)
        self.assertFalse(out["clear"])
        self.assertEqual(out["status"],"no_common_visibility")

    def test_missing_and_mismatched_frames_fail(self):
        self.mask(self.a,0)
        self.mask(self.b,1)
        with self.assertRaises(ValueError):scan(self.a,self.b)

    def test_gap_in_both_sequences_fails(self):
        for folder in (self.a,self.b):
            for number in (3,5):self.mask(folder,number)
        with self.assertRaises(ValueError):scan(self.a,self.b)

    def test_canvas_mismatch_and_rgb_only_fail(self):
        self.mask(self.a,0)
        self.mask(self.b,0,size=(32,25))
        with self.assertRaises(ValueError):scan(self.a,self.b)
        self.mask(self.b,0,rgba=False)
        with self.assertRaises(ValueError):scan(self.a,self.b)

    def test_bbox_overlap_alone_is_not_a_collision(self):
        for folder,coords in ((self.a,[(4,4),(10,10)]),(self.b,[(4,10),(10,4)])):
            im=Image.new('RGBA',(16,16))
            for x,y in coords:im.putpixel((x,y),(9,8,7,255))
            im.save(folder/'frame_000000.png')
        out=scan(self.a,self.b)
        self.assertTrue(out["clear"])
        self.assertEqual(out["max_overlap_pixels"],0)

    def test_required_visible_span_catches_disappearing_actor(self):
        for n in range(20,25):
            self.mask(self.a,n,(4,3,10,8) if n != 22 else None)
            self.mask(self.b,n,(15,3,20,8))
        self.assertTrue(scan(self.a,self.b)["clear"])
        out=scan(self.a,self.b,require_visible=[(21,23)])
        self.assertFalse(out["clear"])
        self.assertEqual(out["status"],"required_visibility_missing")
        self.assertEqual(out["missing_visibility_ranges"],[[22,22]])
        self.assertTrue(scan(self.a,self.b,require_visible=[(20,21),(23,24)])["clear"])

    def test_required_span_cannot_reference_missing_frames(self):
        self.mask(self.a,20,(4,3,10,8))
        self.mask(self.b,20,(15,3,20,8))
        for ranges in ([(19,20)],[(20,21)],[(21,20)],[(20.0,20)]):
            with self.subTest(ranges=ranges), self.assertRaises(ValueError):
                scan(self.a,self.b,require_visible=ranges)

    def test_reports_overlap_and_missing_visibility_independently(self):
        for n in range(2):
            self.mask(self.a,n,(4,3,10,8))
            self.mask(self.b,n,(7,3,20,8) if n == 0 else None)
        out=scan(self.a,self.b,require_visible=[(0,1)])
        self.assertEqual(out["status"],"overlap")
        self.assertEqual(out["fail_ranges"],[[0,0]])
        self.assertEqual(out["missing_visibility_ranges"],[[1,1]])
