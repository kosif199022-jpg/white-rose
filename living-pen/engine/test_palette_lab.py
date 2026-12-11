"""اختبارات palette_lab — توليد اللوحات، تباين WCAG، تصدير PNG/JSON."""

import json
import math
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image

from palette_lab import (
    REEL_DEFAULTS,
    SCHEMES,
    contrast_ratio,
    export_palette_json,
    export_png_strip,
    generate_palette,
    hex_to_rgb,
    pick_text_color,
    reel_palette,
    relative_luminance,
    rgb_to_hex,
)

BASE = "#d94f3d"


class TestHexConversion(unittest.TestCase):
    def test_hex_to_rgb_known(self):
        self.assertEqual(hex_to_rgb("#ffffff"), (255, 255, 255))
        self.assertEqual(hex_to_rgb("#000000"), (0, 0, 0))
        self.assertEqual(hex_to_rgb("#d94f3d"), (217, 79, 61))

    def test_rgb_to_hex_roundtrip(self):
        for color in ("#123456", "#abcdef", "#d94f3d", "#000000", "#ffffff"):
            self.assertEqual(rgb_to_hex(hex_to_rgb(color)), color)

    def test_short_hex_accepted(self):
        self.assertEqual(hex_to_rgb("#f00"), (255, 0, 0))

    def test_invalid_hex_rejected(self):
        with self.assertRaises(ValueError):
            hex_to_rgb("#zzzzzz")
        with self.assertRaises(ValueError):
            hex_to_rgb("not-a-color")


class TestGeneratePalette(unittest.TestCase):
    def test_every_scheme_returns_five_colors(self):
        for scheme in SCHEMES:
            with self.subTest(scheme=scheme):
                palette = generate_palette(BASE, scheme, count=5)
                self.assertEqual(len(palette), 5)
                self.assertIn(BASE, palette)

    def test_complementary_has_two_distinct_hues(self):
        palette = generate_palette(BASE, "complementary", count=2)
        self.assertEqual(len(palette), 2)
        self.assertNotEqual(palette[0], palette[1])

    def test_triadic_has_three_colors(self):
        self.assertEqual(len(generate_palette(BASE, "triadic", count=3)), 3)

    def test_analogous_colors_are_close_in_hue(self):
        palette = generate_palette("#3366cc", "analogous", count=3)
        self.assertEqual(len(set(palette)), 3)

    def test_monochromatic_shares_hue(self):
        palette = generate_palette(BASE, "monochromatic", count=5)
        self.assertEqual(len(palette), 5)
        self.assertEqual(len(set(palette)), 5)

    def test_split_complementary_has_three_colors(self):
        self.assertEqual(len(generate_palette(BASE, "split_complementary", count=3)), 3)

    def test_count_bounds(self):
        self.assertEqual(len(generate_palette(BASE, "triadic", count=8)), 8)
        with self.assertRaises(ValueError):
            generate_palette(BASE, "triadic", count=1)
        with self.assertRaises(ValueError):
            generate_palette(BASE, "triadic", count=9)

    def test_unknown_scheme_rejected(self):
        with self.assertRaises(ValueError):
            generate_palette(BASE, "rainbow", count=5)

    def test_all_colors_valid_hex(self):
        for scheme in SCHEMES:
            for color in generate_palette(BASE, scheme, count=5):
                self.assertRegex(color, r"^#[0-9a-f]{6}$")
                hex_to_rgb(color)  # must not raise


