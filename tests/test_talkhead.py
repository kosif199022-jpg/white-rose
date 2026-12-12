"""اختبارات بوابة film.talkhead (ريل الرأس المتكلم).

مقطع إثبات القلم الحي نفسه (talkhead-demo: مأخذ
Harbour take محلي بلا مساس، 40 كلمة مفرّغة
موقّتة، 4 إزالات صمت/حشو مجموعها 4 ثوانٍ،
3 مقاطع محفوظة تبلط خرج 16 ثانية من مصدر 20
(ضغط 0.8، 480 إطارًا عند 30)، قص وجه 9:16،
قطع تعليقات من الكلمات تغطية 96.875%، جهارة
-14.2 ضد هدف -14، مجسّات 2/2)؛ حقائق الإثبات
معاد إنتاجها: عند ثانية واحدة إطار 30 ومقطع
k1 وزمن مصدر 1.5 وكلمة wakes، جاهز للشحن.
التجميع 0b1dc795… والجيدة 3624b862… والسيئة
46cac727… (رخصة Apache-2.0 وتعليقات فارغة،
خطآن) والتحذيرية ebfab8a1… (مصدر بلا وسم)
وat ‏1s ‏b4426e50… وSVG ‏5c9c8492… والفصول
ff00c58e… والبيان aceec26e… وتصدير JSON
‏d298fe57… وCSV ‏b145e1be… وتقرير القلم
765c9570… وdemo القلم bf67a138… كلها مطابقة
للقلم. ورقة القلم المنشورة 330dd799….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, talkhead

GOOD_SHA = ("f01c56990278bba48860867a2f9d0f1560f6c09"
            "b2f11dc050371013d005579f7")
BAD_SHA = ("358ee62a3d67de45b1ffdd1a712dba5ea05a5c88"
           "e22a07e96166d5e9c484b664")
WARN_SHA = ("cd253c6cdbd2e87623aaf6e4df6a46e3db5a266"
            "d04ba8b32100d192389dad0b8")
COMPILE_SHA = ("0b1dc795744ecd51024bb06b4e7b639f0018c"
               "11eb714ba49fb7764c720eda663")
AT_SHA = ("88dd24d9c21c4d003459b8b2cfabc07becd28337"
          "a0f93f2483ce4e69f43697dd")
SVG_SHA = ("5c9c8492220882f04f1ff0bbd058a0995d93fcb4"
           "52e4f0e217c148e6ed6c28ff")
CHAPTERS_SHA = ("ff00c58ed81a6de40b27ab40b95f3d1fb12d"
                "5eef90d471f64bce3ef8d295d0e9")
MANIFEST_SHA = ("aceec26ee3cde5a6d4ce01ebb04b431491fcd"
                "7f9e676af3ff103c98c383c5571")
EXPORT_JSON_SHA = ("d298fe5727b1a215cda534b94a739ed879"
                   "d71ba3de3484c64f4cad77c031c3b5")
EXPORT_CSV_SHA = ("b145e1be2e21ddf12facf585ad9bd72cc53"
                  "92d028585cfa45d4b57e046b36714")
PNG_SHA = ("f0fe83d58ff14ee95e10ab93909128909c914838"
           "e05fec57bae9d9391968f526")


def source():
    return {"id": "take1", "label": "Harbour take",
            "hash": "abc123", "width": 1920,
            "height": 1080, "local_only": True,
            "cloud": False, "uploading": False,
            "untouched": True}


def words():
    text = ("the harbour wakes before dawn and "
            "the boats head home over calm water "
            "while gulls circle above the quiet "
            "pier and nets dry in early light "
            "today we sail").split()
    out = []
    for start, end in ((0.5, 6.5), (8.0, 14.0),
                       (15.5, 19.5)):
        t = start
        while t + 0.35 <= end + 1e-9:
            out.append({
                "text": text[len(out) % len(text)],
                "start_s": round(t, 2),
                "end_s": round(t + 0.35, 2),
                "confidence": 0.95})
            t += 0.4
    return out


def bundle(**over):
    data = {"board": {"name": "talkhead-demo"},
            "licence": "contract-only",
            "title": "talkhead-demo",
            "source": source(), "words": words(),
            "duration_s": 20.0, "fps": 30,
            "removals": [
                {"id": "r1", "label": "head silence",
                 "kind": "silence", "start_s": 0,
                 "end_s": 0.5},
                {"id": "r2", "label": "pause",
                 "kind": "silence", "start_s": 6.5,
                 "end_s": 8.0},
                {"id": "r3", "label": "filler",
                 "kind": "filler", "start_s": 14.0,
                 "end_s": 15.5},
                {"id": "r4", "label": "tail silence",
                 "kind": "silence", "start_s": 19.5,
                 "end_s": 20.0}],
            "segments": [
                {"id": "k1", "label": "open",
                 "start_s": 0.5, "end_s": 6.5},
                {"id": "k2", "label": "middle",
                 "start_s": 8.0, "end_s": 14.0},
                {"id": "k3", "label": "close",
                 "start_s": 15.5, "end_s": 19.5}],
            "reframe": {
                "crop": {"x": 656, "y": 0, "w": 608,
                         "h": 1080},
                "face": {"x": 800, "y": 180,
                         "w": 320, "h": 400},
                "safe_margin_px": 40,
                "target_w": 1080, "target_h": 1920},
            "captions": None,
            "loudness": {"target_lufs": -14,
                         "measured_lufs": -14.2,
                         "tolerance_lu": 1.0,
                         "true_peak_dbtp": -1.5},
            "exports": [
                {"id": "e1", "label": "Reel",
                 "kind": "mp4", "fps": 30,
                 "frames": 480, "width": 1080,
                 "height": 1920},
                {"id": "e2", "label": "Subs",
                 "kind": "srt", "fps": 30,
                 "frames": 0}],
            "probes": [
                {"t_s": 1.0, "expect_segment": "k1",
                 "expect_word": "wakes"},
                {"t_s": 7.0, "expect_segment": "k2",
                 "expect_word": "the"}],
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = talkhead.talkhead_compile(
            data["title"], data["source"],
            data["words"],
            **talkhead._talkhead_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    data = bundle()
    return ((data["title"], data["source"],
             data["words"]),
            talkhead._talkhead_kwargs(data))


def report_of(data):
    return talkhead.talkhead_report(
        talkhead.talkhead_plan(data))


def codes_of(data):
    return {f["code"] for f in talkhead.talkhead_check(
        talkhead.talkhead_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class TalkheadCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = talkhead.talkhead_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["words"], 40)
        self.assertEqual(st["kept_words"], 40)
        self.assertEqual(st["removals"], 4)
        self.assertEqual(st["removed_s"], 4.0)
        self.assertEqual(st["segments"], 3)
        self.assertEqual(out["output_duration_s"], 16.0)
        self.assertEqual(st["compression"], 0.8)
        self.assertEqual(out["frames"], 480)
        self.assertTrue(st["ship_ready"])

    def test_caption_chunks_built(self):
        args, kwargs = args_kwargs()
        out = talkhead.talkhead_compile(*args, **kwargs)
        self.assertEqual(out["stats"]["caption_chunks"], 10)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.96875)

    def test_at_1s_state(self):
        args, kwargs = args_kwargs()
        at = talkhead.talkhead_at(*args, 1.0, **kwargs)
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["frame"], 30)
        self.assertEqual(at["segment"], "k1")
        self.assertEqual(at["source_t_s"], 1.5)
        self.assertEqual(at["word"], "wakes")

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        self.assertEqual(
            talkhead.talkhead_at(*args, 1.0, **kwargs),
            talkhead.talkhead_at(*args, 1.0, **kwargs))

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            talkhead.talkhead_at(*args, 16.0, **kwargs)
        with self.assertRaises(ValueError):
            talkhead.talkhead_at(*args, -1.0, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            talkhead.talkhead_compile("", source(), words())
        with self.assertRaises(ValueError):
            talkhead.talkhead_compile("x", "no", words())
        with self.assertRaises(ValueError):
            talkhead.talkhead_compile("x", source(), "no")
        with self.assertRaises(ValueError):
            talkhead.talkhead_compile(
                "x", source(), words(), fps="fast")

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            talkhead.talkhead_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            talkhead.talkhead_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            talkhead.talkhead_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            talkhead.talkhead_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        csv = talkhead.talkhead_export_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv), EXPORT_CSV_SHA)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = talkhead.talkhead_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["talkhead_ready"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)

    def test_bad_report(self):
        report = report_of(bundle(licence="Apache-2.0",
                                  captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"talkhead-licence",
             "talkhead-caption-coverage"})

    def test_warn_report(self):
        src = source()
        src["label"] = ""
        report = report_of(bundle(source=src))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["ok"])

    def test_duplicate_block(self):
        data = bundle()
        data["segments"][1]["id"] = "k1"
        self.assertIn("talkhead-duplicate-id",
                      codes_of(bundle(
                          segments=data["segments"])))

    def test_cloud_source_block(self):
        src = source()
        src["cloud"] = True
        self.assertIn("talkhead-source",
                      codes_of(bundle(source=src)))

    def test_touched_source_block(self):
        src = source()
        src["untouched"] = False
        self.assertIn("talkhead-source",
                      codes_of(bundle(source=src)))

    def test_bad_words_block(self):
        rows = words()
        rows[1]["start_s"] = rows[0]["start_s"]
        self.assertIn("talkhead-transcript",
                      codes_of(bundle(words=rows)))

    def test_low_confidence_warns(self):
        rows = words()
        rows[0]["confidence"] = 0.2
        self.assertIn("talkhead-low-confidence",
                      codes_of(bundle(words=rows)))

    def test_removal_speech_block(self):
        data = bundle()
        data["removals"][1]["start_s"] = 6.0
        self.assertIn("talkhead-cuts",
                      codes_of(bundle(
                          removals=data["removals"])))

    def test_bad_reframe_block(self):
        data = bundle()
        data["reframe"]["crop"]["x"] = 1800
        self.assertIn("talkhead-reframe",
                      codes_of(bundle(
                          reframe=data["reframe"])))

    def test_tight_margin_warns(self):
        data = bundle()
        data["reframe"]["face"]["x"] = 660
        self.assertIn("talkhead-tight-margin",
                      codes_of(bundle(
                          reframe=data["reframe"])))

    def test_big_chunk_block(self):
        caps = [{"start_s": 0, "end_s": 16,
                 "text": " ".join(["word"] * 40)}]
        self.assertIn("talkhead-caption-chunk",
                      codes_of(bundle(captions=caps)))

    def test_loudness_block_and_drift(self):
        data = bundle()
        data["loudness"]["measured_lufs"] = -20
        self.assertIn("talkhead-loudness",
                      codes_of(bundle(
                          loudness=data["loudness"])))
        data = bundle()
        data["loudness"]["measured_lufs"] = -15.5
        codes = codes_of(bundle(loudness=data["loudness"]))
        self.assertTrue(
            "talkhead-loudness" in codes
            or "talkhead-loudness-drift" in codes)

    def test_export_fps_mismatch_block(self):
        data = bundle()
        data["exports"][0]["fps"] = 24
        self.assertIn("talkhead-exports",
                      codes_of(bundle(
                          exports=data["exports"])))

    def test_missing_mp4_block(self):
        data = bundle()
        self.assertIn("talkhead-exports",
                      codes_of(bundle(
                          exports=data["exports"][1:])))

    def test_probe_mismatch_and_unknown_block(self):
        probes = [{"t_s": 1.0, "expect_segment": "k3",
                   "expect_word": "nope"},
                  {"t_s": 99.0, "expect_segment": "k1",
                   "expect_word": "x"}]
        codes = codes_of(bundle(probes=probes))
        self.assertIn("talkhead-probe-mismatch", codes)
        self.assertIn("talkhead-unknown-probe", codes)

    def test_format_and_empty_block(self):
        self.assertIn("talkhead-format",
                      codes_of(bundle(fps=13)))
        self.assertIn("talkhead-empty",
                      codes_of(bundle(words=[])))

    def test_timeline_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 30,
                 "text": " ".join(["word"] * 200)}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("talkhead-timeline-outside", codes)
        self.assertIn("talkhead-fast-caption", codes)

    def test_board_and_status_block(self):
        self.assertIn("talkhead-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("talkhead-status-unknown",
                      codes_of(bundle(status="weird")))
        self.assertIn("talkhead-output-failed",
                      codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        self.assertIn("talkhead-invalid-input",
                      codes_of(bundle(source="no")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="other")
        self.assertIn("talkhead-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        src = source()
        src["label"] = ""
        data = bundle(source=src, accepted=[
            {"code": "talkhead-unlabelled",
             "reason": "take label in credits"}])
        report = report_of(data)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = talkhead.talkhead_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "source", "transcript", "cuts",
             "reframe", "captions", "totals"])

    def test_text_and_check(self):
        plan = talkhead.talkhead_plan(bundle())
        self.assertTrue(talkhead.talkhead_check(plan)["ok"])
        self.assertIn("SHIPS", talkhead.talkhead_text(plan))

    def test_handler_measure_and_declared(self):
        handler = talkhead.HANDLERS["film.talkhead"]
        data = bundle()
        del data["rendered"]
        measured = handler(data)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["talkhead_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = talkhead.HANDLERS["film.talkhead"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/talkhead_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 301)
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
            report_sha(demo["talkhead_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["talkhead_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["talkhead_failure"]), BAD_SHA)


class TalkheadRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.talkhead", talkhead.HANDLERS)
        self.assertIn("film.talkhead", talkhead.INFO)
        if "film.talkhead" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 329)
            plan_dict = core.plan(
                "رأس متكلم محلي ريل مصدر بلا مساس "
                "كلمات إزالة صمت مقاطع قص وجه جهارة "
                "talkhead aigent")
            ids = [s["id"] for s in plan_dict["steps"]]
            self.assertIn("film.talkhead", ids)


class TalkheadExtraTests(unittest.TestCase):
    def test_no_captions_built_from_words(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = None
        out = talkhead.talkhead_compile(*args, **kwargs)
        self.assertGreater(out["stats"]["caption_chunks"], 0)

    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = talkhead.talkhead_compile(*args, **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = words()
        snapshot = copy.deepcopy(rows)
        talkhead.talkhead_compile(
            "talkhead-demo", source(), rows,
            **talkhead._talkhead_kwargs(bundle()))
        self.assertEqual(rows, snapshot)

    def test_probe_words(self):
        args, kwargs = args_kwargs()
        out = talkhead.talkhead_compile(*args, **kwargs)
        self.assertTrue(all(r["passed"]
                            for r in out["probes"]))

    def test_unlabelled_segment_warns(self):
        data = bundle()
        data["segments"][0]["label"] = ""
        self.assertIn("talkhead-unlabelled",
                      codes_of(bundle(
                          segments=data["segments"])))

    def test_heavy_compression_warns(self):
        data = bundle()
        segs = [{"id": "k1", "label": "open",
                 "start_s": 0.5, "end_s": 2.5}]
        codes = codes_of(bundle(segments=segs))
        self.assertIn("talkhead-heavy-compression", codes)


if __name__ == "__main__":
    unittest.main()
