"""اختبارات النوتان — صور تركيبية بـ PIL فقط."""
import io
import unittest

from PIL import Image

from white_rose import notan


def png(pixels, size=(60, 60)):
    img = Image.new("RGB", size)
    img.putdata(pixels)
    buf = io.BytesIO(); img.save(buf, format="PNG")
    return buf.getvalue()


def solid(v, size=(60, 60)):
    return png([(v, v, v)] * (size[0] * size[1]), size)


def halves():
    # يسار أسود يمين أبيض: توازن مركزي، حصص نصف/نصف
    return png([(0, 0, 0) if x < 30 else (255, 255, 255)
                for y in range(60) for x in range(60)])


def dark_left_spot():
    # بقعة داكنة صغيرة يسارًا على أرضية فاتحة: جذب يساري
    px = []
    for y in range(60):
        for x in range(60):
            px.append((0, 0, 0) if x < 20 and 15 <= y < 45 else (240, 240, 240))
    return png(px)


def checker():
    return png([(0, 0, 0) if (x + y) % 2 else (255, 255, 255)
                for y in range(60) for x in range(60)])


class NotanTests(unittest.TestCase):
    def test_halves_balanced(self):
        p = notan.notan_plan(halves(), levels=2)
        self.assertEqual(p["shares"], [0.5, 0.5])
        self.assertEqual(p["dark_light_ratio"], 1.0)
        self.assertLess(p["balance_offset"], 0.05)
        self.assertEqual(p["verdict"], "balanced")
        self.assertAlmostEqual(p["left_right_balance"], 1.0, places=2)

    def test_solid_is_monotone(self):
        p = notan.notan_plan(solid(128), levels=3)
        self.assertEqual(p["verdict"], "monotone")
        self.assertIn("monotony", [f["code"] for f in notan.notan_check(p)])
        self.assertEqual(p["attraction_center"], [0.5, 0.5])

    def test_spot_pulls_centre_left(self):
        p = notan.notan_plan(dark_left_spot(), levels=3)
        self.assertLess(p["attraction_center"][0], 0.40)
        self.assertEqual(p["verdict"], "off-balance")

    def test_checker_fragmented(self):
        p = notan.notan_plan(checker(), levels=2)
        self.assertGreater(p["fragmentation"], 0.9)
        self.assertIn("fragmented", p["findings"])

    def test_ross_nine_scale_names_and_shares_sum(self):
        p = notan.notan_plan(halves(), levels=9)
        self.assertEqual(p["value_names"][0], "Blk")
        self.assertEqual(p["value_names"][-1], "Wt")
        self.assertAlmostEqual(sum(p["shares"]), 1.0, places=3)

    def test_adaptive_vs_scale(self):
        # صورة كلها في مدى ضيق 100..140: scale مجموعة واحدة، adaptive تتوزع
        px = [(100 + x, 100 + x, 100 + x) for y in range(60) for x in range(60)]
        img = png(px)
        self.assertEqual(notan.notan_plan(img, 3, "scale")["dominant_share"], 1.0)
        self.assertLess(notan.notan_plan(img, 3, "adaptive")["dominant_share"], 0.6)

    def test_posterize_png_values(self):
        out = notan.notan_png(halves(), levels=2)
        img = Image.open(io.BytesIO(out))
        self.assertEqual(img.size, (60, 60))
        self.assertEqual(sorted(set(img.convert("L").getdata())), [0, 255])
        out3 = notan.notan_png(solid(200), levels=3)
        self.assertEqual(set(Image.open(io.BytesIO(out3)).convert("L").getdata()),
                         {255})

    def test_deterministic_and_report_text(self):
        a, b = notan.notan_plan(halves(), 4), notan.notan_plan(halves(), 4)
        self.assertEqual(a, b)
        self.assertEqual(notan.notan_report(a)["verdict"], a["verdict"])
        self.assertIn("verdict=", notan.notan_text(a))

    def test_rejects_bad_input(self):
        for bad in (b"not png", "text", None):
            with self.assertRaises(ValueError):
                notan.notan_plan(bad)
        with self.assertRaises(ValueError):
            notan.notan_plan(halves(), levels=5)
        with self.assertRaises(ValueError):
            notan.notan_plan(halves(), mode="otsu")
        with self.assertRaises(ValueError):
            notan.notan_check({"kind": "x"})


if __name__ == "__main__":
    unittest.main()
