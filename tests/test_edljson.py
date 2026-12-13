"""اختبارات بوابة film.edljson (قائمة JSON).

مقطع إثبات القلم الحي نفسه (edljson-demo:
4 أصول منها فيديوان مسجلان، بحثا أبرز بـ4 نتائج
3 مختارة، 4 مقاطع تبلط 12 ثانية، تراكبان،
موسيقى، نسبة 9:16 بقص وصورة-في-صورة،
تعليقان، مشاركة تحرير مثبّتة، تصدير MP4
بجودة high، تعليقات تغطية 100%، مجسّات 3/3)؛
حقائق الإثبات معاد إنتاجها: عند 1.5 ثانية
إطار 36 ومقطع open من harbour بزمن مصدر 3.5
وتراكب title وتعليق The harbour wakes، جاهز
للشحن. التجميع c3c5ab5f… والجيدة eb9218ef…
والسيئة 50a1a992… (رخصة MIT وتعليقات فارغة،
خطآن) والتحذيرية 4096eb43… (أصل spare غير
مستعمل بلا سجل) وat ‏1.5s ‏f187633c… وSVG
‏5744303f… والفصول 16cb2d40… والبيان
38d151e2… وتصدير JSON ‏85e7347f… وCSV
‏b938da35… كلها مطابقة حرفيًا لملفات إثبات
القلم المنشورة، وكذلك demo.json ‏99617254…
وreport.json ‏cec1903a… عند إعادة توليدهما
بتنسيق القلم (indent=2، ترتيب الإدخال، بلا
سطر أخير). ورقة PNG هنا 31e793c9…
(1100×420) بينما ورقة القلم المنشورة
4d444e43… (1100×636) لأن هيكل ديمو القلم
يضيف ذيل ضمانات تحت الشريط؛ بكسلات الشريط
العلوي 1100×420 متطابقة تمامًا مع ورقتنا،
موثّق بصدق ولا يُدّعى تطابق الملفين.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, edljson

GOOD_SHA = ("eb9218efe036b585476c90999103f17eefc17b"
            "7bf7527a83ee3365238b39233b")
BAD_SHA = ("50a1a99222e7a432ceaeaf9dcd7269198176602"
           "3bc71ba135781408c04b5f703")
WARN_SHA = ("4096eb43d52d9d9f2ac35382fc1e6f01f5b3257"
            "8c52313a62ea53a78f55928d8")
COMPILE_SHA = ("c3c5ab5f32944ae8050eb086c541b4eecb6f"
               "a430db1a2d928708d50ef8d155f4")
AT_SHA = ("f187633c2f1e9c2b8b937d85ea9b5d4fe4552a55a"
          "c6e115bfd59a21551165442")
DOC_SHA = ("d9f6e81bc8403a65b4149f0779c330bb1675ceb"
           "5c6a1f749beb0db785a6b628c")
SVG_SHA = ("5744303f47a7b2fe4df53b4925e43a884c87c1d"
           "e65366d07f147ad88a34c6298")
CHAPTERS_SHA = ("16cb2d40117e89d15576625cfcd37d7c9f8f"
                "3b973e58eb6d6d86caa1afddbf7b")
MANIFEST_SHA = ("38d151e24821f0d0c7d0bb4709afa6efdf7"
                "12de83ced6aac47509b30942f69fa")
EXPORT_JSON_SHA = ("85e7347f7ed7dbd9c1bc182fae4d630c1"
                   "d0bd953fae0ce77684f7dac7aafa8a4")
EXPORT_CSV_SHA = ("b938da357c992fbfdf4f33195d4a5eec15"
                  "ad0453a6ad7407bae373c60e7b21cb")
PNG_SHA = ("31e793c9743089f0dfb541b20eb0b6ab016c4d4c"
           "8649c2e6105f33f2af92a603")


def assets():
    return [
        {"id": "harbour", "kind": "video",
         "sha256": "a" * 64, "duration_s": 20.0},
        {"id": "bell", "kind": "video",
         "sha256": "b" * 64, "duration_s": 15.0},
        {"id": "chart", "kind": "still",
         "sha256": "c" * 64, "duration_s": 10.0},
        {"id": "theme", "kind": "music",
         "sha256": "d" * 64, "duration_s": 30.0}]


def footage_log():
    return [
        {"asset": "harbour",
         "shows": "Boats leaving at dawn",
         "best_lines": [
             {"t_s": 3.0, "text": "The harbour wakes"},
             {"t_s": 11.0,
              "text": "The tide turned early"}],
         "cutaway_moments": [4.5, 12.0],
         "readable_text": ["MV KESTREL"]},
        {"asset": "bell",
         "shows": "Bell tower over the quay",
         "best_lines": [
             {"t_s": 2.0,
              "text": "The bell rings twice"}],
         "cutaway_moments": [3.5],
         "readable_text": ["QUAY 4"]}]


def timeline():
    return [
        {"id": "open", "asset": "harbour",
         "start_s": 0.0, "end_s": 3.0,
         "source_in_s": 2.0, "source_out_s": 5.0,
         "label": "Harbour opening"},
        {"id": "ring", "asset": "bell",
         "start_s": 3.0, "end_s": 7.0,
         "source_in_s": 1.0, "source_out_s": 5.0,
         "label": "Bell rings"},
        {"id": "map", "asset": "chart",
         "start_s": 7.0, "end_s": 10.0,
         "source_in_s": 0.0, "source_out_s": 3.0,
         "label": "Log check"},
        {"id": "tide", "asset": "harbour",
         "start_s": 10.0, "end_s": 12.0,
         "source_in_s": 10.0, "source_out_s": 12.0,
         "label": "Tide title"}]


def bundle(**over):
    data = {"board": {"name": "edljson-demo"},
            "licence": "contract-only",
            "title": "edljson-demo",
            "timeline": timeline(),
            "assets": assets(),
            "footage_log": footage_log(),
            "highlights": [
                {"id": "h1",
                 "title": "Best dawn lines",
                 "ask": "strongest spoken lines "
                        "at dawn",
                 "results": [
                     {"asset": "harbour", "t_s": 3.0,
                      "score": 0.95, "selected": True},
                     {"asset": "bell", "t_s": 2.0,
                      "score": 0.8, "selected": True},
                     {"asset": "harbour", "t_s": 11.0,
                      "score": 0.7,
                      "selected": True}]},
                {"id": "h2", "title": "Cutaways",
                 "ask": "clean cutaway moments",
                 "results": [
                     {"asset": "bell", "t_s": 3.5,
                      "score": 0.6,
                      "selected": False}]}],
            "overlays": [
                {"id": "title", "text": "Harbour dawn",
                 "start_s": 0.5, "end_s": 2.5, "z": 1,
                 "style": {"colour": "#ffffff",
                           "box": True,
                           "outline": False}},
                {"id": "credit", "text": "Quay 4",
                 "start_s": 10.0, "end_s": 12.0,
                 "z": 1,
                 "style": {"colour": "#ffe9a8",
                           "box": False,
                           "outline": True}}],
            "audio": [{"id": "music", "asset": "theme",
                       "start_s": 0.0, "end_s": 12.0,
                       "gain": 0.8,
                       "source_in_s": 4.0}],
            "format": {"aspect": "9:16",
                       "width": 1080, "height": 1920,
                       "crop": {"x": 0.1, "y": 0.0,
                                "w": 0.8, "h": 1.0,
                                "hold_aspect": None},
                       "pip": {"x": 0.65, "y": 0.05,
                               "w": 0.3, "h": 0.2}},
            "comments": [
                {"t_s": 1.5, "author": "human-1",
                 "text": "Keep this line",
                 "resolved": True},
                {"t_s": 8.0, "author": "agent-1",
                 "text": "Chart is readable",
                 "resolved": False}],
            "share": {"scope": "edit"},
            "exports": [{"kind": "mp4",
                         "sha256": "e" * 64,
                         "quality": "high",
                         "width": 1080,
                         "height": 1920}],
            "verification": {"verified": True,
                             "frames": 288,
                             "sha256": "e" * 64},
            "captions": [
                {"start_s": i * 3.0,
                 "end_s": i * 3.0 + 3.0, "text": t}
                for i, t in enumerate([
                    "The harbour wakes",
                    "The bell rings twice",
                    "We check the log",
                    "The tide turned early"])],
            "probes": [
                {"t_s": 1.5, "expect_clip": "open",
                 "expect_overlay": "title"},
                {"t_s": 6.5, "expect_clip": "ring"},
                {"t_s": 11.0, "expect_clip": "tide",
                 "expect_overlay": "credit"}],
            "duration_s": 12.0, "fps": 24,
            "status": "completed", "accepted": []}
    data.update(over)
    payload = {"title": data["title"],
               "assets": data["assets"],
               "footage_log": data["footage_log"],
               "highlights": data["highlights"],
               "timeline": data["timeline"],
               "overlays": data["overlays"],
               "audio": data["audio"],
               "format": data["format"],
               "comments": data["comments"],
               "share": {"scope":
                         data["share"].get("scope")}
               if isinstance(data["share"], dict)
               else data["share"]}
    try:
        doc_hash = edljson.edljson_document_hash(
            payload)
    except (TypeError, ValueError):
        doc_hash = "0" * 64
    if isinstance(data["share"], dict) \
            and data["share"].get("scope") == "edit" \
            and "document_sha256" not in data["share"]:
        data["share"] = dict(
            data["share"], document_sha256=doc_hash)
    data["document"] = {
        "schema": "edl-json", "version": 1,
        "document_sha256": doc_hash,
        "surfaces": [
            {"kind": "human",
             "document_sha256": doc_hash},
            {"kind": "agent",
             "document_sha256": doc_hash}]}
    if "document" in over:
        data["document"] = over["document"]
    try:
        data["rendered"] = edljson.edljson_compile(
            data["title"], data["document"],
            data["timeline"],
            **edljson._edljson_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    data = bundle()
    return ((data["title"], data["document"],
             data["timeline"]),
            edljson._edljson_kwargs(data))


def report_of(data):
    return edljson.edljson_report(
        edljson.edljson_plan(data))


def codes_of(data):
    return set(report_of(data)["by_code"])


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class EdljsonCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = edljson.edljson_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["assets"], 4)
        self.assertEqual(st["logged"], 2)
        self.assertEqual(st["best_lines"], 3)
        self.assertEqual(st["cutaways"], 3)
        self.assertEqual(st["highlights"], 2)
        self.assertEqual(st["highlight_results"], 4)
        self.assertEqual(st["selected"], 3)
        self.assertEqual(st["clips"], 4)
        self.assertEqual(st["overlays"], 2)
        self.assertEqual(st["aspect"], "9:16")
        self.assertEqual(st["quality"], "high")
        self.assertEqual(st["document_sha256"],
                         DOC_SHA)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(out["frames"], 288)
        self.assertTrue(st["ship_ready"])

    def test_document_hash_recomputes(self):
        data = bundle()
        payload = {
            "title": data["title"],
            "assets": data["assets"],
            "footage_log": data["footage_log"],
            "highlights": data["highlights"],
            "timeline": data["timeline"],
            "overlays": data["overlays"],
            "audio": data["audio"],
            "format": data["format"],
            "comments": data["comments"],
            "share": {"scope": "edit"}}
        self.assertEqual(
            edljson.edljson_document_hash(payload),
            DOC_SHA)

    def test_at_1_5s_state(self):
        args, kwargs = args_kwargs()
        at = edljson.edljson_at(*args, 1.5, **kwargs)
        self.assertEqual(at["sha256"], AT_SHA)
        self.assertEqual(at["frame"], 36)
        self.assertEqual(at["clip"], "open")
        self.assertEqual(at["asset"], "harbour")
        self.assertEqual(at["source_t_s"], 3.5)
        self.assertEqual(at["overlays"], ["title"])
        self.assertEqual(at["caption"],
                         "The harbour wakes")

    def test_at_later(self):
        args, kwargs = args_kwargs()
        at = edljson.edljson_at(*args, 11.0, **kwargs)
        self.assertEqual(at["clip"], "tide")
        self.assertEqual(at["overlays"], ["credit"])

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        self.assertEqual(
            edljson.edljson_at(*args, 1.5, **kwargs),
            edljson.edljson_at(*args, 1.5, **kwargs))
        self.assertEqual(
            edljson.edljson_compile(*args, **kwargs),
            edljson.edljson_compile(*args, **kwargs))

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        for t_s in (-1, 12, 99):
            with self.assertRaises(ValueError):
                edljson.edljson_at(*args, t_s, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            edljson.edljson_compile("", {}, [])
        with self.assertRaises(ValueError):
            edljson.edljson_compile("t", {}, "nope")
        with self.assertRaises(ValueError):
            edljson.edljson_compile(
                "t", bundle()["document"], timeline(),
                fps="fast")
        with self.assertRaises(ValueError):
            edljson.edljson_compile(
                "t", bundle()["document"], timeline(),
                fps=0)
        with self.assertRaises(ValueError):
            edljson.edljson_compile(
                "t", bundle()["document"], [])

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            edljson.edljson_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            edljson.edljson_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            edljson.edljson_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            edljson.edljson_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        csv = edljson.edljson_export_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv),
                         EXPORT_CSV_SHA)
        self.assertEqual(
            csv.splitlines()[1],
            "open,harbour,0.000,3.000,2.000,5.000")

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = edljson.edljson_png_bytes(*args,
                                        **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["edljson_ready"])
        self.assertTrue(report["edljson_verified"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"edljson-licence",
             "edljson-caption-coverage"})

    def test_warn_report(self):
        rows = assets() + [
            {"id": "spare", "kind": "video",
             "sha256": "f" * 64, "duration_s": 8.0}]
        report = report_of(bundle(assets=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["ok"])

    def test_bad_document_block(self):
        document = copy.deepcopy(bundle()["document"])
        document["schema"] = "other"
        self.assertIn(
            "edljson-bad-document",
            codes_of(bundle(document=document)))
        document = copy.deepcopy(bundle()["document"])
        document["document_sha256"] = "0" * 64
        self.assertIn(
            "edljson-bad-document",
            codes_of(bundle(document=document)))
        document = copy.deepcopy(bundle()["document"])
        document["surfaces"] = document["surfaces"][:1]
        self.assertIn(
            "edljson-bad-document",
            codes_of(bundle(document=document)))
        self.assertIn("edljson-bad-document",
                      codes_of(bundle(document=None)))

    def test_non_json_document_block(self):
        rows = assets()
        rows[0]["duration_s"] = float("inf")
        self.assertIn("edljson-bad-document",
                      codes_of(bundle(assets=rows)))

    def test_bad_and_duplicate_asset_block(self):
        rows = assets()
        rows[0]["kind"] = "hologram"
        self.assertIn("edljson-bad-asset",
                      codes_of(bundle(assets=rows)))
        rows = assets()
        rows[1]["id"] = "harbour"
        self.assertIn("edljson-bad-asset",
                      codes_of(bundle(assets=rows)))

    def test_bad_log_and_unlogged_used_block(self):
        rows = footage_log()
        rows[0]["best_lines"] = list(
            reversed(rows[0]["best_lines"]))
        self.assertIn("edljson-bad-log",
                      codes_of(bundle(
                          footage_log=rows)))
        rows = footage_log()[:1]
        self.assertIn("edljson-unlogged-used",
                      codes_of(bundle(
                          footage_log=rows)))

    def test_highlight_blocks(self):
        rows = copy.deepcopy(bundle()["highlights"])
        rows[0]["ask"] = ""
        self.assertIn("edljson-bad-highlight",
                      codes_of(bundle(highlights=rows)))
        rows = copy.deepcopy(bundle()["highlights"])
        rows[0]["results"] = list(
            reversed(rows[0]["results"]))
        self.assertIn("edljson-unsorted-results",
                      codes_of(bundle(highlights=rows)))
        rows = copy.deepcopy(bundle()["highlights"])
        rows[1]["results"][0]["selected"] = True
        rows[1]["results"][0]["t_s"] = 9.0
        self.assertIn("edljson-selected-unused",
                      codes_of(bundle(highlights=rows)))

    def test_bad_clip_and_source_range_block(self):
        rows = timeline()
        rows[0]["asset"] = "theme"
        self.assertIn("edljson-bad-clip",
                      codes_of(bundle(timeline=rows)))
        rows = timeline()
        rows[0]["source_out_s"] = 99.0
        self.assertIn("edljson-bad-source-range",
                      codes_of(bundle(timeline=rows)))

    def test_unaligned_tiling_duration_block(self):
        rows = timeline()
        rows[0]["end_s"] = 3.01
        rows[0]["source_out_s"] = 5.01
        rows[1]["start_s"] = 3.01
        rows[1]["source_in_s"] = 0.99
        self.assertIn("edljson-unaligned",
                      codes_of(bundle(timeline=rows)))
        rows = timeline()
        rows[1]["start_s"] = 3.5
        rows[1]["source_in_s"] = 1.5
        self.assertIn("edljson-tiling",
                      codes_of(bundle(timeline=rows)))
        self.assertIn(
            "edljson-bad-duration",
            codes_of(bundle(duration_s=13.0)))

    def test_overlay_and_z_clash_block(self):
        rows = copy.deepcopy(bundle()["overlays"])
        rows[0]["style"]["colour"] = ""
        self.assertIn("edljson-bad-overlay",
                      codes_of(bundle(overlays=rows)))
        rows = copy.deepcopy(bundle()["overlays"])
        rows[1]["start_s"] = 1.0
        rows[1]["end_s"] = 2.0
        self.assertIn("edljson-overlay-z-clash",
                      codes_of(bundle(overlays=rows)))

    def test_bad_audio_block(self):
        rows = copy.deepcopy(bundle()["audio"])
        rows[0]["gain"] = 2.0
        self.assertIn("edljson-bad-audio",
                      codes_of(bundle(audio=rows)))
        rows = copy.deepcopy(bundle()["audio"])
        rows[0]["asset"] = "harbour"
        self.assertIn("edljson-bad-audio",
                      codes_of(bundle(audio=rows)))

    def test_bad_format_block(self):
        fmt = copy.deepcopy(bundle()["format"])
        fmt["aspect"] = "21:9"
        self.assertIn("edljson-bad-format",
                      codes_of(bundle(format=fmt)))
        fmt = copy.deepcopy(bundle()["format"])
        fmt["width"] = 1000
        self.assertIn("edljson-bad-format",
                      codes_of(bundle(format=fmt)))
        fmt = copy.deepcopy(bundle()["format"])
        fmt["crop"]["x"] = 0.5
        self.assertIn("edljson-bad-format",
                      codes_of(bundle(format=fmt)))
        fmt = copy.deepcopy(bundle()["format"])
        fmt["pip"]["x"] = 0.9
        self.assertIn("edljson-bad-format",
                      codes_of(bundle(format=fmt)))
        self.assertIn("edljson-bad-format",
                      codes_of(bundle(format=None)))

    def test_bad_comment_and_share_block(self):
        rows = copy.deepcopy(bundle()["comments"])
        rows[0]["author"] = ""
        self.assertIn("edljson-bad-comment",
                      codes_of(bundle(comments=rows)))
        self.assertIn(
            "edljson-bad-share",
            codes_of(bundle(share={"scope": "owner"})))
        self.assertIn(
            "edljson-bad-share",
            codes_of(bundle(
                share={"scope": "edit",
                       "document_sha256": "0" * 64})))

    def test_export_and_verification_block(self):
        exports = [{"kind": "mov", "sha256": "e" * 64,
                    "quality": "high", "width": 1080,
                    "height": 1920}]
        codes = codes_of(bundle(exports=exports))
        self.assertIn("edljson-bad-export", codes)
        self.assertIn("edljson-missing-mp4", codes)
        self.assertIn("edljson-unverified", codes)
        self.assertIn(
            "edljson-unverified",
            codes_of(bundle(
                verification={"verified": True,
                              "frames": 1,
                              "sha256": "e" * 64})))

    def test_probe_mismatch_and_unknown_block(self):
        probes = [{"t_s": 1.5,
                   "expect_clip": "ring",
                   "expect_overlay": "title"}]
        self.assertIn("edljson-probe-mismatch",
                      codes_of(bundle(probes=probes)))
        probes = [{"t_s": 99.0,
                   "expect_clip": "open"}]
        self.assertIn("edljson-probe-unknown",
                      codes_of(bundle(probes=probes)))

    def test_big_and_outside_caption_block(self):
        captions = [{"start_s": 0.0, "end_s": 12.0,
                     "text": "x" * 43}]
        self.assertIn("edljson-big-caption",
                      codes_of(bundle(
                          captions=captions)))
        captions = [{"start_s": 11.0, "end_s": 13.0,
                     "text": "late"}]
        self.assertIn("edljson-caption-outside",
                      codes_of(bundle(
                          captions=captions)))

    def test_fast_caption_warns_alone(self):
        captions = copy.deepcopy(bundle()["captions"])
        captions[0]["text"] = "one two three four five"
        captions[0]["end_s"] = 1.0
        report = report_of(bundle(captions=captions))
        self.assertIn("edljson-fast-caption",
                      report["by_code"])

    def test_board_and_status_block(self):
        self.assertIn("edljson-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("edljson-status-unknown",
                      codes_of(bundle(status="weird")))
        self.assertIn("edljson-output-failed",
                      codes_of(bundle(status="failed")))

    def test_licence_and_invalid_block(self):
        self.assertIn("edljson-licence",
                      codes_of(bundle(licence="MIT")))
        self.assertIn("edljson-invalid-input",
                      codes_of(bundle(timeline="nope")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("edljson-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT", captions=[])
        data["accepted"] = [
            {"code": "edljson-licence",
             "reason": "declared for the test"}]
        report = report_of(data)
        self.assertEqual(report["errors"], 1)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        coverage = edljson.edljson_coverage()
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "document", "footage",
             "highlights", "timeline",
             "presentation", "ship"])

    def test_text_and_check(self):
        plan = edljson.edljson_plan(bundle())
        check = edljson.edljson_check(plan)
        self.assertTrue(check["ok"])
        text = edljson.edljson_text(plan)
        self.assertIn("edljson_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_handler_measure_and_declared(self):
        handler = edljson.HANDLERS["film.edljson"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["edljson_ready"])
        self.assertEqual(
            measured["rendered"]["sha256"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = edljson.HANDLERS["film.edljson"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/edljson_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 330)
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
            report_sha(demo["edljson_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["edljson_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["edljson_failure"]),
            BAD_SHA)


class EdljsonRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.edljson", edljson.HANDLERS)
        self.assertIn("film.edljson", edljson.INFO)
        self.assertEqual(len(core.HANDLERS), 407)
        plan_dict = core.plan(
            "قائمة قرارات تحرير JSON مستند بصمة "
            "سجل لقطات edljson OpenVideo")
        ids = [s["id"] for s in plan_dict["steps"]]
        self.assertIn("film.edljson", ids)


class EdljsonExtraTests(unittest.TestCase):
    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = edljson.edljson_compile(*args, **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = timeline()
        snapshot = copy.deepcopy(rows)
        data = bundle()
        edljson.edljson_compile(
            "edljson-demo", data["document"], rows,
            **edljson._edljson_kwargs(data))
        self.assertEqual(rows, snapshot)

    def test_probe_states(self):
        args, kwargs = args_kwargs()
        out = edljson.edljson_compile(*args, **kwargs)
        self.assertTrue(all(r["passed"]
                            for r in out["probes"]))

    def test_duration_derived_from_clips(self):
        args, kwargs = args_kwargs()
        kwargs["duration_s"] = None
        out = edljson.edljson_compile(*args, **kwargs)
        self.assertEqual(out["duration_s"], 12.0)
        self.assertTrue(out["stats"]["ship_ready"])


if __name__ == "__main__":
    unittest.main()
