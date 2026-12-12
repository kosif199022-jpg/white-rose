"""jp.rubytext / jp.creativesketch: furigana layout, sketch loop, Ruby bridge."""
import tempfile
import unittest
from pathlib import Path

from white_rose import jpkit


class RubyTextTests(unittest.TestCase):
    def test_parse_mono_group_plain(self):
        toks = jpkit.parse_ruby("{漢字|かん/じ}と{今日|きょう}は")
        self.assertEqual([t["mode"] for t in toks],
                         ["mono", "plain", "group", "plain"])
        self.assertEqual(toks[0]["reading"], ["かん", "じ"])

    def test_parse_rejects_bad_markup(self):
        for bad in ("{漢字}", "{漢字|かん/じ/extra}", "{漢字|}", "漢字}", "{|かん}"):
            with self.assertRaises(ValueError):
                jpkit.parse_ruby(bad)

    def test_mono_centred_half_size_no_overhang(self):
        layout = jpkit.layout_ruby("{漢|かん}", max_width_em=12)
        run = layout["lines"][0]["runs"][0]
        self.assertEqual(run["width"], 1.0)          # 2 ruby chars * 0.5em
        self.assertEqual([c["x"] for c in run["ruby_chars"]], [0.0, 0.5])
        # long reading widens unit instead of overhanging neighbours
        run = jpkit.layout_ruby("{市|バザール}")["lines"][0]["runs"][0]
        self.assertEqual(run["width"], 2.0)
        self.assertEqual(run["base_x"], 0.5)         # base centred under ruby

    def test_group_short_reading_distributed_1_2_1(self):
        run = jpkit.layout_ruby("{日本語|にほんご}")["lines"][0]["runs"][0]
        xs = [c["x"] for c in run["ruby_chars"]]
        # span 3em, 4 ruby chars solid 2em, slack 1em: edge 1/8, gaps 2/8
        self.assertAlmostEqual(xs[0], 1 / 8, places=3)
        self.assertAlmostEqual(xs[1] - xs[0] - 0.5, 2 * xs[0], places=3)

    def test_group_unbreakable_mono_breakable(self):
        group = jpkit.layout_ruby("{日本語|にほんご}{日本語|にほんご}",
                                  max_width_em=4)
        self.assertEqual(group["line_count"], 2)
        mono = jpkit.layout_ruby("{日|に}{本|ほん}{語|ご}{日|に}",
                                 max_width_em=3)
        self.assertEqual(mono["line_count"], 2)
        self.assertEqual(len(mono["lines"][0]["runs"]), 3)

    def test_kinsoku_no_line_start_closing_or_small_kana(self):
        layout = jpkit.layout_ruby("あいう。えお", max_width_em=3)
        for line in layout["lines"][1:]:
            self.assertNotIn(line["runs"][0]["base"], jpkit.NO_LINE_START)
        layout = jpkit.layout_ruby("あいうっえお", max_width_em=3)
        for line in layout["lines"][1:]:
            self.assertNotEqual(line["runs"][0]["base"], "っ")

    def test_kinsoku_no_line_end_opening_bracket(self):
        layout = jpkit.layout_ruby("あい「うえお", max_width_em=3)
        for line in layout["lines"][:-1]:
            self.assertNotIn(line["runs"][-1]["base"], jpkit.NO_LINE_END)

    def test_render_png_and_capability(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "ruby.png"
            result = jpkit.rubytext({"markup": "{漢字|かん/じ}の{勉強|べんきょう}",
                                     "out_png": str(out)})
            self.assertTrue(out.exists() and out.stat().st_size > 1000)
            self.assertEqual(result["capability"], "jp.rubytext")
            with self.assertRaises(ValueError):  # never overwrite
                jpkit.render_ruby_png("{漢|かん}", out)


class SketchTests(unittest.TestCase):
    def test_easing_endpoints_and_monotonic(self):
        for name in ("linear", "in_quad", "out_quad", "in_out", "out_bounce"):
            self.assertAlmostEqual(jpkit.ease(name, 0), 0.0, places=6)
            self.assertAlmostEqual(jpkit.ease(name, 1), 1.0, places=6)
        vals = [jpkit.ease("in_out", t / 10) for t in range(11)]
        self.assertEqual(vals, sorted(vals))
        with self.assertRaises(ValueError):
            jpkit.ease("nope", 0.5)

    def test_sketch_loop_deterministic_seeded(self):
        a = jpkit.SakuraSketch(seed=42).run_frames(6)
        b = jpkit.SakuraSketch(seed=42).run_frames(6)
        c = jpkit.SakuraSketch(seed=43).run_frames(6)
        self.assertEqual(a[-1].tobytes(), b[-1].tobytes())
        self.assertNotEqual(a[-1].tobytes(), c[-1].tobytes())
        self.assertNotEqual(a[0].tobytes(), a[-1].tobytes())  # really moves

    def test_contact_sheet_capability(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "sheet.png"
            result = jpkit.creativesketch({"frames": 8, "seed": 3,
                                           "out_png": str(out)})
            self.assertTrue(out.exists() and out.stat().st_size > 5000)
            self.assertEqual(result["contact_sheet"]["frames"], 8)


class RubyBridgeTests(unittest.TestCase):
    SPEC = {"title": "Sakura", "frames": 30, "shapes": [
        {"kind": "circle", "x": 340, "y": 120, "r": 44, "color": "red"},
        {"kind": "rect", "x": 0, "y": 256, "w": 480, "h": 64, "color": "green"}]}

    def test_generated_script_idioms_and_validation(self):
        script = jpkit.ruby_script(self.SPEC)
        for needle in ("class Scene", "attr_accessor", "def initialize",
                       "@shapes.each do |shape|", "if __FILE__ == $0",
                       "kind: :circle"):
            self.assertIn(needle, script)
        report = jpkit.validate_ruby_script(script)
        self.assertTrue(report["ok"], report)

    def test_validator_catches_unbalanced(self):
        broken = jpkit.ruby_script(self.SPEC).replace("\nend\n", "\n", 1)
        self.assertFalse(jpkit.validate_ruby_script(broken)["ok"])

    def test_spec_validation(self):
        with self.assertRaises(ValueError):
            jpkit.ruby_script({"shapes": [{"kind": "star", "x": 1, "y": 2}]})
        with self.assertRaises(ValueError):
            jpkit.ruby_script({"shapes": []})


if __name__ == "__main__":
    unittest.main()
