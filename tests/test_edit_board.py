from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from white_rose.edit_board import review


class EditBoardTests(unittest.TestCase):
    def setUp(self):
        d = TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.before, self.after = self.root / "before", self.root / "after"
        self.before.mkdir()
        self.after.mkdir()

    def pair(self, frame, changes):
        a = Image.new("RGBA", (20, 20), (0, 0, 0, 255))
        b = a.copy()
        for xy in changes:
            b.putpixel(xy, (255, 255, 255, 255))
        for img, path in ((a, self.before), (b, self.after)):
            img.save(path / f"frame_{frame:06}.png")

    def test_red_marks_only_unauthorized_pixels(self):
        self.pair(1, [(0, 0), (3, 4)])
        result, board = review(self.before, self.after, (2, 2, 8, 8))
        self.assertEqual(result["review_frames"], [1])
        self.assertEqual(result["outside_changed_pixels"], 1)
        self.assertEqual(board.getpixel((352, 68)), (255, 102, 83))
        self.assertEqual(board.getpixel((355, 72)), (255, 255, 255))
        self.assertEqual(board.getpixel((183, 72)), (255, 255, 255))

    def test_limit_caps_board_not_audit(self):
        self.pair(1, [(2, 2)])
        self.pair(2, [(2, 2)])
        result, _ = review(self.before, self.after, (0, 0, 1, 1), limit=1)
        self.assertEqual(result["review_frames"], [1])
        self.assertEqual(result["fail_ranges"], [[1, 2]])
        self.assertEqual(result["omitted_review_frames"], 1)

    def test_clean_edit_returns_no_board(self):
        self.pair(1, [(2, 2)])
        result, board = review(self.before, self.after, (0, 0, 8, 8))
        self.assertTrue(result["passed"])
        self.assertIsNone(board)

    def test_outside_time_is_still_visible(self):
        self.pair(1, [(2, 2)])
        self.pair(2, [(2, 2)])
        result, board = review(self.before, self.after, (0, 0, 10, 10),
                               allowed_frames=(1, 1))
        self.assertEqual(result["review_frames"], [2])
        self.assertEqual(board.getpixel((354, 70)), (255, 102, 83))

    def test_limit_validated(self):
        with self.assertRaises(ValueError):
            review(self.before, self.after, (0, 0, 1, 1), limit=0)
