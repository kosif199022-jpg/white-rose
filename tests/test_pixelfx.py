import hashlib
import unittest
from white_rose import pixelfx

SPEC = {"effect": "burst", "width": 32, "height": 32, "frames": 12,
        "fps": 12, "particles": 60,
        "palette": ["#f2c14e", "#e58aa5", "#ffffff"], "seed": 7}

def bundle(**over):
    data = {"film": {"name": "dawn"}, "licence": "MIT (font excluded)",
            "source": {"link_mode": "model-only"},
            "spec": dict(SPEC), "status": "completed", "accepted": []}
    data.update(over)
    return data

class PixelfxTests(unittest.TestCase):
    def test_frames_have_ink(self):
        out = pixelfx.pixelfx_compile(SPEC)
        self.assertEqual(len(out["ink_per_frame"]), 12)
        self.assertGreater(max(out["ink_per_frame"]), 10)
    def test_deterministic(self):
        self.assertEqual(pixelfx.pixelfx_compile(SPEC)["sha256"],
                         pixelfx.pixelfx_compile(SPEC)["sha256"])
    def test_seed_changes(self):
        other = pixelfx.pixelfx_compile(dict(SPEC, seed=8))
        self.assertNotEqual(other["sha256"],
                            pixelfx.pixelfx_compile(SPEC)["sha256"])
    def test_sheet_png(self):
        out = pixelfx.pixelfx_compile(SPEC)
        png = pixelfx.pixelfx_png_bytes(out)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertTrue(hashlib.sha256(png).hexdigest())
    def test_all_effects(self):
        for effect in ("spark", "burst", "trail", "ring"):
            out = pixelfx.pixelfx_compile(dict(SPEC, effect=effect))
            self.assertGreater(max(out["ink_per_frame"]), 0, effect)
    def test_oversize_refused(self):
        with self.assertRaises(ValueError):
            pixelfx.pixelfx_compile(dict(SPEC, particles=99999))
    def test_handler_ships(self):
        report = pixelfx.HANDLERS["film.pixelfx"](bundle())
        self.assertTrue(report["ok"], report["text"])
        self.assertIn("sheet_sha256", report)
    def test_coverage_six(self):
        self.assertEqual(pixelfx.pixelfx_coverage()["enforced"], 6)

if __name__ == "__main__":
    unittest.main()
