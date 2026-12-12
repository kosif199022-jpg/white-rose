import base64
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from white_rose.temporal_review import handle


@unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg required")
class TemporalBoardTest(unittest.TestCase):
    def test_cut_sheet_contains_actual_neighboring_frames(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            clip = root / "source.mkv"
            board = root / "board.html"
            frames = bytes((205, 26, 30))*64*64*10 + bytes((20, 28, 215))*64*64*10
            subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo",
                "-pix_fmt", "rgb24", "-s", "64x64", "-r", "24", "-i", "-",
                "-c:v", "ffv1", str(clip)], input=frames, check=True)
            original = clip.read_bytes()

            result = handle({"path": str(clip), "board": str(board),
                             "planned_cuts": [10], "chroma": True})
            self.assertEqual(result.get("review_board", {}).get("rows"), 1)
            self.assertEqual(result["review_board"]["thumbnail_frames"], [9, 10, 11])
            html = board.read_text(encoding="utf-8")
            jpgs = re.findall(r'data:image/jpeg;base64,([A-Za-z0-9+/=]+)', html)
            self.assertEqual(len(jpgs), 3)
            for i, jpg in enumerate(jpgs):
                rgb = subprocess.run(["ffmpeg", "-v", "error", "-i", "-",
                    "-vf", "crop=1:1:112:62:exact=1", "-pix_fmt", "rgb24",
                    "-f", "rawvideo", "-"], input=base64.b64decode(jpg),
                    stdout=subprocess.PIPE, check=True).stdout
                self.assertEqual(len(rgb), 3)
                self.assertGreater(rgb[0] if i == 0 else rgb[2], 170)

            with self.assertRaises(FileExistsError):
                handle({"path": str(clip), "board": str(board)})
            self.assertEqual(board.read_text(encoding="utf-8"), html)
            self.assertEqual(clip.read_bytes(), original)
