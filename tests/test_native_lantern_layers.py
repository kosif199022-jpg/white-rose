import shutil
import tempfile
import unittest
from pathlib import Path
from white_rose.language_layers import make_scene
from white_rose.produce import produce

HERE = Path(__file__).resolve().parents[1]
LANGS = ("java", "python", "jq")

@unittest.skipUnless(shutil.which("java") and shutil.which("jq"), "optional Java 11+ JDK and jq required")
class LanternLayers(unittest.TestCase):
    def test_seeded_workers_are_independent_and_repeatable(self):
        def spec(seed):
            return {"width": 180, "height": 320, "layers": [
                {"language": lang, "seed": seed} for lang in LANGS]}
        with tempfile.TemporaryDirectory() as root:
            _, a = make_scene(spec(71), root)
            _, b = make_scene(spec(71), root)
            _, c = make_scene(spec(72), root)
        self.assertEqual(a, b)
        self.assertEqual([item["language"] for item in a], list(LANGS))
        self.assertEqual([item["strokes"] for item in a], [17, 14, 10])
        self.assertEqual(len({item["stroke_sha256"] for item in a}), 3)
        for one, two in zip(a, c):
            self.assertNotEqual(one["stroke_sha256"], two["stroke_sha256"])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "optional video tools required")
    def test_real_video(self):
        with tempfile.TemporaryDirectory() as root:
            out = Path(root)/"proof.mp4"
            r = produce(HERE/"examples/language-layers/lantern-production.json", out)
            self.assertEqual(r["frames"], 48)
            self.assertTrue(r["decode_verified"])
            self.assertGreater(out.stat().st_size, 2500)
            self.assertEqual([x["language"] for x in r["shots"][0]["language_workers"]], list(LANGS))
