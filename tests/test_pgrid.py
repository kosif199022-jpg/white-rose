"""اختبارات بوابة film.pgrid (فحص سبرايت شبكة النص).

سبرايت إثبات القلم الحي نفسه (فانوس 14x16 جيد، وشرارة
شاردة تحذيرية، وسيئة ملوثة)؛ قاموس التقرير وهاشاته معاد
إنتاجها حرفيًا: الجيدة sha ‏ea9f4308… والتحذيرية
fd826d48… والسيئة 4 أخطاء بنفس الأكواد والرسائل والحقائق.
"""
import copy
import hashlib
import io
import json
import unittest

from white_rose import pgrid

PEN_GOOD_SHA = ("ea9f4308ac5f919c70b204435ec684c57a1ea43"
                "cec55e8f316248595fd0415ba")
PEN_WARN_SHA = ("fd826d487fc2187877b2ca3b1fe9eda66b86ea"
                "e206e42e8022c65ff61ae1e8f3")
SOURCE = {"engine": "living-pen .pgrid sprite lint "
                    "(own code)",
          "licence": "MIT"}
ROWS = [".....KKKK.....",
        "....KGGGGK....",
        "...KKKKKKKK...",
        "..KKRRRRRRKK..",
        ".KRYYYYYYYYRK.",
        ".KRYWWWWWWYRK.",
        ".KRYWWYYWWYRK.",
        ".KRYWWYYWWYRK.",
        ".KRYWWWWWWYRK.",
        ".KRYYYYYYYYRK.",
        "..KKRRRRRRKK..",
        "...KKKKKKKK...",
        "....KGGGGK....",
        ".....KKKK.....",
        ".....KRRK.....",
        ".....KRRK....."]
PALETTE = {".": "transparent", "K": "#2B2118",
           "G": "#E8A33D", "R": "#B03040",
           "Y": "#FFD75E", "W": "#FFF3D6"}


def bundle(rows=None, palette=None, max_orphans=0,
           rendered=None, film=None, source=None, **extra):
    rows = ROWS if rows is None else rows
    palette = PALETTE if palette is None else palette
    source = SOURCE if source is None else source
    if rendered is None:
        rendered = pgrid.pgrid_compile(
            rows, palette, max_orphans=max_orphans,
            source=source)
    out = {"film": ({"name": "lantern-v1"} if film is None
                    else film),
           "source": source, "rows": rows,
           "palette": palette, "max_orphans": max_orphans,
           "rendered": rendered,
           "status": rendered.get("status"),
           "accepted": []}
    out.update(extra)
    return out


def codes(report):
    return [f["code"] for f in report["findings"]]


def report_of(b):
    return pgrid.pgrid_report(pgrid.pgrid_plan(b))


