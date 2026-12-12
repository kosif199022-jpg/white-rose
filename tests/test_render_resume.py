import tempfile
import unittest
from pathlib import Path

from PIL import Image
from white_rose.render_resume import check, record


def plan(count=4):
    return {"first_frame": 1, "frame_count": count, "width": 4, "height": 3, "render_sha256": "a" * 64}


class RenderResumeTests(unittest.TestCase):
    def test_partial_check_then_changes_and_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            for n in (1, 2, 3):
                Image.new("RGBA", (4, 3), (n, 0, 0, 128)).save(p / f"frame_{n:06d}.png")
            receipt = record(plan(), p)
            self.assertEqual(len(receipt["frames"]), 3)
            Image.new("RGBA", (4, 3), (9, 0, 0, 128)).save(p / "frame_000002.png")
            f = p / "frame_000003.png"
            f.write_bytes(f.read_bytes()[:-20])
            report = check(plan(), p, receipt)
            self.assertEqual(report["reuse"], ["frame_000001.png"])
            self.assertEqual([r["reason"] for r in report["rerender"]],
                             ["hash_changed", "invalid_png", "missing"])

    def test_wrong_dimensions_and_unrecorded_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            receipt = record(plan(2), p)
            Image.new("RGB", (4, 3)).save(p / "frame_000001.png")
            Image.new("RGB", (2, 3)).save(p / "frame_000002.png")
            report = check(plan(2), p, receipt)
            self.assertEqual([r["reason"] for r in report["rerender"]],
                             ["not_checkpointed", "wrong_dimensions"])

    def test_refuses_project_mismatch_and_unsafe_checkpoint_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            receipt = record(plan(), p)
            different = dict(plan(), render_sha256="b" * 64)
            with self.assertRaisesRegex(ValueError, "different render"):
                check(different, p, receipt)
            receipt["frames"]["../frame_000001.png"] = "c" * 64
            with self.assertRaisesRegex(ValueError, "invalid checkpoint"):
                check(plan(), p, receipt)
