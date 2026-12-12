"""اختبارات بوابة film.threegate (بوابات المخرج
الثلاث).

مقطع إثبات القلم الحي نفسه (threegate-demo:
3 بطاقات مفهوم باختيار c2، 4 لقطات بإطار
مفتاحي ومأخذ على 12 ثانية، 4 إشارات صوت أولًا
تعليقها 0، فحص ذاتي 20/20، مراجعة 8 محاور
متوسطها 7.75، مسودة بورقة اتصال وأقل ما يعجب،
مجسّات 3/3، تعليقات تغطية 100%)؛ حقائق
الإثبات معاد إنتاجها: عند 7.5 اللقطة s3
والمأخذ harbour gate وتقدم 0.5 وإشارة v2 وكلمة
harbour، جاهز للشحن. التجميع 8527ec37… والجيدة
b893666e… والسيئة 2ee4b2c8… (رخصة MIT
وتعليقات فارغة، خطآن) والتحذيرية b5fe4c56…
(فحص بلا وسم) وat 7.5 ‏50334824… وSVG
‏0ac18252… والفصول 9deb8dc9… والبيان
6b6992d7… وتصدير JSON ‏38d35ca7… وCSV
‏7ccb917b… وتقرير القلم 39e4adff… وdemo القلم
682e4d7c… كلها مطابقة للقلم. PNG الخام
36610ec4… وورقة القلم المنشورة مركّبة
3a2c90db….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, threegate

GOOD_SHA = ("b893666e7836920bf718fa4ebcb5346833c600fa8"
            "bf06d3bec69f0064039491f")
BAD_SHA = ("2ee4b2c861e604aea20e7e4249cac10bd82238a1c"
           "6653158f8ba94a3690d0586")
WARN_SHA = ("b5fe4c56c3384b77a07a9e3193d669399311a7f1"
            "0fe17fa30afdfd5a5d5c18d2")
COMPILE_SHA = ("8527ec37a4ee1e2fa0a385bc8cac84210c6ee61"
               "c9f334ab49934a2251973d4ac")
AT_SHA = ("503348249a6469fcd6b2cbccb97c4f25a5ea7042b7"
          "40680eaf142e9e4d8fd38b")
SVG_SHA = ("0ac18252cfd2a0fd52f0b3d393423fbcdeb86c0c87"
           "35e80669bfd8d7c2319e60")
CHAPTERS_SHA = ("9deb8dc9569672d92c43d80694ea24692e1f7"
                "19f439e9669b82a107dccc2a866")
MANIFEST_SHA = ("6b6992d70696024436878c8d53ff6d7b20c2d"
                "800723845679c7c9a4119faa065")
EXPORT_JSON_SHA = ("38d35ca782e0cfa2037347f367c725c4a07"
                   "99e481d80adc305a0ca622874c18f")
EXPORT_CSV_SHA = ("7ccb917b2f0a1012506c8ceacda1395ee08"
                  "2067ae45bd7ad056cbdbef35705e8")
PNG_SHA = ("36610ec495022eea0affa49287d5a415c90ee68a8"
           "dd50f5dd4663ff4f040d9c6")


def cards():
    return [
        {"id": "c1", "label": "Harbour dawn",
         "hook": "the harbour wakes in one breath",
         "idea": "dawn over paper boats",
         "look": "ink wash", "frame": True,
         "picked": False},
        {"id": "c2", "label": "Paper harbour",
         "hook": "a paper boat outruns the tide",
         "idea": "one boat, three gates, home",
         "look": "cut paper", "frame": True,
         "picked": True},
        {"id": "c3", "label": "Night harbour",
         "hook": "lamps count the returning boats",
         "idea": "night tally of boats",
         "look": "chalkboard", "frame": True,
         "picked": False}]


def shots():
    return [
        {"id": "s1", "label": "Launch", "start_s": 0,
         "end_s": 3, "keyframe": True,
         "takeaway": "the boat leaves"},
        {"id": "s2", "label": "Tide", "start_s": 3,
         "end_s": 6, "keyframe": True,
         "takeaway": "the tide pushes back"},
        {"id": "s3", "label": "Gate", "start_s": 6,
         "end_s": 9, "keyframe": True,
         "takeaway": "the harbour gate opens"},
        {"id": "s4", "label": "Home", "start_s": 9,
         "end_s": 12, "keyframe": True,
         "takeaway": "the boat is home"}]


def cues():
    return [
        {"id": "v1", "label": "Voice launch",
         "kind": "voice", "start_s": 0, "end_s": 3},
        {"id": "b1", "label": "Beat tide",
         "kind": "beat", "start_s": 3, "end_s": 6},
        {"id": "v2", "label": "Voice gate",
         "kind": "voice", "start_s": 6, "end_s": 9},
        {"id": "m1", "label": "Music home",
         "kind": "music", "start_s": 9, "end_s": 12}]


def checks():
    return [{"id": "k%02d" % (i + 1),
             "label": "check %d" % (i + 1),
             "scene": "s%d" % (i % 4 + 1),
             "status": "pass", "fix": ""}
            for i in range(20)]


def review():
    axes = ("idea", "look", "hook", "sound", "pace",
            "clarity", "craft", "ending")
    scores = (8, 7, 8, 9, 7, 8, 7, 8)
    return [{"axis": a, "score": s}
            for a, s in zip(axes, scores)]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "a paper boat outruns the tide"},
            {"start_s": 6, "end_s": 12,
             "text": "the harbour gate opens home"}]


def probes():
    return [{"t_s": 1.5, "expect_shot": "s1"},
            {"t_s": 4.5, "expect_shot": "s2"},
            {"t_s": 7.5, "expect_shot": "s3"}]


def bundle(**over):
    data = {"board": {"name": "threegate-demo"},
            "licence": "contract-only",
            "title": "threegate-demo",
            "cards": cards(), "shots": shots(),
            "duration_s": 12.0, "fps": 30,
            "cues": cues(), "sound_first": True,
            "heavy_3d": False, "paid_service": False,
            "gate2_approved": False,
            "checks": checks(), "review": review(),
            "draft": {"contact_sheet": True,
                      "least_liked": "tide shot drags",
                      "versions": []},
            "probes": probes(),
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = threegate.threegate_compile(
            data["title"], data["cards"],
            data["shots"], data["duration_s"],
            **threegate._threegate_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    data = bundle()
    return ((data["title"], data["cards"],
             data["shots"], data["duration_s"]),
            threegate._threegate_kwargs(data))


def report_of(data):
    return threegate.threegate_report(
        threegate.threegate_plan(data))


def codes_of(data):
    return {f["code"] for f in threegate.threegate_check(
        threegate.threegate_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class ThreegateCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = threegate.threegate_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["cards"], 3)
        self.assertEqual(st["shots"], 4)
        self.assertEqual(out["frames"], 360)
        self.assertEqual(out["picked_card"], "c2")
        self.assertEqual(st["max_hang_s"], 0.0)
        self.assertEqual(st["checks_passed"], 20)
        self.assertEqual(st["review_mean"], 7.75)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_gate2_rule_measured(self):
        args, kwargs = args_kwargs()
        kwargs["heavy_3d"] = True
        out = threegate.threegate_compile(*args, **kwargs)
        self.assertTrue(out["gate2_required"])
        self.assertTrue(out["stats"]["gate2_missing"])
        self.assertFalse(out["stats"]["ship_ready"])

    def test_hang_measured(self):
        rows = shots()
        rows[1]["start_s"] = 3.4
        rows[0]["end_s"] = 3.4
        out = threegate.threegate_compile(
            "t", cards(), rows, 12.0,
            **threegate._threegate_kwargs(bundle()))
        self.assertIn("s2", out["stats"]["hang_block"])

    def test_at_7_5_state(self):
        args, kwargs = args_kwargs()
        hit = threegate.threegate_at(*args, 7.5, **kwargs)
        self.assertEqual(hit["sha256"], AT_SHA)
        self.assertEqual(hit["shot_id"], "s3")
        self.assertEqual(hit["progress"], 0.5)
        self.assertEqual(hit["cues"], ["v2"])
        self.assertEqual(hit["caption"]["word"],
                         "harbour")
        self.assertEqual(hit["picked_card"], "c2")
        self.assertEqual(hit["review_mean"], 7.75)
        self.assertEqual(hit["checks_passed"], 20)

    def test_at_end_and_caption_word(self):
        args, kwargs = args_kwargs()
        hit = threegate.threegate_at(*args, 12.0, **kwargs)
        self.assertEqual(hit["shot_id"], "s4")

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        first = threegate.threegate_at(*args, 5.0,
                                       **kwargs)
        threegate.threegate_at(*args, 1.0, **kwargs)
        again = threegate.threegate_at(*args, 5.0,
                                       **kwargs)
        self.assertEqual(first, again)

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            threegate.threegate_at(*args, 13.0, **kwargs)
        with self.assertRaises(ValueError):
            threegate.threegate_at(*args, -1.0, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            threegate.threegate_compile(
                "", cards(), shots(), 12.0)
        with self.assertRaises(ValueError):
            threegate.threegate_compile(
                "t", cards(), shots(), 0)
        with self.assertRaises(ValueError):
            threegate.threegate_compile(
                "t", "nope", shots(), 12.0)
        with self.assertRaises(ValueError):
            threegate.threegate_compile(
                "t", ["nope"], shots(), 12.0)
        with self.assertRaises(ValueError):
            threegate.threegate_compile(
                "t", cards(), ["nope"], 12.0)

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            threegate.threegate_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            threegate.threegate_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            threegate.threegate_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            threegate.threegate_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            threegate.threegate_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        payload = json.loads(
            threegate.threegate_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["stats"]["shots"], 4)
        self.assertTrue(payload["stats"]["ship_ready"])
        csv_text = threegate.threegate_export_csv_text(
            *args, **kwargs)
        self.assertIn("s3", csv_text)
        svg = threegate.threegate_svg_text(*args, **kwargs)
        self.assertIn("threegate", svg)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = threegate.threegate_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class ThreegateGateTests(unittest.TestCase):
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
            {"threegate-licence",
             "threegate-caption-coverage"})

    def test_warn_report(self):
        rows = checks()
        rows[-1]["label"] = ""
        report = report_of(bundle(checks=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)

    def test_duplicate_block(self):
        rows = shots()
        rows.append(dict(rows[0]))
        self.assertIn("threegate-duplicate-id",
                      codes_of(bundle(shots=rows)))

    def test_cards_and_pick_block(self):
        rows = cards()
        rows[0]["hook"] = ""
        rows[0]["picked"] = True
        codes = codes_of(bundle(cards=rows))
        self.assertIn("threegate-cards", codes)
        self.assertIn("threegate-pick", codes)

    def test_no_pick_block(self):
        rows = cards()
        for row in rows:
            row["picked"] = False
        self.assertIn("threegate-pick",
                      codes_of(bundle(cards=rows)))

    def test_storyboard_block(self):
        rows = shots()
        rows[0]["keyframe"] = False
        rows[1]["takeaway"] = ""
        self.assertIn("threegate-storyboard",
                      codes_of(bundle(shots=rows)))

    def test_overlap_and_outside_block(self):
        rows = shots()
        rows.append({"id": "extra", "label": "Extra",
                     "start_s": 2, "end_s": 20,
                     "keyframe": True,
                     "takeaway": "extra"})
        codes = codes_of(bundle(shots=rows))
        self.assertIn("threegate-overlap", codes)
        self.assertIn("threegate-outside", codes)

    def test_gate2_block(self):
        self.assertIn("threegate-gate2",
                      codes_of(bundle(heavy_3d=True)))
        self.assertIn("threegate-gate2",
                      codes_of(bundle(paid_service=True)))
        self.assertNotIn(
            "threegate-gate2",
            codes_of(bundle(heavy_3d=True,
                            gate2_approved=True)))

    def test_sound_first_and_hang_block(self):
        self.assertIn(
            "threegate-sound-first",
            codes_of(bundle(sound_first=False)))
        rows = shots()
        rows[1]["start_s"] = 3.4
        rows[0]["end_s"] = 3.4
        self.assertIn("threegate-hang",
                      codes_of(bundle(shots=rows)))
        rows = shots()
        rows[1]["start_s"] = 3.1
        rows[0]["end_s"] = 3.1
        self.assertIn("threegate-hang-warn",
                      codes_of(bundle(shots=rows)))

    def test_checks_and_fix_block(self):
        rows = checks()
        rows[0]["status"] = "fail"
        rows[1]["status"] = "pending"
        codes = codes_of(bundle(checks=rows))
        self.assertIn("threegate-checks", codes)
        self.assertIn("threegate-fix-missing", codes)
        rows[0]["fix"] = "redo the launch"
        self.assertNotIn("threegate-fix-missing",
                         codes_of(bundle(checks=rows)))

    def test_review_block_and_warn(self):
        rows = review()
        rows[0]["score"] = 3
        self.assertIn("threegate-review",
                      codes_of(bundle(review=rows)))
        rows = review()
        for row in rows:
            row["score"] = 6
        self.assertIn("threegate-review-warn",
                      codes_of(bundle(review=rows)))

    def test_draft_block(self):
        self.assertIn(
            "threegate-draft",
            codes_of(bundle(draft={
                "contact_sheet": False,
                "least_liked": "", "versions": []})))
        self.assertNotIn(
            "threegate-draft",
            codes_of(bundle(draft={
                "contact_sheet": True,
                "least_liked": "",
                "versions": ["a", "b"]})))

    def test_probe_mismatch_and_unknown_block(self):
        bad = [{"t_s": 1.5, "expect_shot": "s3"},
               {"t_s": 4.5, "expect_shot": "nope"}]
        codes = codes_of(bundle(probes=bad))
        self.assertIn("threegate-probe-mismatch", codes)
        self.assertIn("threegate-unknown-probe", codes)

    def test_format_and_empty_block(self):
        self.assertIn("threegate-format",
                      codes_of(bundle(fps=12)))
        self.assertIn("threegate-empty",
                      codes_of(bundle(shots=[])))

    def test_gap_and_checks_short_warn(self):
        rows = shots()
        rows[1]["start_s"] = 3.5
        codes = codes_of(bundle(shots=rows,
                                checks=checks()[:10]))
        self.assertIn("threegate-gap", codes)
        self.assertIn("threegate-checks-short", codes)

    def test_timeline_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 20,
                 "text": " ".join(["word"] * 90)}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("threegate-timeline-outside",
                      codes)
        caps = [{"start_s": 0, "end_s": 12,
                 "text": " ".join(["word"] * 60)}]
        self.assertIn("threegate-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_board_and_status_block(self):
        self.assertIn("threegate-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("threegate-output-failed",
                      codes_of(bundle(status="failed")))
        self.assertIn("threegate-status-unknown",
                      codes_of(bundle(status="maybe")))

    def test_invalid_input_blocks(self):
        self.assertIn("threegate-invalid-input",
                      codes_of(bundle(duration_s="soon")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("threegate-rendered-mismatch",
                      codes_of(data))

    def test_bad_input_block(self):
        rows = cues()
        rows[0]["kind"] = "siren"
        self.assertIn("threegate-bad-input",
                      codes_of(bundle(cues=rows)))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT", captions=[])
        data["accepted"] = [
            {"code": "threegate-licence",
             "reason": "owner accepted the licence note"},
            {"code": "threegate-caption-coverage",
             "reason": "silent film by design"}]
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(len(report["waived"]), 2)

    def test_coverage_seven(self):
        coverage = threegate.threegate_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "cards", "storyboard",
             "sound", "checks", "draft", "totals"])

    def test_text_and_check(self):
        plan = threegate.threegate_plan(bundle())
        check = threegate.threegate_check(plan)
        self.assertTrue(check["ok"])
        text = threegate.threegate_text(plan)
        self.assertIn("threegate: 0 error(s)", text)
        self.assertIn("SHIPS", text)

    def test_handler_measure_and_declared(self):
        handler = threegate.HANDLERS["film.threegate"]
        data = bundle()
        del data["rendered"]
        measured = handler(data)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["threegate_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertEqual(declared["capability"],
                         "film.threegate")

    def test_handler_rejects(self):
        handler = threegate.HANDLERS["film.threegate"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/threegate_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 295)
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
            report_sha(demo["threegate_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["threegate_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["threegate_failure"]),
            BAD_SHA)


class ThreegateRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.threegate", threegate.HANDLERS)
        self.assertIn("film.threegate", threegate.INFO)
        if "film.threegate" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 323)
            plan = core.plan(
                "بوابات مخرج ثلاث بطاقات مفهوم اختيار "
                "ستوري بورد صوت أولا فحص ذاتي مراجعة "
                "مسودة ورقة اتصال threegate director "
                "gates concept cards storyboard sound "
                "first self-check review draft "
                "openvideoharness")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.threegate", ids)


class ThreegateExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = captions()[:1]
        out = threegate.threegate_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_no_captions_zero_coverage(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = []
        out = threegate.threegate_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)

    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = threegate.threegate_compile(*args, **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = shots()
        snapshot = copy.deepcopy(rows)
        threegate.threegate_compile(
            "threegate-demo", cards(), rows, 12.0,
            **threegate._threegate_kwargs(bundle()))
        self.assertEqual(rows, snapshot)

    def test_versions_draft_ready(self):
        data = bundle(draft={"contact_sheet": True,
                             "least_liked": "",
                             "versions": ["a", "b", "c"]})
        self.assertTrue(report_of(data)["ok"])

    def test_long_film_gate2(self):
        rows = shots()
        for row in rows:
            row["start_s"] *= 10
            row["end_s"] *= 10
        caps = [{"start_s": 0, "end_s": 120,
                 "text": "a paper boat"}]
        codes = codes_of(bundle(shots=rows,
                                duration_s=120.0,
                                captions=caps))
        self.assertIn("threegate-gate2", codes)


if __name__ == "__main__":
    unittest.main()
