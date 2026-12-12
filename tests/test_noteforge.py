"""اختبارات بوابة film.noteforge (ملاحظات بحبر يدوي).

مقطع إثبات القلم الحي نفسه (noteforge-harbour-demo:
37 كتلة وصفحتان و1551 حرف حبر عند بذرة 42)؛ حقائق
الإثبات معاد إنتاجها بالهاش: التجميع والبيان
وتصدير JSON بصيغة حزمة القلم وCSV وصفحة PNG
وPDF ومصدر .note كلها مطابقة لملفات القلم
المنشورة (لا board.svg عند القلم؛ PDF و.note
بدلها). السيئة رخصة MIT ومصيّر سحابي، والتحذيرية
خاصة بالوردة (لا شكل عائم معلن؛ القلم لا تحذير
عنده) وموثّقتان. blob f304b527 عند c15314a.
"""
import copy
import hashlib
import json
import unittest

from white_rose import noteforge

GOOD_SHA = "482484387996eee8420fabedf684f52065d2f817e3d377742694725ce138bcfa"
BAD_SHA = "af4846edbf9365e72c981295f0c0868b3c984d40cdf0b47730e0401c40870f58"
WARN_SHA = "9c8c3a1029070acf309252ae7d683f5556fe1fde43e45c850f18511389c7898c"
COMPILE_SHA = "edd6265cd2b766ab87a4a9670a9be6abe22e2afe7d89dd942823ff1a9de7cc5d"
MANIFEST_SHA = "9b2ce347"
EXPORT_JSON_SHA = "33cb2b36"
EXPORT_CSV_SHA = "b9344063"
SOURCE_SHA = "426d8586"
PNG_SHA = "eb26073d3a3a17640457c2baa55319a50544a90444acea48ea98113d149de8a1"
PDF_SHA = "608fc153679c28951c29f7cd1057a8e489cc32964b26347bf9d66185d6e991f3"


def bundle(mutate=None):
    data = copy.deepcopy(noteforge.noteforge_demo_bundle())
    if mutate is not None:
        mutate(data)
    compiled = noteforge._noteforge_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def no_figure(data):
    data["source"] = "\n".join(
        line for line in data["source"].splitlines()
        if not line.startswith("[figure:")) + "\n"
    parsed = noteforge.noteforge_parse(data["source"])
    data["pages"] = noteforge.noteforge_layout(parsed)["pages"]
    data["ink_hash"] = noteforge._noteforge_hash(
        noteforge.noteforge_ink(parsed))
    data["outputs"] = noteforge.noteforge_outputs(data)


