import math
from pathlib import Path
import tempfile
import unittest

from white_rose import browser_art


class BrowserArtTests(unittest.TestCase):
    def test_pencil_geometry_matches_independent_distances(self):
        v = [[0,0]]
        for i in range(36):
            a = math.radians(31*i)
            d = 3+.5*i
            v.append([v[-1][0]+math.sin(a)*d, v[-1][1]+math.cos(a)*d])
        report = {"points":v, "errors":[], "coffee":"1.8.0-c"}
        self.assertEqual(len(browser_art.pencil_points(report)), 37)
        v[2][1] += 1
        with self.assertRaises(ValueError):
            browser_art.pencil_points(report)

    def test_bad_canvas_cannot_produce_output(self):
        with self.assertRaises(ValueError):
            browser_art.dx_pixels(b'{"w":224,"h":144}')

    def test_wrong_executable_archive_rejected(self):
        with tempfile.TemporaryDirectory() as p, tempfile.TemporaryDirectory() as w:
            root = Path(p)
            (root/"shell.zip").write_bytes(b"not approved")
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                browser_art._stage(root, Path(w), "shell.zip")

    def test_output_cannot_be_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            dst = Path(d)/"test.svg"
            dst.write_bytes(b"original")
            with self.assertRaises(FileExistsError):
                browser_art.render_art("pencil", Path(d), dst)
            self.assertEqual(dst.read_bytes(), b"original")