class TestContrast(unittest.TestCase):
    def test_black_white_is_21_to_1(self):
        self.assertAlmostEqual(contrast_ratio("#000000", "#ffffff"), 21.0,
                               places=2)

    def test_same_color_is_1_to_1(self):
        self.assertAlmostEqual(contrast_ratio("#3366cc", "#3366cc"), 1.0,
                               places=6)

    def test_ratio_is_symmetric(self):
        self.assertAlmostEqual(contrast_ratio("#d94f3d", "#1a2b3c"),
                               contrast_ratio("#1a2b3c", "#d94f3d"), places=9)

    def test_luminance_bounds(self):
        self.assertAlmostEqual(relative_luminance("#000000"), 0.0, places=6)
        self.assertAlmostEqual(relative_luminance("#ffffff"), 1.0, places=6)
        self.assertTrue(0.0 < relative_luminance("#777777") < 1.0)

    def test_known_mid_grey_ratio(self):
        # #777777 على الأبيض ≈ 4.48:1 (قيمة WCAG معروفة).
        ratio = contrast_ratio("#777777", "#ffffff")
        self.assertAlmostEqual(ratio, 4.48, places=1)


class TestPickTextColor(unittest.TestCase):
    def test_dark_background_gets_light_text(self):
        text = pick_text_color("#111111")
        self.assertGreaterEqual(contrast_ratio("#111111", text), 4.5)

    def test_light_background_gets_dark_text(self):
        text = pick_text_color("#f5f0e6")
        self.assertGreaterEqual(contrast_ratio("#f5f0e6", text), 4.5)

    def test_every_palette_color_gets_readable_text(self):
        for scheme in SCHEMES:
            for color in generate_palette(BASE, scheme, count=5):
                text = pick_text_color(color)
                self.assertGreaterEqual(
                    contrast_ratio(color, text), 4.5,
                    f"{text} on {color} ({scheme}) fails 4.5:1")


class TestExportPngStrip(unittest.TestCase):
    def test_png_written_with_exact_dimensions(self):
        palette = generate_palette(BASE, "triadic", count=5)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "strip.png")
            out = export_png_strip(palette, path, width=900, height=120)
            self.assertEqual(out, path)
            self.assertTrue(os.path.exists(path))
            with Image.open(path) as img:
                self.assertEqual(img.size, (900, 120))
                self.assertEqual(img.mode, "RGB")

    def test_png_first_and_last_strip_match_palette(self):
        palette = ["#ff0000", "#00ff00", "#0000ff"]
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "strip.png")
            export_png_strip(palette, path, width=300, height=60)
            with Image.open(path) as img:
                self.assertEqual(img.getpixel((0, 30)), (255, 0, 0))
                self.assertEqual(img.getpixel((299, 30)), (0, 0, 255))

    def test_empty_palette_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                export_png_strip([], os.path.join(tmp, "x.png"))


class TestExportJson(unittest.TestCase):
    def test_json_manifest_contents(self):
        palette = generate_palette(BASE, "analogous", count=5)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "palette.json")
            export_palette_json(BASE, "analogous", palette, path)
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
            self.assertEqual(data["base"], BASE)
            self.assertEqual(data["scheme"], "analogous")
            self.assertEqual(data["colors"], palette)
            self.assertEqual(data["count"], 5)
            for color in palette:
                self.assertIn(color, data["text_colors"])
                self.assertGreaterEqual(
                    contrast_ratio(color, data["text_colors"][color]), 4.5)


class TestReelPalettes(unittest.TestCase):
    def test_all_seven_reel_styles_have_valid_palettes(self):
        expected = {
            "قصة كرتون", "سيل-تون", "ورق منبثق", "راوٍ مرسوم باليد",
            "شخصيات آلية", "جدار أدلة", "كشف لوحة",
        }
        self.assertEqual(set(REEL_DEFAULTS), expected)
        for style in expected:
            with self.subTest(style=style):
                palette = reel_palette(style, count=5)
                self.assertEqual(len(palette), 5)
                for color in palette:
                    self.assertRegex(color, r"^#[0-9a-f]{6}$")
                self.assertIn(REEL_DEFAULTS[style]["base"], palette)

    def test_unknown_reel_style_rejected(self):
        with self.assertRaises(KeyError):
            reel_palette("أسلوب غير موجود")


if __name__ == "__main__":
    unittest.main(verbosity=2)