def report_of(data):
    return noteforge.noteforge_report(
        noteforge.noteforge_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class NoteforgeCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["seed"], 42)
        self.assertEqual(out["blocks"], 37)
        self.assertEqual(out["pages"], 2)
        self.assertEqual(out["columns"], 2)
        self.assertEqual(out["ink_chars"], 1551)

    def test_units(self):
        data = bundle()
        parsed = noteforge.noteforge_parse(data["source"])
        self.assertEqual(parsed["meta"]["seed"], 42)
        self.assertEqual(parsed["meta"]["columns"], 2)
        kinds = [blk["kind"] for blk in parsed["blocks"]]
        for need in ("heading", "prose", "math", "sketch",
                     "figure"):
            self.assertIn(need, kinds)
        ink = noteforge.noteforge_ink(parsed)
        warps = {(w["slant"], w["dx"], w["dy"], w["pressure"])
                 for w in ink}
        self.assertEqual(len(warps), len(ink))
        self.assertEqual(noteforge.noteforge_warp(42, 7, "e"),
                         noteforge.noteforge_warp(42, 7, "e"))
        self.assertNotEqual(noteforge.noteforge_warp(42, 7, "e"),
                            noteforge.noteforge_warp(42, 8, "e"))
        self.assertNotEqual(noteforge.noteforge_warp(42, 7, "e"),
                            noteforge.noteforge_warp(43, 7, "e"))
        layout = noteforge.noteforge_layout(parsed)
        self.assertEqual(layout["pages"], 2)
        fig = layout["figures"][0]
        for line in layout["lines"]:
            if line["page"] == fig["page"]:
                self.assertFalse(
                    noteforge._noteforge_overlap(line, fig))

    def test_exports_proof(self):
        data = bundle()
        pen = {k: v for k, v in data.items()
               if k not in ("board", "licence", "rendered",
                            "status", "accepted")}
        pairs = (
            (noteforge.noteforge_manifest_text(data),
             MANIFEST_SHA),
            (noteforge.noteforge_export_json_text(pen),
             EXPORT_JSON_SHA),
            (noteforge.noteforge_export_csv_text(data),
             EXPORT_CSV_SHA),
            (noteforge.noteforge_source_text(data), SOURCE_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertEqual(data["outputs"]["pdf"]["file"],
                         "notes/harbour-flow.pdf")
        self.assertEqual(data["outputs"]["source"]["file"],
                         "notes/harbour-flow.note")

    def test_png_pdf_board(self):
        data = bundle()
        png = noteforge.noteforge_png_bytes(data)
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        pdf = noteforge.noteforge_pdf_bytes(data)
        self.assertEqual(hashlib.sha256(pdf).hexdigest(),
                         PDF_SHA)
        self.assertIn(b"/Count 2", pdf)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            noteforge.noteforge_compile("", {})
        with self.assertRaises(ValueError):
            noteforge.noteforge_plan("nope")

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data["outputs"])
        noteforge._noteforge_compile_bundle(data)
        self.assertEqual(data["outputs"], snapshot)


class NoteforgeGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["noteforge_ready"])

        def cloud(data):
            data["renderer"] = "cloud-notes"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(no_figure))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("noteforge-no-figure", warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_source_allograph_layout_block(self):
        def seed(data):
            data["source"] = data["source"].replace(
                "seed: 42", "seed: soon")
        rep = report_of(bundle(seed))
        self.assertIn("noteforge-source", rep["by_code"])

        def ink(data):
            data["ink_hash"] = "0" * 64
        rep = report_of(bundle(ink))
        self.assertIn("noteforge-allograph", rep["by_code"])

        def pages(data):
            data["pages"] = 3
        rep = report_of(bundle(pages))
        self.assertIn("noteforge-layout", rep["by_code"])

    def test_collision_blocks_trio_block(self):
        def sketch_under_figure(data):
            lines = data["source"].splitlines()
            at = next(i for i, line in enumerate(lines)
                      if line.startswith("[figure:"))
            lines.insert(
                at + 1,
                "[sketch: early | brief -> board -> ship]")
            data["source"] = "\n".join(lines) + "\n"
        rep = report_of(bundle(sketch_under_figure))
        self.assertIn("noteforge-collision", rep["by_code"])

        def math(data):
            data["source"] = data["source"].replace(
                "$$frames", "$$frames = \\frac{1}{2")
        rep = report_of(bundle(math))
        self.assertIn("noteforge-blocks", rep["by_code"])

        def trio(data):
            data["outputs"]["pdf"]["hash"] = "0" * 64
        rep = report_of(bundle(trio))
        self.assertIn("noteforge-trio", rep["by_code"])

    def test_licence_block(self):
        data = bundle()
        data["licence"] = "MIT"
        rep = report_of(data)
        self.assertIn("noteforge-licence", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["pages"] = 99
        rep = report_of(data)
        self.assertIn("noteforge-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["noteforge_verified"])

    def test_accepted_waiver(self):
        data = bundle(no_figure)
        data["accepted"] = [{
            "code": "noteforge-no-figure",
            "reason": "figure-free bundle accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{"code": "noteforge-no-figure"}]
        rep = report_of(data)
        self.assertIn("noteforge-accept-no-reason",
                      rep["by_code"])

    def test_coverage_eight(self):
        cov = noteforge.noteforge_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"], [
            "source", "allograph", "layout", "collision",
            "blocks", "trio", "local", "ship"])

    def test_text_and_check(self):
        plan = noteforge.noteforge_plan(bundle())
        check = noteforge.noteforge_check(plan)
        self.assertTrue(check["ok"])
        text = noteforge.noteforge_text(plan)
        self.assertIn("noteforge_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            noteforge.noteforge_check({})
        self.assertEqual(str(ctx.exception),
                         "not a noteforge_plan dict")

    def test_handler_measure_and_declared(self):
        handler = noteforge.HANDLERS["film.noteforge"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["noteforge_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"], COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["noteforge_ready"])

    def test_handler_rejects(self):
        handler = noteforge.HANDLERS["film.noteforge"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class NoteforgeRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.noteforge", noteforge.HANDLERS)
        self.assertIn("film.noteforge", noteforge.INFO)

    def test_factory_binding(self):
        self.assertEqual(noteforge.noteforge_check.__name__,
                         "noteforge_check")
        self.assertEqual(noteforge.noteforge_check.__module__,
                         "white_rose.noteforge")
        self.assertIn("noteforge_plan",
                      noteforge.noteforge_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/noteforge_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 375)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["compile_hash"],
            COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["noteforge_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["noteforge_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["noteforge_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
