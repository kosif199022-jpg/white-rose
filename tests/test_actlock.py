"""اختبارات بوابة film.actlock (قفل فصول مقطع
المستودع، run170).

مقطع إثبات القلم الحي نفسه (actlock-demo: جملة
قصة 12 كلمة، 4 فصول pain/move/twist/payoff
مجمّدة تُبلّط 45 ثانية، 3 أرقام مصدرية معروضة
حرفيًا، مجسّات 3/3، تعليقات 100%، حزمة
html/mp4/gif، هدف 45)؛ حقائق الإثبات معاد
إنتاجها: عند 28 الفصل a3 twist مجمّد بتقدم
0.5، جاهز للشحن. التجميع af87ed6a… والجيدة
37148eb1… والسيئة 9fbf3e44… (رخصة MIT
وتعليقات فارغة، خطآن) والتحذيرية 3aeb5bd0…
(فصل أخير بلا وسم) وat 28 ‏d2fc7493… وSVG
‏fea8a931… والفصول 0b85860c… والبيان
2dd48eae… وتصدير JSON ‏91c0d2f3… وCSV
‏fd79f990… وتقرير القلم c44c42c9… وdemo
القلم 26597772… كلها مطابقة للقلم. PNG الخام
6b9931a6… وورقة القلم المنشورة مركّبة
5e77e8d9….
"""
import copy
import hashlib
import json
import unittest

from white_rose import actlock, core

GOOD_SHA = ("37148eb11be57a4868022ff12d6f48c13c68c"
            "76ce898367d600eb585dd1edbdf")
BAD_SHA = ("9fbf3e4425c916effc0a4526d55b2a2c2ba2807"
           "4f1247ff5c3e828331220fb31")
WARN_SHA = ("3aeb5bd04fbcfbe189645c9e463c8b75d10e88"
            "a08833926bc961663e40501172")
COMPILE_SHA = ("af87ed6ac54fab0b8159d6dc50601ba0fabb"
               "8c6f48d5ec3a3c136f12c7043045")
AT_SHA = ("d2fc74934b05daee349946ca50b9cadf42b5fb9"
          "2b7d75a34cabec984cdf79673")
SVG_SHA = ("fea8a931e8fd42d1a09c81c7358574c96ea3733"
           "bb9b9386f7854ceec2054902f")
CHAPTERS_SHA = ("0b85860c0d7fff700aacc97703e05600ba"
                "520c9e0d2948de3560c44bedb6338f")
MANIFEST_SHA = ("2dd48eae427a6fadfddc2cf190c6232e9e0"
                "8b4662413fbf00ae8d459a328a2a6")
EXPORT_JSON_SHA = ("91c0d2f39f880662209e9ae1868fb852e"
                   "563b3a585a34558b1d6c0e1f02ad9e7")
EXPORT_CSV_SHA = ("fd79f9901e45d46c35249c282042f5d16f"
                  "f7c7854bd1c8cc39c0c3fc9ff40b9a")
PNG_SHA = ("6b9931a629f5e2b00ec63f669e82d505a16d31c"
           "30e0c2964e953c09b63b55b08")
STORY = ("A stalled queue moves, reveals a hidden "
         "map, and ships itself clean.")


def acts():
    rows = [
        ("a1", "The pain", "pain", 0.0, 10.0,
         "a queue of files piles up and stalls"),
        ("a2", "The move", "move", 10.0, 22.0,
         "one command sweeps the queue clean"),
        ("a3", "The twist", "twist", 22.0, 34.0,
         "the clean queue reveals a hidden map"),
        ("a4", "The payoff", "payoff", 34.0, 45.0,
         "the map lights up and ships itself")]
    return [{"id": aid, "label": label, "kind": kind,
             "status": "frozen", "start_s": start,
             "end_s": end, "visual": visual,
             "hash": "h-" + aid,
             "frozen_hash": "h-" + aid,
             "contact_sheet": True,
             "motion_checked": True}
            for aid, label, kind, start, end, visual
            in rows]


def numbers():
    return [
        {"id": "n1", "label": "Tests", "value": "2419",
         "shown": "2419", "source": "engine tests",
         "act": "a4"},
        {"id": "n2", "label": "Acts", "value": "4",
         "shown": "4", "source": "storyboard acts",
         "act": "a2"},
        {"id": "n3", "label": "Seconds", "value": "45",
         "shown": "45", "source": "target_s",
         "act": "a4"}]


def probes():
    return [{"t_s": 5.0, "expect_act": "a1"},
            {"t_s": 28.0, "expect_act": "a3"},
            {"t_s": 45.0, "expect_act": "a4"}]


