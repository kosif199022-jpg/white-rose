"""اختبارات بوابة film.truedoc (وثائقي المصادر الأولية).

مقطع إثبات القلم الحي نفسه (truedoc-demo: سؤال
Why did the harbour bell ring? و3 مصادر أولها
primary وثانيها archive بحقوق إعادة استخدام،
تفصيلة letter من 3 إلى 6 ثوانٍ في صندوق
[0.1,0.2,0.5,0.3]، 5 ضربات تبلط 12 ثانية،
3 ادعاءات موثقة كلها، مراجعة 288 إطارًا
1080x1920 و4 إشارات، تعليقات تغطية 100%،
مجسّات 2/2)؛ حقائق الإثبات معاد إنتاجها: عند
4.5 ثانية إطار 108 وضربة look بدور detail
ومصدر letter والتفصيلة نشطة وتعليق Read the
margin note، جاهز للشحن. التجميع 83c12e2b…
والجيدة f58ccdce… والسيئة e30c0185… (رخصة MIT
وتعليقات فارغة مع caption_cues=0، خطآن)
والتحذيرية 470693dd… (مصدر letter بلا وسم)
وat ‏4.5s ‏196bc4bf… وSVG ‏55f3bd1b… والفصول
f713a7df… والبيان 75815c23… وتصدير JSON
‏fc57a138… وCSV ‏6a3ec44a… كلها مطابقة لملفات
إثبات القلم المنشورة. ورقة PNG هنا d96deefc…
بينما ورقة القلم المنشورة e175978e… — اختلاف
بيئة تصيير الخط كما في htmltl، موثّق بصدق ولا
يُدّعى تطابقها.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, truedoc

GOOD_SHA = ("f58ccdce3ffec37c5ee11306563c21b6ba6c"
            "485206d91c696fee7fd74df6c15c")
BAD_SHA = ("e30c01853d73f9a2aa01d23fb7fa8ed366c0c"
           "4a4b572f84104f2c03701ddcb82")
WARN_SHA = ("470693dd52b0f05073e1852ea68195a9fd11c"
            "cc111c4d1b73572ca5cfd3d34e1")
COMPILE_SHA = ("83c12e2bce29344146566a423004e3a1f0"
               "37f82722e27a850f835a6d8a1e78dd")
AT_SHA = ("196bc4bf0878158023165b9bc8cbfe43287050"
          "26485c1a604d35508a425bc382")
SVG_SHA = ("55f3bd1bb87911dd4501bbe0b8c51db4ab1c8a"
           "6b00f6a34bb6c964ef31b757e6")
CHAPTERS_SHA = ("f713a7dfe518b85b4b45fbdc9752165f4"
                "2979f020a760353089c0b8964a732dc")
MANIFEST_SHA = ("75815c23438a80bb439100e3193195a6b"
                "6bca8b5f1e8e39a63beca34ea0c3b77")
EXPORT_JSON_SHA = ("fc57a1387bffb17f1d943a31359596e2"
                   "e3608b01bb3843a98ea2e81b09f3d1a8")
EXPORT_CSV_SHA = ("6a3ec44a6139a6e003455c2a836a3b5f"
                  "92e7179063467fd4441951a5bf272f51")
PNG_SHA = ("d96deefce4ad2e06c0235e6ad5f125f7071dd4"
           "aab82f355409bafbf3a1fcf3ff")


def sources():
    return [
        {"id": "letter", "label": "Harbour letter",
         "kind": "primary",
         "locator": "archive/letter-1911",
         "hash": "src-letter",
         "rights": "public domain",
         "credit": "City archive"},
        {"id": "ledger", "label": "Tide ledger",
         "kind": "archive",
         "locator": "archive/tide-ledger",
         "hash": "src-ledger",
         "rights": "CC BY 4.0",
         "credit": "Port museum"},
        {"id": "gauge", "label": "Gauge data",
         "kind": "data",
         "locator": "data/tide-gauge.csv",
         "hash": "src-gauge",
         "rights": "CC0",
         "credit": "Gauge service"}]


def bundle(**over):
    data = {"board": {"name": "truedoc-demo"},
            "licence": "contract-only",
            "title": "truedoc-demo",
            "question": "Why did the harbour bell ring?",
            "sources": sources(),
            "duration_s": 12.0, "fps": 24,
            "detail": {
                "source_id": "letter",
                "description": "dated margin note",
                "start_s": 3, "end_s": 6,
                "box": [0.1, 0.2, 0.5, 0.3]},
            "beats": [
                {"id": "open", "role": "question",
                 "start_s": 0, "end_s": 3,
                 "source_ids": ["letter"],
                 "narration": "Why did it ring?"},
                {"id": "look", "role": "detail",
                 "start_s": 3, "end_s": 6,
                 "source_ids": ["letter"],
                 "narration": "Read the margin note."},
                {"id": "proof", "role": "evidence",
                 "start_s": 6, "end_s": 9,
                 "source_ids": ["ledger", "gauge"],
                 "narration": "Ledger meets gauge."},
                {"id": "answer", "role": "answer",
                 "start_s": 9, "end_s": 11,
                 "source_ids": ["ledger"],
                 "narration": "The tide turned early."},
                {"id": "credits", "role": "credit",
                 "start_s": 11, "end_s": 12,
                 "source_ids": ["letter", "ledger",
                                "gauge"],
                 "narration": "Sources credited."}],
            "claims": [
                {"id": "c1", "beat_id": "look",
                 "text": "Note dated that morning",
                 "source_ids": ["letter"]},
                {"id": "c2", "beat_id": "proof",
                 "text": "Ledger matches gauge",
                 "source_ids": ["ledger", "gauge"]},
                {"id": "c3", "beat_id": "answer",
                 "text": "Tide turned early",
                 "source_ids": ["ledger"]}],
            "credits": ["letter", "ledger", "gauge"],
            "review": {"frames": 288, "width": 1080,
                       "height": 1920,
                       "caption_cues": 4,
                       "srt_hash": "srt1"},
            "exports": [
                {"id": "film", "kind": "mp4",
                 "hash": "e-mp4", "fps": 24,
                 "width": 1080, "height": 1920},
                {"id": "pack", "kind": "zip",
                 "hash": "e-pack",
                 "contents": ["script", "sources",
                              "captions"]}],
            "captions": [
                {"start_s": i * 3, "end_s": i * 3 + 3,
                 "text": t}
                for i, t in enumerate([
                    "Why did it ring",
                    "Read the margin note",
                    "Ledger meets the gauge",
                    "The tide turned early"])],
            "probes": [
                {"t_s": 1.5, "expect_beat": "open",
                 "expect_source": "letter"},
                {"t_s": 4.5, "expect_beat": "look",
                 "expect_source": "letter"}],
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = truedoc.truedoc_compile(
            data["title"], data["question"],
            data["sources"],
            **truedoc._truedoc_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    data = bundle()
    return ((data["title"], data["question"],
             data["sources"]),
            truedoc._truedoc_kwargs(data))


def report_of(data):
    return truedoc.truedoc_report(
        truedoc.truedoc_plan(data))


def codes_of(data):
    return {f["code"] for f in truedoc.truedoc_check(
        truedoc.truedoc_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class TruedocCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = truedoc.truedoc_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["sources"], 3)
        self.assertEqual(st["primary_sources"], 2)
        self.assertEqual(st["beats"], 5)
        self.assertEqual(st["claims"], 3)
        self.assertEqual(st["sourced_share"], 1.0)
        self.assertEqual(st["detail_window_s"], 3.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(out["frames"], 288)
        self.assertTrue(st["ship_ready"])

    def test_at_4_5s_state(self):
        args, kwargs = args_kwargs()
        at = truedoc.truedoc_at(*args, 4.5, **kwargs)
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["frame"], 108)
        self.assertEqual(at["beat"], "look")
        self.assertEqual(at["role"], "detail")
        self.assertEqual(at["sources"], ["letter"])
        self.assertTrue(at["detail_active"])
        self.assertEqual(at["caption"],
                         "Read the margin note")

    def test_at_detail_inactive_early(self):
        args, kwargs = args_kwargs()
        at = truedoc.truedoc_at(*args, 1.5, **kwargs)
        self.assertEqual(at["beat"], "open")
        self.assertFalse(at["detail_active"])

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        self.assertEqual(
            truedoc.truedoc_at(*args, 4.5, **kwargs),
            truedoc.truedoc_at(*args, 4.5, **kwargs))
        self.assertEqual(
            truedoc.truedoc_compile(*args, **kwargs),
            truedoc.truedoc_compile(*args, **kwargs))

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        for t_s in (-1, 12, 99):
            with self.assertRaises(ValueError):
                truedoc.truedoc_at(*args, t_s, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            truedoc.truedoc_compile("", "Why?", [])
        with self.assertRaises(ValueError):
            truedoc.truedoc_compile("t", "Why?", "nope")
        with self.assertRaises(ValueError):
            truedoc.truedoc_compile(
                "t", "Why?", [{"id": "x"}],
                detail={"box": [0, 0]})
        with self.assertRaises(ValueError):
            truedoc.truedoc_compile(
                "t", "Why?", sources(), fps="fast")

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            truedoc.truedoc_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            truedoc.truedoc_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            truedoc.truedoc_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            truedoc.truedoc_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        csv = truedoc.truedoc_export_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv), EXPORT_CSV_SHA)
        self.assertEqual(csv.splitlines()[2],
                         "pack,zip,e-pack,"
                         "captions|script|sources")

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = truedoc.truedoc_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["truedoc_ready"])
        self.assertTrue(report["truedoc_verified"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)

    def test_bad_report(self):
        report = report_of(bundle(
            licence="MIT", captions=[],
            review={"frames": 288, "width": 1080,
                    "height": 1920, "caption_cues": 0,
                    "srt_hash": "srt1"}))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"truedoc-licence",
             "truedoc-caption-coverage"})

    def test_warn_report(self):
        rows = sources()
        rows[0]["label"] = ""
        report = report_of(bundle(sources=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["ok"])

    def test_question_block(self):
        self.assertIn("truedoc-question", codes_of(
            bundle(question="The bell rang")))

    def test_no_primary_block(self):
        rows = sources()
        for row in rows:
            row["kind"] = "other"
        self.assertIn("truedoc-sources",
                      codes_of(bundle(sources=rows)))

    def test_rights_missing_block(self):
        rows = sources()
        rows[1]["rights"] = ""
        self.assertIn("truedoc-sources",
                      codes_of(bundle(sources=rows)))

    def test_duplicate_and_bad_source_block(self):
        rows = sources()
        rows[1]["id"] = "letter"
        self.assertIn("truedoc-sources",
                      codes_of(bundle(sources=rows)))
        for field in ("locator", "hash", "credit"):
            rows = sources()
            rows[0][field] = ""
            self.assertIn("truedoc-sources",
                          codes_of(bundle(sources=rows)))
        rows = sources()
        rows[0]["kind"] = "rumour"
        self.assertIn("truedoc-sources",
                      codes_of(bundle(sources=rows)))

    def test_detail_box_block(self):
        data = bundle()
        detail = dict(data["detail"],
                      box=[0.8, 0.2, 0.5, 0.3])
        self.assertIn("truedoc-detail",
                      codes_of(bundle(detail=detail)))

    def test_detail_unknown_source_block(self):
        data = bundle()
        detail = dict(data["detail"], source_id="ghost")
        self.assertIn("truedoc-detail",
                      codes_of(bundle(detail=detail)))

    def test_detail_missing_and_outside_block(self):
        self.assertIn("truedoc-detail",
                      codes_of(bundle(detail=None)))
        data = bundle()
        detail = dict(data["detail"], end_s=13)
        self.assertIn("truedoc-detail",
                      codes_of(bundle(detail=detail)))
        detail = dict(data["detail"], description="")
        self.assertIn("truedoc-detail",
                      codes_of(bundle(detail=detail)))

    def test_short_detail_warns(self):
        data = bundle()
        detail = dict(data["detail"], end_s=4)
        self.assertIn("truedoc-short-detail",
                      codes_of(bundle(detail=detail)))

    def test_tiling_gap_block(self):
        data = bundle()
        data["beats"][1]["start_s"] = 3.5
        self.assertIn("truedoc-beats", codes_of(
            bundle(beats=data["beats"])))

    def test_question_not_first_block(self):
        data = bundle()
        data["beats"][0]["role"] = "evidence"
        self.assertIn("truedoc-beats", codes_of(
            bundle(beats=data["beats"])))

    def test_answer_before_detail_block(self):
        data = bundle()
        data["beats"][3]["role"] = "evidence"
        self.assertIn("truedoc-beats", codes_of(
            bundle(beats=data["beats"])))

    def test_uncredited_block(self):
        data = bundle(credits=["letter"])
        data["beats"][4]["source_ids"] = ["letter"]
        self.assertIn("truedoc-beats", codes_of(
            bundle(credits=["letter"],
                   beats=data["beats"])))

    def test_credit_beat_alone_covers(self):
        report = report_of(bundle(credits=[]))
        self.assertEqual(report["errors"], 0)

    def test_bad_and_duplicate_beat_block(self):
        data = bundle()
        data["beats"][1]["source_ids"] = ["ghost"]
        self.assertIn("truedoc-beats", codes_of(
            bundle(beats=data["beats"])))
        data = bundle()
        data["beats"][1]["id"] = "open"
        self.assertIn("truedoc-beats", codes_of(
            bundle(beats=data["beats"])))
        data = bundle()
        data["beats"][1]["narration"] = ""
        self.assertIn("truedoc-beats", codes_of(
            bundle(beats=data["beats"])))

    def test_unsourced_claim_block(self):
        data = bundle()
        data["claims"][0]["source_ids"] = []
        self.assertIn("truedoc-claims", codes_of(
            bundle(claims=data["claims"])))

    def test_bad_and_duplicate_claim_block(self):
        data = bundle()
        data["claims"][0]["beat_id"] = "ghost"
        self.assertIn("truedoc-claims", codes_of(
            bundle(claims=data["claims"])))
        data = bundle()
        data["claims"][0]["source_ids"] = ["ghost"]
        self.assertIn("truedoc-claims", codes_of(
            bundle(claims=data["claims"])))
        data = bundle()
        data["claims"][1]["id"] = "c1"
        self.assertIn("truedoc-claims", codes_of(
            bundle(claims=data["claims"])))

    def test_review_frames_and_cues_block(self):
        data = bundle()
        review = dict(data["review"], frames=287)
        self.assertIn("truedoc-review",
                      codes_of(bundle(review=review)))
        review = dict(data["review"], caption_cues=3)
        self.assertIn("truedoc-review",
                      codes_of(bundle(review=review)))

    def test_review_size_srt_missing_block(self):
        data = bundle()
        review = dict(data["review"], width=0)
        self.assertIn("truedoc-review",
                      codes_of(bundle(review=review)))
        review = dict(data["review"], srt_hash="")
        self.assertIn("truedoc-review",
                      codes_of(bundle(review=review)))
        self.assertIn("truedoc-review",
                      codes_of(bundle(review=None)))

    def test_pack_contents_block(self):
        data = bundle()
        data["exports"][1]["contents"] = ["script"]
        self.assertIn("truedoc-review", codes_of(
            bundle(exports=data["exports"])))

    def test_mp4_mismatch_and_missing_block(self):
        data = bundle()
        data["exports"][0]["fps"] = 30
        self.assertIn("truedoc-review", codes_of(
            bundle(exports=data["exports"])))
        data = bundle()
        data["exports"][0]["width"] = 720
        self.assertIn("truedoc-review", codes_of(
            bundle(exports=data["exports"])))
        data = bundle()
        self.assertIn("truedoc-review", codes_of(
            bundle(exports=data["exports"][1:])))
        self.assertIn("truedoc-review", codes_of(
            bundle(exports=data["exports"][:1])))

    def test_json_pack_alternative_ships(self):
        data = bundle()
        data["exports"][1]["kind"] = "json"
        report = report_of(bundle(
            exports=data["exports"]))
        self.assertEqual(report["errors"], 0)

    def test_probe_mismatch_and_unknown_block(self):
        probes = [{"t_s": 1.5, "expect_beat": "answer",
                   "expect_source": "letter"},
                  {"t_s": 99.0, "expect_beat": "open"}]
        codes = codes_of(bundle(probes=probes))
        self.assertIn("truedoc-probe-mismatch", codes)
        self.assertIn("truedoc-unknown-probe", codes)

    def test_big_chunk_block(self):
        caps = [{"start_s": 0, "end_s": 12,
                 "text": " ".join(["word"] * 40)}]
        self.assertIn("truedoc-caption-chunk",
                      codes_of(bundle(captions=caps)))

    def test_timeline_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 30,
                 "text": " ".join(["word"] * 200)}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("truedoc-timeline-outside", codes)
        self.assertIn("truedoc-fast-caption", codes)

    def test_fast_caption_warns_alone(self):
        data = bundle()
        caps = copy.deepcopy(data["captions"])
        caps[0]["end_s"] = 0.5
        codes = codes_of(bundle(captions=caps))
        self.assertIn("truedoc-fast-caption", codes)
        self.assertNotIn("truedoc-caption-coverage",
                         codes)

    def test_unused_source_warns(self):
        rows = sources()
        rows.append(
            {"id": "extra", "label": "Extra note",
             "kind": "other", "locator": "archive/x",
             "hash": "src-x", "rights": "CC0",
             "credit": "Archive"})
        report = report_of(bundle(sources=rows))
        self.assertEqual(report["errors"], 0)
        self.assertIn("truedoc-unused-source",
                      report["by_code"])

    def test_format_and_empty_block(self):
        self.assertIn("truedoc-format",
                      codes_of(bundle(fps=13)))
        self.assertIn("truedoc-empty",
                      codes_of(bundle(sources=[])))

    def test_board_and_status_block(self):
        self.assertIn("truedoc-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("truedoc-status-unknown",
                      codes_of(bundle(status="weird")))
        self.assertIn("truedoc-output-failed",
                      codes_of(bundle(status="failed")))

    def test_licence_and_invalid_block(self):
        self.assertIn("truedoc-licence",
                      codes_of(bundle(licence="MIT")))
        self.assertIn("truedoc-invalid-input",
                      codes_of(bundle(sources="no")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("truedoc-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        rows = sources()
        rows[0]["label"] = ""
        data = bundle(sources=rows, accepted=[
            {"code": "truedoc-unlabelled",
             "reason": "label in credits"}])
        report = report_of(data)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = truedoc.truedoc_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "sources", "detail",
             "beats", "claims", "review", "totals"])

    def test_text_and_check(self):
        plan = truedoc.truedoc_plan(bundle())
        self.assertTrue(truedoc.truedoc_check(plan)["ok"])
        self.assertIn("SHIPS", truedoc.truedoc_text(plan))

    def test_handler_measure_and_declared(self):
        handler = truedoc.HANDLERS["film.truedoc"]
        data = bundle()
        del data["rendered"]
        measured = handler(data)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["truedoc_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = truedoc.HANDLERS["film.truedoc"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/truedoc_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 313)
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
            report_sha(demo["truedoc_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["truedoc_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["truedoc_failure"]), BAD_SHA)


class TruedocRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.truedoc", truedoc.HANDLERS)
        self.assertIn("film.truedoc", truedoc.INFO)
        if "film.truedoc" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 359)
            plan_dict = core.plan(
                "وثائقي مصادر أولية سؤال افتتاحي "
                "تفصيلة قابلة للفحص ادعاءات موثقة "
                "truedoc true-story-video")
            ids = [s["id"] for s in plan_dict["steps"]]
            self.assertIn("film.truedoc", ids)


class TruedocExtraTests(unittest.TestCase):
    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = truedoc.truedoc_compile(*args, **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = sources()
        snapshot = copy.deepcopy(rows)
        truedoc.truedoc_compile(
            "truedoc-demo",
            "Why did the harbour bell ring?", rows,
            **truedoc._truedoc_kwargs(bundle()))
        self.assertEqual(rows, snapshot)

    def test_probe_beats(self):
        args, kwargs = args_kwargs()
        out = truedoc.truedoc_compile(*args, **kwargs)
        self.assertTrue(all(r["passed"]
                            for r in out["probes"]))

    def test_duration_derived_from_beats(self):
        args, kwargs = args_kwargs()
        kwargs["duration_s"] = None
        out = truedoc.truedoc_compile(*args, **kwargs)
        self.assertEqual(out["duration_s"], 12.0)
        self.assertTrue(out["stats"]["ship_ready"])


if __name__ == "__main__":
    unittest.main()