class CompileTests(unittest.TestCase):
    def test_pen_good_facts(self):
        ir = pgrid.pgrid_compile(ROWS, PALETTE, source=SOURCE)
        self.assertEqual(ir["sha256"], PEN_GOOD_SHA)
        self.assertEqual((ir["width"], ir["height"]), (14, 16))
        self.assertEqual(ir["cells"], 224)
        self.assertEqual(ir["ink_cells"], 136)
        self.assertEqual(ir["transparent_cells"], 88)
        self.assertEqual(ir["coverage"], 0.6071)
        self.assertEqual(ir["orphan_count"], 0)
        self.assertFalse(ir["orphans_over"])
        self.assertEqual(ir["unused_palette"], [])
        self.assertEqual(ir["used_chars"],
                         ["G", "K", "R", "W", "Y"])
        self.assertEqual(ir["colour_counts"]["K"],
                         {"colour": "#2B2118", "count": 52,
                          "share": 0.3824})
        self.assertEqual(ir["bbox"],
                         {"x0": 1, "y0": 0, "x1": 12, "y1": 15,
                          "width": 12, "height": 16})
        self.assertEqual(ir["symmetry"],
                         {"vertical": 1.0,
                          "horizontal": 0.5357})
        self.assertEqual(ir["border_touch"], 8)
        self.assertEqual(ir["status"], "completed")

    def test_pixels_and_canonical_text(self):
        ir = pgrid.pgrid_compile(ROWS, PALETTE, source=SOURCE)
        self.assertEqual(len(ir["pixels"]), 136)
        self.assertEqual(ir["pixels"][0],
                         {"x": 5, "y": 0, "key": "K",
                          "colour": "#2B2118"})
        self.assertEqual(ir["pgrid_text"],
                         "\n".join(ROWS) + "\n")

    def test_text_block_input_same_sha(self):
        ir = pgrid.pgrid_compile("\n".join(ROWS) + "\n",
                                 PALETTE, source=SOURCE)
        self.assertEqual(ir["sha256"], PEN_GOOD_SHA)

    def test_warn_sprite_facts(self):
        rows = ["Y....KKKK....."] + ROWS[1:]
        ir = pgrid.pgrid_compile(rows, PALETTE, max_orphans=2,
                                 source=SOURCE)
        self.assertEqual(ir["sha256"], PEN_WARN_SHA)
        self.assertEqual(ir["ink_cells"], 137)
        self.assertEqual(ir["coverage"], 0.6116)
        self.assertEqual(ir["orphans"],
                         [{"x": 0, "y": 0, "char": "Y"}])
        self.assertFalse(ir["orphans_over"])

    def test_orphan_is_same_char_not_any_ink(self):
        # Y بجوار K فقط: يتيمة رغم جار الحبر المختلف.
        ir = pgrid.pgrid_compile(["YK", "KK"], PALETTE,
                                 max_orphans=9, source=SOURCE)
        self.assertEqual(ir["orphans"],
                         [{"x": 0, "y": 0, "char": "Y"}])
        self.assertTrue(ir["orphans_over"] is False)

    def test_palette_normalised_upper_and_none(self):
        ir = pgrid.pgrid_compile(
            ["K."], {".": None, "K": " #2b2118 "},
            source=SOURCE)
        self.assertEqual(ir["palette"],
                         {".": "transparent", "K": "#2B2118"})
        self.assertEqual(ir["pixels"][0]["colour"], "#2B2118")

    def test_ragged_refused(self):
        with self.assertRaisesRegex(ValueError, "ragged"):
            pgrid.pgrid_compile(["KKK", "KK"], PALETTE)

    def test_unknown_char_refused(self):
        with self.assertRaisesRegex(
                ValueError, r"unknown palette keys: \['Z'\]"):
            pgrid.pgrid_compile(["KZK", "KKK"], PALETTE)

    def test_whitespace_and_empty_refused(self):
        with self.assertRaises(ValueError):
            pgrid.pgrid_compile(["K K"], PALETTE)
        with self.assertRaises(ValueError):
            pgrid.pgrid_compile([], PALETTE)
        with self.assertRaises(ValueError):
            pgrid.pgrid_compile([""], PALETTE)
        with self.assertRaises(ValueError):
            pgrid.pgrid_compile([1], PALETTE)

    def test_palette_contract_refused(self):
        for bad in ({}, None, {"KK": "#112233"},
                    {" ": "#112233"}, {"K": "red"},
                    {"K": "#12345"}, {".": "transparent"}):
            with self.assertRaises(ValueError):
                pgrid.pgrid_compile(["KK"], bad)

    def test_all_transparent_refused(self):
        with self.assertRaisesRegex(ValueError,
                                    "draws nothing"):
            pgrid.pgrid_compile(["..", ".."], PALETTE)

    def test_budgets_refuse_never_truncate(self):
        with self.assertRaises(ValueError):
            pgrid.pgrid_compile(["K" * 129], PALETTE)
        with self.assertRaises(ValueError):
            pgrid.pgrid_compile(["K"] * 129, PALETTE)
        big = {chr(33 + i): "#112233" for i in range(65)}
        with self.assertRaises(ValueError):
            pgrid.pgrid_compile(["K"], big)

    def test_max_orphans_validated(self):
        for bad in (-1, True, 1.5, "0"):
            with self.assertRaises(ValueError):
                pgrid.pgrid_compile(ROWS, PALETTE,
                                    max_orphans=bad)

    def test_png_deterministic_integer_scale(self):
        a = pgrid.pgrid_png_bytes(ROWS, PALETTE, scale=18)
        b = pgrid.pgrid_png_bytes(ROWS, PALETTE, scale=18)
        self.assertEqual(a, b)
        self.assertTrue(a.startswith(b"\x89PNG\r\n\x1a\n"))
        from PIL import Image
        img = Image.open(io.BytesIO(a))
        self.assertEqual(img.size, (14 * 18, 16 * 18))
        # خلية شفافة (0,0) رقعة فاتحة، وحبر K دقيق اللون.
        self.assertEqual(img.getpixel((0, 0)), (205, 205, 205))
        self.assertEqual(img.getpixel((5 * 18, 0)),
                         (0x2B, 0x21, 0x18))

    def test_png_background_and_scale_validated(self):
        a = pgrid.pgrid_png_bytes(ROWS, PALETTE, scale=2,
                                  background="#101010")
        from PIL import Image
        img = Image.open(io.BytesIO(a))
        self.assertEqual(img.getpixel((0, 0)), (16, 16, 16))
        for bad in (0, 65, True, 2.5):
            with self.assertRaises(ValueError):
                pgrid.pgrid_png_bytes(ROWS, PALETTE, scale=bad)
        with self.assertRaises(ValueError):
            pgrid.pgrid_png_bytes(ROWS, PALETTE,
                                  background="black")