def captions():
    return [{"start_s": 0.0, "end_s": 15.0,
             "text": "the queue stalls then moves"},
            {"start_s": 15.0, "end_s": 30.0,
             "text": "a hidden map appears inside"},
            {"start_s": 30.0, "end_s": 45.0,
             "text": "the map ships itself clean"}]


def bundle(**over):
    data = {"board": {"name": "actlock-demo"},
            "licence": "contract-only",
            "title": "actlock-demo",
            "acts": acts(), "numbers": numbers(),
            "duration_s": 45.0, "story": STORY,
            "probes": probes(),
            "captions": captions(), "target_s": 45.0,
            "exports": ["html", "mp4", "gif"],
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = actlock.actlock_compile(
            data["title"], data["acts"],
            data["numbers"], data["duration_s"],
            **actlock._actlock_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("actlock-demo", acts(), numbers(), 45.0),
            {"story": STORY, "probes": probes(),
             "captions": captions(), "target_s": 45.0,
             "exports": ["html", "mp4", "gif"]})


def report_of(data):
    return actlock.actlock_report(
        actlock.actlock_plan(data))


def codes_of(data):
    return {f["code"] for f in
            actlock.actlock_check(
                actlock.actlock_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class ActlockCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = actlock.actlock_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["acts"], 4)
        self.assertEqual(st["frozen"], 4)
        self.assertEqual(st["numbers"], 3)
        self.assertEqual(st["sourced"], 3)
        self.assertEqual(st["probes_passed"], 3)
        self.assertEqual(st["coverage"], 1.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_kind_and_status_mix(self):
        args, kwargs = args_kwargs()
        st = actlock.actlock_compile(
            *args, **kwargs)["stats"]
        self.assertEqual(
            st["kind_mix"],
            {"pain": 1, "move": 1, "twist": 1,
             "payoff": 1, "other": 0})
        self.assertEqual(
            st["status_mix"],
            {"draft": 0, "accepted": 0, "frozen": 4})
        self.assertEqual(st["story_words"], 12)
        self.assertTrue(st["kind_order_ok"])
        self.assertEqual(st["missing_kinds"], [])

    def test_at_28_state(self):
        args, kwargs = args_kwargs()
        hit = actlock.actlock_at(*args, 28.0, **kwargs)
        self.assertEqual(report_sha(hit), AT_SHA)
        self.assertEqual(hit["act"], "a3")
        self.assertEqual(hit["kind"], "twist")
        self.assertEqual(hit["progress"], 0.5)

    def test_at_exact_end_is_last_act(self):
        args, kwargs = args_kwargs()
        hit = actlock.actlock_at(*args, 45.0, **kwargs)
        self.assertEqual(hit["act"], "a4")
        self.assertEqual(hit["progress"], 1.0)

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        first = actlock.actlock_at(*args, 13.5, **kwargs)
        actlock.actlock_at(*args, 1.0, **kwargs)
        again = actlock.actlock_at(*args, 13.5, **kwargs)
        self.assertEqual(first, again)

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            actlock.actlock_at(*args, 46.0, **kwargs)
        with self.assertRaises(ValueError):
            actlock.actlock_at(*args, -1.0, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            actlock.actlock_compile(
                "", acts(), numbers(), 45.0)
        with self.assertRaises(ValueError):
            actlock.actlock_compile(
                "t", acts(), numbers(), 0)
        with self.assertRaises(ValueError):
            actlock.actlock_compile(
                "t", "nope", numbers(), 45.0)
        with self.assertRaises(ValueError):
            actlock.actlock_compile(
                "t", ["nope"], numbers(), 45.0)
        with self.assertRaises(ValueError):
            actlock.actlock_compile(
                "t", acts(), ["nope"], 45.0)

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            actlock.actlock_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            actlock.actlock_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            actlock.actlock_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            actlock.actlock_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            actlock.actlock_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        payload = json.loads(
            actlock.actlock_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["acts"], 4)
        self.assertEqual(payload["frozen"], 4)
        self.assertTrue(payload["ship_ready"])
        self.assertEqual(
            len(payload["by_status"]["frozen"]), 4)
        csv_text = actlock.actlock_export_csv_text(
            *args, **kwargs)
        self.assertIn("a3,The twist,twist,frozen",
                      csv_text)
        svg = actlock.actlock_svg_text(*args, **kwargs)
        self.assertIn('id="act-a3"', svg)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = actlock.actlock_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class ActlockGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["ok"])
        self.assertTrue(report["actlock_ready"])

    def test_bad_report(self):
        report = report_of(bundle(
            licence="MIT", captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertFalse(report["actlock_ready"])

    def test_warn_report(self):
        rows = acts()
        rows[-1]["label"] = ""
        report = report_of(bundle(acts=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["actlock_ready"])

    def test_story_missing_blocks(self):
        self.assertIn("actlock-story-missing",
                      codes_of(bundle(story="")))

    def test_story_acts_missing_or_order_blocks(self):
        rows = acts()
        rows[2]["kind"] = "other"
        self.assertIn("actlock-story-acts",
                      codes_of(bundle(acts=rows)))
        rows = acts()
        rows[0]["kind"], rows[1]["kind"] = \
            rows[1]["kind"], rows[0]["kind"]
        self.assertIn("actlock-story-acts",
                      codes_of(bundle(acts=rows)))

    def test_unsourced_and_mismatch_block(self):
        rows = numbers()
        rows[0]["source"] = ""
        self.assertIn("actlock-unsourced",
                      codes_of(bundle(numbers=rows)))
        rows = numbers()
        rows[0]["shown"] = "2400"
        self.assertIn("actlock-number-mismatch",
                      codes_of(bundle(numbers=rows)))

    def test_unknown_act_blocks(self):
        rows = numbers()
        rows[0]["act"] = "a9"
        self.assertIn("actlock-unknown-act",
                      codes_of(bundle(numbers=rows)))

    def test_frozen_changed_blocks(self):
        rows = acts()
        rows[1]["hash"] = "h-changed"
        self.assertIn("actlock-frozen-changed",
                      codes_of(bundle(acts=rows)))
        rows = acts()
        rows[1]["frozen_hash"] = ""
        self.assertIn("actlock-frozen-changed",
                      codes_of(bundle(acts=rows)))

    def test_unchecked_blocks(self):
        rows = acts()
        rows[0]["motion_checked"] = False
        self.assertIn("actlock-unchecked",
                      codes_of(bundle(acts=rows)))

    def test_exports_block(self):
        self.assertIn("actlock-exports",
                      codes_of(bundle(exports=["mp4"])))
        self.assertIn("actlock-exports",
                      codes_of(bundle(exports=["html"])))
        self.assertIn(
            "actlock-exports",
            codes_of(bundle(
                exports=["html", "mp4", "webm"])))

    def test_drift_blocks_and_warns(self):
        self.assertIn("actlock-drift",
                      codes_of(bundle(target_s=30.0)))
        report = report_of(bundle(target_s=40.0))
        self.assertEqual(report["errors"], 0)
        self.assertIn("actlock-drift",
                      {f["code"]
                       for f in report["findings"]})

    def test_overlap_and_no_visual_block(self):
        rows = acts()
        rows[1]["start_s"] = 9.0
        self.assertIn("actlock-overlap",
                      codes_of(bundle(acts=rows)))
        rows = acts()
        rows[0]["visual"] = ""
        self.assertIn("actlock-no-visual",
                      codes_of(bundle(acts=rows)))

    def test_probe_mismatch_and_unknown_block(self):
        self.assertIn(
            "actlock-probe-mismatch",
            codes_of(bundle(probes=[
                {"t_s": 5.0, "expect_act": "a2"}])))
        self.assertIn(
            "actlock-unknown-ref",
            codes_of(bundle(probes=[
                {"t_s": 5.0, "expect_act": "a9"}])))
        self.assertIn(
            "actlock-unknown-ref",
            codes_of(bundle(probes=[
                {"t_s": 50.0, "expect_act": "a1"}])))

    def test_bad_acts_and_numbers_block(self):
        rows = acts()
        rows[0]["kind"] = "hook"
        self.assertIn("actlock-bad-input",
                      codes_of(bundle(acts=rows)))
        rows = numbers()
        rows[0]["value"] = ""
        rows[0]["shown"] = ""
        self.assertIn("actlock-bad-input",
                      codes_of(bundle(numbers=rows)))

    def test_duplicate_and_outside_block(self):
        rows = acts()
        rows[1]["id"] = "a1"
        self.assertIn("actlock-duplicate-id",
                      codes_of(bundle(acts=rows)))
        rows = acts()
        rows[-1]["end_s"] = 50.0
        self.assertIn("actlock-outside",
                      codes_of(bundle(acts=rows)))

    def test_format_and_empty_block(self):
        self.assertIn("actlock-format",
                      codes_of(bundle(target_s=0)))
        self.assertIn("actlock-empty",
                      codes_of(bundle(acts=[])))

    def test_warnings(self):
        rows = acts()
        rows[0]["label"] = rows[1]["label"]
        rows[2]["visual"] = "map appears"
        rows[3]["status"] = "draft"
        codes = codes_of(bundle(
            acts=rows, story="word " * 31))
        self.assertIn("actlock-duplicate-label", codes)
        self.assertIn("actlock-thin-visual", codes)
        self.assertIn("actlock-draft", codes)
        self.assertIn("actlock-story-long", codes)

    def test_gap_and_unsorted_warn(self):
        rows = acts()
        rows[1]["start_s"] = 11.0
        self.assertIn("actlock-gap",
                      codes_of(bundle(acts=rows)))
        rows = list(reversed(acts()))
        self.assertIn("actlock-unsorted",
                      codes_of(bundle(acts=rows)))

    def test_timeline_and_fast_caption(self):
        codes = codes_of(bundle(captions=[
            {"start_s": 0.0, "end_s": 50.0,
             "text": "one two three four five six "
                     "seven eight nine ten eleven "
                     "twelve thirteen fourteen fifteen "
                     "sixteen seventeen eighteen "
                     "nineteen twenty twentyone "
                     "twentytwo twentythree twentyfour "
                     "twentyfive"}]))
        self.assertIn("actlock-timeline-outside", codes)

    def test_board_and_status_block(self):
        self.assertIn("actlock-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("actlock-status-unknown",
                      codes_of(bundle(status="shipped")))
        self.assertIn("actlock-output-failed",
                      codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        data = bundle()
        data["acts"] = "nope"
        data["rendered"] = {"stale": True}
        self.assertIn("actlock-invalid-input",
                      codes_of(data))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("actlock-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT", captions=[])
        data["accepted"] = [
            {"code": "actlock-licence",
             "reason": "owner accepted"}]
        report = report_of(data)
        self.assertEqual(report["errors"], 1)
        self.assertEqual(report["waived"],
                         ["actlock-licence"])

    def test_coverage_seven(self):
        cov = actlock.actlock_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(cov["guarantees"], [
            "declared", "story", "acts", "numbers",
            "freeze", "exports", "totals"])

    def test_text_and_check(self):
        plan = actlock.actlock_plan(bundle())
        text = actlock.actlock_text(plan)
        self.assertIn("SHIPS", text)
        check = actlock.actlock_check(plan)
        self.assertTrue(check["actlock_ready"])
        self.assertTrue(check["complete"])
        self.assertTrue(check["actlock_verified"])

    def test_handler_measure_and_declared(self):
        handler = actlock.HANDLERS["film.actlock"]
        measured = handler({
            "board": {"name": "actlock-demo"},
            "licence": "contract-only",
            "title": "actlock-demo",
            "acts": acts(), "numbers": numbers(),
            "duration_s": 45.0, "story": STORY,
            "probes": probes(),
            "captions": captions(), "target_s": 45.0,
            "exports": ["html", "mp4", "gif"]})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["actlock_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertEqual(declared["capability"],
                         "film.actlock")

    def test_handler_rejects(self):
        handler = actlock.HANDLERS["film.actlock"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/actlock_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 291)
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
            report_sha(demo["actlock_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["actlock_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["actlock_failure"]),
            BAD_SHA)


class ActlockRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.actlock", actlock.HANDLERS)
        self.assertIn("film.actlock", actlock.INFO)
        if "film.actlock" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 367)
            plan = core.plan(
                "قفل فصول مقطع مستودع قصة ألم حركة "
                "انعطافة عائد أرقام مصدرية حرفية "
                "تجميد هاش ورقة اتصال حزمة تصدير "
                "انحراف هدف actlock repo trailer "
                "story sentence pain move twist "
                "payoff acts muted sourced numbers "
                "verbatim frozen hash contact motion "
                "exports drift")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.actlock", ids)


class ActlockExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = captions()[:1]
        out = actlock.actlock_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"],
            round(15.0 / 45.0, 6))

    def test_no_captions_zero_coverage(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = []
        out = actlock.actlock_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)

    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = actlock.actlock_compile(*args, **kwargs)
        self.assertEqual(out["stats"]["probes"], 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = acts()
        snapshot = copy.deepcopy(rows)
        actlock.actlock_compile(
            "actlock-demo", rows, numbers(), 45.0,
            story=STORY, probes=probes(),
            captions=captions(),
            exports=["html", "mp4", "gif"])
        self.assertEqual(rows, snapshot)

    def test_gif_only_bundle_ok(self):
        report = report_of(bundle(
            exports=["html", "gif"]))
        self.assertTrue(report["actlock_ready"])

    def test_other_kind_act_allowed(self):
        rows = acts()
        rows.append({
            "id": "a5", "label": "Logo", "kind": "other",
            "status": "draft", "start_s": 45.0,
            "end_s": 45.0, "visual": "logo holds still "
            "on screen", "hash": "", "frozen_hash": "",
            "contact_sheet": False,
            "motion_checked": False})
        out = actlock.actlock_compile(
            "actlock-demo", rows, numbers(), 45.0,
            story=STORY, probes=probes(),
            captions=captions(),
            exports=["html", "mp4"])
        self.assertEqual(out["stats"]["kind_mix"]
                         ["other"], 1)


if __name__ == "__main__":
    unittest.main()
