from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from PIL import Image
from white_rose.watercolor_strokes import _compile, _render, export


def job():
    return dict(width=84, height=34, frames=6, fps=12, paper="#ffffff", paper_grain=0,
                strokes=[dict(start=1,end=4,brush_px=4,points=[[8,12],[16,12],[72,12]],
                              pigment="#255c82",density=132,granulation=0)])


class WatercolorStrokeTests(unittest.TestCase):
    def test_short_segment_does_not_consume_half_animation(self):
        c = _compile(job())
        blank, partial, full, held = (_render(c, i) for i in (1, 2, 4, 5))
        self.assertEqual(blank.getpixel((18,12)), (255,255,255))
        self.assertLess(partial.getpixel((18,12))[0], 255)
        self.assertEqual(partial.getpixel((62,12)), (255,255,255))
        self.assertLess(full.getpixel((62,12))[0], 255)
        self.assertEqual(full.tobytes(), held.tobytes())

    def test_archive_preserves_all_frames_and_declared_fps(self):
        j = job()
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "seq.zip"
            self.assertEqual(export(j,p), 6)
            with ZipFile(p) as z:
                manifest = json.loads(z.read("manifest.json"))
                self.assertEqual(manifest["fps"],12)
                self.assertEqual(len(manifest["frames"]),6)
                for i,n in enumerate(manifest["frames"]):
                    with Image.open(BytesIO(z.read(n))) as frame:
                        self.assertEqual(frame.tobytes(), _render(_compile(j),i).tobytes())

    def test_rejects_degenerate_and_non_finite_points(self):
        for points in ([[8,12],[8,12]], [[0,0],[float("inf"),2]]):
            invalid = job()
            invalid["strokes"][0]["points"] = points
            with self.assertRaises(ValueError):
                _compile(invalid)
