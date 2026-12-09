import hashlib
import json
import subprocess
from pathlib import Path
import shutil
import tempfile
import unittest

try:
    from PIL import Image
except ImportError:
    Image = None
from white_rose.produce import produce


@unittest.skipUnless(Image is not None and shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
class TestReferenceReveal(unittest.TestCase):
    def test_reference_image_animates_and_finishes_with_exact_canvas(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            im = Image.new("RGBA", (72, 128), (40, 76, 105, 255))
            for y in range(50, 80):
                for x in range(16, 53):
                    im.putpixel((x, y), (220, 140, 26, 255))
            im.save(root / "ref.png")
            (root / "timeline.json").write_text(json.dumps({
                "mode": "pro", "fps": 12, "width": 72, "height": 128, "sound": None,
                "shots": [{"kind": "reveal", "source": "ref.png", "frames": 24}],
            }))
            output = root / "out.mp4"
            report = produce(root / "timeline.json", output)
            proof = report["shots"][0]["reveal"]
            self.assertTrue(proof["source_canvas_pixel_exact"])
            self.assertEqual(proof["canvas_sha256"],
                             hashlib.sha256(im.convert("RGB").tobytes()).hexdigest())
            decoded = subprocess.check_output([
                "ffmpeg", "-v", "error", "-i", str(output), "-f", "framemd5", "-"
            ], text=True)
            frames = [line.rsplit(",", 1)[1].strip() for line in decoded.splitlines()
                      if line and not line.startswith("#")]
            self.assertEqual(len(frames), 24)
            self.assertGreater(len(set(frames)), 10)
            raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(output),
                                           "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
            stride = 72 * 128 * 3
            self.assertLess(sum(abs(a-b) for a,b in zip(raw[-stride:], raw[-2*stride:-stride])) / stride, 1.0)
            self.assertGreater(proof["changing_canvas_frames"], 10)
            self.assertEqual(report["frames"], 24)
            self.assertTrue(report["decode_verified"])
            self.assertGreater(output.stat().st_size, 0)
