import tempfile
import unittest
from pathlib import Path

from PIL import Image
from white_rose import edit_region


class EditRegionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.a, self.b = (root/"a", root/"b")
        self.a.mkdir()
        self.b.mkdir()

    def frame(self, n, edits=(), *, size=(10, 9)):
        a = Image.new("RGBA",size,(4,70,104,255))
        b = a.copy()
        for pos,color in edits:
            b.putpixel(pos,color)
        a.save(self.a/f"frame_{n:06d}.png")
        b.save(self.b/f"frame_{n:06d}.png")

    def test_flags_leak_out_of_rectangle_and_time(self):
        self.frame(5,[((2,2),(8,70,104,255))])
        self.frame(6,[((2,2),(8,70,104,255)),((6,2),(4,70,134,255))])
        self.frame(7,[((5,5),(4,70,104,140))])
        r=edit_region.audit(self.a,self.b,(2,2,6,6),allowed_frames=(6,7))
        self.assertFalse(r["passed"])
        self.assertEqual(r["fail_ranges"],[[5,6]])
        self.assertEqual(r["violations"][1]["outside_bbox_xyxy"],[6,2,7,3])
        self.assertEqual(r["inside_changed_pixels"],2)

    def test_rejects_noop_and_counts_alpha_only(self):
        self.frame(0)
        self.assertFalse(edit_region.audit(self.a,self.b,(1,1,8,8))["passed"])
        self.frame(0,[((2,2),(4,70,104,254))])
        self.assertTrue(edit_region.audit(self.a,self.b,(1,1,8,8))["passed"])
        self.assertFalse(edit_region.audit(self.a,self.b,(1,1,8,8),tolerance=1)["passed"])

    def test_refuses_unpaired_or_invalid_bounds(self):
        self.frame(0)
        with self.assertRaisesRegex(ValueError,"rectangle"):
            edit_region.audit(self.a,self.b,(1,1,11,9))
        (self.b/"frame_000000.png").rename(self.b/"frame_000001.png")
        with self.assertRaisesRegex(ValueError,"frame numbers"):
            edit_region.audit(self.a,self.b,(1,1,8,8))
