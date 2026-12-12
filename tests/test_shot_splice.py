import shutil
import subprocess
from pathlib import Path
import tempfile
import unittest

from white_rose.shot_splice import replace_shot


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class ShotSpliceTests(unittest.TestCase):
    def fixture(self, base, name, color, count, sound=False):
        path = base / (name + ".mp4")
        cmd = ["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
               f"color={color}:s=96x54:r=24"]
        if sound:
            cmd += ["-f", "lavfi", "-i", "sine=frequency=670:sample_rate=48000",
                    "-c:a", "aac", "-t", str(count / 24)]
        subprocess.run(cmd + ["-frames:v", str(count), "-c:v", "libx264",
                              str(path)], check=True, timeout=25)
        return path

    def test_replaces_only_planned_frames_and_copies_aac(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            master = self.fixture(root, "main", "blue", 16, sound=True)
            insert = self.fixture(root, "insert", "red", 5)
            out = root / "new.mp4"
            result = replace_shot(master, insert, out, start=5, end=10, fps="24")
            self.assertEqual(result["frames"], 16)
            self.assertTrue(result["audio_preserved"])
            pixels = subprocess.check_output(
                ["ffmpeg", "-v", "error", "-i", str(out), "-vf", "scale=1:1",
                 "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], timeout=20)
            colors = [pixels[i] > pixels[i + 2] for i in range(0, len(pixels), 3)]
            self.assertEqual(colors, [False] * 5 + [True] * 5 + [False] * 6)

    def test_length_mismatch_or_existing_destination_never_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            master = self.fixture(root, "main", "blue", 16, sound=True)
            insert = self.fixture(root, "insert", "red", 4)
            out = root / "new.mp4"
            with self.assertRaisesRegex(ValueError, "replacement"):
                replace_shot(master, insert, out, start=5, end=10, fps="24")
            self.assertFalse(out.exists())
            out.write_bytes(b"keep")
            with self.assertRaises(FileExistsError):
                replace_shot(master, insert, out, start=5, end=9, fps="24")
            self.assertEqual(out.read_bytes(), b"keep")


if __name__ == "__main__":
    unittest.main()
