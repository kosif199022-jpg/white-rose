"""اختبارات بوابة film.scrubqa (ضمان جودة
المسح الحتمي، run166).

ورقة إثبات القلم الحي نفسها (scrubqa-demo:
9 عينات، شبكة 3x3 مغطاة 9/9، pass 9،
مجسّات 3/3، 720 إطارًا، 12 ثانية، 60fps
‏2160x3840 supersample x2 bt709)؛ حقائق
الإثبات معاد إنتاجها: عند 6.0 العينة s4 خلية
4، جاهز للشحن، تعليقات 100%. التجميع
a20079cf… والجيدة 9f618fb6… والسيئة
0ed68fbc… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية 10ef7b8a… (عينة s8 بلا وسم)
وat 6.0 ‏827c9aee… وSVG ‏2fa9816c… والفصول
bf8ffdf0… والبيان c2529122… وتصدير JSON
‏d50bd0df… وCSV ‏8661bab7… وتقرير القلم
9fbb4ced… وdemo القلم e631ac2f… كلها مطابقة
للقلم. PNG الخام 480ea64c… وورقة القلم
المنشورة مركّبة 42a77651….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, scrubqa

GOOD_SHA = ("9f618fb696d6f7fbb1874acaf5aa9b69e"
            "9500747079005443fc3b1e7cb9507e0")
BAD_SHA = ("0ed68fbcd83288213e514f0010558b04d6"
           "e7b42c6c1c2bb742bec94b4f1c74e9")
WARN_SHA = ("10ef7b8af2d3044039ecc1026b7e9e2f6"
            "bf8a57e9dfef6e5a6089fbf4a593efd")
COMPILE_SHA = ("a20079cfb8308110537f623eb5ba61f9"
               "5a252e183405550f509681d0329b9786")
AT_SHA = ("827c9aee4072bc4e5dd2f779b95e96a168"
          "c12cbdb90f9e94d80dca0c190d44d4")
SVG_SHA = ("2fa9816c2dff61a0dbfb65da97bf594cc7"
           "8d68cb59b88e7fc903a0cda4461fc8")
CHAPTERS_SHA = ("bf8ffdf0fb782c9672856b72e8239d3"
                "d3f06d595fe68db3a22c298615d99bba3")
MANIFEST_SHA = ("c25291229ec3da9f90f1745820bf1ad0"
                "b63f69e3f46fb3254ca7e8fc9fd2f1b2")
EXPORT_JSON_SHA = ("d50bd0df4d55abd74c861cd10d06120"
                   "1e40e966e6e72b6c09a2839e221b5d55a")
EXPORT_CSV_SHA = ("8661bab75b161aa1860fd72197c14ac"
                  "029c04c7c540a0b80a807b27c67b04af8")
PNG_SHA = ("480ea64c55402bf720469a3b6dd58c6aa0"
           "dfb16ce12d93cc85651ab5a8104409")


def samples():
    return [{"id": "s%d" % i,
             "label": "Frame %d" % i,
             "t_s": i * 1.5, "seed": 100 + i,
             "hash": "hash0%d" % i,
             "repeat_hash": "hash0%d" % i,
             "verdict": "pass", "cell": i}
            for i in range(9)]


def probes():
    return [{"t_s": 0.2, "expect_sample": "s0"},
            {"t_s": 6.0, "expect_sample": "s4"},
            {"t_s": 11.8, "expect_sample": "s8"}]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "the harbour wakes at dawn"},
            {"start_s": 6, "end_s": 12,
             "text": "every line tells a story"}]


def bundle(**over):
    data = {"board": {"name": "scrubqa-demo"},
            "licence": "contract-only",
            "title": "scrubqa-demo",
            "samples": samples(),
            "duration_s": 12.0,
            "probes": probes(),
            "captions": captions(), "rows": 3,
            "cols": 3, "fps": 60, "width": 1080,
            "height": 1920, "supersample": 2.0,
            "colour_space": "bt709", "seed": 100,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            scrubqa.scrubqa_compile(
                data["title"], data["samples"],
                data["duration_s"],
                **scrubqa._scrubqa_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("scrubqa-demo", samples(), 12.0),
            {"probes": probes(),
             "captions": captions(), "rows": 3,
             "cols": 3, "fps": 60, "width": 1080,
             "height": 1920, "supersample": 2.0,
             "colour_space": "bt709", "seed": 100})


def report_of(data):
    return scrubqa.scrubqa_report(
        scrubqa.scrubqa_plan(data))


def codes_of(data):
    return {f["code"] for f in
            scrubqa.scrubqa_check(
                scrubqa.scrubqa_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class ScrubqaCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = scrubqa.scrubqa_compile(
            *args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["samples"], 9)
        self.assertEqual(st["cells_covered"], 9)
        self.assertEqual(st["cells_total"], 9)
        self.assertEqual(st["repeat_matches"], 9)
        self.assertEqual(st["probes_passed"], 3)
        self.assertEqual(out["total_frames"], 720)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_verdict_and_row_rollups(self):
        args, kwargs = args_kwargs()
        out = scrubqa.scrubqa_compile(
            *args, **kwargs)
        st = out["stats"]
        self.assertEqual(st["verdict_mix"], {
            "pass": 9, "fail": 0, "pending": 0})
        self.assertEqual(st["seeds"],
                         list(range(100, 109)))
        self.assertEqual(st["max_gap_s"], 1.5)
        self.assertEqual(
            st["row_rollup"]["1"]["pass"], 3)
        self.assertEqual(out["render_width"], 2160)
        self.assertEqual(out["render_height"], 3840)

    def test_at_6_state(self):
        args, kwargs = args_kwargs()
        hit = scrubqa.scrubqa_at(
            *args, 6.0, **kwargs)
        self.assertEqual(report_sha(hit), AT_SHA)
        self.assertEqual(hit["active"], "s4")
        self.assertEqual(hit["nearest"], "s4")
        self.assertEqual(hit["cell"], 4)
        self.assertEqual(hit["verdict"], "pass")
        self.assertEqual(hit["seed"], 104)

    def test_at_pure_and_nearest(self):
        args, kwargs = args_kwargs()
        first = scrubqa.scrubqa_at(
            *args, 0.2, **kwargs)
        scrubqa.scrubqa_at(*args, 11.8, **kwargs)
        again = scrubqa.scrubqa_at(
            *args, 0.2, **kwargs)
        self.assertEqual(first, again)
        self.assertEqual(first["nearest"], "s0")
        late = scrubqa.scrubqa_at(
            *args, 11.8, **kwargs)
        self.assertEqual(late["nearest"], "s8")
        self.assertEqual(late["active"], "s7")

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            scrubqa.scrubqa_at(
                *args, 13.0, **kwargs)
        with self.assertRaises(ValueError):
            scrubqa.scrubqa_at(
                *args, -1.0, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            scrubqa.scrubqa_compile("", samples(), 12.0)
        with self.assertRaises(ValueError):
            scrubqa.scrubqa_compile(
                "t", samples(), 0)
        with self.assertRaises(ValueError):
            scrubqa.scrubqa_compile(
                "t", "nope", 12.0)
        with self.assertRaises(ValueError):
            scrubqa.scrubqa_compile(
                "t", ["nope"], 12.0)

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            scrubqa.scrubqa_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            scrubqa.scrubqa_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            scrubqa.scrubqa_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            scrubqa.scrubqa_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            scrubqa.scrubqa_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_sheet_contents(self):
        args, kwargs = args_kwargs()
        payload = json.loads(
            scrubqa.scrubqa_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["samples"], 9)
        self.assertEqual(payload["cells_covered"], 9)
        self.assertTrue(payload["ship_ready"])
        csv_text = scrubqa.scrubqa_export_csv_text(
            *args, **kwargs)
        self.assertIn("s4,Frame 4,6.0,104,4,pass",
                      csv_text)
        svg = scrubqa.scrubqa_svg_text(
            *args, **kwargs)
        self.assertIn('id="sample-s8"', svg)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = scrubqa.scrubqa_png_bytes(
            *args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class ScrubqaGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["ok"])
        self.assertTrue(report["scrubqa_ready"])

    def test_bad_report(self):
        report = report_of(bundle(
            licence="MIT", captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertFalse(report["scrubqa_ready"])

    def test_warn_report(self):
        rows = samples()
        rows[8]["label"] = ""
        report = report_of(bundle(samples=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["scrubqa_ready"])

    def test_nondeterministic_blocks(self):
        rows = samples()
        rows[3]["repeat_hash"] = "other"
        self.assertIn("scrubqa-nondeterministic",
                      codes_of(bundle(samples=rows)))
        self.assertIn("scrubqa-nondeterministic",
                      codes_of(bundle(wall_clock=True)))
        self.assertIn(
            "scrubqa-nondeterministic",
            codes_of(bundle(random_unseeded=True)))

    def test_grid_blocks(self):
        rows = samples()
        rows[8]["cell"] = 0
        codes = codes_of(bundle(samples=rows))
        self.assertIn("scrubqa-grid-duplicate", codes)
        self.assertIn("scrubqa-grid-uncovered", codes)

    def test_verdict_blocks(self):
        rows = samples()
        rows[2]["verdict"] = "fail"
        self.assertIn("scrubqa-verdict-fail",
                      codes_of(bundle(samples=rows)))
        rows = samples()
        rows[2]["verdict"] = "pending"
        self.assertIn("scrubqa-verdict-pending",
                      codes_of(bundle(samples=rows)))

    def test_probe_mismatch_and_unknown_block(self):
        bad = [{"t_s": 6.0, "expect_sample": "s0"}]
        self.assertIn("scrubqa-probe-mismatch",
                      codes_of(bundle(probes=bad)))
        unknown = [{"t_s": 6.0,
                    "expect_sample": "nope"}]
        self.assertIn("scrubqa-unknown-ref",
                      codes_of(bundle(probes=unknown)))

    def test_duplicate_and_outside_block(self):
        rows = samples()
        rows[8]["id"] = "s0"
        self.assertIn("scrubqa-duplicate-id",
                      codes_of(bundle(samples=rows)))
        rows = samples()
        rows[8]["t_s"] = 0.0
        self.assertIn("scrubqa-duplicate-time",
                      codes_of(bundle(samples=rows)))
        rows = samples()
        rows[8]["t_s"] = 99.0
        self.assertIn("scrubqa-outside",
                      codes_of(bundle(samples=rows)))

    def test_bad_item_and_format_block(self):
        rows = samples()
        rows[1]["verdict"] = "maybe"
        self.assertIn("scrubqa-bad-input",
                      codes_of(bundle(samples=rows)))
        self.assertIn("scrubqa-format", codes_of(
            bundle(supersample=0.5)))
        self.assertIn("scrubqa-format", codes_of(
            bundle(colour_space="cmyk")))
        self.assertIn("scrubqa-empty", codes_of(
            bundle(samples=[])))

    def test_warnings(self):
        rows = samples()
        rows[1]["label"] = "Frame 0"
        self.assertIn("scrubqa-duplicate-label",
                      codes_of(bundle(samples=rows)))
        rows = list(reversed(samples()))
        self.assertIn("scrubqa-unsorted",
                      codes_of(bundle(samples=rows)))

    def test_timeline_and_fast_caption(self):
        caps = [{"start_s": 10, "end_s": 99,
                 "text": "late"}]
        self.assertIn("scrubqa-timeline-outside",
                      codes_of(bundle(captions=caps)))
        fast = [{"start_s": 0, "end_s": 12,
                 "text": "word " * 200}]
        self.assertIn("scrubqa-fast-caption",
                      codes_of(bundle(captions=fast)))

    def test_board_and_status_block(self):
        self.assertIn("scrubqa-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("scrubqa-output-failed",
                      codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        self.assertIn("scrubqa-invalid-input",
                      codes_of(bundle(duration_s=0)))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("scrubqa-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT")
        data["accepted"] = [{
            "code": "scrubqa-licence",
            "reason": "owner accepted"}]
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = scrubqa.scrubqa_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(cov["guarantees"], [
            "declared", "samples", "determinism",
            "grid", "verdicts", "export", "exports"])

    def test_text_and_check(self):
        plan = scrubqa.scrubqa_plan(bundle())
        text = scrubqa.scrubqa_text(plan)
        self.assertIn("SHIPS", text)
        check = scrubqa.scrubqa_check(plan)
        self.assertTrue(check["scrubqa_ready"])
        self.assertTrue(check["complete"])
        self.assertTrue(check["scrubqa_verified"])

    def test_handler_measure_and_declared(self):
        handler = scrubqa.HANDLERS["film.scrubqa"]
        measured = handler({
            "board": {"name": "scrubqa-demo"},
            "licence": "contract-only",
            "title": "scrubqa-demo",
            "samples": samples(),
            "duration_s": 12.0, "probes": probes(),
            "captions": captions(), "seed": 100})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["scrubqa_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertEqual(declared["capability"],
                         "film.scrubqa")

    def test_handler_rejects(self):
        handler = scrubqa.HANDLERS["film.scrubqa"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/scrubqa_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 288)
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
            report_sha(demo["scrubqa_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["scrubqa_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["scrubqa_failure"]),
            BAD_SHA)


class ScrubqaRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.scrubqa",
                      scrubqa.HANDLERS)
        self.assertIn("film.scrubqa",
                      scrubqa.INFO)
        if "film.scrubqa" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 375)
            plan = core.plan(
                "مسح حتمي عينات تصيير زمن بذرة هاش "
                "تكرار ورقة اتصال خلايا أحكام مجس "
                "scrubqa deterministic scrub QA "
                "render-at-time seed repeat hash "
                "contact sheet grid verdict probe")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.scrubqa", ids)


class ScrubqaExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = captions()[:1]
        out = scrubqa.scrubqa_compile(
            *args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_colour_aliases(self):
        args, kwargs = args_kwargs()
        kwargs["colour_space"] = "bt.709"
        out = scrubqa.scrubqa_compile(
            *args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)

    def test_no_captions_zero_coverage(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = []
        out = scrubqa.scrubqa_compile(
            *args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)

    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = scrubqa.scrubqa_compile(
            *args, **kwargs)
        self.assertEqual(out["stats"]["probes"], 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = samples()
        snapshot = copy.deepcopy(rows)
        scrubqa.scrubqa_compile(
            "scrubqa-demo", rows, 12.0,
            probes=probes(), captions=captions())
        self.assertEqual(rows, snapshot)

    def test_cell_row_col_form(self):
        rows = samples()
        rows[4]["cell"] = [1, 1]
        args, kwargs = args_kwargs()
        out = scrubqa.scrubqa_compile(
            args[0], rows, args[2], **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)

    def test_status_unknown_blocks(self):
        self.assertIn(
            "scrubqa-status-unknown",
            codes_of(bundle(status="shipped")))


if __name__ == "__main__":
    unittest.main()
