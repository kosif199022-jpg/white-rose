"""film.style_library / film.style_custom / film.style_demo."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from white_rose import core, filmstyles


class FilmStyleTests(unittest.TestCase):
    def test_registered_and_planned(self):
        for cid in ("film.style_library", "film.style_custom", "film.style_demo"):
            self.assertIn(cid, core.HANDLERS)
        ids = [s["id"] for s in core.plan("film style library demo in code")["steps"]]
        self.assertIn("film.style_demo", ids)

    def test_library_has_valid_original_styles(self):
        out = filmstyles.library({})
        self.assertEqual(out["total"], 12)
        self.assertEqual(len({s["id"] for s in out["styles"]}), 12)
        for s in filmstyles.STYLES:
            checked = filmstyles.validate_style(s)
            self.assertGreaterEqual(checked["contrast"]["readable_accents"], 1, s["id"])
        self.assertIn("nothing", out["source"]["copied"])

    def test_library_search(self):
        self.assertEqual(filmstyles.library({"query": "rain"})["count"], 1)
        self.assertEqual(filmstyles.library({"pattern": "scan"})["count"], 2)
        with self.assertRaises(ValueError):
            filmstyles.library({"pattern": "laser"})

    def test_custom_style_contrast_and_hash(self):
        style = {"name": "My Dawn", "palette": ["#ffffff", "#ffcc66"], "background": "#101820",
                 "pattern": "drift", "camera": "push_in", "do": ["slow"], "dont": ["neon"]}
        a = filmstyles.custom({"style": style})
        b = filmstyles.custom({"style": dict(style)})
        self.assertEqual(a["sha256"], b["sha256"])
        self.assertEqual(a["contrast"]["readable_accents"], 2)
        self.assertNotEqual(a["sha256"], filmstyles.custom({"style": dict(style, camera="static")})["sha256"])

    def test_custom_style_refusals(self):
        base = {"name": "x", "palette": ["#ffffff", "#000000"], "background": "#808080", "pattern": "rain"}
        for bad in (dict(base, prompt="copied text"), dict(base, style_text="copied"),
                    dict(base, palette=["#7f7f7f", "#818181"]), dict(base, pattern="laser"),
                    dict(base, background="grey"), dict(base, density=0), dict(base, extra=1),
                    {"palette": ["#fff"]}):
            with self.assertRaises(ValueError):
                filmstyles.custom({"style": bad})

    def test_demo_is_deterministic_and_seeded(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = lambda name, seed: filmstyles.demo({
                "style": "first-rain-dust", "out_dir": str(Path(tmp) / name), "seconds": 1,
                "fps": 8, "width": 160, "height": 90, "seed": seed, "mp4": False})
            a, b, c = run("a", 3), run("b", 3), run("c", 4)
            self.assertEqual(a["frames"], 8)
            self.assertEqual(len(list(Path(a["frames_dir"]).glob("frame_*.png"))), 8)
            self.assertEqual(a["film_pixels_sha256"], b["film_pixels_sha256"])
            self.assertNotEqual(a["film_pixels_sha256"], c["film_pixels_sha256"])
            self.assertNotEqual(a["first_frame_sha256"], a["last_frame_sha256"])
            self.assertIsNone(a["mp4"])
            report = json.loads(Path(a["report"]).read_text(encoding="utf-8"))
            self.assertEqual(report["film_pixels_sha256"], a["film_pixels_sha256"])

    def test_every_style_and_custom_style_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            for s in filmstyles.STYLES:
                out = filmstyles.demo({"style": s["id"], "out_dir": str(Path(tmp) / s["id"]),
                                       "seconds": 1, "fps": 6, "width": 96, "height": 64, "mp4": False})
                self.assertEqual(out["frames"], 6)
            mine = {"name": "Mine", "palette": ["#ffffff", "#ff3366"], "background": "#000000",
                    "pattern": "bloom", "camera": "sway"}
            out = filmstyles.demo({"style": mine, "out_dir": str(Path(tmp) / "mine"),
                                   "seconds": 1, "fps": 6, "width": 96, "height": 64, "mp4": False})
            self.assertEqual(out["style"]["name"], "Mine")

    def test_demo_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "keep.txt").write_text("mine")
            with self.assertRaises(ValueError):
                filmstyles.demo({"style": "sea-morning", "out_dir": tmp, "seconds": 1, "fps": 6})
            self.assertEqual((Path(tmp) / "keep.txt").read_text(), "mine")

    def test_demo_limits(self):
        with tempfile.TemporaryDirectory() as tmp:
            for bad in ({"seconds": 20}, {"fps": 60}, {"width": 101}, {"style": "unknown"}, {"mp4": "yes"}):
                payload = {"style": "sea-morning", "out_dir": str(Path(tmp) / "x"), "seconds": 1}
                payload.update(bad)
                with self.assertRaises(ValueError):
                    filmstyles.demo(payload)

    @unittest.skipUnless(shutil.which("ffmpeg"), "requires FFmpeg")
    def test_demo_mp4(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = core.execute("film.style_demo", {"style": "pulse-studio", "out_dir": str(Path(tmp) / "m"),
                                                   "seconds": 1, "fps": 12, "width": 128, "height": 72})
            mp4 = out["result"]["mp4"]
            self.assertTrue(mp4 and Path(mp4).stat().st_size > 0, out)


if __name__ == "__main__":
    unittest.main()
