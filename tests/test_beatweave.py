"""اختبارات بوابة film.beatweave (نسج نبضات
الاستمرارية، run160).

نبضات وفحوص إثبات القلم الحي نفسها
(beatweave-demo: 4 نبضات، 10 فحوص، 6 أقسام،
12 ثانية)؛ حقائق الإثبات معاد إنتاجها: أقسام
مغطاة 6/6، مقبولة 5 ومنجزة 5، لا دليل مفقود
ولا مفتوح عالٍ، جاهز للشحن، تعليقات 100%.
التجميع 4f667279… والجيدة 5c1c7e20…
والسيئة 4dacba49… (رخصة Apache-2.0 وتعليقات
فارغة، خطآن) والتحذيرية 47e0f952… (فحص
مرفوض c10) وat(b1) ‏15bddea2… وSVG
‏05d5b87d… والفصول 75106d00… والبيان
9048e270… وتصدير JSON ‏ef1ccf97… وCSV
‏936505f0… وتقرير القلم b6e023ff… وdemo
القلم d253bb9f… كلها مطابقة للقلم. PNG الخام
80b2b141… وورقة القلم المنشورة مركّبة
7d3d1ba4….
"""
import copy
import hashlib
import json
import unittest

from white_rose import beatweave, core

GOOD_SHA = ("5c1c7e20fd6db7c0b008aeaa64f55b092847"
            "9a5fc1e0ec0957726538730217ff")
BAD_SHA = ("4dacba49a1fb5575faaeee352eceb39f120b"
           "85bddcec0cbb184d078c0e9a4782")
WARN_SHA = ("47e0f95265bd52708bdd4938a81869b9ad4"
            "1a14ac1c2af7011a6ee8cbcb05bac")
COMPILE_SHA = ("4f667279293ae478ad1925c5619c648e6"
               "1d396350e27b9c1065ad6f5347d7e46")
AT_SHA = ("15bddea29ddf66c769bdee2eeeec4b6b16a14"
          "8be41cfc45159b17655f40dcdf9")
SVG_SHA = ("05d5b87d3b9586d1131df484aba918e4a1e8"
           "7c2cd929e366af30cc927c00631a")
CHAPTERS_SHA = ("75106d00430755103073e9ebe567581e"
                "4de08be3a04ae157e253c4381b3329dd")
MANIFEST_SHA = ("9048e2706bb135d52804dad42ea0ad3a"
                "2f39c1f12f4c69bc22450e0bae1ee851")
EXPORT_JSON_SHA = ("ef1ccf97dad37419ae564a1604fa8"
                   "e464893018e8f2158e9b8173fa0f10"
                   "c9154")
EXPORT_CSV_SHA = ("936505f0514139fa41ed42309fbf40"
                  "cf90681ec152b537f1ad1b967ba105"
                  "cbc6")
PNG_SHA = ("80b2b141d4178e45a098456291c4e38248ef"
           "122026d1ac91c66ef2e05bdd28ce")


def beats():
    return [
        {"id": "b1", "label": "dawn harbour",
         "text": "Dawn light spills over the "
                 "harbour and the brass lantern "
                 "swings."},
        {"id": "b2", "label": "wet stones",
         "text": "She crosses the wet stones in "
                 "a burgundy coat, braid over one "
                 "shoulder."},
        {"id": "b3", "label": "gull and bell",
         "text": "A gull cries overhead while "
                 "the boat bell rings twice."},
        {"id": "b4", "label": "wide settle",
         "text": "The camera settles wide as "
                 "harbour lamps fade into "
                 "morning."}]


def checks():
    spec = [
        ("c1", "b1", "lighting", "sara", "done",
         "high", "Dawn light spills"),
        ("c2", "b1", "props", "mina", "done",
         "high", "brass lantern"),
        ("c3", "b2", "wardrobe", "mina",
         "accepted", "medium", "burgundy coat"),
        ("c4", "b2", "blocking", "omar", "done",
         "medium", "crosses the wet stones"),
        ("c5", "b3", "sound", "sara", "done",
         "high", "boat bell rings twice"),
        ("c6", "b3", "props", "omar", "accepted",
         "low", "boat bell"),
        ("c7", "b4", "camera", "omar", "done",
         "medium", "camera settles wide"),
        ("c8", "b4", "lighting", "sara",
         "accepted", "low", "harbour lamps fade"),
        ("c9", "b1", "camera", "omar", "accepted",
         "low", "over the harbour"),
        ("c10", "b3", "blocking", "mina",
         "accepted", "low", "gull cries overhead")]
    return [{"id": cid, "beat": beat,
             "department": dept, "owner": owner,
             "status": status, "severity": severity,
             "evidence": evidence, "note": ""}
            for cid, beat, dept, owner, status,
            severity, evidence in spec]


