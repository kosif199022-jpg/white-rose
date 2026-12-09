"""اختبارات استخراج نص PDF (white_rose.pdf_text).

كل ملفات PDF هنا تركيبية مصغَّرة تُبنى داخل الاختبار نفسه
(بايتات أصلية، لا نص كتاب ولا وسائط): صفحتان، تيارات
FlateDecode، معاملات Tj وTJ، وخط ToUnicode عربي.
"""
import base64
import unittest
import zlib

from white_rose import pdf_text

PAGE1_CONTENT = (b"BT /F1 12 Tf 14 TL (Hello White Rose) Tj T* "
                 b"[(Second ) -50 (line ) 40 (2026)] TJ T* ET")
PAGE2_CONTENT = b"BT /F2 12 Tf <00410042> Tj T* ET"

TOUNICODE_CMAP = (b"/CIDInit /ProcSet findresource begin\n"
                  b"12 dict begin\nbegincmap\n"
                  b"/CIDSystemInfo << /Registry (Adobe) "
                  b"/Ordering (UCS) /Supplement 0 >> def\n"
                  b"/CMapName /Adobe-Identity-UCS def\n"
                  b"/CMapType 2 def\n"
                  b"1 begincodespacerange\n<0000> <FFFF>\n"
                  b"endcodespacerange\n"
                  b"2 beginbfchar\n<0041> <0627>\n<0042> <0644>\n"
                  b"endbfchar\nendcmap\n"
                  b"CMapName currentdict /CMap defineresource pop\n"
                  b"end\nend")

