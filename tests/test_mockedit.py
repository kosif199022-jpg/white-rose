"""اختبارات بوابة film.mockedit (جلسة تحرير بالوكيل).

مقطع إثبات القلم الحي نفسه (mockedit-demo: مأخذ
Harbour take محلي بلا مساس، 40 كلمة مفرّغة
موقّتة، 5 مقترحات قص على حدود الكلمات منها 4
معتمدة مطبّقة مجموعها 4 ثوانٍ وواحدة مرفوضة،
سجل 6 مكالمات MCP منها مدمّرتان قابلتان
للتراجع، 3 مقاطع محفوظة تبلط خرج 16 ثانية من
مصدر 20 (ضغط 0.8، 480 إطارًا عند 30)، 3 مفاتيح
تأطير متكلم بقص 9:16، قطع تعليقات بأسلوب Amiri
من الكلمات تغطية 96.875%، جهارة -14.2 ضد هدف
-14، مجسّات 2/2)؛ حقائق الإثبات معاد إنتاجها:
عند ثانية واحدة إطار 30 ومقطع keep-1 وزمن مصدر
1.5 وكلمة wakes وقص مستوفى x=609.333333، جاهز
للشحن. التجميع 122915fd… والجيدة d1e42f9d…
والسيئة 8b5b0522… (رخصة MIT وتعليقات فارغة،
خطآن) والتحذيرية c9a25221… (مصدر بلا وسم)
وat ‏1s ‏2ea0f921… وSVG ‏5f82a255… والفصول
3890e501… والبيان f88408fe… وتصدير JSON
‏d98aa549… وCSV ‏f0dfc29b… وتقرير القلم
7b0948af… وdemo القلم 4187cede… كلها مطابقة
للقلم. ورقة القلم المنشورة 4eef8e26….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, mockedit

GOOD_SHA = ("d1e42f9d187d004bb63405c71cbfb09cd9617ad"
            "58e37f5dfd9bb393194d70e07")
BAD_SHA = ("8b5b05227a5fddcdf739b8b070cc6328642679b"
           "1f35142e6694f656130b92593")
WARN_SHA = ("c9a252217bee8c422c2d36de449668e603f50b3"
            "aa884d15f3cfcc0b95cca3472")
COMPILE_SHA = ("122915fdf9d84c2dd6ca6ef095b085a3199e"
               "4622a405913be337261d1b8f2add")
AT_SHA = ("2ea0f92128674ee966aa84e1af0c2c6a1fb3ed3b"
          "90887280df9ad72f835d0d7a")
SVG_SHA = ("5f82a25521a998da31eb63f6cbd818e1c681fbe1"
           "7bdf74f73bd0e3e8350c4d64")
CHAPTERS_SHA = ("3890e5018c05f5344fe8feb18808781dda1"
                "58f44e97e4e9604e97248c9f5e0cc")
MANIFEST_SHA = ("f88408febffb6402092b7a1d83e5cc0abbc"
                "5f5165fcf00e3a2f29a3061b160b9")
EXPORT_JSON_SHA = ("d98aa5492dadb39c3fc9f79003b41669"
                   "41f8ccf331fcd9afbc873a7cdd6189ac")
EXPORT_CSV_SHA = ("f0dfc29b5c0c6035628739d84f9a9a484e"
                  "701678bfd54a2f083e64e62b8a587a")
PNG_SHA = ("22b977c02ff25c03cb53d5bdca161d8c22ccf99"
           "5d0860874c3ae652126f28e33")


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
    data = {"board": {"name": "mockedit-demo"},
            "licence": "contract-only",
            "title": "mockedit-demo",
            "source": source(), "words": words(),
            "duration_s": 20.0, "fps": 30,
            "boundary_tolerance_s": 0.05,
            "cuts": [
                {"id": "c1", "label": "head silence",
                 "kind": "silence", "start_s": 0,
                 "end_s": 0.5, "status": "approved",
                 "applied": True},
                {"id": "c2", "label": "pause",
                 "kind": "silence", "start_s": 6.5,
                 "end_s": 8.0, "status": "approved",
                 "applied": True},
                {"id": "c3", "label": "filler",
                 "kind": "filler", "start_s": 14.0,
                 "end_s": 15.5, "status": "approved",
                 "applied": True},
                {"id": "c4", "label": "tail silence",
                 "kind": "silence", "start_s": 19.5,
                 "end_s": 20.0, "status": "approved",
                 "applied": True},
                {"id": "c5", "label": "keep the laugh",
                 "kind": "other", "start_s": 8.0,
                 "end_s": 8.4, "status": "rejected",
                 "applied": False}],
            "tool_calls": [
                {"seq": 1, "tool": "transcribe",
                 "label": "Whisper words",
                 "args_hash": "a1", "result": "ok",
                 "destructive": False,
                 "undoable": True},
                {"seq": 2, "tool": "propose_cuts",
                 "label": "word-boundary proposals",
                 "args_hash": "a2", "result": "ok",
                 "destructive": False,
                 "undoable": True},
                {"seq": 3, "tool": "apply_cuts",
                 "label": "approved cuts only",
                 "args_hash": "a3", "result": "ok",
                 "destructive": True,
                 "undoable": True},
                {"seq": 4, "tool": "frame_speaker",
                 "label": "vertical keyframes",
                 "args_hash": "a4", "result": "ok",
                 "destructive": False,
                 "undoable": True},
                {"seq": 5, "tool": "caption_words",
                 "label": "styled word captions",
                 "args_hash": "a5", "result": "ok",
                 "destructive": False,
                 "undoable": True},
                {"seq": 6, "tool": "export_mp4",
                 "label": "loudness + export",
                 "args_hash": "a6", "result": "ok",
                 "destructive": True,
                 "undoable": True}],
            "framing": {
                "keyframes": [
                    {"t_s": 0.0, "speaker": "host",
                     "crop": {"x": 600, "y": 0,
                              "w": 608, "h": 1080}},
                    {"t_s": 6.0, "speaker": "host",
                     "crop": {"x": 656, "y": 0,
                              "w": 608, "h": 1080}},
                    {"t_s": 12.0, "speaker": "host",
                     "crop": {"x": 712, "y": 0,
                              "w": 608, "h": 1080}}],
                "target_w": 1080, "target_h": 1920},
            "caption_style": {
                "font": "Amiri", "size_px": 64,
                "colour": "#ffffff",
                "position": "bottom",
                "max_words": 4, "max_chars": 32},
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
                {"t_s": 1.0, "expect_segment": "keep-1",
                 "expect_word": "wakes"},
                {"t_s": 7.0, "expect_segment": "keep-2",
                 "expect_word": "the"}],
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = mockedit.mockedit_compile(
            data["title"], data["source"],
            data["words"],
            **mockedit._mockedit_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    data = bundle()
    return ((data["title"], data["source"],
             data["words"]),
            mockedit._mockedit_kwargs(data))


def report_of(data):
    return mockedit.mockedit_report(
        mockedit.mockedit_plan(data))


def codes_of(data):
    return {f["code"] for f in mockedit.mockedit_check(
        mockedit.mockedit_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class MockeditCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = mockedit.mockedit_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["words"], 40)
        self.assertEqual(st["kept_words"], 40)
        self.assertEqual(st["proposals"], 5)
        self.assertEqual(st["applied_cuts"], 4)
        self.assertEqual(st["rejected_cuts"], 1)
        self.assertEqual(st["removed_s"], 4.0)
        self.assertEqual(st["tool_calls"], 6)
        self.assertEqual(st["destructive_calls"], 2)
        self.assertEqual(st["segments"], 3)
        self.assertEqual(st["keyframes"], 3)
        self.assertEqual(out["output_duration_s"], 16.0)
        self.assertEqual(st["compression"], 0.8)
        self.assertEqual(out["frames"], 480)
        self.assertTrue(st["ship_ready"])

    def test_caption_chunks_built(self):
        args, kwargs = args_kwargs()
        out = mockedit.mockedit_compile(*args, **kwargs)
        self.assertEqual(out["stats"]["caption_chunks"], 10)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.96875)

    def test_at_1s_state(self):
        args, kwargs = args_kwargs()
        at = mockedit.mockedit_at(*args, 1.0, **kwargs)
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["frame"], 30)
        self.assertEqual(at["segment"], "keep-1")
        self.assertEqual(at["source_t_s"], 1.5)
        self.assertEqual(at["word"], "wakes")
        self.assertEqual(at["crop"]["x"], 609.333333)
        self.assertEqual(at["applied_cuts"], 4)
        self.assertEqual(at["tool_calls"], 6)

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        self.assertEqual(
            mockedit.mockedit_at(*args, 1.0, **kwargs),
            mockedit.mockedit_at(*args, 1.0, **kwargs))

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            mockedit.mockedit_at(*args, 16.0, **kwargs)
        with self.assertRaises(ValueError):
            mockedit.mockedit_at(*args, -1.0, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            mockedit.mockedit_compile("", source(), words())
        with self.assertRaises(ValueError):
            mockedit.mockedit_compile("x", "no", words())
        with self.assertRaises(ValueError):
            mockedit.mockedit_compile("x", source(), "no")
        with self.assertRaises(ValueError):
            mockedit.mockedit_compile(
                "x", source(), words(), fps="fast")

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            mockedit.mockedit_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            mockedit.mockedit_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            mockedit.mockedit_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            mockedit.mockedit_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        csv = mockedit.mockedit_export_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv), EXPORT_CSV_SHA)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = mockedit.mockedit_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["mockedit_ready"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"mockedit-licence",
             "mockedit-caption-coverage"})

    def test_warn_report(self):
        src = source()
        src["label"] = ""
        report = report_of(bundle(source=src))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["ok"])

    def test_duplicate_block(self):
        data = bundle()
        data["cuts"][1]["id"] = "c1"
        self.assertIn("mockedit-duplicate-id",
                      codes_of(bundle(
                          cuts=data["cuts"])))

    def test_cloud_source_block(self):
        src = source()
        src["cloud"] = True
        self.assertIn("mockedit-source",
                      codes_of(bundle(source=src)))

    def test_touched_source_block(self):
        src = source()
        src["untouched"] = False
        self.assertIn("mockedit-source",
                      codes_of(bundle(source=src)))

    def test_bad_words_block(self):
        rows = words()
        rows[1]["start_s"] = rows[0]["start_s"]
        self.assertIn("mockedit-transcript",
                      codes_of(bundle(words=rows)))

    def test_low_confidence_warns(self):
        rows = words()
        rows[0]["confidence"] = 0.2
        self.assertIn("mockedit-low-confidence",
                      codes_of(bundle(words=rows)))

    def test_off_boundary_cut_block(self):
        data = bundle()
        data["cuts"][1]["start_s"] = 6.2
        self.assertIn("mockedit-cuts",
                      codes_of(bundle(
                          cuts=data["cuts"])))

    def test_unapproved_applied_block(self):
        data = bundle()
        data["cuts"][4]["applied"] = True
        self.assertIn("mockedit-cuts",
                      codes_of(bundle(
                          cuts=data["cuts"])))

    def test_pending_cut_warns(self):
        data = bundle()
        data["cuts"][4]["status"] = "pending"
        self.assertIn("mockedit-pending-cuts",
                      codes_of(bundle(
                          cuts=data["cuts"])))

    def test_destructive_not_undoable_block(self):
        data = bundle()
        data["tool_calls"][2]["undoable"] = False
        self.assertIn("mockedit-session",
                      codes_of(bundle(
                          tool_calls=data["tool_calls"])))

    def test_unordered_calls_block(self):
        data = bundle()
        data["tool_calls"][1]["seq"] = 1
        self.assertIn("mockedit-session",
                      codes_of(bundle(
                          tool_calls=data["tool_calls"])))

    def test_missing_args_hash_block(self):
        data = bundle()
        data["tool_calls"][0]["args_hash"] = ""
        self.assertIn("mockedit-session",
                      codes_of(bundle(
                          tool_calls=data["tool_calls"])))

    def test_failed_call_warns(self):
        data = bundle()
        data["tool_calls"][0]["result"] = "failed"
        self.assertIn("mockedit-failed-call",
                      codes_of(bundle(
                          tool_calls=data["tool_calls"])))

    def test_bad_framing_block(self):
        data = bundle()
        data["framing"]["keyframes"][0]["crop"]["x"] = 1800
        self.assertIn("mockedit-framing",
                      codes_of(bundle(
                          framing=data["framing"])))

    def test_crop_jump_warns(self):
        data = bundle()
        for key in data["framing"]["keyframes"][1:]:
            key["crop"]["x"] = 1200
        self.assertIn("mockedit-crop-jump",
                      codes_of(bundle(
                          framing=data["framing"])))

    def test_bad_style_block(self):
        data = bundle()
        data["caption_style"]["font"] = ""
        self.assertIn("mockedit-caption-chunk",
                      codes_of(bundle(
                          caption_style=data[
                              "caption_style"])))

    def test_big_chunk_block(self):
        caps = [{"start_s": 0, "end_s": 16,
                 "text": " ".join(["word"] * 40)}]
        self.assertIn("mockedit-caption-chunk",
                      codes_of(bundle(captions=caps)))

    def test_loudness_block_and_drift(self):
        data = bundle()
        data["loudness"]["measured_lufs"] = -20
        self.assertIn("mockedit-loudness",
                      codes_of(bundle(
                          loudness=data["loudness"])))
        data = bundle()
        data["loudness"]["measured_lufs"] = -15.5
        codes = codes_of(bundle(loudness=data["loudness"]))
        self.assertTrue(
            "mockedit-loudness" in codes
            or "mockedit-loudness-drift" in codes)

    def test_export_fps_mismatch_block(self):
        data = bundle()
        data["exports"][0]["fps"] = 24
        self.assertIn("mockedit-exports",
                      codes_of(bundle(
                          exports=data["exports"])))

    def test_missing_mp4_block(self):
        data = bundle()
        self.assertIn("mockedit-exports",
                      codes_of(bundle(
                          exports=data["exports"][1:])))

    def test_probe_mismatch_and_unknown_block(self):
        probes = [{"t_s": 1.0,
                   "expect_segment": "keep-3",
                   "expect_word": "nope"},
                  {"t_s": 99.0,
                   "expect_segment": "keep-1",
                   "expect_word": "x"}]
        codes = codes_of(bundle(probes=probes))
        self.assertIn("mockedit-probe-mismatch", codes)
        self.assertIn("mockedit-unknown-probe", codes)

    def test_format_and_empty_block(self):
        self.assertIn("mockedit-format",
                      codes_of(bundle(fps=13)))
        self.assertIn("mockedit-empty",
                      codes_of(bundle(words=[])))

    def test_timeline_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 30,
                 "text": " ".join(["word"] * 200)}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("mockedit-timeline-outside", codes)
        self.assertIn("mockedit-fast-caption", codes)

    def test_board_and_status_block(self):
        self.assertIn("mockedit-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("mockedit-status-unknown",
                      codes_of(bundle(status="weird")))
        self.assertIn("mockedit-output-failed",
                      codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        self.assertIn("mockedit-invalid-input",
                      codes_of(bundle(source="no")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="other")
        self.assertIn("mockedit-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        src = source()
        src["label"] = ""
        data = bundle(source=src, accepted=[
            {"code": "mockedit-unlabelled",
             "reason": "take label in credits"}])
        report = report_of(data)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = mockedit.mockedit_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "source", "session", "cuts",
             "framing", "captions", "totals"])

    def test_text_and_check(self):
        plan = mockedit.mockedit_plan(bundle())
        self.assertTrue(mockedit.mockedit_check(plan)["ok"])
        self.assertIn("SHIPS", mockedit.mockedit_text(plan))

    def test_handler_measure_and_declared(self):
        handler = mockedit.HANDLERS["film.mockedit"]
        data = bundle()
        del data["rendered"]
        measured = handler(data)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["mockedit_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = mockedit.HANDLERS["film.mockedit"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/mockedit_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 302)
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
            report_sha(demo["mockedit_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["mockedit_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["mockedit_failure"]), BAD_SHA)


class MockeditRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.mockedit", mockedit.HANDLERS)
        self.assertIn("film.mockedit", mockedit.INFO)
        if "film.mockedit" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 377)
            plan_dict = core.plan(
                "جلسة تحرير وكيل مكالمات أدوات قص "
                "حدود كلمات اعتماد مستخدم تأطير "
                "متكلم mockedit mockingbird")
            ids = [s["id"] for s in plan_dict["steps"]]
            self.assertIn("film.mockedit", ids)


class MockeditExtraTests(unittest.TestCase):
    def test_no_captions_built_from_words(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = None
        out = mockedit.mockedit_compile(*args, **kwargs)
        self.assertGreater(out["stats"]["caption_chunks"], 0)

    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = mockedit.mockedit_compile(*args, **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = words()
        snapshot = copy.deepcopy(rows)
        mockedit.mockedit_compile(
            "mockedit-demo", source(), rows,
            **mockedit._mockedit_kwargs(bundle()))
        self.assertEqual(rows, snapshot)

    def test_probe_words(self):
        args, kwargs = args_kwargs()
        out = mockedit.mockedit_compile(*args, **kwargs)
        self.assertTrue(all(r["passed"]
                            for r in out["probes"]))

    def test_unlabelled_call_warns(self):
        data = bundle()
        data["tool_calls"][0]["label"] = ""
        self.assertIn("mockedit-unlabelled",
                      codes_of(bundle(
                          tool_calls=data["tool_calls"])))

    def test_rejected_cut_never_applies(self):
        args, kwargs = args_kwargs()
        out = mockedit.mockedit_compile(*args, **kwargs)
        self.assertEqual(out["stats"]["pending_cuts"], 0)
        self.assertEqual(
            [r["id"] for r in out["segments"]],
            ["keep-1", "keep-2", "keep-3"])


if __name__ == "__main__":
    unittest.main()