def departments():
    return ["props", "lighting", "blocking",
            "wardrobe", "sound", "camera"]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "the harbour wakes at dawn"},
            {"start_s": 6, "end_s": 12,
             "text": "every line tells a story"}]


def bundle(**over):
    data = {"board": {"name": "beatweave-demo"},
            "licence": "contract-only",
            "title": "beatweave-demo",
            "beats": beats(),
            "checks": checks(),
            "duration_s": 12.0,
            "departments": departments(),
            "required_departments": [
                "props", "lighting", "sound"],
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            beatweave.beatweave_compile(
                data["title"], data["beats"],
                data["checks"], data["duration_s"],
                departments=data.get("departments"),
                required_departments=data.get(
                    "required_departments"),
                captions=data.get("captions"))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("beatweave-demo", beats(), checks(),
             12.0),
            {"departments": departments(),
             "required_departments": [
                 "props", "lighting", "sound"],
             "captions": captions()})


def report_of(data):
    return beatweave.beatweave_report(
        beatweave.beatweave_plan(data))


def codes_of(data):
    return {f["code"] for f in
            beatweave.beatweave_check(
                beatweave.beatweave_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class BeatweaveCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = beatweave.beatweave_compile(
            *args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["beats"], 4)
        self.assertEqual(st["checks"], 10)
        self.assertEqual(st["departments"], 6)
        self.assertEqual(st["covered_departments"], 6)
        self.assertEqual(st["accepted_checks"], 5)
        self.assertEqual(st["done_checks"], 5)
        self.assertEqual(st["open_checks"], 0)
        self.assertEqual(st["evidence_missing"], [])
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_mixes_and_rollups(self):
        args, kwargs = args_kwargs()
        st = beatweave.beatweave_compile(
            *args, **kwargs)["stats"]
        self.assertEqual(st["status_mix"], {
            "accepted": 5, "done": 5})
        self.assertEqual(st["severity_mix"], {
            "high": 3, "low": 4, "medium": 3})
        self.assertEqual(st["department_mix"], {
            "blocking": 2, "camera": 2,
            "lighting": 2, "props": 2,
            "sound": 1, "wardrobe": 1})
        self.assertEqual(
            st["beat_rollup"]["b1"]["checks"], 3)
        self.assertEqual(
            st["department_rollup"]["props"]
            ["beats"], ["b1", "b3"])
        self.assertTrue(
            all(c["evidence_found"]
                for c in beatweave.beatweave_compile(
                    *args, **kwargs)["checks"]))

    def test_at_beat_department_summary(self):
        args, kwargs = args_kwargs()
        hit = beatweave.beatweave_at(
            *args, "b1", **kwargs)
        self.assertEqual(hit["beat"]["id"], "b1")
        self.assertEqual(
            [c["id"] for c in hit["checks"]],
            ["c1", "c2", "c9"])
        self.assertEqual(report_sha(hit), AT_SHA)
        dept = beatweave.beatweave_at(
            *args, "props", **kwargs)
        self.assertEqual(dept["department"], "props")
        self.assertEqual(
            [c["id"] for c in dept["checks"]],
            ["c2", "c6"])
        summary = beatweave.beatweave_at(
            *args, "summary", **kwargs)
        self.assertTrue(
            summary["summary"]["ship_ready"])
        self.assertEqual(summary["beat_count"], 4)
        self.assertEqual(summary["check_count"], 10)

    def test_at_unknown(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            beatweave.beatweave_at(
                *args, "z9", **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            beatweave.beatweave_compile(
                "", beats(), checks(), 12.0)
        with self.assertRaises(ValueError):
            beatweave.beatweave_compile(
                "t", beats(), checks(), -1)
        with self.assertRaises(ValueError):
            beatweave.beatweave_compile(
                "t", "nope", checks(), 12.0)
        with self.assertRaises(ValueError):
            beatweave.beatweave_compile(
                "t", beats(), checks(), "soon")

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            beatweave.beatweave_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            beatweave.beatweave_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            beatweave.beatweave_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            beatweave.beatweave_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            beatweave.beatweave_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_sheet_contents(self):
        args, kwargs = args_kwargs()
        self.assertIn('id="beat-b1"',
                      beatweave.beatweave_svg_text(
                          *args, **kwargs))
        chapters = beatweave.beatweave_chapters_text(
            *args, **kwargs)
        self.assertIn("## props (2 checks, 0 open)",
                      chapters)
        self.assertIn('- [x] c1 beat b1 done high',
                      chapters)
        self.assertIn(
            "# beatweave beatweave-demo",
            beatweave.beatweave_manifest_text(
                *args, **kwargs))
        payload = json.loads(
            beatweave.beatweave_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["beats"], 4)
        self.assertEqual(payload["checks"], 10)
        self.assertEqual(
            len(payload["checklist"]["props"]), 2)
        csv_text = \
            beatweave.beatweave_export_csv_text(
                *args, **kwargs)
        self.assertTrue(csv_text.splitlines()[0]
                        .startswith("check,beat,"))
        self.assertTrue(csv_text.splitlines()[-1]
                        .startswith("total,4,10,6,6"))

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = beatweave.beatweave_png_bytes(
            *args, **kwargs)
        self.assertEqual(png[:8],
                         b"\x89PNG\r\n\x1a\n")
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class BeatweaveGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(
            licence="Apache-2.0", captions=[]))
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            {f["code"] for f in report["findings"]},
            {"beatweave-licence",
             "beatweave-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        data_checks = checks()
        data_checks[-1]["status"] = "rejected"
        report = report_of(bundle(checks=data_checks))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_evidence_missing_blocks(self):
        data_checks = checks()
        data_checks[0]["evidence"] = "purple dragon"
        self.assertIn("beatweave-evidence-missing",
                      codes_of(bundle(
                          checks=data_checks)))

    def test_evidence_case_and_space_insensitive(self):
        data_checks = checks()
        data_checks[0]["evidence"] = \
            "  DAWN   light spills "
        self.assertNotIn(
            "beatweave-evidence-missing",
            codes_of(bundle(checks=data_checks)))

    def test_beat_unchecked_and_count_block(self):
        data_checks = [c for c in checks()
                       if c["beat"] != "b4"]
        self.assertIn("beatweave-beat-unchecked",
                      codes_of(bundle(
                          checks=data_checks)))
        self.assertIn(
            "beatweave-beat-count",
            codes_of(bundle(beats=beats()[:1],
                            checks=checks()[:3])))

    def test_required_department_blocks(self):
        data_checks = [c for c in checks()
                       if c["department"] != "sound"]
        codes = codes_of(bundle(checks=data_checks))
        self.assertIn(
            "beatweave-required-department", codes)
        self.assertNotIn(
            "beatweave-department-uncovered", codes)

    def test_uncovered_department_warns(self):
        data_checks = [c for c in checks()
                       if c["department"] != "wardrobe"]
        self.assertIn(
            "beatweave-department-uncovered",
            codes_of(bundle(checks=data_checks)))

    def test_open_high_blocks_open_rest_warns(self):
        data_checks = checks()
        data_checks[0]["status"] = "open"
        self.assertIn("beatweave-open-high",
                      codes_of(bundle(
                          checks=data_checks)))
        data_checks = checks()
        data_checks[5]["status"] = "open"
        codes = codes_of(bundle(checks=data_checks))
        self.assertIn("beatweave-open-checks", codes)
        self.assertNotIn("beatweave-open-high", codes)

    def test_unknown_and_duplicate_block(self):
        data_checks = checks()
        data_checks[0]["beat"] = "ghost"
        self.assertIn("beatweave-unknown-ref",
                      codes_of(bundle(
                          checks=data_checks)))
        data_checks = checks()
        data_checks[1]["id"] = "c1"
        self.assertIn("beatweave-duplicate-id",
                      codes_of(bundle(
                          checks=data_checks)))

    def test_bad_input_and_empty_block(self):
        data_checks = checks()
        data_checks[0]["status"] = "pending"
        self.assertIn("beatweave-bad-input",
                      codes_of(bundle(
                          checks=data_checks)))
        self.assertIn(
            "beatweave-empty",
            codes_of(bundle(beats=[], checks=[])))

    def test_unlabelled_and_no_owner_warn(self):
        data_beats = beats()
        data_beats[0]["label"] = ""
        self.assertIn("beatweave-unlabelled",
                      codes_of(bundle(
                          beats=data_beats)))
        data_checks = checks()
        data_checks[0]["owner"] = ""
        self.assertIn("beatweave-no-owner",
                      codes_of(bundle(
                          checks=data_checks)))

    def test_timeline_outside_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 1,
                 "text": "one two three four five"},
                {"start_s": 6, "end_s": 13,
                 "text": "every line tells a story"}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("beatweave-timeline-outside",
                      codes)
        self.assertIn("beatweave-fast-caption",
                      codes)

    def test_board_and_status_block(self):
        self.assertIn(
            "beatweave-board-undeclared",
            codes_of(bundle(board={})))
        self.assertIn(
            "beatweave-output-failed",
            codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        data = bundle()
        data["beats"] = "nope"
        data["rendered"] = {"stale": True}
        self.assertIn("beatweave-invalid-input",
                      codes_of(data))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn(
            "beatweave-rendered-mismatch",
            codes_of(data))

    def test_waiver_exact_code(self):
        data_checks = checks()
        data_checks[-1]["status"] = "rejected"
        data = bundle(checks=data_checks, accepted=[{
            "code": "beatweave-rejected",
            "reason": "rework scheduled in host"}])
        report = report_of(data)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        coverage = beatweave.beatweave_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(coverage["guarantees"], [
            "declared", "beats", "evidence",
            "departments", "status", "ship",
            "exports"])

    def test_text_and_check(self):
        plan = beatweave.beatweave_plan(bundle())
        text = beatweave.beatweave_text(plan)
        self.assertIn("beatweave: 0 error(s)", text)
        check = beatweave.beatweave_check(plan)
        self.assertTrue(check["ok"])
        self.assertTrue(check["beatweave_ready"])

    def test_handler_measure_and_declared(self):
        handler = beatweave.HANDLERS[
            "film.beatweave"]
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
        handler = beatweave.HANDLERS[
            "film.beatweave"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/beatweave_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 282)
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
            report_sha(demo["beatweave_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["beatweave_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["beatweave_failure"]),
            BAD_SHA)


class BeatweaveRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.beatweave",
                      beatweave.HANDLERS)
        self.assertIn("film.beatweave",
                      beatweave.INFO)
        if "film.beatweave" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 284)
            plan = core.plan(
                "نسج نبضات استمرارية نبضة فحوص "
                "أقسام دليل مقتبس تجميعات قائمة "
                "فحص beatweave beat continuity "
                "weave checks departments evidence "
                "quote rollup checklist storyboard "
                "ship")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.beatweave", ids)


class BeatweaveExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = captions()[:1]
        out = beatweave.beatweave_compile(
            *args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_status_and_severity_aliases(self):
        data_checks = checks()
        data_checks[0]["status"] = "complete"
        data_checks[0]["severity"] = "critical"
        data_checks[1]["beat_id"] = \
            data_checks[1].pop("beat")
        data_checks[1]["dept"] = \
            data_checks[1].pop("department")
        data_checks[1]["quote"] = \
            data_checks[1].pop("evidence")
        out = beatweave.beatweave_compile(
            "t", beats(), data_checks, 12.0,
            departments=departments(),
            required_departments=[
                "props", "lighting", "sound"],
            captions=captions())
        self.assertTrue(out["stats"]["ship_ready"])

    def test_no_captions_zero_coverage(self):
        args, kwargs = args_kwargs()
        del kwargs["captions"]
        out = beatweave.beatweave_compile(
            *args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_default_departments(self):
        out = beatweave.beatweave_compile(
            "t", beats(), checks(), 12.0,
            captions=captions())
        self.assertEqual(
            out["stats"]["departments"], 7)
        self.assertEqual(
            out["stats"][
                "departments_without_coverage"],
            ["other"])

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)

    def test_duplicate_beat_blocks(self):
        data_beats = beats()
        data_beats[1]["id"] = "b1"
        self.assertIn("beatweave-duplicate-id",
                      codes_of(bundle(
                          beats=data_beats)))

    def test_duplicate_label_warns(self):
        data_beats = beats()
        data_beats[1]["label"] = \
            data_beats[0]["label"]
        self.assertIn(
            "beatweave-duplicate-label",
            codes_of(bundle(beats=data_beats)))

    def test_status_unknown_blocks(self):
        self.assertIn(
            "beatweave-status-unknown",
            codes_of(bundle(status="shipped")))


if __name__ == "__main__":
    unittest.main()
