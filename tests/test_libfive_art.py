import json
from pathlib import Path
import math
import tempfile
import unittest

from white_rose import libfive_art


def sample():
    centers = [(0, 0, 1), (0, 0, .54)]
    centers.extend((1.59*math.cos(i*math.pi/3), 1.59*math.sin(i*math.pi/3), .29)
                   for i in range(6))
    rows = []
    for x, y, r in centers:
        row = [[x+r*math.cos(i*math.pi/48), y+r*math.sin(i*math.pi/48)] for i in range(96)]
        rows.append(row + [row[0]])
    return rows


class LibfiveArtTests(unittest.TestCase):
    def test_eight_contours_are_checked_and_emitted(self):
        paths, error = libfive_art.validate_contours(json.dumps(sample()))
        self.assertLess(error, 1e-12)
        self.assertEqual(len(paths), 8)
        self.assertEqual(libfive_art.render_svg(paths).count("<polyline"), 8)

    def test_open_or_out_of_plane_contours_fail(self):
        rows = sample()
        rows[0].pop()
        with self.assertRaises(ValueError):
            libfive_art.validate_contours(json.dumps(rows))

    def test_changed_header_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "libfive.h"
            path.write_bytes(b"wrong")
            with self.assertRaisesRegex(ValueError, "do not match"):
                libfive_art._pinned_bytes(path, libfive_art.HEADER_SHA256, 100)

    def test_preserves_existing_output(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "output.svg"
            p.write_bytes(b"existing")
            with self.assertRaises(FileExistsError):
                libfive_art.artwork(Path(d), p)
            self.assertEqual(p.read_bytes(), b"existing")
