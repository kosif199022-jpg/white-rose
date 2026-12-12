from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from PIL import Image
from white_rose.render_master import _fps, encode
from white_rose.render_resume import record


class RenderMasterTests(unittest.TestCase):
    def _setup(self, root):
        spec = {"first_frame": 13, "frame_count": 2, "width": 8, "height": 6,
                "render_sha256": "b" * 64}
        frames = root / "frames"
        frames.mkdir()
        expected = b""
        for i in range(13, 15):
            im = Image.new("RGBA", (8, 6), (i, 211, 30, i * 8))
            im.save(frames / f"frame_{i:06d}.png")
            expected += im.tobytes()
        return spec, frames, record(spec, frames), expected

    def test_fps_is_explicit_and_bounded(self):
        self.assertEqual(_fps("24000/1001"), "24000/1001")
        for value in ("NaN", "0", "25/0", "1001", "24.0", "24&"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                _fps(value)

    def test_refuses_to_publish_if_any_frame_changed(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            spec, frames, receipt, _ = self._setup(root)
            (frames / "frame_000014.png").unlink()
            output = root / "result.mkv"
            with self.assertRaisesRegex(ValueError, "000014.png.*missing"):
                encode(spec, frames, receipt, output, "24")
            self.assertFalse(output.exists())

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg required for native decode test")
    def test_ffv1_preserves_rgba_and_nonzero_frame_start(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            spec, frames, receipt, expected = self._setup(root)
            output = root / "result.mkv"
            result = encode(spec, frames, receipt, output, "24000/1001")
            self.assertEqual(result["frames"], 2)
            actual = subprocess.check_output(
                ["ffmpeg", "-v", "error", "-i", str(output), "-f", "rawvideo", "-pix_fmt", "rgba", "-"]
            )
            self.assertEqual(actual, expected)
            with self.assertRaisesRegex(ValueError, "new .mkv"):
                encode(spec, frames, receipt, output, "24")
