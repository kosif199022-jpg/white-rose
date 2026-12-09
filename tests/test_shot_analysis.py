"""اختبارات تحليل اللقطة (white_rose.shot_analysis).

كل الصور تركيبية مولّدة بـ PIL داخل الاختبار نفسه — لا وسائط
حقيقية ولا ملفات خارجية.
"""
import io
import random
import unittest

from PIL import Image

from white_rose import shot_analysis as sa


def make_png(size, fill=None, pixels=None, mode="RGB"):
    """ولّد بايتات PNG تركيبية: لون موحّد أو خريطة بكسلات."""
    image = Image.new(mode, size, fill if fill is not None else (0, 0, 0))
    if pixels is not None:
        image.putdata(pixels)
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    return buf.getvalue()


def solid_png(value, size=(90, 90)):
    """صورة رمادية موحّدة بقيمة سطوع معروفة."""
    return make_png(size, fill=(value, value, value))


def thirds_png():
    """صورة 90×90: كل عمود من الأثلاث سطوع مختلف (30/128/220)."""
    pixels = []
    for _y in range(90):
        for x in range(90):
            v = 30 if x < 30 else (128 if x < 60 else 220)
            pixels.append((v, v, v))
    return make_png((90, 90), pixels=pixels)


def noisy_band_png(seed=7):
    """صورة متوسطة لكن شريطها الأوسط مزدحم (ضجيج عشوائي)."""
    rng = random.Random(seed)
    pixels = []
    for y in range(90):
        for _x in range(90):
            if 30 <= y < 60:
                v = rng.choice((0, 255))
            else:
                v = 128
            pixels.append((v, v, v))
    return make_png((90, 90), pixels=pixels)


class BrightDarkMidTests(unittest.TestCase):
    def test_bright_image_values(self):
        plan = sa.shot_analysis_plan(solid_png(240))
        self.assertEqual(plan["brightness_mean"], 240.0)
        self.assertEqual(plan["brightness_std"], 0.0)
        self.assertEqual(plan["contrast"], 0.0)
        self.assertEqual(plan["saturation_mean"], 0.0)
        self.assertEqual(plan["width"], 90)
        self.assertEqual(plan["height"], 90)

    def test_dark_image_values(self):
        plan = sa.shot_analysis_plan(solid_png(10))
        self.assertEqual(plan["brightness_mean"], 10.0)
        self.assertEqual(plan["brightness_std"], 0.0)

    def test_mid_image_values(self):
        plan = sa.shot_analysis_plan(solid_png(128))
        self.assertEqual(plan["brightness_mean"], 128.0)
        self.assertEqual(plan["brightness_std"], 0.0)

    def test_half_black_half_white(self):
        pixels = ([(0, 0, 0)] * 45 + [(255, 255, 255)] * 45) * 90
        plan = sa.shot_analysis_plan(make_png((90, 90), pixels=pixels))
        self.assertEqual(plan["brightness_mean"], 127.5)
        self.assertEqual(plan["brightness_std"], 127.5)
        self.assertEqual(plan["contrast"], 127.5)

    def test_coloured_image_has_saturation(self):
        plan = sa.shot_analysis_plan(make_png((30, 30), fill=(200, 30, 30)))
        self.assertGreater(plan["saturation_mean"], 0.5)
        self.assertAlmostEqual(plan["brightness_mean"], 80.83, places=1)

    def test_grey_image_is_monochrome(self):
        check = sa.shot_analysis_check(
            sa.shot_analysis_plan(solid_png(128)))
        self.assertTrue(any(f["code"] == "monochrome"
                            for f in check["findings"]))

    def test_coloured_image_not_monochrome(self):
        check = sa.shot_analysis_check(
            sa.shot_analysis_plan(
                make_png((30, 30), fill=(200, 30, 30))))
        self.assertFalse(any(f["code"] == "monochrome"
                             for f in check["findings"]))


class GatesTests(unittest.TestCase):
    def test_bright_image_warns_blown_out(self):
        check = sa.shot_analysis_check(
            sa.shot_analysis_plan(solid_png(240)))
        self.assertTrue(check["ok"])
        self.assertTrue(any(f["code"] == "blown-out"
                            for f in check["findings"]))

    def test_dark_image_warns_too_dark(self):
        check = sa.shot_analysis_check(
            sa.shot_analysis_plan(solid_png(10)))
        self.assertTrue(any(f["code"] == "too-dark"
                            for f in check["findings"]))

    def test_mid_image_has_no_gate_warnings(self):
        check = sa.shot_analysis_check(
            sa.shot_analysis_plan(
                make_png((30, 30), fill=(120, 140, 100))))
        self.assertEqual(check["warnings"], 0)
        self.assertEqual(check["findings"], [])


class ThirdsGridTests(unittest.TestCase):
    def test_thirds_grid_columns(self):
        plan = sa.shot_analysis_plan(thirds_png())
        grid = plan["thirds_grid"]
        self.assertEqual(len(grid), 3)
        self.assertTrue(all(len(row) == 3 for row in grid))
        for row in grid:
            self.assertEqual(row, [30.0, 128.0, 220.0])

    def test_thirds_grid_uniform(self):
        plan = sa.shot_analysis_plan(solid_png(100, size=(60, 60)))
        self.assertEqual(plan["thirds_grid"],
                         [[100.0, 100.0, 100.0]] * 3)


