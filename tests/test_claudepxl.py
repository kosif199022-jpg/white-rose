"""اختبارات بوابة film.claudepxl (بكسل-كود، run139).

كانفس ولوحة وإطارات وتعليقات إثبات القلم الحي
نفسها (pxl-demo: كانفس 24x16، 6 ألوان، 3 إطارات،
24 عملية، 4 ثوانٍ)؛ حقائق الإثبات معاد إنتاجها:
حبر 154/152/154، متغير 24/24، تعليقات 100%،
at(2.0) إطار noon تقدم 0.333333. التجميع
c0269970… والجيدة d188e4be… والسيئة 58acaff3…
(رخصة MIT وتعليقات فارغة، خطآن) والتحذيرية
fff9a060… (ألوان بلا عناوين) وat cb45b3f4…
وSVG c3211cda… والفصول 2da541ae… والبيان
0274d632… كلها مطابقة للقلم. PNG الخام
886f1f56… وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import claudepxl, core

GOOD_SHA = ("d188e4be124085473d41d04404f93f677e016dd"
            "209bc370b33a0d64855ed4aba")
BAD_SHA = ("58acaff364437179bb46ae5ef8d665b92204c533"
           "ae0b2feea08b492acc99e938")
WARN_SHA = ("fff9a06049205e1eeea9de94eb87361bc8568fff"
            "24830b64d214329d83aa8cdc")
COMPILE_SHA = ("c02699702b9b39aa7697ab5ff9a1ae1c917574"
               "c3e0449ecb9256f65d37dd728d")
AT_SHA = ("cb45b3f482fc527d0d2f9293288992529be8189be8"
          "60252e4bfbb5f10fcef2a8")
SVG_SHA = ("c3211cdad5232411de952170814d332a267d3f634"
           "bdd2b863e03a27a1ae085ed")
CHAPTERS_SHA = ("2da541ae7cbc631e2b8a6f7515215261ca4df"
                "f084a7ae498fa0c567a174dd70b")
MANIFEST_SHA = ("0274d63212a1920cd1268913211a1f2568892"
                "b644d76319183d356c18f9f88f3")
PNG_SHA = ("886f1f56f82c1985f15639f21f93fa51"
           "331bdb80cccb353906dd2f5847476b92")


def canvas():
    return {"width": 24, "height": 16,
            "background": "sky"}


def palette():
    return [
        {"key": "sky", "label": "sky blue",
         "char": ".", "hex": "#87ceeb"},
        {"key": "grass", "label": "grass green",
         "char": "g", "hex": "#3e9b4f"},
        {"key": "sun", "label": "sun yellow",
         "char": "s", "hex": "#f2c230"},
        {"key": "wall", "label": "wall cream",
         "char": "w", "hex": "#f4ead8"},
        {"key": "roof", "label": "roof red",
         "char": "r", "hex": "#b03040"},
        {"key": "door", "label": "door brown",
         "char": "d", "hex": "#7a4a21"}]


def frame(fid, label, start, end, sunx):
    return {"id": fid, "label": label,
            "start_s": start, "end_s": end, "ops": [
                {"op": "fill", "color": "sky"},
                {"op": "rect", "color": "grass",
                 "x": 0, "y": 12, "w": 24, "h": 4},
                {"op": "circle", "color": "sun",
                 "cx": sunx, "cy": 3, "r": 2},
                {"op": "rect", "color": "wall",
                 "x": 9, "y": 7, "w": 7, "h": 5},
                {"op": "line", "color": "roof",
                 "x1": 8, "y1": 7, "x2": 12, "y2": 4},
                {"op": "line", "color": "roof",
                 "x1": 12, "y1": 4, "x2": 16, "y2": 7},
                {"op": "rect", "color": "door",
                 "x": 11, "y": 9, "w": 2, "h": 3},
                {"op": "point", "color": "roof",
                 "x": 12, "y": 3}]}


def frames():
    return [frame("dawn", "dawn frame", 0, 1.5, 4),
            frame("noon", "noon frame", 1.5, 3, 12),
            frame("dusk", "dusk frame", 3, 4, 20)]


def captions():
    return [{"start_s": 0, "end_s": 2,
             "text": "sun rises over house"},
            {"start_s": 2, "end_s": 4,
             "text": "then sets down softly"}]


def bundle(**over):
    data = {"board": {"name": "pxl-demo"},
            "licence": "contract-only",
            "title": "pxl-demo", "canvas": canvas(),
            "palette": palette(), "frames": frames(),
            "duration_s": 4.0, "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = claudepxl.claudepxl_compile(
            data["title"], data["canvas"],
            data["palette"], data["frames"],
            data["duration_s"],
            captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def codes(report):
    return [f["code"] for f in report["findings"]]


def report_of(data):
    return claudepxl.claudepxl_report(
        claudepxl.claudepxl_plan(data))


class ClaudepxlCompileTests(unittest.TestCase):
    def compile(self, **kw):
        return claudepxl.claudepxl_compile(
            "pxl-demo", canvas(), palette(), frames(),
            4.0, captions=captions(), **kw)

    def test_compile_sha_and_stats(self):
        out = self.compile()
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["palette"], 6)
        self.assertEqual(st["frames"], 3)
        self.assertEqual(st["ops"], 24)
        self.assertEqual(st["pixels"], 384)
        self.assertEqual(st["clipped"], 0)
        self.assertEqual(st["painted"], 483)
        self.assertEqual(st["overdrawn"], 23)
        self.assertEqual(st["overdraw_ratio"], 0.047619)
        self.assertEqual(st["frame_coverage"], 1.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["replay_ok"])
        self.assertEqual(st["unused_colours"], [])
        self.assertEqual(st["unlabelled"], [])

    def test_frame_grids_ink_changed(self):
        out = self.compile()
        self.assertEqual(
            [f["ink"] for f in out["frames"]],
            [154, 152, 154])
        self.assertEqual(
            [f["ops"] for f in out["frames"]], [8, 8, 8])
        self.assertTrue(all(
            len(f["grid"]) == 16
            and all(len(r) == 24 for r in f["grid"])
            for f in out["frames"]))
        self.assertEqual(out["changed"], [
            {"frame": "noon", "changed_pixels": 24},
            {"frame": "dusk", "changed_pixels": 24}])
        self.assertEqual(
            out["frames"][0]["grid"][12],
            "g" * 24)

    def test_at_two_seconds(self):
        at = claudepxl.claudepxl_at(
            "pxl-demo", canvas(), palette(), frames(),
            4.0, 2.0, captions=captions())
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["frame"], "noon")
        self.assertEqual(at["progress"], 0.333333)
        self.assertEqual(at["ink"], 152)

    def test_at_start_and_end(self):
        at = claudepxl.claudepxl_at(
            "pxl-demo", canvas(), palette(), frames(),
            4.0, 0, captions=captions())
        self.assertEqual(
            (at["frame"], at["progress"]), ("dawn", 0.0))
        at = claudepxl.claudepxl_at(
            "pxl-demo", canvas(), palette(), frames(),
            4.0, 4.0, captions=captions())
        self.assertEqual(
            (at["frame"], at["progress"]), ("dusk", 1.0))

    def test_at_out_of_range_and_gap(self):
        for t in (-0.1, 4.1):
            with self.assertRaises(ValueError):
                claudepxl.claudepxl_at(
                    "pxl-demo", canvas(), palette(),
                    frames(), 4.0, t,
                    captions=captions())
        rows = frames()
        rows[1]["start_s"] = 2.0
        with self.assertRaises(ValueError):
            claudepxl.claudepxl_at(
                "pxl-demo", canvas(), palette(), rows,
                4.0, 1.75, captions=captions())

    def test_ops_geometry(self):
        pal = [
            {"key": "sky", "label": "sky", "char": ".",
             "hex": "#87ceeb"},
            {"key": "ink", "label": "ink", "char": "#",
             "hex": "#101010"}]
        rows = [{"id": "f", "label": "f", "start_s": 0,
                 "end_s": 1, "ops": [
                     {"op": "fill", "color": "sky"},
                     {"op": "rect", "color": "ink",
                      "x": 1, "y": 1, "w": 2, "h": 2},
                     {"op": "point", "color": "ink",
                      "x": 4, "y": 0},
                     {"op": "line", "color": "ink",
                      "x1": 0, "y1": 3, "x2": 4, "y2": 3},
                     {"op": "circle", "color": "ink",
                      "cx": 0, "cy": 0, "r": 1}]}]
        out = claudepxl.claudepxl_compile(
            "t", {"width": 5, "height": 4,
                  "background": "sky"},
            pal, rows, 1.0)
        self.assertEqual(out["frames"][0]["grid"], [
            "##..#", "###..", ".##..", "#####"])
        self.assertEqual(out["frames"][0]["ink"], 13)
        self.assertEqual(out["frames"][0]["clipped"], 2)
        self.assertEqual(out["frames"][0]["painted"], 13)

    def test_clipped_and_overdraw_stats(self):
        rows = frames()
        rows[0]["ops"] = [
            {"op": "rect", "color": "grass",
             "x": -1, "y": 0, "w": 3, "h": 1},
            {"op": "rect", "color": "grass",
             "x": -1, "y": 0, "w": 3, "h": 1},
            {"op": "point", "color": "sun",
             "x": 99, "y": 0}]
        out = claudepxl.claudepxl_compile(
            "t", canvas(), palette(), rows[:1], 4.0,
            captions=captions())
        self.assertEqual(out["stats"]["clipped"], 3)
        self.assertEqual(out["stats"]["painted"], 4)
        self.assertEqual(out["stats"]["overdrawn"], 2)
        self.assertEqual(
            out["stats"]["overdraw_ratio"], 0.5)

    def test_unknown_and_invalid_stats(self):
        rows = frames()
        rows[0]["ops"] = [
            {"op": "spray", "color": "sun"},
            {"op": "rect", "color": "nope",
             "x": 0, "y": 0, "w": 1, "h": 1},
            {"op": "rect", "color": "sun",
             "x": 0, "y": 0, "w": 0, "h": 1},
            {"op": "circle", "color": "sun",
             "cx": 0, "cy": 0, "r": -1},
            {"op": "point", "color": "sun", "y": 0}]
        out = claudepxl.claudepxl_compile(
            "t", canvas(), palette(), rows[:1], 4.0,
            captions=captions())
        st = out["stats"]
        self.assertEqual(st["unknown_ops"], ["dawn:spray"])
        self.assertEqual(
            st["unknown_colours"], ["dawn:nope"])
        self.assertEqual(len(st["invalid_ops"]), 3)
        self.assertTrue(any(
            "rect needs positive" in s
            for s in st["invalid_ops"]))

    def test_defaults_no_captions(self):
        out = claudepxl.claudepxl_compile(
            "pxl-demo", canvas(), palette(), frames(), 4.0)
        self.assertEqual(out["captions"], [])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)
        self.assertEqual(
            out["stats"]["fast_captions"], [])

    def test_structural_refusals(self):
        bad = [
            ("", canvas(), palette(), frames(), 4.0),
            ("t", canvas(), palette(), frames(), 0),
            ("t", canvas(), palette(), frames(), True),
            ("t", "x", palette(), frames(), 4.0),
            ("t", {"width": 0, "height": 16,
                   "background": "sky"},
             palette(), frames(), 4.0),
            ("t", {"width": 24.5, "height": 16,
                   "background": "sky"},
             palette(), frames(), 4.0),
            ("t", {"width": 513, "height": 16,
                   "background": "sky"},
             palette(), frames(), 4.0),
            ("t", canvas(), ["x"], frames(), 4.0),
            ("t", canvas(), palette(), ["x"], 4.0),
        ]
        for args in bad:
            with self.assertRaises(ValueError):
                claudepxl.claudepxl_compile(*args)
        rows = frames()
        rows[0]["ops"] = "x"
        with self.assertRaises(ValueError):
            claudepxl.claudepxl_compile(
                "t", canvas(), palette(), rows, 4.0)
        with self.assertRaises(ValueError):
            claudepxl.claudepxl_compile(
                "t", canvas(), palette(), frames(), 4.0,
                captions=[{"start_s": 2, "end_s": 2,
                           "text": "x"}])

    def test_render_text_hashes(self):
        args = ("pxl-demo", canvas(), palette(), frames(),
                4.0)
        kw = {"captions": captions()}
        self.assertEqual(text_sha(
            claudepxl.claudepxl_svg_text(*args, **kw)),
            SVG_SHA)
        self.assertEqual(text_sha(
            claudepxl.claudepxl_chapters_text(*args, **kw)),
            CHAPTERS_SHA)
        self.assertEqual(text_sha(
            claudepxl.claudepxl_manifest_text(*args, **kw)),
            MANIFEST_SHA)

    def test_png_bytes(self):
        png = claudepxl.claudepxl_png_bytes(
            "pxl-demo", canvas(), palette(), frames(),
            4.0, captions=captions())
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class ClaudepxlGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["ok"])
        self.assertTrue(report["claudepxl_ready"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["facts"]["palette"], 6)
        self.assertEqual(report["facts"]["ops"], 24)

    def test_bad_report(self):
        report = report_of(
            bundle(licence="MIT", captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], 2)
        self.assertEqual(codes(report), [
            "claudepxl-licence",
            "claudepxl-caption-coverage"])

    def test_warn_report(self):
        pal = palette()
        for row in pal:
            row["label"] = ""
        report = report_of(bundle(palette=pal))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(
            codes(report), ["claudepxl-unlabelled"])

    def test_board_and_empty_program(self):
        self.assertIn(
            "claudepxl-board-undeclared",
            codes(report_of(bundle(board={}))))
        self.assertIn(
            "claudepxl-empty-program",
            codes(report_of(bundle(palette=[]))))
        self.assertIn(
            "claudepxl-empty-program",
            codes(report_of(bundle(frames=[]))))

    def test_duplicate_id(self):
        pal = palette() + [dict(palette()[0])]
        self.assertIn(
            "claudepxl-duplicate-id",
            codes(report_of(bundle(palette=pal))))
        pal = palette()
        pal[1]["char"] = "."
        self.assertIn(
            "claudepxl-duplicate-id",
            codes(report_of(bundle(palette=pal))))
        rows = frames()
        rows[1]["id"] = "dawn"
        self.assertIn(
            "claudepxl-duplicate-id",
            codes(report_of(bundle(frames=rows))))

    def test_bad_palette_and_background(self):
        pal = palette()
        pal[0]["hex"] = "blue"
        self.assertIn(
            "claudepxl-bad-palette",
            codes(report_of(bundle(palette=pal))))
        pal = palette()
        pal[0]["char"] = ".."
        self.assertIn(
            "claudepxl-bad-palette",
            codes(report_of(bundle(palette=pal))))
        can = canvas()
        can["background"] = "nope"
        self.assertIn(
            "claudepxl-bad-palette",
            codes(report_of(bundle(canvas=can))))

    def test_unknown_op_and_colour(self):
        rows = frames()
        rows[0]["ops"].append(
            {"op": "spray", "color": "sun"})
        self.assertIn(
            "claudepxl-unknown-op",
            codes(report_of(bundle(frames=rows))))
        rows = frames()
        rows[0]["ops"].append(
            {"op": "point", "color": "nope",
             "x": 0, "y": 0})
        self.assertIn(
            "claudepxl-unknown-colour",
            codes(report_of(bundle(frames=rows))))

    def test_invalid_op_and_frame(self):
        rows = frames()
        rows[0]["ops"].append(
            {"op": "rect", "color": "sun",
             "x": 0, "y": 0, "w": 0, "h": 1})
        self.assertIn(
            "claudepxl-invalid-op",
            codes(report_of(bundle(frames=rows))))
        rows = frames()
        rows[1]["start_s"] = 1.0
        self.assertIn(
            "claudepxl-invalid-frame",
            codes(report_of(bundle(frames=rows))))
        rows = frames()
        rows[0]["end_s"] = 0
        self.assertIn(
            "claudepxl-invalid-frame",
            codes(report_of(bundle(frames=rows))))

    def test_timeline_outside_and_gap(self):
        rows = frames()
        rows[2]["end_s"] = 5.0
        self.assertIn(
            "claudepxl-timeline-outside",
            codes(report_of(bundle(frames=rows))))
        rows = frames()[:2]
        self.assertIn(
            "claudepxl-frame-gap",
            codes(report_of(bundle(frames=rows))))

    def test_caption_coverage(self):
        caps = [{"start_s": 0, "end_s": 1,
                 "text": "sun rises"}]
        self.assertIn(
            "claudepxl-caption-coverage",
            codes(report_of(bundle(captions=caps))))

    def test_unused_empty_static_warnings(self):
        pal = palette() + [
            {"key": "pink", "label": "pink",
             "char": "p", "hex": "#ffc0cb"}]
        rows = frames()
        rows[1]["ops"] = copy.deepcopy(rows[0]["ops"])
        rows[2]["ops"] = [{"op": "fill", "color": "sky"}]
        found = codes(report_of(
            bundle(palette=pal, frames=rows)))
        self.assertIn("claudepxl-unused-colour", found)
        self.assertIn("claudepxl-empty-frame", found)
        self.assertIn("claudepxl-static-frame", found)

    def test_clipped_overdraw_warnings(self):
        rows = frames()
        for _ in range(3):
            rows[0]["ops"].append(
                {"op": "rect", "color": "grass",
                 "x": 0, "y": 12, "w": 24, "h": 4})
        rows[0]["ops"].append(
            {"op": "point", "color": "sun",
             "x": -1, "y": 0})
        found = codes(report_of(bundle(frames=rows)))
        self.assertIn("claudepxl-clipped", found)
        self.assertIn("claudepxl-overdraw", found)

    def test_unlabelled_duplicate_label(self):
        rows = frames()
        rows[0]["label"] = ""
        self.assertIn(
            "claudepxl-unlabelled",
            codes(report_of(bundle(frames=rows))))
        pal = palette()
        pal[1]["label"] = "sky blue"
        self.assertIn(
            "claudepxl-duplicate-label",
            codes(report_of(bundle(palette=pal))))

    def test_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 4,
                 "text": "one two three four five six "
                         "seven eight nine ten eleven "
                         "twelve thirteen fourteen "
                         "fifteen sixteen seventeen"}]
        self.assertIn(
            "claudepxl-fast-caption",
            codes(report_of(bundle(captions=caps))))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["title"] = "tampered"
        self.assertIn(
            "claudepxl-rendered-mismatch",
            codes(report_of(data)))
        data = bundle()
        del data["rendered"]
        self.assertFalse(
            report_of(data)["claudepxl_ready"])

    def test_status_and_invalid_input(self):
        self.assertIn(
            "claudepxl-output-failed",
            codes(report_of(bundle(status="failed"))))
        self.assertIn(
            "claudepxl-status-unknown",
            codes(report_of(bundle(status="done"))))
        data = bundle()
        data["duration_s"] = -1
        data["rendered"] = {"stale": True}
        self.assertIn("claudepxl-invalid-input",
                      codes(report_of(data)))

    def test_waiver(self):
        pal = palette()
        for row in pal:
            row["label"] = ""
        data = bundle(
            palette=pal,
            accepted=[{"code": "claudepxl-unlabelled",
                       "reason": "keys are labels"}])
        report = report_of(data)
        self.assertEqual(report["waived"],
                         ["claudepxl-unlabelled"])
        bad = bundle(accepted=[
            {"code": "claudepxl-nope", "reason": "x"}])
        self.assertIn("claudepxl-accept-unknown-code",
                      codes(report_of(bad)))

    def test_coverage_seven(self):
        cov = claudepxl.claudepxl_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "canvas", "palette", "ops",
             "frames", "replay", "captioned"])

    def test_text_and_check(self):
        plan = claudepxl.claudepxl_plan(bundle())
        self.assertIn("SHIPS",
                      claudepxl.claudepxl_text(plan))
        self.assertTrue(
            claudepxl.claudepxl_check(plan)["ok"])


class ClaudepxlHandlerTests(unittest.TestCase):
    def test_handler_measure_and_declared(self):
        out = claudepxl.HANDLERS["film.claudepxl"](
            {"board": {"name": "pxl-demo"},
             "licence": "contract-only",
             "title": "pxl-demo", "canvas": canvas(),
             "palette": palette(), "frames": frames(),
             "duration_s": 4.0, "captions": captions()})
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rendered"]["sha256"],
                         COMPILE_SHA)
        out = claudepxl.HANDLERS["film.claudepxl"](
            bundle())
        self.assertEqual(out["mode"], "declared")

    def test_handler_rejects(self):
        with self.assertRaises(ValueError):
            claudepxl.HANDLERS["film.claudepxl"]("x")
        with self.assertRaises(ValueError):
            claudepxl.HANDLERS["film.claudepxl"](
                {"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/claudepxl_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 261)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["claudepxl_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["claudepxl_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["claudepxl_failure"]),
            BAD_SHA)


class ClaudepxlRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.claudepxl",
                      claudepxl.HANDLERS)
        self.assertIn("film.claudepxl", claudepxl.INFO)
        if "film.claudepxl" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 418)
            plan = core.plan(
                "بكسل كود لوحة ألوان كانفس عمليات رسم "
                "إطارات شبكة إعادة تشغيل claudepxl "
                "pixel dsl palette ops frames replay")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.claudepxl", ids)


class ClaudepxlExtraTests(unittest.TestCase):
    def test_clear_default_and_colour_alias(self):
        rows = [{"id": "f", "label": "f", "start_s": 0,
                 "end_s": 1, "ops": [
                     {"op": "fill", "colour": "grass"},
                     {"op": "clear"},
                     {"op": "point", "colour": "sun",
                      "x": 0, "y": 0}]}]
        out = claudepxl.claudepxl_compile(
            "t", canvas(), palette(), rows, 1.0)
        grid = out["frames"][0]["grid"]
        self.assertEqual(grid[0], "s" + "." * 23)
        self.assertEqual(grid[1], "." * 24)
        self.assertEqual(out["stats"]["painted"], 1)

    def test_caption_coverage_partial_union(self):
        caps = [{"start_s": 0, "end_s": 2,
                 "text": "sun rises"},
                {"start_s": 1, "end_s": 3,
                 "text": "over house"}]
        out = claudepxl.claudepxl_compile(
            "t", canvas(), palette(), frames(), 4.0,
            captions=caps)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.75)
        self.assertEqual(
            out["captions"][0]["words_per_s"], 1.0)

    def test_frame_coverage_overlap_union(self):
        rows = frames()
        rows[1]["start_s"] = 1.0
        out = claudepxl.claudepxl_compile(
            "t", canvas(), palette(), rows, 4.0,
            captions=captions())
        self.assertEqual(out["stats"]["overlaps"],
                         ["noon"])
        self.assertEqual(
            out["stats"]["frame_coverage"], 1.0)

    def test_hex_normalised_and_bad_char(self):
        pal = palette()
        pal[0]["hex"] = "#87CEEB"
        out = claudepxl.claudepxl_compile(
            "t", canvas(), pal, frames(), 4.0,
            captions=captions())
        self.assertEqual(out["palette"][0]["hex"],
                         "#87ceeb")
        self.assertEqual(out["stats"]["bad_palette"], [])
        pal[0]["char"] = ""
        out = claudepxl.claudepxl_compile(
            "t", canvas(), pal, frames()[:1], 4.0,
            captions=captions())
        self.assertEqual(out["stats"]["bad_palette"],
                         ["sky"])

    def test_line_diagonal_dedup(self):
        rows = [{"id": "f", "label": "f", "start_s": 0,
                 "end_s": 1, "ops": [
                     {"op": "line", "color": "sun",
                      "x1": 0, "y1": 0, "x2": 2,
                      "y2": 2},
                     {"op": "line", "color": "sun",
                      "x1": 5, "y1": 5, "x2": 5,
                      "y2": 5}]}]
        out = claudepxl.claudepxl_compile(
            "t", canvas(), palette(), rows, 1.0)
        self.assertEqual(out["frames"][0]["painted"], 4)
        self.assertEqual(out["frames"][0]["ink"], 4)
        self.assertEqual(
            out["frames"][0]["grid"][1][1], "s")

    def test_unknown_background_grid_marks(self):
        can = canvas()
        can["background"] = "nope"
        rows = [{"id": "f", "label": "f", "start_s": 0,
                 "end_s": 1, "ops": []}]
        out = claudepxl.claudepxl_compile(
            "t", can, palette(), rows, 1.0)
        self.assertTrue(
            out["stats"]["background_unknown"])
        self.assertEqual(out["frames"][0]["grid"][0],
                         "?" * 24)
        self.assertEqual(out["frames"][0]["ink"], 0)

    def test_circle_radius_zero(self):
        rows = [{"id": "f", "label": "f", "start_s": 0,
                 "end_s": 1, "ops": [
                     {"op": "circle", "color": "sun",
                      "cx": 3, "cy": 3, "r": 0}]}]
        out = claudepxl.claudepxl_compile(
            "t", canvas(), palette(), rows, 1.0)
        self.assertEqual(out["frames"][0]["ink"], 1)
        self.assertEqual(
            out["frames"][0]["grid"][3][3], "s")


if __name__ == "__main__":
    unittest.main()
