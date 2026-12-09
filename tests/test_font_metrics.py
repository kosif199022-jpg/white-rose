"""اختبارات قياس الخط واختيار خط النظام (white_rose.font_metrics)."""
import hashlib
import json
import os
import shutil
import tempfile
import unittest

from white_rose import font_metrics as fm

LATIN_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
# خط لاتيني فقط (بلا عربية) لاختبار مسار الـ fallback المعلن.
LATIN_ONLY_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
ARABIC_TEXT = "الوردة البيضاء"
LATIN_TEXT = "Hello White Rose"


def _latin_only_dir():
    tmp = tempfile.mkdtemp(prefix="fm-latin-only-")
    shutil.copy(LATIN_ONLY_FONT, tmp)
    return tmp


class MeasureTextTests(unittest.TestCase):
    def test_latin_measure_positive_and_bbox_consistent(self):
        m = fm.measure_text(LATIN_TEXT)
        self.assertGreater(m["width"], 0)
        self.assertGreater(m["height"], 0)
        self.assertEqual(m["width"], m["bbox"][2] - m["bbox"][0])
        self.assertEqual(m["height"], m["bbox"][3] - m["bbox"][1])
        self.assertEqual(m["size"], 64)
        self.assertEqual(m["text"], LATIN_TEXT)
        self.assertGreater(m["length"], 0)
        self.assertGreater(m["ascent"], 0)
        self.assertGreaterEqual(m["descent"], 0)
        self.assertFalse(m["fallback"])

    def test_latin_longer_text_is_wider(self):
        short = fm.measure_text("Hi", font_path=LATIN_FONT)
        long_ = fm.measure_text("Hello White Rose", font_path=LATIN_FONT)
        self.assertGreater(long_["width"], short["width"])
        self.assertGreater(long_["length"], short["length"])

    def test_arabic_measure_or_declared_fallback(self):
        fonts = fm.list_fonts()
        arabic_available = any(f["supports_arabic"] for f in fonts)
        m = fm.measure_text(ARABIC_TEXT)
        if arabic_available:
            self.assertGreater(m["width"], 0)
            self.assertGreater(m["height"], 0)
            self.assertFalse(m["fallback"])
            self.assertTrue(fm._font_covers(m["font_path"],
                                            fm._ARABIC_PROBE))
        else:
            # لا خط عربي محليًا: قياس معلن كـ fallback لا فشل صامت.
            self.assertTrue(m["fallback"])

    def test_empty_text_is_zero(self):
        m = fm.measure_text("")
        self.assertEqual(m["width"], 0)
        self.assertEqual(m["height"], 0)
        self.assertEqual(m["bbox"], [0, 0, 0, 0])
        self.assertEqual(m["length"], 0.0)

    def test_measure_is_deterministic(self):
        a = fm.measure_text(ARABIC_TEXT)
        b = fm.measure_text(ARABIC_TEXT)
        c = fm.measure_text(LATIN_TEXT)
        d = fm.measure_text(LATIN_TEXT)
        self.assertEqual(a, b)
        self.assertEqual(c, d)

    def test_larger_size_is_wider(self):
        small = fm.measure_text("Hello", font_path=LATIN_FONT, size=32)
        big = fm.measure_text("Hello", font_path=LATIN_FONT, size=64)
        self.assertGreater(big["width"], small["width"])
        self.assertGreater(big["height"], small["height"])

    def test_missing_font_raises_clear_error(self):
        missing = "/nonexistent/fonts/NoSuchFont.ttf"
        with self.assertRaises(FileNotFoundError) as ctx:
            fm.measure_text("Hello", font_path=missing)
        self.assertIn("not found", str(ctx.exception))
        self.assertIn(missing, str(ctx.exception))

    def test_invalid_size_rejected(self):
        for bad in (0, -12, "big"):
            with self.assertRaises(ValueError):
                fm.measure_text("Hello", size=bad)

    def test_non_string_text_rejected(self):
        with self.assertRaises(ValueError):
            fm.measure_text(123)

    def test_explicit_font_path_is_used(self):
        m = fm.measure_text(LATIN_TEXT, font_path=LATIN_FONT, size=48)
        self.assertEqual(m["font_path"], LATIN_FONT)
        self.assertEqual(m["size"], 48)

    def test_explicit_script_overrides_detection(self):
        m = fm.measure_text(LATIN_TEXT, script="latin")
        self.assertFalse(m["fallback"])
        with self.assertRaises(ValueError):
            fm.measure_text(LATIN_TEXT, script="cyrillic")


