"""اختبارات بوابة film.codeframe (إطار الكود،
run162).

مشاهد إثبات القلم الحي نفسها (codeframe-demo:
10 مشاهد، عدد 120، إطارات 1368، 10 أنواع،
12 ثانية، mp4 مشروع react-ts، 30fps
1080x1920 بلا ألفا)؛ حقائق الإثبات معاد
إنتاجها: مدعوم 89.166667% ومقرّب 10.833333%
ومحذوف 0% بوزن العدد، لا DOM-only ولا انحراف
تكافؤ، جاهز للشحن، تعليقات 100%. التجميع
e35733c6… والجيدة a2633158… والسيئة
b03193fe… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية 22ac975e… (مشهد i10 بلا وسم)
وat(i3) ‏557a458b… وSVG ‏21bb09da…
والفصول 697ca0af… والبيان 789a982e…
وتصدير JSON ‏be0dac69… وCSV ‏a5ae35c1…
وتقرير القلم 1b5cad25… وdemo القلم
dc3f36b9… كلها مطابقة للقلم. PNG الخام
d473bdc9… وورقة القلم المنشورة مركّبة
d2515f59….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, codeframe

GOOD_SHA = ("a2633158402afbd5778dbee26ff28b84dd9c3c71"
            "f7c04186ff04e4c807b21368")
BAD_SHA = ("b03193fe88365b82027f78e4d553d2a6651f031f"
            "718cb9fcc619c63db3cd1dc4")
WARN_SHA = ("22ac975eb47f1770bc5d637362551393e5830216"
            "529fd84f59018c2a8f24e405")
COMPILE_SHA = ("e35733c68544284418936aa2fceb90cfb4f5d7dd"
            "f796803f77fc9438985ddc93")
AT_SHA = ("557a458b4cfa5c84e31992b7322b60f9f77d4ebd"
            "48acfa36259a7339c1eedaa9")
SVG_SHA = ("21bb09daf3ad1e417e1e18a0ef2bd2053ef41071"
            "4832c8d8c6a3a6d70cf8d291")
CHAPTERS_SHA = ("697ca0af470eef2d2438b5501e7af7ef0a496a16"
            "92ce500c54aa941e310a7444")
MANIFEST_SHA = ("789a982ed2749c2f2cab54edc54014c5fee7538c"
            "c1c740d1d5652319ee72e641")
EXPORT_JSON_SHA = ("be0dac6915e8cfaebc2e6be0facfcd9d3533063a"
            "7cb7e2490c972802699855a7")
EXPORT_CSV_SHA = ("a5ae35c10cbe8f38ebb507b0cb8aa451368f207b"
            "7a8ac1c73a05476bd8ad8097")
PNG_SHA = ("d473bdc91a0a3be78fd27d122ecba0690fc57c64"
            "347ae1ae2cb50f40e2217301")


def scenes():
    spec = [
        ("i1", "harbour scene", "video", "both",
         "supported", "high", 40, 288,
         "video scene renders in both"),
        ("i2", "painted backdrop", "image",
         "preview", "supported", "medium", 12,
         24, "image previewed frame by frame"),
        ("i3", "dawn title", "text", "both",
         "approximated", "medium", 8, 96,
         "font hinting approximated"),
        ("i4", "lantern shape", "shape", "export",
         "supported", "low", 6, 48,
         "shape exported exactly"),
        ("i5", "gull sprite", "svg", "both",
         "supported", "high", 15, 180,
         "svg sprite kept", "i1"),
        ("i6", "boat motion", "transition",
         "both", "supported", "high", 20, 240,
         "transition keys kept"),
        ("i7", "coat flutter", "effect", "export",
         "approximated", "low", 5, 60,
         "effect approximated in export"),
        ("i8", "timing chart", "chart", "preview",
         "supported", "medium", 9, 108,
         "chart previewed"),
        ("i9", "wide camera", "camera", "both",
         "supported", "medium", 2, 288,
         "camera moves kept"),
        ("i10", "bell sound", "audio", "export",
         "supported", "low", 3, 36,
         "audio mixed in export")]
    out = []
    for row in spec:
        entry = {"id": row[0], "label": row[1],
                 "kind": row[2], "surface": row[3],
                 "status": row[4],
                 "severity": row[5],
                 "count": row[6], "frames": row[7],
                 "note": row[8]}
        if len(row) > 9:
            entry["ref"] = row[9]
        out.append(entry)
    return out


def parity():
    return [{"id": row["id"], "status": row["status"]}
            for row in scenes()
            if row["surface"] in ("export", "both")]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "the harbour wakes at dawn"},
            {"start_s": 6, "end_s": 12,
             "text": "every line tells a story"}]


def bundle(**over):
    data = {"board": {"name": "codeframe-demo"},
            "licence": "contract-only",
            "title": "codeframe-demo",
            "scenes": scenes(),
            "duration_s": 12.0,
            "format": "mp4",
            "project_format": "react-ts",
            "parity": parity(),
            "captions": captions(), "fps": 30,
            "width": 1080, "height": 1920,
            "alpha": False,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            codeframe.codeframe_compile(
                data["title"], data["scenes"],
                data["duration_s"],
                format=data.get("format", "mp4"),
                project_format=data.get(
                    "project_format", "react-ts"),
                parity=data.get("parity"),
                captions=data.get("captions"),
                fps=data.get("fps", 30),
                width=data.get("width", 1080),
                height=data.get("height", 1920),
                alpha=data.get("alpha", False))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("codeframe-demo", scenes(), 12.0),
            {"format": "mp4",
             "project_format": "react-ts",
             "parity": parity(),
             "captions": captions(), "fps": 30,
             "width": 1080, "height": 1920,
             "alpha": False})


def report_of(data):
    return codeframe.codeframe_report(
        codeframe.codeframe_plan(data))


def codes_of(data):
    return {f["code"] for f in
            codeframe.codeframe_check(
                codeframe.codeframe_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class CodeframeCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = codeframe.codeframe_compile(
            *args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["scenes"], 10)
        self.assertEqual(st["total_count"], 120)
        self.assertEqual(st["total_frames"], 1368)
        self.assertEqual(st["kinds"], 10)
        self.assertEqual(st["supported_pct"],
                         89.166667)
        self.assertEqual(st["approximated_pct"],
                         10.833333)
        self.assertEqual(st["omitted_pct"], 0.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_mixes_and_rollups(self):
        args, kwargs = args_kwargs()
        st = codeframe.codeframe_compile(
            *args, **kwargs)["stats"]
        self.assertEqual(st["status_mix"], {
            "approximated": 2, "supported": 8})
        self.assertEqual(st["surface_mix"], {
            "both": 5, "export": 3, "preview": 2})
        self.assertEqual(st["severity_mix"], {
            "high": 3, "low": 3, "medium": 4})
        self.assertEqual(
            st["kind_rollup"]["video"]["count"], 40)
        self.assertEqual(
            st["surface_rollup"]["both"]
            ["supported_pct"], 90.588235)
        self.assertEqual(st["dom_only_scenes"], [])
        self.assertEqual(st["parity_missing"], [])

    def test_at_scene_kind_surface_summary(self):
        args, kwargs = args_kwargs()
        hit = codeframe.codeframe_at(
            *args, "i3", **kwargs)
        self.assertEqual(hit["scene"]["id"], "i3")
        self.assertEqual(report_sha(hit), AT_SHA)
        kind = codeframe.codeframe_at(
            *args, "video", **kwargs)
        self.assertEqual(kind["kind"], "video")
        surface = codeframe.codeframe_at(
            *args, "preview", **kwargs)
        self.assertEqual(
            [r["id"] for r in surface["scenes"]],
            ["i2", "i8"])
        summary = codeframe.codeframe_at(
            *args, "summary", **kwargs)
        self.assertTrue(
            summary["summary"]["ship_ready"])
        self.assertEqual(summary["scene_count"], 10)
        self.assertEqual(summary["total_count"], 120)

    def test_at_unknown(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            codeframe.codeframe_at(
                *args, "z9", **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            codeframe.codeframe_compile(
                "", scenes(), 12.0)
        with self.assertRaises(ValueError):
            codeframe.codeframe_compile(
                "t", scenes(), -1)
        with self.assertRaises(ValueError):
            codeframe.codeframe_compile(
                "t", "nope", 12.0)
        with self.assertRaises(ValueError):
            codeframe.codeframe_compile(
                "t", scenes(), "soon")

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            codeframe.codeframe_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            codeframe.codeframe_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            codeframe.codeframe_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            codeframe.codeframe_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            codeframe.codeframe_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_sheet_contents(self):
        args, kwargs = args_kwargs()
        self.assertIn('id="scene-i1"',
                      codeframe.codeframe_svg_text(
                          *args, **kwargs))
        chapters = codeframe.codeframe_chapters_text(
            *args, **kwargs)
        self.assertIn(
            ## video (1 scenes, count 40, "
            "supported 100%)", chapters)
        self.assertIn('- [x] i1 harbour scene',
                      chapters)
        self.assertIn(
            "# codeframe codeframe-demo",
            codeframe.codeframe_manifest_text(
                *args, **kwargs))
        payload = json.loads(
            codeframe.codeframe_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["scenes"], 10)
        self.assertEqual(payload["total_count"], 120)
        self.assertEqual(
            len(payload["by_kind"]["video"]), 1)
        csv_text = \
            codeframe.codeframe_export_csv_text(
                *args, **kwargs)
        self.assertTrue(csv_text.splitlines()[0]
                        .startswith("scene,label,"))
        self.assertTrue(csv_text.splitlines()[-1]
                        .startswith("total,mp4,react-ts"))

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = codeframe.codeframe_png_bytes(
            *args, **kwargs)
        self.assertEqual(png[:8],
                         b"\x89PNG\r\n\x1a\n")
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class CodeframeGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(
            licence="MIT", captions=[]))
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            {f["code"] for f in report["findings"]},
            {"codeframe-licence",
             "codeframe-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        data_scenes = scenes()
        data_scenes[-1]["label"] = ""
        report = report_of(bundle(scenes=data_scenes))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_dom_only_blocks(self):
        data_scenes = scenes()
        data_scenes[0]["kind"] = "dom_only"
        self.assertIn("codeframe-dom-only",
                      codes_of(bundle(
                          scenes=data_scenes)))

    def test_omitted_high_blocks_rest_warns(self):
        data_scenes = scenes()
        data_scenes[0]["status"] = "omitted"
        self.assertIn("codeframe-omitted-high",
                      codes_of(bundle(
                          scenes=data_scenes)))
        data_scenes = scenes()
        data_scenes[3]["status"] = "omitted"
        codes = codes_of(bundle(scenes=data_scenes))
        self.assertIn("codeframe-omitted", codes)
        self.assertNotIn("codeframe-omitted-high",
                         codes)

    def test_approximated_no_note_severity(self):
        data_scenes = scenes()
        data_scenes[0]["status"] = "approximated"
        data_scenes[0]["note"] = ""
        report = report_of(bundle(scenes=data_scenes))
        self.assertIn(
            "codeframe-approximated-no-note",
            {f["code"] for f in report["findings"]
             if f["severity"] == "error"})
        data_scenes = scenes()
        data_scenes[6]["note"] = ""
        report = report_of(bundle(scenes=data_scenes))
        self.assertIn(
            "codeframe-approximated-no-note",
            {f["code"] for f in report["findings"]
             if f["severity"] == "warning"})

    def test_parity_degraded_blocks(self):
        rt = parity()
        rt[0]["status"] = "omitted"
        self.assertIn(
            "codeframe-parity-degraded",
            codes_of(bundle(parity=rt)))

    def test_parity_missing_warns(self):
        rt = parity()[:-1]
        self.assertIn("codeframe-parity-missing",
                      codes_of(bundle(parity=rt)))

    def test_unknown_and_duplicate_block(self):
        data_scenes = scenes()
        data_scenes[4]["ref"] = "ghost"
        self.assertIn("codeframe-unknown-ref",
                      codes_of(bundle(
                          scenes=data_scenes)))
        data_scenes = scenes()
        data_scenes[1]["id"] = "i1"
        self.assertIn("codeframe-duplicate-id",
                      codes_of(bundle(
                          scenes=data_scenes)))

    def test_bad_input_format_and_empty_block(self):
        data_scenes = scenes()
        data_scenes[0]["kind"] = "hologram"
        self.assertIn("codeframe-bad-input",
                      codes_of(bundle(
                          scenes=data_scenes)))
        self.assertIn("codeframe-format",
                      codes_of(bundle(format="swf")))
        self.assertIn(
            "codeframe-empty",
            codes_of(bundle(scenes=[])))

    def test_omitted_no_note_warns(self):
        data_scenes = scenes()
        data_scenes[3]["status"] = "omitted"
        data_scenes[3]["note"] = ""
        self.assertIn("codeframe-omitted-no-note",
                      codes_of(bundle(
                          scenes=data_scenes)))

    def test_timeline_outside_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 1,
                 "text": "one two three four five"},
                {"start_s": 6, "end_s": 13,
                 "text": "every line tells a story"}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("codeframe-timeline-outside",
                      codes)
        self.assertIn("codeframe-fast-caption",
                      codes)

    def test_board_and_status_block(self):
        self.assertIn(
            "codeframe-board-undeclared",
            codes_of(bundle(board={})))
        self.assertIn(
            "codeframe-output-failed",
            codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        data = bundle()
        data["scenes"] = "nope"
        data["rendered"] = {"stale": True}
        self.assertIn("codeframe-invalid-input",
                      codes_of(data))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn(
            "codeframe-rendered-mismatch",
            codes_of(data))

    def test_waiver_exact_code(self):
        data_scenes = scenes()
        data_scenes[-1]["label"] = ""
        data = bundle(scenes=data_scenes, accepted=[{
            "code": "codeframe-unlabelled",
            "reason": "label lands in host"}])
        report = report_of(data)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        coverage = codeframe.codeframe_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(coverage["guarantees"], [
            "declared", "scenes", "kinds",
            "support", "parity",
            "coverage", "exports"])

    def test_text_and_check(self):
        plan = codeframe.codeframe_plan(bundle())
        text = codeframe.codeframe_text(plan)
        self.assertIn("codeframe: 0 error(s)", text)
        check = codeframe.codeframe_check(plan)
        self.assertTrue(check["ok"])
        self.assertTrue(check["codeframe_ready"])

    def test_handler_measure_and_declared(self):
        handler = codeframe.HANDLERS[
            "film.codeframe"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["ok"])
        self.assertEqual(
            measured["rendered"]["sha256"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertTrue(declared["ok"])

    def test_handler_rejects(self):
        handler = codeframe.HANDLERS[
            "film.codeframe"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/codeframe_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 284)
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
            report_sha(demo["codeframe_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["codeframe_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["codeframe_failure"]),
            BAD_SHA)


class CodeframeRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.codeframe",
                      codeframe.HANDLERS)
        self.assertIn("film.codeframe",
                      codeframe.INFO)
        if "film.codeframe" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 345)
            plan = core.plan(
                "إطار كود مشاهد معاينة تصدير تكافؤ "
                "مدعوم مقرّب محذوف ألفا codeframe "
                "code first scene preview export "
                "parity supported approximated "
                "omitted dom only alpha fps project")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.codeframe", ids)


class CodeframeExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = captions()[:1]
        out = codeframe.codeframe_compile(
            *args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_kind_and_severity_aliases(self):
        data_scenes = scenes()
        data_scenes[2]["kind"] = "text"
        data_scenes[0]["severity"] = "critical"
        data_scenes[4]["parent"] = \
            data_scenes[4].pop("ref")
        out = codeframe.codeframe_compile(
            "t", data_scenes, 12.0, format="mov",
            parity=parity(),
            captions=captions())
        self.assertEqual(out["format"], "mov")
        self.assertTrue(out["stats"]["ship_ready"])

    def test_no_captions_zero_coverage(self):
        args, kwargs = args_kwargs()
        del kwargs["captions"]
        out = codeframe.codeframe_compile(
            *args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_no_parity_no_missing(self):
        out = codeframe.codeframe_compile(
            "t", scenes(), 12.0, captions=captions())
        self.assertEqual(
            out["stats"]["parity_missing"], [])
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)

    def test_duplicate_label_warns(self):
        data_scenes = scenes()
        data_scenes[1]["label"] = \
            data_scenes[0]["label"]
        self.assertIn(
            "codeframe-duplicate-label",
            codes_of(bundle(scenes=data_scenes)))

    def test_status_unknown_blocks(self):
        self.assertIn(
            "codeframe-status-unknown",
            codes_of(bundle(status="shipped")))

    def test_count_weighted_coverage(self):
        data_scenes = scenes()
        data_scenes[0]["status"] = "omitted"
        data_scenes[0]["severity"] = "low"
        st = codeframe.codeframe_compile(
            "t", data_scenes, 12.0,
            parity=parity(),
            captions=captions())["stats"]
        self.assertEqual(st["omitted_pct"], 33.333333)
        self.assertEqual(st["omitted_scenes"], 1)


if __name__ == "__main__":
    unittest.main()