FONT_F1 = (b"<< /Type /Font /Subtype /Type1 "
           b"/BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
FONT_F2 = (b"<< /Type /Font /Subtype /Type1 "
           b"/BaseFont /Helvetica /ToUnicode 9 0 R >>")


def _stream_obj(num, raw, flate=True, compress=True):
    data = zlib.compress(raw) if (flate and compress) else raw
    filt = b"/Filter /FlateDecode " if flate else b""
    return (num, b"%d 0 obj\n<< /Length %d %s>>\nstream\n%s\n"
                 b"endstream\nendobj\n"
            % (num, len(data), filt, data))


def _obj(num, body):
    return (num, b"%d 0 obj\n%s\nendobj\n" % (num, body))


def _assemble(objects, broken_xref=False):
    out = bytearray(b"%PDF-1.4\n")
    offsets = {}
    for num, body in objects:
        offsets[num] = len(out)
        out += body
    xref_pos = len(out)
    size = max(offsets) + 1
    out += b"xref\n0 %d\n" % size
    out += b"0000000000 65535 f \n"
    for i in range(1, size):
        off = 0 if broken_xref else offsets.get(i, 0)
        out += b"%010d 00000 n \n" % off
    out += (b"trailer\n<< /Size %d /Root 1 0 R >>\n"
            b"startxref\n%d\n%%%%EOF\n" % (size, xref_pos))
    return bytes(out)


def build_two_page_pdf(broken_xref=False):
    """PDF تركيبي: صفحة إنجليزية + صفحة عربية عبر ToUnicode."""
    objects = [
        _obj(1, b"<< /Type /Catalog /Pages 2 0 R >>"),
        _obj(2, b"<< /Type /Pages /Kids [3 0 R 5 0 R] "
                b"/Count 2 >>"),
        _obj(3, b"<< /Type /Page /Parent 2 0 R /MediaBox "
                b"[0 0 612 792] /Resources << /Font << /F1 7 0 R "
                b">> >> /Contents 4 0 R >>"),
        _stream_obj(4, PAGE1_CONTENT),
        _obj(5, b"<< /Type /Page /Parent 2 0 R /MediaBox "
                b"[0 0 612 792] /Resources << /Font << /F2 8 0 R "
                b">> >> /Contents 6 0 R >>"),
        _stream_obj(6, PAGE2_CONTENT),
        _obj(7, FONT_F1),
        _obj(8, FONT_F2),
        _stream_obj(9, TOUNICODE_CMAP, flate=False),
    ]
    return _assemble(objects, broken_xref=broken_xref)


def build_one_page_pdf(content, font_obj=FONT_F1, flate=True,
                       compress=True):
    objects = [
        _obj(1, b"<< /Type /Catalog /Pages 2 0 R >>"),
        _obj(2, b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>"),
        _obj(3, b"<< /Type /Page /Parent 2 0 R /MediaBox "
                b"[0 0 612 792] /Resources << /Font << /F1 7 0 R "
                b">> >> /Contents 4 0 R >>"),
        _stream_obj(4, content, flate=flate, compress=compress),
        _obj(7, font_obj),
    ]
    return _assemble(objects)


class ExtractionTests(unittest.TestCase):
    def test_english_from_compressed_stream(self):
        plan = pdf_text.pdf_text_plan(build_two_page_pdf())
        self.assertEqual(plan["page_count"], 2)
        self.assertEqual(plan["pages"][0]["text"],
                         "Hello White Rose\nSecond line 2026\n")
        self.assertIn("Hello White Rose", plan["text"])
        self.assertTrue(plan["xref_ok"])

    def test_tj_array_multiple_strings_joined(self):
        plan = pdf_text.pdf_text_plan(build_two_page_pdf())
        self.assertIn("Second line 2026", plan["pages"][0]["text"])
        # أرقام التباعد (-50 و40) لا تدخل في النص
        self.assertNotIn("-50", plan["text"])
        self.assertNotIn("40", plan["text"])

    def test_page_count_and_chars(self):
        plan = pdf_text.pdf_text_plan(build_two_page_pdf())
        self.assertEqual(plan["page_count"], 2)
        self.assertEqual(plan["pages"][0]["chars"],
                         len("Hello White Rose\nSecond line 2026\n"))
        self.assertEqual(plan["pages"][1]["chars"], 3)
        self.assertEqual(plan["char_count"], len(plan["text"]))

    def test_tounicode_arabic(self):
        plan = pdf_text.pdf_text_plan(build_two_page_pdf())
        self.assertEqual(plan["pages"][1]["text"].strip(), "ال")

    def test_report_ok_and_clean(self):
        report = pdf_text.pdf_text_report(
            pdf_text.pdf_text_plan(build_two_page_pdf()))
        self.assertEqual(report["capability"], "reader.pdf_text")
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["page_count"], 2)
        self.assertIn("2 صفحة", report["summary"])

    def test_extract_text_shortcut(self):
        text = pdf_text.extract_text(build_two_page_pdf())
        self.assertEqual(text, "Hello White Rose\nSecond line 2026\n"
                               "ال")


class RejectionTests(unittest.TestCase):
    def test_not_a_pdf_rejected(self):
        with self.assertRaises(ValueError) as ctx:
            pdf_text.pdf_text_plan(b"Hello, this is not a PDF")
        self.assertIn("ليس ملف PDF", str(ctx.exception))

    def test_empty_input_rejected(self):
        with self.assertRaises(ValueError):
            pdf_text.pdf_text_plan(b"")

    def test_corrupt_pdf_no_objects_rejected(self):
        with self.assertRaises(ValueError) as ctx:
            pdf_text.pdf_text_plan(b"%PDF-1.4\n% garbage, no "
                                   b"objects here\n%%EOF\n")
        self.assertIn("تالف", str(ctx.exception))

    def test_corrupt_flate_stream_rejected(self):
        bad = build_one_page_pdf(b"BT (not compressed) Tj ET",
                                 flate=True, compress=False)
        with self.assertRaises(ValueError):
            pdf_text.pdf_text_plan(bad)

    def test_non_bytes_input_rejected(self):
        with self.assertRaises(ValueError):
            pdf_text.pdf_text_plan("not bytes")

    def test_broken_xref_falls_back_to_object_scan(self):
        plan = pdf_text.pdf_text_plan(
            build_two_page_pdf(broken_xref=True))
        self.assertFalse(plan["xref_ok"])
        self.assertIn("Hello White Rose", plan["text"])
        self.assertTrue(any(f["code"] == "xref-unreadable"
                            for f in plan["findings"]))


class EdgeTests(unittest.TestCase):
    def test_empty_content_page_warns_but_ships(self):
        data = build_one_page_pdf(b"BT ET")
        plan = pdf_text.pdf_text_plan(data)
        self.assertEqual(plan["page_count"], 1)
        self.assertEqual(plan["text"], "")
        check = pdf_text.pdf_text_check(plan)
        self.assertTrue(check["ok"])
        self.assertTrue(any(f["code"] == "no-text-on-page"
                            for f in check["findings"]))

    def test_winansi_high_byte_best_effort(self):
        # بايت 0xE9 بلا ToUnicode: يُفكّ WinAnsi (é) مع تحذير
        data = build_one_page_pdf(b"BT /F1 12 Tf (caf\xe9) Tj ET")
        plan = pdf_text.pdf_text_plan(data)
        self.assertIn("caf\u00e9", plan["text"])
        self.assertTrue(any(f["code"] == "winansi-best-effort"
                            for f in plan["findings"]))

    def test_hex_string_and_escaped_parens(self):
        data = build_one_page_pdf(
            b"BT /F1 12 Tf <48656C6C6F> Tj T* (a\\(b\\)) Tj ET")
        plan = pdf_text.pdf_text_plan(data)
        self.assertEqual(plan["pages"][0]["text"], "Hello\na(b)")


class HandlerTests(unittest.TestCase):
    def test_handler_bytes(self):
        result = pdf_text.HANDLERS["reader.pdf_text"](
            {"pdf_bytes": build_two_page_pdf()})
        self.assertEqual(result["capability"], "reader.pdf_text")
        self.assertTrue(result["ok"])
        self.assertEqual(result["page_count"], 2)

    def test_handler_base64(self):
        encoded = base64.b64encode(build_two_page_pdf()).decode()
        result = pdf_text.HANDLERS["reader.pdf_text"](
            {"pdf_base64": encoded})
        self.assertEqual(result["page_count"], 2)

    def test_handler_bad_payload_rejected(self):
        with self.assertRaises(ValueError):
            pdf_text.HANDLERS["reader.pdf_text"]({})
        with self.assertRaises(ValueError):
            pdf_text.HANDLERS["reader.pdf_text"](
                {"pdf_base64": "!!! not base64 !!!"})

    def test_info_names_capability(self):
        self.assertIn("reader.pdf_text", pdf_text.INFO)
        purpose, inputs = pdf_text.INFO["reader.pdf_text"]
        self.assertIn("PDF", purpose)
        self.assertEqual(inputs, "pdf_bytes")


if __name__ == "__main__":
    unittest.main()