class TextBandTests(unittest.TestCase):
    def test_uniform_mid_band_is_safe(self):
        plan = sa.shot_analysis_plan(solid_png(128))
        band = plan["text_band"]
        self.assertTrue(band["safe"])
        self.assertEqual(band["reasons"], [])
        self.assertEqual(band["mean"], 128.0)
        self.assertEqual(band["std"], 0.0)

    def test_noisy_mid_band_is_unsafe_busy(self):
        plan = sa.shot_analysis_plan(noisy_band_png())
        band = plan["text_band"]
        self.assertFalse(band["safe"])
        self.assertIn("busy", band["reasons"])
        self.assertGreater(band["std"], 100.0)
        check = sa.shot_analysis_check(plan)
        self.assertTrue(any(f["code"] == "text-band-busy"
                            for f in check["findings"]))

    def test_dark_mid_band_is_unsafe(self):
        plan = sa.shot_analysis_plan(solid_png(10))
        self.assertIn("too-dark", plan["text_band"]["reasons"])
        check = sa.shot_analysis_check(plan)
        self.assertTrue(any(f["code"] == "text-band-too-dark"
                            for f in check["findings"]))

    def test_bright_mid_band_is_unsafe(self):
        plan = sa.shot_analysis_plan(solid_png(240))
        self.assertIn("too-bright", plan["text_band"]["reasons"])
        check = sa.shot_analysis_check(plan)
        self.assertTrue(any(f["code"] == "text-band-too-bright"
                            for f in check["findings"]))


class RejectionTests(unittest.TestCase):
    def test_not_png_fails_politely(self):
        with self.assertRaises(ValueError):
            sa.shot_analysis_plan(b"hello, this is not a png")
        with self.assertRaises(ValueError):
            sa.shot_analysis_plan(b"")

    def test_jpeg_bytes_rejected(self):
        buf = io.BytesIO()
        Image.new("RGB", (10, 10), (1, 2, 3)).save(buf, format="JPEG")
        with self.assertRaises(ValueError):
            sa.shot_analysis_plan(buf.getvalue())

    def test_truncated_png_rejected(self):
        data = solid_png(128)
        with self.assertRaises(ValueError):
            sa.shot_analysis_plan(data[:40])

    def test_non_bytes_rejected(self):
        with self.assertRaises(ValueError):
            sa.shot_analysis_plan("not bytes")
        with self.assertRaises(ValueError):
            sa.shot_analysis_plan(None)

    def test_rgba_png_accepted(self):
        data = make_png((20, 20), fill=(255, 0, 0, 128), mode="RGBA")
        plan = sa.shot_analysis_plan(data)
        self.assertEqual(plan["width"], 20)

    def test_grey_png_accepted(self):
        data = make_png((20, 20), fill=77, mode="L")
        plan = sa.shot_analysis_plan(data)
        self.assertEqual(plan["brightness_mean"], 77.0)


class ReportHandlerTests(unittest.TestCase):
    def test_report_shape_and_text(self):
        report = sa.shot_analysis_report(
            sa.shot_analysis_plan(solid_png(128)))
        self.assertEqual(report["capability"], "visual.shot_analysis")
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertIn("منطقة نص آمنة", report["text"])
        self.assertIn("سطوع 128.0", report["text"])

    def test_handler_registered_and_runs(self):
        result = sa.HANDLERS["visual.shot_analysis"](
            {"png_bytes": solid_png(128)})
        self.assertEqual(result["capability"], "visual.shot_analysis")
        self.assertTrue(result["ok"])

    def test_handler_base64_payload(self):
        import base64
        data = base64.b64encode(solid_png(128)).decode("ascii")
        result = sa.HANDLERS["visual.shot_analysis"]({"png_b64": data})
        self.assertEqual(result["brightness_mean"], 128.0)

    def test_handler_bad_payload_rejected(self):
        with self.assertRaises(ValueError):
            sa.HANDLERS["visual.shot_analysis"]({})
        with self.assertRaises(ValueError):
            sa.HANDLERS["visual.shot_analysis"](
                {"png_bytes": b"not a png"})
        with self.assertRaises(ValueError):
            sa.HANDLERS["visual.shot_analysis"](
                {"png_b64": "!!! not base64 !!!"})

    def test_info_names_capability(self):
        self.assertIn("visual.shot_analysis", sa.INFO)
        purpose, inputs = sa.INFO["visual.shot_analysis"]
        self.assertIn("PNG", purpose)
        self.assertEqual(inputs, "png_bytes")

    def test_bad_plan_rejected(self):
        with self.assertRaises(ValueError):
            sa.shot_analysis_check({"kind": "nope"})
        with self.assertRaises(ValueError):
            sa.shot_analysis_report({})


if __name__ == "__main__":
    unittest.main()
