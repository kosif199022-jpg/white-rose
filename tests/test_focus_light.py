import unittest

from PIL import Image

from white_rose import focus_light


class FocusLightTest(unittest.TestCase):
    def test_preserves_center_and_softens_to_edge(self):
        mask, report = focus_light.prepare(
            {"center": [.505, .505], "radii": [.4, .3], "dim": .5}, 100, 100)
        self.assertEqual(report["space"], "screen")
        image = Image.new("RGB", (100, 100), (200, 140, 80))
        result = focus_light.apply(image.tobytes(), 100, 100, mask)
        result = Image.frombytes("RGB", (100, 100), result)
        self.assertEqual(result.getpixel((50, 50)), (200, 140, 80))
        self.assertEqual(result.getpixel((0, 0)), (100, 70, 40))
        self.assertGreater(result.getpixel((78, 50))[0], 100)
        self.assertLess(result.getpixel((78, 50))[0], 200)

    def test_rejects_unknown_and_invalid_config(self):
        for tweak in ({"radii": [0, .5]}, {"target": "auto"}, {"dim": True},
                      {"dim": float("nan")}, {"center": [1.1, 0]},
                      {"inner": 1}):
            with self.subTest(tweak=tweak), self.assertRaises(ValueError):
                focus_light.prepare({"center": [.5, .5], "radii": [.35, .35],
                                     "dim": .38, **tweak}, 100, 100)

    def test_zero_is_byte_exact(self):
        mask, _ = focus_light.prepare(
            {"center": [.5, .5], "radii": [.3, .3], "dim": 0}, 20, 20)
        sample = bytes(range(240)) * 5
        self.assertIs(focus_light.apply(sample, 20, 20, mask), sample)

    def test_final_production_darkens_edges_without_dimming_center(self):
        import json
        from pathlib import Path
        import shutil
        import subprocess
        import tempfile

        from white_rose.produce import produce

        if not all(shutil.which(tool) for tool in ("ffmpeg", "ffprobe")):
            self.skipTest("FFmpeg and FFprobe required")
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            scene = {"width": 96, "height": 96, "fps": 16, "frames": 16,
                     "background": "#788088", "grain": 0, "strokes": [
                         {"points": [[48, 48]], "radius": 10, "color": "#ffce60"}
                     ]}
            project = {"width": 96, "height": 96, "fps": 16,
                       "mode": "pro", "sound": None,
                       "shots": [{"kind": "draw", "source": "scene.json", "frames": 16}]}
            (folder / "project.json").write_text(json.dumps(project))
            outputs = {}
            for mode, extra in (("plain", {}), ("focus", {"focus_light": {
                    "center": [.5, .5], "radii": [.40, .40], "dim": .55}})):
                (folder / "scene.json").write_text(json.dumps({**scene, **extra}))
                output = folder / (mode + ".mp4")
                report = produce(folder / "project.json", output)
                self.assertTrue(report["decode_verified"])
                self.assertEqual("focus_light" in report["shots"][0], bool(extra))
                outputs[mode] = subprocess.check_output(
                    ["ffmpeg", "-v", "error", "-i", str(output), "-f", "rawvideo",
                     "-pix_fmt", "rgb24", "-threads", "1", "-"])
                self.assertEqual(len(outputs[mode]), 16 * 96 * 96 * 3)
            for i in range(16):
                def red(x, y):
                    offset = ((i * 96 + y) * 96 + x) * 3
                    return tuple(data[offset] for data in outputs.values())
                old, new = red(6, 6)
                self.assertGreater(old - new, 40)
                old, new = red(48, 48)
                self.assertLessEqual(abs(old - new), 5)
