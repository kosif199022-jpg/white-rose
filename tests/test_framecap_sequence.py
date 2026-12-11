import io
import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from PIL import Image

from white_rose import framecap_sequence


def make_archive(path, broken=False):
    with ZipFile(path, "w") as z:
        z.writestr("sequence.json", json.dumps({
            "frames": 12, "fps": 12, "duration_s": 1,
            "canvas": [24, 16], "alpha": True, "codec": "png",
        }))
        for i in range(12):
            image = Image.new("RGBA", (25 if broken and i == 6 else 24, 16))
            image.putpixel((i, 3), (80 + i, 57, 212, 111))
            b = io.BytesIO()
            image.save(b, format="PNG")
            z.writestr(f"frames/frame-{i+1:06d}.png", b.getvalue())


class FrameCapSequenceTests(unittest.TestCase):
    def test_selection_is_byte_exact_and_starts_at_zero(self):
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d) / "source.zip", Path(d) / "shots.zip"
            make_archive(src)
            job = {"title": "Review", "jobs": [
                {"id": "beat", "start_s": 0, "end_s": 1,
                 "requested_times": [0, 0.5, 11 / 12]},
            ]}
            report = framecap_sequence.export_review_frames(job, src, dst)
            self.assertEqual([x["frame"] for x in report["frames"]], [0, 6, 11])
            with ZipFile(src) as original, ZipFile(dst) as out:
                self.assertEqual(out.namelist(), [
                    "beat_000000.png", "beat_000006.png", "beat_000011.png", "review.json",
                ])
                for i in (0, 6, 11):
                    self.assertEqual(out.read(f"beat_{i:06d}.png"),
                                     original.read(f"frames/frame-{i+1:06d}.png"))
                self.assertEqual(json.loads(out.read("review.json")), report)

    def test_wrong_canvas_and_invalid_id_do_not_create_output(self):
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d) / "source.zip", Path(d) / "shots.zip"
            make_archive(src, broken=True)
            job = {"title": "Review", "jobs": [
                {"id": "beat", "start_s": 0, "end_s": 1, "requested_times": [0, 0.5]},
            ]}
            with self.assertRaisesRegex(ValueError, "canvas"):
                framecap_sequence.export_review_frames(job, src, dst)
            self.assertFalse(dst.exists())
            job["jobs"][0]["id"] = '../trick'
            with self.assertRaisesRegex(ValueError, "job ID"):
                framecap_sequence.export_review_frames(job, src, dst)
            self.assertFalse(dst.exists())

    def test_existing_delivery_and_off_grid_time_are_refused(self):
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d) / "source.zip", Path(d) / "shots.zip"
            make_archive(src)
            job = {"title": "Review", "jobs": [
                {"id": "beat", "start_s": 0, "end_s": 1, "requested_times": [0.02]},
            ]}
            with self.assertRaisesRegex(ValueError, "quantise_over"):
                framecap_sequence.export_review_frames(job, src, dst)
            self.assertFalse(dst.exists())
            dst.write_bytes(b"existing")
            with self.assertRaises(ValueError):
                framecap_sequence.export_review_frames(job, src, dst)
            self.assertEqual(dst.read_bytes(), b"existing")