class GateTests(unittest.TestCase):
    def test_pen_good_ships(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertTrue(report["pgrid_ready"])
        self.assertTrue(report["complete"])
        self.assertTrue(report["pgrid_verified"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["by_code"], {})
        self.assertEqual(report["facts"],
                         {"width": 14, "height": 16,
                          "ink_cells": 136,
                          "coverage": 0.6071,
                          "orphan_count": 0,
                          "sha256": PEN_GOOD_SHA})
        self.assertEqual(
            report["text"],
            "pgrid: 0 error(s), 0 warning(s), "
            "pgrid_ready=True — SHIPS")

    def test_pen_warn_orphan_present(self):
        rows = ["Y....KKKK....."] + ROWS[1:]
        report = report_of(bundle(rows=rows, max_orphans=2))
        self.assertTrue(report["ok"])
        self.assertFalse(report["pgrid_ready"])
        self.assertFalse(report["pgrid_verified"])
        self.assertTrue(report["complete"])
        self.assertEqual(codes(report),
                         ["pgrid-orphans-present"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_SHA)
        self.assertEqual(
            report["text"],
            "pgrid: 0 error(s), 1 warning(s), "
            "pgrid_ready=False — SHIPS\n"
            "[pgrid-orphans-present] 1 orphan pixel(s) "
            "inside the declared threshold: "
            "[{'x': 0, 'y': 0, 'char': 'Y'}]")

    def test_pen_bad_four_errors(self):
        rendered = copy.deepcopy(pgrid.pgrid_compile(
            ROWS, PALETTE, source=SOURCE))
        rendered["sha256"] = "0" * 64
        rendered["status"] = "failed"
        report = report_of(bundle(
            rendered=rendered, film={"name": ""},
            source={"engine": "borrowed spriter",
                    "licence": "unknown"}))
        self.assertEqual(report["errors"], 4)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(codes(report), [
            "pgrid-film-undeclared",
            "pgrid-licence-unknown",
            "pgrid-rendered-mismatch",
            "pgrid-output-failed"])
        self.assertFalse(report["complete"])
        self.assertFalse(report["pgrid_ready"])
        self.assertEqual(report["facts"]["sha256"], "0" * 64)

    def test_undeclared_source_and_licence(self):
        report = report_of(bundle(source={}))
        self.assertIn("pgrid-source-undeclared", codes(report))
        self.assertIn("pgrid-licence-unknown", codes(report))

    def test_ragged_and_unknown_codes(self):
        good = pgrid.pgrid_compile(ROWS, PALETTE, source=SOURCE)
        report = report_of(bundle(rows=["KKK", "KK"],
                                  rendered=good))
        self.assertIn("pgrid-ragged-grid", codes(report))
        report = report_of(bundle(rows=["KZK", "KKK"],
                                  rendered=good))
        self.assertIn("pgrid-unknown-char", codes(report))

    def test_invalid_input_code(self):
        good = pgrid.pgrid_compile(ROWS, PALETTE, source=SOURCE)
        report = report_of(bundle(rows=["K K"],
                                  rendered=good))
        self.assertIn("pgrid-invalid-input", codes(report))

    def test_orphan_over_threshold_blocks(self):
        rows = ["Y....KKKK....."] + ROWS[1:]
        report = report_of(bundle(rows=rows, max_orphans=0))
        self.assertIn("pgrid-orphan-over-threshold",
                      codes(report))
        self.assertFalse(report["ok"])
        self.assertFalse(report["complete"])

    def test_unused_palette_and_coverage_warnings(self):
        palette = dict(PALETTE, B="#2244AA")
        report = report_of(bundle(palette=palette))
        self.assertEqual(codes(report),
                         ["pgrid-unused-palette"])
        self.assertTrue(report["ok"])
        self.assertFalse(report["pgrid_verified"])
        sparse = ["K" + "." * 19] + ["." * 20] * 19
        sparse[0] = "KK" + "." * 18
        report = report_of(bundle(rows=sparse))
        self.assertIn("pgrid-coverage-extreme", codes(report))

    def test_measured_mismatch(self):
        rendered = pgrid.pgrid_compile(ROWS, PALETTE,
                                       source=SOURCE)
        rendered["ink_cells"] = 1
        report = report_of(bundle(rendered=rendered))
        self.assertEqual(codes(report),
                         ["pgrid-measured-mismatch"])

    def test_status_unknown_and_failed(self):
        report = report_of(bundle(status="running"))
        self.assertIn("pgrid-status-unknown", codes(report))
        rendered = pgrid.pgrid_compile(ROWS, PALETTE,
                                       source=SOURCE)
        rendered["status"] = "failed"
        report = report_of(bundle(rendered=rendered))
        self.assertIn("pgrid-output-failed", codes(report))

    def test_accepted_waiver_keeps_unverified(self):
        rows = ["Y....KKKK....."] + ROWS[1:]
        report = report_of(bundle(
            rows=rows, max_orphans=2,
            accepted=[{"code": "pgrid-orphans-present",
                       "reason": "spark is intentional"}]))
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["pgrid-orphans-present"])
        self.assertFalse(report["pgrid_verified"])
        self.assertFalse(report["pgrid_ready"])

    def test_accepted_needs_reason_and_real_code(self):
        rows = ["Y....KKKK....."] + ROWS[1:]
        report = report_of(bundle(
            rows=rows, max_orphans=2,
            accepted=[{"code": "pgrid-orphans-present",
                       "reason": ""},
                      {"code": "pgrid-nope", "reason": "x"}]))
        self.assertIn("pgrid-accept-no-reason", codes(report))
        self.assertIn("pgrid-accept-unknown-code",
                      codes(report))

    def test_check_rederives_not_trusts_plan(self):
        plan = pgrid.pgrid_plan(bundle())
        plan["findings"] = []
        plan["rows"] = ["KZK", "KKK"]
        result = pgrid.pgrid_check(plan)
        self.assertIn("pgrid-unknown-char",
                      [f["code"] for f in result["findings"]])

    def test_coverage_six_guarantees(self):
        cov = pgrid.pgrid_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        self.assertEqual(cov["guarantees"],
                         ["declared", "grid", "palette",
                          "orphans", "render", "output"])
        self.assertTrue(all(p["status"] == "covered"
                            for p in cov["pipeline"]))

    def test_plan_not_dict_and_check_kind(self):
        with self.assertRaises(ValueError):
            pgrid.pgrid_plan("nope")
        with self.assertRaises(ValueError):
            pgrid.pgrid_check({"kind": "other"})


class HandlerTests(unittest.TestCase):
    def test_handler_registered(self):
        self.assertEqual(pgrid.CAPABILITY, "film.pgrid")
        self.assertIn("film.pgrid", pgrid.HANDLERS)
        self.assertIn("film.pgrid", pgrid.INFO)

    def test_handler_measure_mode(self):
        r = pgrid.HANDLERS["film.pgrid"]({
            "film": {"name": "lantern-v1"}, "source": SOURCE,
            "rows": ROWS, "palette": PALETTE})
        self.assertEqual(r["mode"], "measure")
        self.assertEqual(r["capability"], "film.pgrid")
        self.assertTrue(r["pgrid_ready"])
        self.assertEqual(r["rendered"]["sha256"], PEN_GOOD_SHA)

    def test_handler_declared_mode(self):
        r = pgrid.HANDLERS["film.pgrid"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("rendered", r)
        self.assertTrue(r["pgrid_ready"])

    def test_handler_needs_input(self):
        with self.assertRaises(ValueError):
            pgrid.HANDLERS["film.pgrid"]({"film": {}})
        with self.assertRaises(ValueError):
            pgrid.HANDLERS["film.pgrid"]("nope")

    def test_demo_file_hash(self):
        with open("examples/pgrid_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 182)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
            separators=(",", ":")).encode(
                "utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_GOOD_SHA)
        self.assertTrue(demo["pgrid_success"]["pgrid_ready"])
        self.assertEqual(
            demo["pgrid_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(demo["pgrid_failure"]["errors"], 4)


if __name__ == "__main__":
    unittest.main()
