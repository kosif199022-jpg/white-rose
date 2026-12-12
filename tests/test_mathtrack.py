"""اختبارات بوابة film.mathtrack (الخط الزمني
لدرس الرياضيات، run172).

مقطع إثبات القلم الحي نفسه (mathtrack-demo:
4 مسارات media/latex/graph/audio، 4 مقاطع على
16 ثانية، معادلة LaTeX متوازنة، رسم x**2 على
[-2,2] بـ41 عينة ومدى y من 0 إلى 4، صوت بسرعة
1.25 مع حفظ النغمة، مجسّات 3/3، تعليقات 100%)؛
حقائق الإثبات معاد إنتاجها: عند 13 النشطان
voice وcurve بتقدم 0.5 ونقطة [0.0, 0.0]، جاهز
للشحن. التجميع 50c95c44… والجيدة 790e1d7c…
والسيئة 01c955e7… (رخصة MIT وتعليقات فارغة،
خطآن) والتحذيرية 149f50a7… (مقطع صوت بلا وسم)
وat 13 ‏08563ea0… وSVG ‏6998f4c3… والفصول
49db0cde… والبيان f4c2a04b… وتصدير JSON
‏55907752… وCSV ‏d84e5da1… وتقرير القلم
8a6d4d06… وdemo القلم 275f8774… كلها مطابقة
للقلم. PNG الخام ff2cc61e… وورقة القلم
المنشورة مركّبة e89ad7c4….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, mathtrack

GOOD_SHA = ("790e1d7c179dddf8e0e01797ecb09b51b25ed3"
            "e88b768b8f493d6115b10c9bd0")
BAD_SHA = ("01c955e7c749717e725ce605d882827d42990c8"
           "f2e1729df78dfba2aea772a7d")
WARN_SHA = ("149f50a748d367ac265a64be59b470437c4847"
            "f7efceab4876edc6ee186e016c")
COMPILE_SHA = ("50c95c4459db152433eb79bf1bba4863c22c"
               "1a0c172fd43465fb11bbbeee92b8")
AT_SHA = ("08563ea0aff8ff665b18dd6100f683817d24e778"
          "341c942afc1cc1794677d9c0")
SVG_SHA = ("6998f4c3d93e3bb417cc93991c6bd74b60705a8"
           "d8dcdc28afd819b32d2ffe0b4")
CHAPTERS_SHA = ("49db0cdea293c219ee14753968e0b98cf7d"
                "c66ff560451dba80f708b8c87a961")
MANIFEST_SHA = ("f4c2a04be89ed5889ecb407694f67fb235d8"
                "e1b07ea9f7274391342ef8448d48")
EXPORT_JSON_SHA = ("55907752a7f9da5e4b67a555f3bc19e1a"
                   "ede92f11522783167dd70fd76d93825")
EXPORT_CSV_SHA = ("d84e5da1d9d0881ac59adb714b0cc51112"
                  "f89f233ee7ec9b6da6f4abdfef1bc8")
PNG_SHA = ("ff2cc61ec2c3afa611948866fcbd00ae908c702"
           "67620f6e86c3676e32e3d021a")


def tracks():
    return [
        {"id": "v", "label": "Media", "kind": "media"},
        {"id": "l", "label": "LaTeX", "kind": "latex"},
        {"id": "g", "label": "Graph", "kind": "graph"},
        {"id": "a", "label": "Audio", "kind": "audio"}]


def clips():
    return [
        {"id": "intro", "label": "Intro", "track": "v",
         "kind": "media", "start_s": 0, "end_s": 4,
         "speed": 1, "source_duration_s": 4},
        {"id": "eq", "label": "Equation", "track": "l",
         "kind": "latex", "start_s": 4, "end_s": 10,
         "expression": r"$\frac{d}{dx} x^2 = 2x$"},
        {"id": "curve", "label": "Curve", "track": "g",
         "kind": "graph", "start_s": 10, "end_s": 16,
         "expression": "x**2", "x_min": -2, "x_max": 2},
        {"id": "voice", "label": "Voice", "track": "a",
         "kind": "audio", "start_s": 0, "end_s": 16,
         "speed": 1.25, "source_duration_s": 20,
         "pitch_preserve": True}]


def probes():
    return [{"t_s": 2, "expect_clip": "intro"},
            {"t_s": 7, "expect_clip": "eq"},
            {"t_s": 13, "expect_clip": "curve"}]


def captions():
    return [{"start_s": 0, "end_s": 8,
             "text": "today we derive the square"},
            {"start_s": 8, "end_s": 16,
             "text": "the slope grows with x"}]


def bundle(**over):
    data = {"board": {"name": "mathtrack-demo"},
            "licence": "contract-only",
            "title": "mathtrack-demo",
            "tracks": tracks(), "clips": clips(),
            "duration_s": 16.0, "fps": 30,
            "probes": probes(), "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = mathtrack.mathtrack_compile(
            data["title"], data["tracks"],
            data["clips"], data["duration_s"],
            **mathtrack._mathtrack_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("mathtrack-demo", tracks(), clips(), 16.0),
            {"fps": 30, "probes": probes(),
             "captions": captions()})


def report_of(data):
    return mathtrack.mathtrack_report(
        mathtrack.mathtrack_plan(data))


def codes_of(data):
    return {f["code"] for f in
            mathtrack.mathtrack_check(
                mathtrack.mathtrack_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class MathtrackCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = mathtrack.mathtrack_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["tracks"], 4)
        self.assertEqual(st["clips"], 4)
        self.assertEqual(out["frames"], 480)
        self.assertEqual(st["graph_samples"], 41)
        self.assertEqual(st["coverage"], 1.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_kind_mix_and_graph_range(self):
        args, kwargs = args_kwargs()
        out = mathtrack.mathtrack_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["kind_mix"],
            {"media": 1, "latex": 1, "graph": 1,
             "shape": 0, "audio": 1, "caption": 0})
        curve = out["clips"][2]
        self.assertEqual(curve["graph"]["y_min"], 0.0)
        self.assertEqual(curve["graph"]["y_max"], 4.0)
        self.assertEqual(curve["graph"]["singular"], 0)
        self.assertEqual(len(curve["graph"]["points"]), 41)

    def test_graph_singular_samples(self):
        rows = clips()
        rows[2]["expression"] = "1/x"
        out = mathtrack.mathtrack_compile(
            "t", tracks(), rows, 16.0,
            probes=probes(), captions=captions())
        self.assertEqual(
            out["clips"][2]["graph"]["singular"], 1)
        self.assertEqual(out["stats"]["graph_singular"],
                         ["curve:1"])

    def test_at_13_state(self):
        args, kwargs = args_kwargs()
        hit = mathtrack.mathtrack_at(*args, 13.0, **kwargs)
        self.assertEqual(hit["sha256"], AT_SHA)
        self.assertEqual(hit["active_ids"],
                         ["voice", "curve"])
        curve = [a for a in hit["active"]
                 if a["id"] == "curve"][0]
        self.assertEqual(curve["progress"], 0.5)
        self.assertEqual(curve["point"], [0.0, 0.0])

    def test_at_latex_reveal(self):
        args, kwargs = args_kwargs()
        hit = mathtrack.mathtrack_at(*args, 7.0, **kwargs)
        eq = [a for a in hit["active"]
              if a["id"] == "eq"][0]
        self.assertEqual(eq["progress"], 0.5)
        self.assertEqual(eq["revealed_chars"],
                         len(r"$\frac{d}{dx} x^2 = 2x$") // 2)

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        first = mathtrack.mathtrack_at(*args, 5.0, **kwargs)
        mathtrack.mathtrack_at(*args, 1.0, **kwargs)
        again = mathtrack.mathtrack_at(*args, 5.0, **kwargs)
        self.assertEqual(first, again)

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            mathtrack.mathtrack_at(*args, 17.0, **kwargs)
        with self.assertRaises(ValueError):
            mathtrack.mathtrack_at(*args, -1.0, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            mathtrack.mathtrack_compile(
                "", tracks(), clips(), 16.0)
        with self.assertRaises(ValueError):
            mathtrack.mathtrack_compile(
                "t", tracks(), clips(), 0)
        with self.assertRaises(ValueError):
            mathtrack.mathtrack_compile(
                "t", "nope", clips(), 16.0)
        with self.assertRaises(ValueError):
            mathtrack.mathtrack_compile(
                "t", ["nope"], clips(), 16.0)
        with self.assertRaises(ValueError):
            mathtrack.mathtrack_compile(
                "t", tracks(), ["nope"], 16.0)

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            mathtrack.mathtrack_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            mathtrack.mathtrack_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            mathtrack.mathtrack_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            mathtrack.mathtrack_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            mathtrack.mathtrack_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        payload = json.loads(
            mathtrack.mathtrack_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["stats"]["tracks"], 4)
        self.assertTrue(payload["stats"]["ship_ready"])
        csv_text = mathtrack.mathtrack_export_csv_text(
            *args, **kwargs)
        self.assertIn("curve,g,graph,10.000,16.000",
                      csv_text)
        svg = mathtrack.mathtrack_svg_text(*args, **kwargs)
        self.assertIn('id="clip-curve"', svg)
        self.assertIn('id="clip-eq"', svg)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = mathtrack.mathtrack_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class MathtrackGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)

    def test_bad_report(self):
        report = report_of(
            bundle(licence="MIT", captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"mathtrack-licence",
             "mathtrack-caption-coverage"})

    def test_warn_report(self):
        rows = clips()
        rows[-1]["label"] = ""
        report = report_of(bundle(clips=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)

    def test_duplicate_block(self):
        rows = tracks()
        rows.append({"id": "v", "label": "Again",
                     "kind": "media"})
        self.assertIn("mathtrack-duplicate-id",
                      codes_of(bundle(tracks=rows)))

    def test_bad_track_and_clip_block(self):
        rows = tracks()
        rows[0]["kind"] = "hologram"
        self.assertIn("mathtrack-bad-input",
                      codes_of(bundle(tracks=rows)))

    def test_overlap_and_outside_block(self):
        rows = clips()
        rows.append({"id": "extra", "label": "Extra",
                     "track": "v", "kind": "media",
                     "start_s": 2, "end_s": 20})
        codes = codes_of(bundle(clips=rows))
        self.assertIn("mathtrack-overlap", codes)
        self.assertIn("mathtrack-outside", codes)

    def test_unknown_ref_and_kind_mismatch_block(self):
        rows = clips()
        rows[0]["track"] = "nope"
        rows[1]["track"] = "v"
        self.assertIn("mathtrack-unknown-ref",
                      codes_of(bundle(clips=rows)))

    def test_latex_unbalanced_blocks(self):
        rows = clips()
        rows[1]["expression"] = r"$\frac{d}{dx$"
        self.assertIn("mathtrack-latex",
                      codes_of(bundle(clips=rows)))

    def test_graph_bad_blocks(self):
        rows = clips()
        rows[2]["expression"] = "sqrt(-1-x*x)"
        self.assertIn("mathtrack-graph",
                      codes_of(bundle(clips=rows)))

    def test_graph_not_whitelisted_blocks(self):
        rows = clips()
        rows[2]["expression"] = "__import__('os')"
        self.assertIn("mathtrack-graph",
                      codes_of(bundle(clips=rows)))

    def test_speed_dishonest_blocks(self):
        rows = clips()
        rows[-1]["source_duration_s"] = 16
        self.assertIn("mathtrack-speed",
                      codes_of(bundle(clips=rows)))

    def test_probe_mismatch_and_unknown_block(self):
        bad = [{"t_s": 2, "expect_clip": "curve"},
               {"t_s": 7, "expect_clip": "nope"}]
        codes = codes_of(bundle(probes=bad))
        self.assertIn("mathtrack-probe-mismatch", codes)
        self.assertIn("mathtrack-unknown-probe", codes)

    def test_format_and_empty_block(self):
        self.assertIn("mathtrack-format",
                      codes_of(bundle(fps=12)))
        self.assertIn("mathtrack-empty",
                      codes_of(bundle(tracks=[], clips=[])))

    def test_pitch_and_singular_warn(self):
        rows = clips()
        rows[-1]["pitch_preserve"] = False
        rows[2]["expression"] = "1/x"
        codes = codes_of(bundle(clips=rows))
        self.assertIn("mathtrack-pitch", codes)
        self.assertIn("mathtrack-graph-singular", codes)

    def test_empty_track_warns(self):
        rows = tracks()
        rows.append({"id": "s", "label": "Shapes",
                     "kind": "shape"})
        self.assertIn("mathtrack-empty-track",
                      codes_of(bundle(tracks=rows)))

    def test_timeline_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 20,
                 "text": "one two three four five six "
                         "seven eight nine ten eleven "
                         "twelve thirteen fourteen "
                         "fifteen sixteen seventeen"}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("mathtrack-timeline-outside", codes)

    def test_board_and_status_block(self):
        self.assertIn("mathtrack-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("mathtrack-output-failed",
                      codes_of(bundle(status="failed")))
        self.assertIn("mathtrack-status-unknown",
                      codes_of(bundle(status="maybe")))

    def test_invalid_input_blocks(self):
        self.assertIn("mathtrack-invalid-input",
                      codes_of(bundle(duration_s="soon")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("mathtrack-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT", captions=[])
        data["accepted"] = [
            {"code": "mathtrack-licence",
             "reason": "owner accepted the licence note"},
            {"code": "mathtrack-caption-coverage",
             "reason": "silent lesson by design"}]
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(len(report["waived"]), 2)

    def test_coverage_seven(self):
        coverage = mathtrack.mathtrack_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "tracks", "latex", "graph",
             "speed", "probes", "totals"])

    def test_text_and_check(self):
        plan = mathtrack.mathtrack_plan(bundle())
        check = mathtrack.mathtrack_check(plan)
        self.assertTrue(check["ok"])
        text = mathtrack.mathtrack_text(plan)
        self.assertIn("mathtrack: 0 error(s)", text)
        self.assertIn("SHIPS", text)

    def test_handler_measure_and_declared(self):
        handler = mathtrack.HANDLERS["film.mathtrack"]
        measured = handler({
            "board": {"name": "mathtrack-demo"},
            "licence": "contract-only",
            "title": "mathtrack-demo",
            "tracks": tracks(), "clips": clips(),
            "duration_s": 16.0, "fps": 30,
            "probes": probes(), "captions": captions()})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["mathtrack_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertEqual(declared["capability"],
                         "film.mathtrack")

    def test_handler_rejects(self):
        handler = mathtrack.HANDLERS["film.mathtrack"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/mathtrack_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 293)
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
            report_sha(demo["mathtrack_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["mathtrack_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["mathtrack_failure"]),
            BAD_SHA)


class MathtrackRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.mathtrack", mathtrack.HANDLERS)
        self.assertIn("film.mathtrack", mathtrack.INFO)
        if "film.mathtrack" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 298)
            plan = core.plan(
                "رياضيات درس خط زمني مسارات مقاطع لاتكس "
                "رسم بياني دالة معاينة سرعة نغمة مجس "
                "mathtrack math lesson timeline tracks "
                "clips latex graph function sample "
                "speed pitch probe")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.mathtrack", ids)


class MathtrackExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = captions()[:1]
        out = mathtrack.mathtrack_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_no_captions_zero_coverage(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = []
        out = mathtrack.mathtrack_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)

    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = mathtrack.mathtrack_compile(*args, **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = tracks()
        snapshot = copy.deepcopy(rows)
        mathtrack.mathtrack_compile(
            "mathtrack-demo", rows, clips(), 16.0,
            probes=probes(), captions=captions())
        self.assertEqual(rows, snapshot)

    def test_latex_escaped_braces_ok(self):
        rows = clips()
        rows[1]["expression"] = r"$\{x\}$"
        out = mathtrack.mathtrack_compile(
            "t", tracks(), rows, 16.0,
            probes=probes(), captions=captions())
        self.assertEqual(out["stats"]["latex_bad"], [])

    def test_graph_functions_whitelist(self):
        rows = clips()
        rows[2]["expression"] = "sin(x) + cos(x)"
        out = mathtrack.mathtrack_compile(
            "t", tracks(), rows, 16.0,
            probes=probes(), captions=captions())
        self.assertEqual(out["stats"]["graph_bad"], [])
        self.assertIsNotNone(
            out["clips"][2]["graph"]["y_max"])

    def test_fast_caption_warns(self):
        caps = [{"start_s": 0, "end_s": 16,
                 "text": " ".join(["word"] * 80)}]
        self.assertIn("mathtrack-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_speed_within_tolerance(self):
        rows = clips()
        rows[-1]["source_duration_s"] = 20.2
        out = mathtrack.mathtrack_compile(
            "t", tracks(), rows, 16.0,
            probes=probes(), captions=captions())
        self.assertEqual(out["stats"]["speed_bad"], [])


if __name__ == "__main__":
    unittest.main()
