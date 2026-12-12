"""اختبارات بوابة film.fcpbridge (جسر FCPXML).

مقطع إثبات القلم الحي نفسه (fcpbridge-demo:
4 مقاطع كسرية تبلط 12 ثانية، مصدر داخل صندوق،
4 كتابات مدفترنة بسلسلة بصمات، عرضا توليد
مؤكدان تحت سقف 5، شريط معاينة 4 إطارات ناجح،
تصدير MP4 وFCPXML، تعليقات تغطية 100%،
مجسّات 3/3)؛ حقائق الإثبات معاد إنتاجها: عند
1.5 ثانية إطار 36 ومقطع open بدور video
وتعليق The harbour wakes، جاهز للشحن.
التجميع bc2331b6… والجيدة e537ddb2… والسيئة
96553884… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية d21f5e7d… (مقطع open بلا وسم)
وat ‏1.5s ‏28cbbc6c… وSVG ‏735e361b…
والفصول 0cb0fef2… والبيان b23b068d… وتصدير
JSON ‏8b6f72ee… وCSV ‏0d2b9900… كلها مطابقة
حرفيًا لملفات إثبات القلم المنشورة، وكذلك
demo.json ‏36d2067e… وreport.json ‏159fe7d7…
عند إعادة توليدهما بتنسيق القلم (indent=2،
ترتيب الإدخال، بلا سطر أخير). ورقة PNG هنا
08aab58f… (1100×420) بينما ورقة القلم
المنشورة f3c276c6… (1100×636) لأن هيكل ديمو
القلم يضيف ذيل ضمانات تحت الشريط؛ بكسلات
الشريط العلوي 1100×420 متطابقة تمامًا مع
ورقتنا، موثّق بصدق ولا يُدّعى تطابق الملفين.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, fcpbridge

GOOD_SHA = ("e537ddb264dbd07762e8d33691849a4aa38e"
            "2e34fd1a7683f43b504b6efc9b4b")
BAD_SHA = ("96553884e5b4e36939bbc4deb3331f7652366"
           "75b8c3ba9cc05797aeac0c613d8")
WARN_SHA = ("d21f5e7dbb0f0906a34ce319424e603b48a6c"
            "989075a22f44558421fb0dbd00c")
COMPILE_SHA = ("bc2331b610288833a0f33e315e570d1f9fe"
               "6ce8360004d6ababc1e7d24bd3abf")
AT_SHA = ("28cbbc6c18d2ada19f9858afdc3bf3ba8a949dff"
          "9744695a63534399aad3a18d")
SVG_SHA = ("735e361b9b687622e31d2180e43bed7fb6d6ead"
           "fa8bdf4ce05d04c0b4aef3dd4")
CHAPTERS_SHA = ("0cb0fef2adf2155f0c476cf84ea49c94559"
                "b4a20acf2e28b79d908368d787fd2")
MANIFEST_SHA = ("b23b068d69a8e378238617cacb34810d4be"
                "e2f8ad0a4c52ef4afcc18b30666dd")
EXPORT_JSON_SHA = ("8b6f72ee937c6b76883cad8877a326941"
                   "55f6b0734d5d6aada8d2d095f764936")
EXPORT_CSV_SHA = ("0d2b9900f81bec92e9f4ccea5c344c9062"
                  "76915ab0b9c505dd70f223a2e8e387")
PNG_SHA = ("08aab58fb7e6f1b1e2435478adb02f62d5cb1e74"
           "36e1f0bf225cf5914a5a2d52")
PATH = "/sandbox/film/project.fcpxml"


def clips():
    return [
        {"id": "open", "role": "video",
         "start": "0/1 s", "duration": "72/24 s",
         "label": "Harbour opening"},
        {"id": "bell", "role": "dialogue",
         "start": "3/1 s", "duration": "96/24 s",
         "label": "Bell rings"},
        {"id": "log", "role": "music",
         "start": "7/1 s", "duration": "72/24 s",
         "label": "Log check"},
        {"id": "tide", "role": "titles",
         "start": "10/1 s", "duration": "48/24 s",
         "label": "Tide title"}]


def writes():
    return [
        {"seq": 1, "op": "trim", "path": PATH,
         "undoable": True,
         "expected_sha256": "a" * 64,
         "resulting_sha256": "b" * 64},
        {"seq": 2, "op": "split", "path": PATH,
         "undoable": True,
         "expected_sha256": "b" * 64,
         "resulting_sha256": "c" * 64},
        {"seq": 3, "op": "marker", "path": PATH,
         "undoable": True,
         "expected_sha256": "c" * 64,
         "resulting_sha256": "d" * 64},
        {"seq": 4, "op": "role", "path": PATH,
         "undoable": True,
         "expected_sha256": "d" * 64,
         "resulting_sha256": "e" * 64}]


def bundle(**over):
    data = {"board": {"name": "fcpbridge-demo"},
            "licence": "contract-only",
            "title": "fcpbridge-demo",
            "clips": clips(), "writes": writes(),
            "source": {"path": PATH,
                       "sandbox_root": "/sandbox/film",
                       "sha256": "a" * 64,
                       "fcpxml_version": "1.11",
                       "parser": "defusedxml",
                       "private_api": False},
            "quotes": [
                {"id": "q1", "quoted_cost": 2.5,
                 "actual_cost": 2.0,
                 "confirmed": True, "used": True},
                {"id": "q2", "quoted_cost": 4.0,
                 "actual_cost": 3.75,
                 "confirmed": True, "used": True}],
            "review": {"filmstrip_frames":
                       [0.5, 3.5, 7.5, 11.0],
                       "verdict": "pass",
                       "reviewer": "human-1"},
            "exports": [{"kind": "mp4",
                         "hash": "e-mp4", "fps": 24},
                        {"kind": "fcpxml",
                         "hash": "e-fcpxml"}],
            "verification": {"verified": True,
                             "frames": 288,
                             "hash": "e-mp4"},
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
                 "expect_role": "video"},
                {"t_s": 6.5, "expect_clip": "bell",
                 "expect_role": "dialogue"},
                {"t_s": 11.0, "expect_clip": "tide",
                 "expect_role": "titles"}],
            "duration_s": 12.0, "fps": 24,
            "sandbox_root": "/sandbox/film",
            "per_call_cap": 5.0,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = fcpbridge.fcpbridge_compile(
            data["title"], data["clips"],
            data["writes"],
            **fcpbridge._fcpbridge_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    data = bundle()
    return ((data["title"], data["clips"],
             data["writes"]),
            fcpbridge._fcpbridge_kwargs(data))


def report_of(data):
    return fcpbridge.fcpbridge_report(
        fcpbridge.fcpbridge_plan(data))


def codes_of(data):
    return set(report_of(data)["by_code"])


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class FcpbridgeCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = fcpbridge.fcpbridge_compile(*args,
                                          **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["clips"], 4)
        self.assertEqual(st["roles"],
                         ["dialogue", "music",
                          "titles", "video"])
        self.assertEqual(st["writes"], 4)
        self.assertEqual(st["head_sha256"], "e" * 64)
        self.assertEqual(st["quotes"], 2)
        self.assertEqual(st["quoted_total"], 6.5)
        self.assertEqual(st["actual_total"], 5.75)
        self.assertEqual(st["filmstrip_frames"], 4)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(out["frames"], 288)
        self.assertTrue(st["ship_ready"])
        self.assertEqual(out["clips"][0]["duration"],
                         "3/1 s")

    def test_at_1_5s_state(self):
        args, kwargs = args_kwargs()
        at = fcpbridge.fcpbridge_at(*args, 1.5,
                                    **kwargs)
        self.assertEqual(at["sha256"], AT_SHA)
        self.assertEqual(at["frame"], 36)
        self.assertEqual(at["clip"], "open")
        self.assertEqual(at["role"], "video")
        self.assertEqual(at["writes"], 4)
        self.assertEqual(at["caption"],
                         "The harbour wakes")

    def test_at_later(self):
        args, kwargs = args_kwargs()
        at = fcpbridge.fcpbridge_at(*args, 6.5,
                                    **kwargs)
        self.assertEqual(at["clip"], "bell")
        self.assertEqual(at["role"], "dialogue")

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        self.assertEqual(
            fcpbridge.fcpbridge_at(*args, 1.5,
                                   **kwargs),
            fcpbridge.fcpbridge_at(*args, 1.5,
                                   **kwargs))
        self.assertEqual(
            fcpbridge.fcpbridge_compile(*args, **kwargs),
            fcpbridge.fcpbridge_compile(*args, **kwargs))

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        for t_s in (-1, 12, 99):
            with self.assertRaises(ValueError):
                fcpbridge.fcpbridge_at(*args, t_s,
                                       **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            fcpbridge.fcpbridge_compile("", [], [])
        with self.assertRaises(ValueError):
            fcpbridge.fcpbridge_compile("t", "nope", [])
        with self.assertRaises(ValueError):
            fcpbridge.fcpbridge_compile(
                "t", clips(), writes(), fps="fast")
        with self.assertRaises(ValueError):
            fcpbridge.fcpbridge_compile(
                "t", clips(), writes(), fps=0)
        with self.assertRaises(ValueError):
            fcpbridge.fcpbridge_compile("t", [], writes())

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            fcpbridge.fcpbridge_svg_text(*args,
                                         **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            fcpbridge.fcpbridge_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            fcpbridge.fcpbridge_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            fcpbridge.fcpbridge_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        csv = fcpbridge.fcpbridge_export_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv),
                         EXPORT_CSV_SHA)
        self.assertEqual(
            csv.splitlines()[1],
            "1,trim,%s,%s,True" % ("a" * 64, "b" * 64))

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = fcpbridge.fcpbridge_png_bytes(*args,
                                            **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["fcpbridge_ready"])
        self.assertTrue(report["fcpbridge_verified"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"fcpbridge-licence",
             "fcpbridge-caption-coverage"})

    def test_warn_report(self):
        rows = clips()
        rows[0]["label"] = ""
        report = report_of(bundle(clips=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["ok"])

    def test_bad_and_duplicate_clip_block(self):
        rows = clips()
        rows[1]["role"] = "hologram"
        self.assertIn("fcpbridge-bad-clip",
                      codes_of(bundle(clips=rows)))
        rows = clips()
        rows[1]["id"] = "open"
        self.assertIn("fcpbridge-bad-clip",
                      codes_of(bundle(clips=rows)))

    def test_bad_rational_block(self):
        rows = clips()
        rows[0]["start"] = "0.0"
        self.assertIn("fcpbridge-bad-rational",
                      codes_of(bundle(clips=rows)))
        rows = clips()
        rows[0]["duration"] = "72/0 s"
        self.assertIn("fcpbridge-bad-rational",
                      codes_of(bundle(clips=rows)))

    def test_unaligned_block(self):
        rows = clips()
        rows[0]["duration"] = "1/7 s"
        rows[1]["start"] = "1/7 s"
        self.assertIn("fcpbridge-unaligned",
                      codes_of(bundle(clips=rows)))

    def test_tiling_and_duration_block(self):
        rows = clips()
        rows[1]["start"] = "7/2 s"
        rows[1]["duration"] = "84/24 s"
        self.assertIn("fcpbridge-tiling",
                      codes_of(bundle(clips=rows)))
        self.assertIn(
            "fcpbridge-bad-duration",
            codes_of(bundle(duration_s=13.0)))

    def test_bad_source_block(self):
        for key, value in (
                ("path", "/elsewhere/project.fcpxml"),
                ("sha256", "nope"),
                ("fcpxml_version", "2.0"),
                ("parser", "xml"),
                ("private_api", True)):
            source = dict(bundle()["source"])
            source[key] = value
            self.assertIn(
                "fcpbridge-bad-source",
                codes_of(bundle(source=source)), key)
        self.assertIn("fcpbridge-bad-source",
                      codes_of(bundle(source=None)))

    def test_bad_write_and_seq_block(self):
        rows = writes()
        rows[0]["op"] = "explode"
        self.assertIn("fcpbridge-bad-write",
                      codes_of(bundle(writes=rows)))
        rows = writes()
        rows[1]["seq"] = 9
        self.assertIn("fcpbridge-bad-seq",
                      codes_of(bundle(writes=rows)))
        self.assertIn("fcpbridge-bad-write",
                      codes_of(bundle(writes=[])))

    def test_bad_chain_block(self):
        rows = writes()
        rows[1]["expected_sha256"] = "f" * 64
        self.assertIn("fcpbridge-bad-chain",
                      codes_of(bundle(writes=rows)))
        rows = writes()
        rows[0]["expected_sha256"] = "f" * 64
        self.assertIn("fcpbridge-bad-chain",
                      codes_of(bundle(writes=rows)))

    def test_not_undoable_and_unsandboxed_block(self):
        rows = writes()
        rows[0]["undoable"] = False
        self.assertIn("fcpbridge-not-undoable",
                      codes_of(bundle(writes=rows)))
        rows = writes()
        rows[0]["path"] = "/sandbox/../etc/x.fcpxml"
        self.assertIn("fcpbridge-unsandboxed-write",
                      codes_of(bundle(writes=rows)))

    def test_quote_blocks(self):
        quotes = copy.deepcopy(bundle()["quotes"])
        quotes[0]["quoted_cost"] = -1
        self.assertIn("fcpbridge-bad-quote",
                      codes_of(bundle(quotes=quotes)))
        quotes = copy.deepcopy(bundle()["quotes"])
        quotes[0]["quoted_cost"] = 9.0
        self.assertIn("fcpbridge-over-cap",
                      codes_of(bundle(quotes=quotes)))
        quotes = copy.deepcopy(bundle()["quotes"])
        quotes[0]["confirmed"] = False
        self.assertIn("fcpbridge-unconfirmed",
                      codes_of(bundle(quotes=quotes)))
        quotes = copy.deepcopy(bundle()["quotes"])
        quotes[0]["actual_cost"] = 3.0
        self.assertIn("fcpbridge-over-actual",
                      codes_of(bundle(quotes=quotes)))
        self.assertIn(
            "fcpbridge-over-cap",
            codes_of(bundle(per_call_cap=None)))

    def test_review_and_unreviewed_deliver_block(self):
        review = {"filmstrip_frames": [99],
                  "verdict": "fail", "reviewer": ""}
        codes = codes_of(bundle(review=review))
        self.assertIn("fcpbridge-bad-review", codes)
        self.assertIn("fcpbridge-unreviewed-deliver",
                      codes)
        self.assertIn("fcpbridge-bad-review",
                      codes_of(bundle(review=None)))

    def test_export_and_verification_block(self):
        exports = [{"kind": "mov", "hash": "x"}]
        codes = codes_of(bundle(exports=exports))
        self.assertIn("fcpbridge-bad-export", codes)
        self.assertIn("fcpbridge-missing-mp4", codes)
        self.assertIn("fcpbridge-missing-fcpxml",
                      codes)
        self.assertIn("fcpbridge-unverified", codes)
        exports = [{"kind": "mp4", "hash": "e-mp4",
                    "fps": 24}]
        self.assertIn(
            "fcpbridge-missing-fcpxml",
            codes_of(bundle(exports=exports)))
        self.assertIn(
            "fcpbridge-unverified",
            codes_of(bundle(
                verification={"verified": True,
                              "frames": 1,
                              "hash": "e-mp4"})))

    def test_probe_mismatch_and_unknown_block(self):
        probes = [{"t_s": 1.5,
                   "expect_clip": "bell",
                   "expect_role": "video"}]
        self.assertIn("fcpbridge-probe-mismatch",
                      codes_of(bundle(probes=probes)))
        probes = [{"t_s": 99.0,
                   "expect_clip": "open"}]
        self.assertIn("fcpbridge-probe-unknown",
                      codes_of(bundle(probes=probes)))

    def test_big_and_outside_caption_block(self):
        captions = [{"start_s": 0.0, "end_s": 12.0,
                     "text": "x" * 43}]
        self.assertIn("fcpbridge-big-caption",
                      codes_of(bundle(
                          captions=captions)))
        captions = [{"start_s": 11.0, "end_s": 13.0,
                     "text": "late"}]
        self.assertIn("fcpbridge-caption-outside",
                      codes_of(bundle(
                          captions=captions)))

    def test_fast_caption_warns_alone(self):
        captions = copy.deepcopy(bundle()["captions"])
        captions[0]["text"] = "one two three four five"
        captions[0]["end_s"] = 1.0
        report = report_of(bundle(captions=captions))
        self.assertIn("fcpbridge-fast-caption",
                      report["by_code"])

    def test_board_and_status_block(self):
        self.assertIn("fcpbridge-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("fcpbridge-status-unknown",
                      codes_of(bundle(status="weird")))
        self.assertIn("fcpbridge-output-failed",
                      codes_of(bundle(status="failed")))

    def test_licence_and_invalid_block(self):
        self.assertIn("fcpbridge-licence",
                      codes_of(bundle(licence="MIT")))
        self.assertIn("fcpbridge-invalid-input",
                      codes_of(bundle(clips="nope")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("fcpbridge-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT", captions=[])
        data["accepted"] = [
            {"code": "fcpbridge-licence",
             "reason": "declared for the test"}]
        report = report_of(data)
        self.assertEqual(report["errors"], 1)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        coverage = fcpbridge.fcpbridge_coverage()
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "timeline", "source",
             "journal", "generation", "review",
             "ship"])

    def test_text_and_check(self):
        plan = fcpbridge.fcpbridge_plan(bundle())
        check = fcpbridge.fcpbridge_check(plan)
        self.assertTrue(check["ok"])
        text = fcpbridge.fcpbridge_text(plan)
        self.assertIn("fcpbridge_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_handler_measure_and_declared(self):
        handler = fcpbridge.HANDLERS["film.fcpbridge"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["fcpbridge_ready"])
        self.assertEqual(
            measured["rendered"]["sha256"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = fcpbridge.HANDLERS["film.fcpbridge"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/fcpbridge_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 329)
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
            report_sha(demo["fcpbridge_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["fcpbridge_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["fcpbridge_failure"]),
            BAD_SHA)


class FcpbridgeRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.fcpbridge",
                      fcpbridge.HANDLERS)
        self.assertIn("film.fcpbridge", fcpbridge.INFO)
        self.assertEqual(len(core.HANDLERS), 329)
        plan_dict = core.plan(
            "جسر FCPXML زمن كسري دفتر كتابات "
            "fcpbridge fcp-mcp-server")
        ids = [s["id"] for s in plan_dict["steps"]]
        self.assertIn("film.fcpbridge", ids)


class FcpbridgeExtraTests(unittest.TestCase):
    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = fcpbridge.fcpbridge_compile(*args,
                                          **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = clips()
        snapshot = copy.deepcopy(rows)
        fcpbridge.fcpbridge_compile(
            "fcpbridge-demo", rows, writes(),
            **fcpbridge._fcpbridge_kwargs(bundle()))
        self.assertEqual(rows, snapshot)

    def test_probe_states(self):
        args, kwargs = args_kwargs()
        out = fcpbridge.fcpbridge_compile(*args,
                                          **kwargs)
        self.assertTrue(all(r["passed"]
                            for r in out["probes"]))

    def test_duration_derived_from_clips(self):
        args, kwargs = args_kwargs()
        kwargs["duration_s"] = None
        out = fcpbridge.fcpbridge_compile(*args,
                                          **kwargs)
        self.assertEqual(out["duration_s"], 12.0)
        self.assertTrue(out["stats"]["ship_ready"])


if __name__ == "__main__":
    unittest.main()
