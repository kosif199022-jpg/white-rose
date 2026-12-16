"""اختبارات بوابة film.cutlist (قائمة القص غير
المدمّرة).

مقطع إثبات القلم الحي نفسه (cutlist-demo:
مصدران 36 ثانية بلا مساس، 3 مقاطع محفوظة خرجها
12 ثانية وضغط 0.333، محذوف 9 ثوانٍ حشو 1.5
وهواء ميت 1.5 وبداية خاطئة 3 وإعادة 3، متغيّر
[[4,7]] وتصيير 3 ثوانٍ، مجسّات 3/3، تعليقات
تغطية 100%)؛ حقائق الإثبات معاد إنتاجها: عند 5
مقطع s2 ومصدر src1 وزمن مصدر 10 وكلمة tide،
جاهز للشحن. التجميع 558864bc… والجيدة
f95bf608… والسيئة 5ecd07e9… (رخصة MIT
وتعليقات فارغة، خطآن) والتحذيرية 6738e6b4…
(مقطع بلا وسم) وat 5 ‏11c1be5a… وSVG
‏8b933627… والفصول d0ddcaad… والبيان
36fd8689… وتصدير JSON ‏cd1c7a5d… وCSV
‏36815470… وتقرير القلم 0af4cec6… وdemo القلم
4759d0c3… كلها مطابقة للقلم. ورقة القلم
المنشورة 5cdfa54f….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, cutlist

GOOD_SHA = ("f95bf60831af2ae3b1949ab977a9a9b943b95b"
            "960527732bc7d3b90c8d873853")
BAD_SHA = ("5ecd07e9a84101b51194390aadebce49e335b80"
           "ec7454be881073fcbf9af1a36")
WARN_SHA = ("6738e6b401493705525b2fd5208c260d8743f7"
            "a3f615531ebbcc5e33604a8338")
COMPILE_SHA = ("558864bced84097ee35156230cdbb551b491"
               "af166de03fde7d1ff7839310d2a7")
AT_SHA = ("11c1be5ad35ff17135da7729c093feddb7b940521"
          "48762435d136930bf337ae6")
SVG_SHA = ("8b9336274a60eb77a9c30e44a7ce838f90d40401"
           "a995ff4d7b245bba7d420a93")
CHAPTERS_SHA = ("d0ddcaadfcd739e0e9123c83587098c51df"
                "2480fcf7e9290be46d5d29f56b9d9")
MANIFEST_SHA = ("36fd868932157365a63d1c699469d6faa056"
                "6f48b33bc85a6d4bd7ea02d7e921")
EXPORT_JSON_SHA = ("cd1c7a5dc100f95610fd95042ade01cf0"
                   "25f8b4944c94a31ebdc3a5c9ac66703")
EXPORT_CSV_SHA = ("368154704c3cdd9e41e67274ba5547d005"
                  "8adb6ce9f2f3dcf28e78edd813d658")
PNG_SHA = ("3695ff6556f26789cf31361dd243fdf119f05429"
           "c3a60d0488da9e4993ed34f1")


def sources():
    return [
        {"id": "src1", "label": "Harbour take",
         "duration_s": 20.0, "hash": "a1b2c3",
         "untouched": True},
        {"id": "src2", "label": "Gate take",
         "duration_s": 16.0, "hash": "d4e5f6",
         "untouched": True}]


def segments():
    return [
        {"id": "s1", "label": "Boat leaves",
         "source": "src1", "in_s": 2.0, "out_s": 6.0,
         "order": 1.0, "declared_start_s": 0.0},
        {"id": "s2", "label": "Tide close-up",
         "source": "src1", "in_s": 9.0, "out_s": 12.0,
         "order": 2.0, "declared_start_s": 4.0},
        {"id": "s3", "label": "Gate opens",
         "source": "src2", "in_s": 3.0, "out_s": 8.0,
         "order": 3.0, "declared_start_s": 7.0}]


def removed():
    return [
        {"id": "r1", "label": "Um before tide",
         "source": "src1", "kind": "filler",
         "in_s": 6.0, "out_s": 7.5},
        {"id": "r2", "label": "Long pause",
         "source": "src1", "kind": "dead_air",
         "in_s": 7.5, "out_s": 9.0},
        {"id": "r3", "label": "False start",
         "source": "src2", "kind": "false_start",
         "in_s": 0.0, "out_s": 3.0},
        {"id": "r4", "label": "Retake of gate",
         "source": "src2", "kind": "retake",
         "in_s": 8.0, "out_s": 11.0}]


def framing():
    return [
        {"segment_id": "s1", "mode": "wide",
         "aspect": "16:9"},
        {"segment_id": "s2", "mode": "punch_in",
         "aspect": "16:9"},
        {"segment_id": "s3", "mode": "face_track",
         "aspect": "16:9"}]


def previous():
    rows = segments()
    rows[1]["out_s"] = 11.5
    rows[2]["declared_start_s"] = 6.5
    return rows


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "a paper boat outruns the tide"},
            {"start_s": 6, "end_s": 12,
             "text": "the harbour gate opens home"}]


def probes():
    return [{"t_s": 1.0, "expect_segment": "s1",
             "expect_source": "",
             "expect_source_t": 3.0},
            {"t_s": 5.0, "expect_segment": "s2",
             "expect_source": "",
             "expect_source_t": 10.0},
            {"t_s": 8.5, "expect_segment": "s3",
             "expect_source": "",
             "expect_source_t": 4.5}]


def bundle(**over):
    data = {"board": {"name": "cutlist-demo"},
            "licence": "contract-only",
            "title": "cutlist-demo",
            "workflow": "talking_head",
            "sources": sources(),
            "segments": segments(),
            "removed": removed(),
            "framing": framing(),
            "previous_segments": previous(),
            "render_claim": {
                "mode": "incremental",
                "ranges": [[4.0, 7.0]],
                "render_seconds": 3.0},
            "fps": 30, "declared_duration_s": 12.0,
            "probes": probes(),
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = cutlist.cutlist_compile(
            data["title"], data["workflow"],
            data["sources"], data["segments"],
            **cutlist._cutlist_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    data = bundle()
    return ((data["title"], data["workflow"],
             data["sources"], data["segments"]),
            cutlist._cutlist_kwargs(data))


def report_of(data):
    return cutlist.cutlist_report(
        cutlist.cutlist_plan(data))


def codes_of(data):
    return {f["code"] for f in cutlist.cutlist_check(
        cutlist.cutlist_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class CutlistCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = cutlist.cutlist_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["sources"], 2)
        self.assertEqual(st["segments"], 3)
        self.assertEqual(out["frames"], 360)
        self.assertEqual(st["compression_ratio"],
                         0.333333)
        self.assertEqual(st["removed_total_s"], 9.0)
        self.assertEqual(out["changed_ranges"],
                         [[4.0, 7.0]])
        self.assertEqual(st["render_seconds"], 3.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_removed_by_kind(self):
        args, kwargs = args_kwargs()
        out = cutlist.cutlist_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["removed_by_kind"],
            {"filler": 1.5, "dead_air": 1.5,
             "retake": 3.0, "false_start": 3.0,
             "other": 0.0})

    def test_tiling_starts(self):
        args, kwargs = args_kwargs()
        out = cutlist.cutlist_compile(*args, **kwargs)
        self.assertEqual(
            [(r["start_s"], r["end_s"])
             for r in out["segments"]],
            [(0.0, 4.0), (4.0, 7.0), (7.0, 12.0)])

    def test_at_5_state(self):
        args, kwargs = args_kwargs()
        hit = cutlist.cutlist_at(*args, 5.0, **kwargs)
        self.assertEqual(hit["sha256"], AT_SHA)
        self.assertEqual(hit["segment"], "s2")
        self.assertEqual(hit["source"], "src1")
        self.assertEqual(hit["source_t"], 10.0)
        self.assertEqual(hit["removed_before"],
                         "dead_air")
        self.assertEqual(hit["caption"]["word"],
                         "tide")

    def test_at_end_state(self):
        args, kwargs = args_kwargs()
        hit = cutlist.cutlist_at(*args, 12.0, **kwargs)
        self.assertEqual(hit["segment"], "s3")

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        first = cutlist.cutlist_at(*args, 5.0,
                                   **kwargs)
        cutlist.cutlist_at(*args, 1.0, **kwargs)
        again = cutlist.cutlist_at(*args, 5.0,
                                   **kwargs)
        self.assertEqual(first, again)

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            cutlist.cutlist_at(*args, 13.0, **kwargs)
        with self.assertRaises(ValueError):
            cutlist.cutlist_at(*args, -1.0, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            cutlist.cutlist_compile(
                "", "talking_head", sources(),
                segments())
        with self.assertRaises(ValueError):
            cutlist.cutlist_compile(
                "t", "talking_head", ["nope"],
                segments())
        with self.assertRaises(ValueError):
            cutlist.cutlist_compile(
                "t", "talking_head", sources(),
                ["nope"])
        with self.assertRaises(ValueError):
            cutlist.cutlist_compile(
                "t", "talking_head", sources(),
                segments(), removed=["nope"])

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            cutlist.cutlist_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            cutlist.cutlist_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            cutlist.cutlist_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            cutlist.cutlist_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            cutlist.cutlist_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        payload = json.loads(
            cutlist.cutlist_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["stats"]["segments"],
                         3)
        self.assertTrue(payload["stats"]["ship_ready"])
        csv_text = cutlist.cutlist_export_csv_text(
            *args, **kwargs)
        self.assertIn("s2,src1,9.000,12.000", csv_text)
        svg = cutlist.cutlist_svg_text(*args, **kwargs)
        self.assertIn("cutlist", svg)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = cutlist.cutlist_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class CutlistGateTests(unittest.TestCase):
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
            {"cutlist-licence",
             "cutlist-caption-coverage"})

    def test_warn_report(self):
        rows = segments()
        rows[-1]["label"] = ""
        report = report_of(bundle(segments=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)

    def test_duplicate_block(self):
        rows = segments()
        rows.append(dict(rows[0]))
        self.assertIn("cutlist-duplicate-id",
                      codes_of(bundle(segments=rows)))

    def test_source_block(self):
        rows = sources()
        rows[0]["untouched"] = False
        self.assertIn("cutlist-source",
                      codes_of(bundle(sources=rows)))
        rows = sources()
        rows[0]["hash"] = ""
        self.assertIn("cutlist-source",
                      codes_of(bundle(sources=rows)))

    def test_bad_segment_block(self):
        rows = segments()
        rows[0]["source"] = "nope"
        self.assertIn("cutlist-bad-segment",
                      codes_of(bundle(segments=rows)))
        rows = segments()
        rows[0]["out_s"] = 99
        self.assertIn("cutlist-bad-segment",
                      codes_of(bundle(segments=rows)))

    def test_overlap_and_gap(self):
        rows = segments()
        rows[1]["declared_start_s"] = 3.0
        self.assertIn("cutlist-overlap",
                      codes_of(bundle(segments=rows)))
        rows = segments()
        rows[1]["declared_start_s"] = 5.0
        self.assertIn("cutlist-gap",
                      codes_of(bundle(segments=rows)))

    def test_removed_overlap_block(self):
        rows = removed()
        rows[0]["in_s"] = 5.0
        self.assertIn("cutlist-removed-overlap",
                      codes_of(bundle(removed=rows)))

    def test_unclassified_warns(self):
        rows = removed()
        rows[0]["kind"] = "other"
        self.assertIn("cutlist-unclassified",
                      codes_of(bundle(removed=rows)))

    def test_render_claim_blocks(self):
        claim = {"mode": "incremental",
                 "ranges": [[0.0, 12.0]],
                 "render_seconds": 12.0}
        self.assertIn(
            "cutlist-render",
            codes_of(bundle(render_claim=claim)))
        claim = {"mode": "incremental", "ranges": [],
                 "render_seconds": 0.0}
        self.assertIn(
            "cutlist-render",
            codes_of(bundle(render_claim=claim)))

    def test_full_render_warns(self):
        claim = {"mode": "full",
                 "ranges": [[0.0, 12.0]],
                 "render_seconds": 12.0}
        codes = codes_of(bundle(render_claim=claim))
        self.assertIn("cutlist-full-render", codes)
        self.assertNotIn("cutlist-render", codes)

    def test_workflow_and_framing(self):
        self.assertIn(
            "cutlist-workflow",
            codes_of(bundle(workflow="vlog")))
        rows = framing()
        rows[0]["segment_id"] = "nope"
        self.assertIn("cutlist-framing",
                      codes_of(bundle(framing=rows)))
        self.assertIn(
            "cutlist-unframed",
            codes_of(bundle(framing=framing()[:2])))

    def test_probe_mismatch_and_unknown_block(self):
        bad = [{"t_s": 5, "expect_segment": "s3"},
               {"t_s": 5, "expect_segment": "nope"}]
        codes = codes_of(bundle(probes=bad))
        self.assertIn("cutlist-probe-mismatch", codes)
        self.assertIn("cutlist-unknown-probe", codes)

    def test_format_and_empty_block(self):
        self.assertIn("cutlist-format",
                      codes_of(bundle(fps=12)))
        self.assertIn("cutlist-empty",
                      codes_of(bundle(segments=[])))

    def test_timeline_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 20,
                 "text": " ".join(["word"] * 90)}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("cutlist-timeline-outside",
                      codes)
        caps = [{"start_s": 0, "end_s": 12,
                 "text": " ".join(["word"] * 60)}]
        self.assertIn("cutlist-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_board_and_status_block(self):
        self.assertIn("cutlist-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("cutlist-output-failed",
                      codes_of(bundle(status="failed")))
        self.assertIn("cutlist-status-unknown",
                      codes_of(bundle(status="maybe")))

    def test_invalid_input_blocks(self):
        self.assertIn("cutlist-invalid-input",
                      codes_of(bundle(fps="soon")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("cutlist-rendered-mismatch",
                      codes_of(data))

    def test_duration_mismatch_block(self):
        self.assertIn(
            "cutlist-duration",
            codes_of(bundle(declared_duration_s=99.0)))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT", captions=[])
        data["accepted"] = [
            {"code": "cutlist-licence",
             "reason": "owner accepted the licence note"},
            {"code": "cutlist-caption-coverage",
             "reason": "silent film by design"}]
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(len(report["waived"]), 2)

    def test_coverage_seven(self):
        coverage = cutlist.cutlist_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "sources", "segments",
             "removed", "incremental", "framing",
             "totals"])

    def test_text_and_check(self):
        plan = cutlist.cutlist_plan(bundle())
        check = cutlist.cutlist_check(plan)
        self.assertTrue(check["ok"])
        text = cutlist.cutlist_text(plan)
        self.assertIn("cutlist: 0 error(s)", text)
        self.assertIn("SHIPS", text)

    def test_handler_measure_and_declared(self):
        handler = cutlist.HANDLERS["film.cutlist"]
        data = bundle()
        del data["rendered"]
        measured = handler(data)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["cutlist_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = cutlist.HANDLERS["film.cutlist"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/cutlist_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 298)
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
            report_sha(demo["cutlist_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["cutlist_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["cutlist_failure"]),
            BAD_SHA)


class CutlistRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.cutlist", cutlist.HANDLERS)
        self.assertIn("film.cutlist", cutlist.INFO)
        if "film.cutlist" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 419)
            plan = core.plan(
                "قائمة قص غير مدمرة مصادر بلا مساس "
                "محذوف حشو cutlist scarlet")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.cutlist", ids)


class CutlistExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = captions()[:1]
        out = cutlist.cutlist_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_no_captions_zero_coverage(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = []
        out = cutlist.cutlist_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)

    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = cutlist.cutlist_compile(*args, **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = segments()
        snapshot = copy.deepcopy(rows)
        cutlist.cutlist_compile(
            "cutlist-demo", "talking_head", sources(),
            rows, **cutlist._cutlist_kwargs(bundle()))
        self.assertEqual(rows, snapshot)

    def test_no_previous_full_render(self):
        args, kwargs = args_kwargs()
        kwargs["previous_segments"] = []
        kwargs["render_claim"] = {
            "mode": "full", "ranges": [[0.0, 12.0]],
            "render_seconds": 12.0}
        out = cutlist.cutlist_compile(*args, **kwargs)
        self.assertEqual(out["render_seconds"], 12.0)
        self.assertEqual(out["changed_ranges"], [])

    def test_changed_share_measured(self):
        args, kwargs = args_kwargs()
        out = cutlist.cutlist_compile(*args, **kwargs)
        self.assertEqual(out["stats"]["changed_share"],
                         0.25)

    def test_probe_source_t(self):
        args, kwargs = args_kwargs()
        out = cutlist.cutlist_compile(*args, **kwargs)
        self.assertTrue(all(r["passed"]
                            for r in out["probes"]))
        self.assertEqual(out["probes"][1]["source_t"],
                         10.0)

    def test_unlabelled_source_warns(self):
        rows = sources()
        rows[0]["label"] = ""
        self.assertIn("cutlist-unlabelled",
                      codes_of(bundle(sources=rows)))


if __name__ == "__main__":
    unittest.main()