class ChooseFontTests(unittest.TestCase):
    def test_choose_arabic_supports_arabic_or_declared_fallback(self):
        fonts = fm.list_fonts()
        arabic_available = any(f["supports_arabic"] for f in fonts)
        chosen = fm.choose_font("arabic")
        self.assertEqual(chosen["script"], "arabic")
        self.assertTrue(os.path.isfile(chosen["path"]))
        if arabic_available:
            self.assertFalse(chosen["fallback"])
            self.assertIsNone(chosen["fallback_note"])
            self.assertTrue(fm._font_covers(chosen["path"],
                                            fm._ARABIC_PROBE))
        else:
            self.assertTrue(chosen["fallback"])
            self.assertIn("no Arabic font", chosen["fallback_note"])

    def test_choose_latin_supports_latin(self):
        chosen = fm.choose_font("latin")
        self.assertEqual(chosen["script"], "latin")
        self.assertFalse(chosen["fallback"])
        self.assertTrue(fm._font_covers(chosen["path"], fm._LATIN_PROBE))

    def test_choose_font_prefer_is_respected(self):
        chosen = fm.choose_font("latin", prefer=["DejaVu Serif"])
        self.assertEqual(chosen["family"], "DejaVu Serif")
        available = {f["family"] for f in fm.list_fonts() if f["supports_arabic"]}
        default_ar = fm.choose_font("arabic")["family"]
        alternate = next((name for name in ("Amiri", "Noto Kufi Arabic", "Noto Sans Arabic")
                          if name in available and name != default_ar), None)
        if alternate:
            self.assertEqual(fm.choose_font("arabic", prefer=[alternate])["family"], alternate)
        elif available:
            self.assertEqual(fm.choose_font("arabic", prefer=["Unavailable Face"])["family"],
                             default_ar)

    def test_choose_font_invalid_script(self):
        with self.assertRaises(ValueError):
            fm.choose_font("cyrillic")

    def test_fallback_when_no_arabic_font(self):
        tmp = _latin_only_dir()
        try:
            chosen = fm.choose_font("arabic", font_dirs=[tmp])
            self.assertTrue(chosen["fallback"])
            self.assertIsNotNone(chosen["fallback_note"])
            self.assertIn("no Arabic font", chosen["fallback_note"])
            self.assertIn("Latin fallback", chosen["fallback_note"])
            self.assertEqual(chosen["path"],
                             os.path.join(tmp, "DejaVuSerif.ttf"))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_fallback_report_declares_note(self):
        tmp = _latin_only_dir()
        try:
            rep = fm.font_metrics_report(ARABIC_TEXT, font_dirs=[tmp])
            self.assertTrue(rep["fallback"])
            self.assertIn("no Arabic font", rep["fallback_note"])
            self.assertFalse(rep["arabic_font_available"])
            self.assertEqual(rep["fonts_found"], 1)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_no_fonts_at_all_is_a_clear_error(self):
        tmp = tempfile.mkdtemp(prefix="fm-empty-")
        try:
            with self.assertRaises(ValueError) as ctx:
                fm.choose_font("arabic", font_dirs=[tmp])
            self.assertIn("no font files", str(ctx.exception))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_detect_script(self):
        self.assertEqual(fm.detect_script(ARABIC_TEXT), "arabic")
        self.assertEqual(fm.detect_script("Hello 123"), "latin")
        self.assertEqual(fm.detect_script("سلام Hello"), "arabic")
        self.assertEqual(fm.detect_script(""), "latin")


class MeasureLinesTests(unittest.TestCase):
    def test_multiline_counts_and_totals(self):
        text = "الوردة\nالبيضاء\nWhite Rose"
        m = fm.measure_lines(text)
        self.assertEqual(m["line_count"], 3)
        self.assertEqual(len(m["lines"]), 3)
        self.assertEqual([ln["text"] for ln in m["lines"]],
                         ["الوردة", "البيضاء", "White Rose"])
        self.assertEqual(m["max_width"],
                         max(ln["width"] for ln in m["lines"]))
        self.assertEqual(m["total_height"],
                         3 * (m["lines"][0]["ascent"]
                              + m["lines"][0]["descent"]))
        self.assertGreater(m["total_height"],
                           m["lines"][0]["height"])

    def test_single_line_equals_measure_text(self):
        a = fm.measure_lines(LATIN_TEXT)
        b = fm.measure_text(LATIN_TEXT)
        self.assertEqual(a["line_count"], 1)
        self.assertEqual(a["lines"][0], b)
        self.assertEqual(a["max_width"], b["width"])


class ReportTests(unittest.TestCase):
    def test_report_structure(self):
        rep = fm.font_metrics_report("سلام Hello", size=48)
        self.assertEqual(rep["capability"], "text.font_metrics")
        self.assertEqual(rep["kind"], fm.FONT_METRICS_KIND)
        self.assertEqual(rep["text"], "سلام Hello")
        self.assertEqual(rep["script"], "arabic")
        self.assertEqual(rep["size"], 48)
        self.assertTrue(os.path.isfile(rep["font_path"]))
        self.assertIn("font_family", rep)
        self.assertIn("lines", rep)
        self.assertEqual(rep["line_count"], len(rep["lines"]))
        self.assertGreaterEqual(rep["max_width"], 0)
        self.assertGreater(rep["total_height"], 0)
        self.assertIsInstance(rep["arabic_font_available"], bool)
        self.assertGreater(rep["fonts_found"], 0)
        self.assertIsInstance(rep["shaped"], bool)

    def test_handler_roundtrip(self):
        rep = fm.HANDLERS["text.font_metrics"](
            {"text": LATIN_TEXT, "size": 32})
        self.assertEqual(rep["capability"], "text.font_metrics")
        self.assertEqual(rep["size"], 32)
        with self.assertRaises(ValueError):
            fm.HANDLERS["text.font_metrics"]({"size": 32})


class DemoHashTests(unittest.TestCase):
    def test_demo_sha256_recomputes(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        path = os.path.join(root, "examples", "font_metrics_demo.json")
        with open(path, encoding="utf-8") as fh:
            demo = json.load(fh)
        recorded = demo.pop("demo_sha256")
        demo.pop("hash_note", None)
        canonical = json.dumps(demo, sort_keys=True, ensure_ascii=False,
                               separators=(",", ":")).encode("utf-8")
        self.assertEqual(hashlib.sha256(canonical).hexdigest(), recorded)
        self.assertTrue(demo["fonts"]["arabic_available"])
        self.assertEqual(demo["arabic"]["text"], ARABIC_TEXT)
        self.assertEqual(demo["latin"]["text"], "White Rose")
        self.assertEqual(demo["multiline"]["line_count"], 2)


if __name__ == "__main__":
    unittest.main()
