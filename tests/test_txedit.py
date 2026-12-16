"""اختبارات بوابة film.txedit (تحرير النص
المفرّغ وتصدير NLE).

مقطع إثبات القلم الحي نفسه (txedit-demo:
مصدر محلي 12 ثانية src1 وتفريغ whisper.cpp
نموذج m1 و14 كلمة، قصّ كلمات c1 يزيل w5
من 3 إلى 4 وقصّ صمت c2 من 9 إلى 10،
3 مقاطع تبلط 10 ثوانٍ، 5 خطوات قابلة
للتراجع بمؤشر 5، تصدير mp4 وFCPXML 1.10
عند 240 إطارًا وxmeml ببصمة SRT، فحص قصّ
240 إطارًا وجهارة -14.5 ومقاس 9:16،
تعليقات تغطية 100%، مجسّات 2/2)؛ حقائق
الإثبات معاد إنتاجها: عند 1.5 ثانية إطار
36 ومقطع open وكلمة wakes وتعليق The
harbour wakes، جاهز للشحن. التجميع
cb3edc02… والجيدة fe804d01… والسيئة
fa660754… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية 327eb662… (كلمة w1 بلا متحدث)
وat ‏1.5s ‏0f8232c4… وSVG ‏b48fe849…
والفصول 4dfcb4ed… والبيان ea7c2b11…
وتصدير JSON ‏84ae833c… وCSV ‏43bbe531…
كلها مطابقة لملفات إثبات القلم المنشورة
حرفيًا (demo.json ‏ffb12489… وreport.json
‏6c640e1d… بصيغة كتابة القلم نفسها).
ورقة PNG هنا 28e065c9… بينما ورقة القلم
المنشورة 4a77d3d0… — ورقته مركّبة: شريط
png_bytes زائد نص الضمانات تحتها بصياغته،
موثّق بصدق ولا يُدّعى تطابقها.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, txedit

GOOD_SHA = ("fe804d0156e6906402c106302aa98aa5a9d9"
            "4573e5d1f98bb55c4472f13f5039")
BAD_SHA = ("fa660754a44b15e6dfb18ad66c76adf0fff20"
           "f2baf70eb854de29ca625bfa664")
WARN_SHA = ("327eb662b71be0549f3c80659fd9f46067b9"
            "a2d5a50b242225fb351aa4282123")
COMPILE_SHA = ("cb3edc0281600435eb372865adc3305e7"
               "ea13905a59952602072af6cb8e32f91")
AT_SHA = ("0f8232c406dcd2938e6e84c0518b9268d3f4e"
          "8fc232c7556a3f93a46b81f3bc7")
SVG_SHA = ("b48fe84909582d798416abfb02738926e512"
           "89bb8fc0ccf68f5263b02a3e8bb3")
CHAPTERS_SHA = ("4dfcb4ed387b2959eb81b02f3f106fb1b"
                "40edac878a9d74147d05392bfee9b1e")
MANIFEST_SHA = ("ea7c2b11bae95c8ef9a5ae4a6e1544b5c"
                "7779da5f98c8d2e35cbfad040849b51")
EXPORT_JSON_SHA = ("84ae833cb72687e65ba1d212a1132aab"
                   "ddb6a57baf99c8f368c1ac593053c2dc")
EXPORT_CSV_SHA = ("43bbe53156cae6aeb5037db7212b1aa9"
                  "8d2366607efe60f6e8d625f38a6433e1")
PNG_SHA = ("28e065c975d4bd2161f3020f7ccea9b4e0bab"
           "374471988e41efbff17d0fddd20")


def words():
    texts = ["The", "harbour", "wakes", "slowly",
             "um", "the", "bell", "rings", "twice",
             "we", "check", "the", "log", "now"]
    starts = [0.0, 0.7, 1.4, 2.1, 3.0, 4.0, 4.7,
              5.4, 6.1, 7.0, 7.7, 8.4, 10.2, 11.0]
    return [{"id": "w%d" % (i + 1), "text": t,
             "start_s": s,
             "end_s": round(s + 0.6, 2),
             "speaker": "host"}
            for i, (t, s) in enumerate(
                zip(texts, starts))]


def segments():
    return [{"id": "open", "start_s": 0, "end_s": 3,
             "source_start_s": 0,
             "source_end_s": 3},
            {"id": "bell", "start_s": 3, "end_s": 8,
             "source_start_s": 4,
             "source_end_s": 9},
            {"id": "close", "start_s": 8,
             "end_s": 10, "source_start_s": 10,
             "source_end_s": 12}]


def steps():
    rows = [(1, "transcribe",
             "local word transcript", "t1"),
            (2, "silence", "drop the pause", "t2"),
            (3, "cut-words",
             "drop the filler take", "t3"),
            (4, "captions", "caption the cut",
             "t4"),
            (5, "export", "mp4 plus FCPXML", "t5")]
    out, prev = [], "src1"
    for seq, kind, summary, after in rows:
        h = txedit.txedit_step_hash(
            prev, seq, kind, after)
        out.append({"seq": seq, "kind": kind,
                    "summary": summary,
                    "undoable": True,
                    "before_hash": prev,
                    "after_hash": after, "hash": h})
        prev = h
    return out


def bundle(**over):
    data = {"board": {"name": "txedit-demo"},
            "licence": "contract-only",
            "title": "txedit-demo",
            "words": words(),
            "segments": segments(),
            "source": {"local": True,
                       "workspace_confined": True,
                       "hash": "src1",
                       "duration_s": 12.0},
            "transcript": {"local": True,
                           "engine": "whisper.cpp",
                           "model_hash": "m1",
                           "language": "en"},
            "cuts": [
                {"id": "c1", "kind": "words",
                 "start_s": 3.0, "end_s": 4.0,
                 "word_ids": ["w5"]},
                {"id": "c2", "kind": "silence",
                 "start_s": 9.0, "end_s": 10.0,
                 "word_ids": []}],
            "steps": steps(), "cursor": 5,
            "exports": [
                {"kind": "mp4", "hash": "e-mp4",
                 "fps": 24},
                {"kind": "fcpxml", "hash": "e-fcp",
                 "version": "1.10", "frames": 240},
                {"kind": "xmeml", "hash": "e-xml",
                 "srt_hash": "e-srt"}],
            "verification": {
                "verified": True, "frames": 240,
                "hash": "e-mp4", "aspect": "9:16",
                "cut_flags": 0,
                "loudness_lufs": -14.5},
            "captions": [
                {"start_s": i * 2.5,
                 "end_s": i * 2.5 + 2.5, "text": t}
                for i, t in enumerate([
                    "The harbour wakes",
                    "The bell rings twice",
                    "We check the log",
                    "The tide turned early"])],
            "probes": [
                {"t_s": 1.5, "expect_word": "wakes",
                 "expect_segment": "open"},
                {"t_s": 8.5, "expect_word": "log",
                 "expect_segment": "close"}],
            "duration_s": 10.0, "fps": 24,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = txedit.txedit_compile(
            data["title"], data["words"],
            data["segments"],
            **txedit._txedit_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    data = bundle()
    return ((data["title"], data["words"],
             data["segments"]),
            txedit._txedit_kwargs(data))


def report_of(data):
    return txedit.txedit_report(
        txedit.txedit_plan(data))


def codes_of(data):
    return {f["code"] for f in txedit.txedit_check(
        txedit.txedit_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class TxeditCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = txedit.txedit_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["words"], 14)
        self.assertEqual(st["words_kept"], 13)
        self.assertEqual(st["words_removed"], 1)
        self.assertEqual(st["cuts"], 2)
        self.assertEqual(
            st["cuts_by_kind"],
            {"silence": 1, "retake": 0, "words": 1})
        self.assertEqual(st["removed_s"], 2.0)
        self.assertEqual(st["segments"], 3)
        self.assertEqual(st["steps"], 5)
        self.assertEqual(st["cursor"], 5)
        self.assertTrue(st["can_undo"])
        self.assertFalse(st["can_redo"])
        self.assertEqual(
            st["export_kinds"],
            ["mp4", "fcpxml", "xmeml"])
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(
            st["head_hash"], "01b5070bc59d13aa")
        self.assertEqual(out["frames"], 240)
        self.assertTrue(st["ship_ready"])

    def test_step_hash_link(self):
        self.assertEqual(
            txedit.txedit_step_hash(
                "src1", 1, "transcribe", "t1"),
            "c5c0ac6f3c47eb32")

    def test_at_1_5s_state(self):
        args, kwargs = args_kwargs()
        at = txedit.txedit_at(*args, 1.5, **kwargs)
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["frame"], 36)
        self.assertEqual(at["segment"], "open")
        self.assertEqual(at["source_t_s"], 1.5)
        self.assertEqual(at["word"], "wakes")
        self.assertEqual(at["caption"],
                         "The harbour wakes")

    def test_at_close_segment_maps_to_source(self):
        args, kwargs = args_kwargs()
        at = txedit.txedit_at(*args, 8.5, **kwargs)
        self.assertEqual(at["frame"], 204)
        self.assertEqual(at["segment"], "close")
        self.assertEqual(at["source_t_s"], 10.5)
        self.assertEqual(at["word"], "log")

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        self.assertEqual(
            txedit.txedit_at(*args, 1.5, **kwargs),
            txedit.txedit_at(*args, 1.5, **kwargs))
        self.assertEqual(
            txedit.txedit_compile(*args, **kwargs),
            txedit.txedit_compile(*args, **kwargs))

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        for t_s in (-1, 10, 99):
            with self.assertRaises(ValueError):
                txedit.txedit_at(*args, t_s, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            txedit.txedit_compile("", [], segments())
        with self.assertRaises(ValueError):
            txedit.txedit_compile(
                "t", "nope", segments())
        with self.assertRaises(ValueError):
            txedit.txedit_compile(
                "t", words(), segments(), fps=0)
        with self.assertRaises(ValueError):
            txedit.txedit_compile(
                "t", words(), segments(), fps="fast")
        with self.assertRaises(ValueError):
            txedit.txedit_compile(
                "t", words(), segments(),
                duration_s=0)
        with self.assertRaises(ValueError):
            txedit.txedit_compile("t", words(), None)

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            txedit.txedit_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            txedit.txedit_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            txedit.txedit_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            txedit.txedit_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        csv = txedit.txedit_export_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv), EXPORT_CSV_SHA)
        self.assertEqual(
            csv.splitlines()[1],
            "1,transcribe,True,c5c0ac6f3c47eb32")

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = txedit.txedit_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["txedit_ready"])
        self.assertTrue(report["txedit_verified"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)

    def test_bad_report(self):
        report = report_of(bundle(
            licence="MIT", captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"txedit-licence",
             "txedit-caption-coverage"})

    def test_warn_report(self):
        rows = words()
        rows[0]["speaker"] = ""
        report = report_of(bundle(words=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["ok"])

    def test_bad_source_block(self):
        data = bundle()
        for field in ("local", "workspace_confined"):
            source = dict(data["source"], **{field: False})
            self.assertIn(
                "txedit-bad-source",
                codes_of(bundle(source=source)))
        source = dict(data["source"], hash="")
        self.assertIn("txedit-bad-source",
                      codes_of(bundle(source=source)))
        self.assertIn("txedit-bad-source",
                      codes_of(bundle(source=None)))

    def test_bad_transcript_block(self):
        data = bundle()
        for field in ("engine", "model_hash"):
            tr = dict(data["transcript"], **{field: ""})
            self.assertIn(
                "txedit-bad-transcript",
                codes_of(bundle(transcript=tr)))
        tr = dict(data["transcript"], local=False)
        self.assertIn("txedit-bad-transcript",
                      codes_of(bundle(transcript=tr)))

    def test_bad_and_duplicate_word_block(self):
        rows = words()
        rows[1]["id"] = "w1"
        self.assertIn("txedit-bad-word",
                      codes_of(bundle(words=rows)))
        rows = words()
        rows[1]["start_s"] = 0.3
        self.assertIn("txedit-bad-word",
                      codes_of(bundle(words=rows)))
        rows = words()
        rows[0]["text"] = ""
        self.assertIn("txedit-bad-word",
                      codes_of(bundle(words=rows)))
        rows = words()
        rows[-1]["end_s"] = 12.5
        self.assertIn("txedit-bad-word",
                      codes_of(bundle(words=rows)))

    def test_bad_cut_block(self):
        data = bundle()
        data["cuts"][0]["kind"] = "bogus"
        self.assertIn("txedit-bad-cut",
                      codes_of(bundle(cuts=data["cuts"])))
        data = bundle()
        data["cuts"][1]["start_s"] = 3.5
        self.assertIn("txedit-bad-cut",
                      codes_of(bundle(cuts=data["cuts"])))

    def test_cut_word_mismatch_block(self):
        data = bundle()
        data["cuts"][0]["word_ids"] = []
        self.assertIn(
            "txedit-cut-word-mismatch",
            codes_of(bundle(cuts=data["cuts"])))
        data = bundle()
        data["cuts"][1]["word_ids"] = ["w13"]
        self.assertIn(
            "txedit-cut-word-mismatch",
            codes_of(bundle(cuts=data["cuts"])))
        data = bundle()
        data["cuts"][0]["start_s"] = 3.3
        self.assertIn(
            "txedit-cut-word-mismatch",
            codes_of(bundle(cuts=data["cuts"])))

    def test_retake_cut_ships(self):
        data = bundle()
        data["cuts"][0]["kind"] = "retake"
        report = report_of(bundle(cuts=data["cuts"]))
        self.assertEqual(report["errors"], 0)
        self.assertEqual(
            report["facts"]["cuts_by_kind"]["retake"],
            1)

    def test_bad_and_duplicate_segment_block(self):
        rows = segments()
        rows[1]["id"] = "open"
        self.assertIn("txedit-bad-segment",
                      codes_of(bundle(segments=rows)))
        rows = segments()
        rows[1]["source_end_s"] = 8
        self.assertIn("txedit-bad-segment",
                      codes_of(bundle(segments=rows)))

    def test_tiling_gap_block(self):
        rows = segments()
        rows[1]["start_s"] = 3.5
        self.assertIn("txedit-tiling",
                      codes_of(bundle(segments=rows)))

    def test_unaccounted_block(self):
        data = bundle()
        source = dict(data["source"], duration_s=13.0)
        self.assertIn("txedit-unaccounted",
                      codes_of(bundle(source=source)))

    def test_bad_step_and_chain_block(self):
        rows = steps()
        rows[-1]["seq"] = 9
        self.assertIn("txedit-bad-step",
                      codes_of(bundle(steps=rows)))
        rows = steps()
        rows[-1]["hash"] = "x"
        self.assertIn("txedit-chain-break",
                      codes_of(bundle(steps=rows)))
        rows = steps()
        rows[0]["before_hash"] = "ghost"
        self.assertIn("txedit-chain-break",
                      codes_of(bundle(steps=rows)))

    def test_not_undoable_block(self):
        rows = steps()
        rows[0]["undoable"] = False
        self.assertIn("txedit-not-undoable",
                      codes_of(bundle(steps=rows)))

    def test_bad_cursor_block(self):
        for cursor in (99, -1, True, 2.5):
            self.assertIn(
                "txedit-bad-cursor",
                codes_of(bundle(cursor=cursor)))

    def test_cursor_zero_and_default(self):
        args, kwargs = args_kwargs()
        kwargs["cursor"] = 0
        out = txedit.txedit_compile(*args, **kwargs)
        self.assertFalse(out["stats"]["can_undo"])
        self.assertTrue(out["stats"]["can_redo"])
        kwargs["cursor"] = None
        out = txedit.txedit_compile(*args, **kwargs)
        self.assertEqual(out["cursor"], 5)

    def test_bad_export_block(self):
        data = bundle()
        data["exports"][1]["version"] = "1.9"
        self.assertIn(
            "txedit-bad-export",
            codes_of(bundle(exports=data["exports"])))
        data = bundle()
        data["exports"][1]["frames"] = 239
        self.assertIn(
            "txedit-bad-export",
            codes_of(bundle(exports=data["exports"])))
        data = bundle()
        data["exports"][2]["srt_hash"] = ""
        self.assertIn(
            "txedit-bad-export",
            codes_of(bundle(exports=data["exports"])))
        data = bundle()
        data["exports"][0]["fps"] = 30
        self.assertIn(
            "txedit-bad-export",
            codes_of(bundle(exports=data["exports"])))

    def test_missing_exports_block(self):
        data = bundle()
        self.assertIn(
            "txedit-missing-mp4",
            codes_of(bundle(exports=data["exports"][1:])))
        self.assertIn(
            "txedit-missing-fcpxml",
            codes_of(bundle(
                exports=[data["exports"][0],
                         data["exports"][2]])))

    def test_unverified_cut_block(self):
        data = bundle()
        for field, value in (("frames", 239),
                             ("hash", "ghost"),
                             ("aspect", "3:2"),
                             ("cut_flags", 1),
                             ("loudness_lufs", -20.0),
                             ("verified", False)):
            ver = dict(data["verification"],
                       **{field: value})
            self.assertIn(
                "txedit-unverified-cut",
                codes_of(bundle(verification=ver)))
        self.assertIn(
            "txedit-unverified-cut",
            codes_of(bundle(verification=None)))

    def test_probe_mismatch_and_unknown_block(self):
        probes = [{"t_s": 1.5, "expect_word": "bell",
                   "expect_segment": "open"},
                  {"t_s": 99.0, "expect_word": "log"}]
        codes = codes_of(bundle(probes=probes))
        self.assertIn("txedit-probe-mismatch", codes)
        self.assertIn("txedit-probe-unknown", codes)

    def test_big_caption_block(self):
        caps = [{"start_s": 0, "end_s": 10,
                 "text": "x" * 43}]
        self.assertIn("txedit-big-caption",
                      codes_of(bundle(captions=caps)))

    def test_caption_outside_block(self):
        caps = [{"start_s": 0, "end_s": 11,
                 "text": "too long"}]
        self.assertIn("txedit-caption-outside",
                      codes_of(bundle(captions=caps)))

    def test_fast_caption_warns_alone(self):
        data = bundle()
        caps = copy.deepcopy(data["captions"])
        caps[0] = {"start_s": 0, "end_s": 0.5,
                   "text": "one two three four five"}
        codes = codes_of(bundle(captions=caps))
        self.assertIn("txedit-fast-caption", codes)
        self.assertNotIn("txedit-caption-coverage",
                         codes)

    def test_board_and_status_block(self):
        self.assertIn("txedit-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("txedit-status-unknown",
                      codes_of(bundle(status="weird")))
        self.assertIn("txedit-output-failed",
                      codes_of(bundle(status="failed")))

    def test_licence_and_invalid_block(self):
        self.assertIn("txedit-licence",
                      codes_of(bundle(licence="MIT")))
        self.assertIn("txedit-invalid-input",
                      codes_of(bundle(words="no")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("txedit-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        rows = words()
        rows[0]["speaker"] = ""
        data = bundle(words=rows, accepted=[
            {"code": "txedit-unlabelled",
             "reason": "speaker in credits"}])
        report = report_of(data)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = txedit.txedit_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "transcript", "cuts",
             "steps", "nle", "cutcheck", "totals"])

    def test_text_and_check(self):
        plan = txedit.txedit_plan(bundle())
        self.assertTrue(txedit.txedit_check(plan)["ok"])
        self.assertIn("SHIPS", txedit.txedit_text(plan))

    def test_handler_measure_and_declared(self):
        handler = txedit.HANDLERS["film.txedit"]
        data = bundle()
        del data["rendered"]
        measured = handler(data)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["txedit_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = txedit.HANDLERS["film.txedit"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/txedit_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 326)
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
            report_sha(demo["txedit_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["txedit_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["txedit_failure"]),
            BAD_SHA)


class TxeditRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.txedit", txedit.HANDLERS)
        self.assertIn("film.txedit", txedit.INFO)
        if "film.txedit" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 446)
            plan_dict = core.plan(
                "تحرير نص مفرغ قص كلمات صمت إعادة "
                "خطوات قابلة للتراجع txedit "
                "MakeMyClip FCPXML xmeml")
            ids = [s["id"] for s in plan_dict["steps"]]
            self.assertIn("film.txedit", ids)


class TxeditExtraTests(unittest.TestCase):
    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = txedit.txedit_compile(*args, **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = words()
        snapshot = copy.deepcopy(rows)
        txedit.txedit_compile(
            "txedit-demo", rows, segments(),
            **txedit._txedit_kwargs(bundle()))
        self.assertEqual(rows, snapshot)

    def test_probe_words(self):
        args, kwargs = args_kwargs()
        out = txedit.txedit_compile(*args, **kwargs)
        self.assertTrue(all(r["passed"]
                            for r in out["probes"]))

    def test_duration_derived_from_segments(self):
        args, kwargs = args_kwargs()
        kwargs["duration_s"] = None
        out = txedit.txedit_compile(*args, **kwargs)
        self.assertEqual(out["duration_s"], 10.0)
        self.assertTrue(out["stats"]["ship_ready"])


if __name__ == "__main__":
    unittest.main()
