"""اختبارات بوابة film.editrun (جولة التحرير
المرحلية).

مقطع إثبات القلم الحي نفسه (editrun-demo: استقبال
4 حقول بمسار talking-head ووصفة harbour-short،
13 مرحلة منجزة بأدلة، خطة plan1 ‏18 قصًا مطبقة
تعديلًا واحدًا قابلًا للتراجع، مكالمات 3/42،
تدقيقان ناجحان، بوابتا مستخدم معتمدتان، 60 ثانية
1800 إطار، مجسّات 2/2، تعليقات تغطية 100%)؛
حقائق الإثبات معاد إنتاجها: عند s6 منجزة بدليل
ev06 وإنجاز حتىها 46.153846% وكلمة before، جاهز
للشحن. التجميع 776770fb… والجيدة a6ac13f5…
والسيئة b9357f98… (رخصة MIT وتعليقات فارغة،
خطآن) والتحذيرية db62e65b… (مرحلة s13 بلا وسم)
وat s6 ‏7de310f9… وSVG ‏88678fef… والفصول
5a42ff26… والبيان ac68911a… وتصدير JSON
‏837446ab… وCSV ‏e5580872… وتقرير القلم
7481c8a7… وdemo القلم 351e4737… كلها مطابقة
للقلم. ورقة القلم المنشورة 120f7fd0….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, editrun

GOOD_SHA = ("a6ac13f5ecb471be0b7ce05afa28d223d2fccc"
            "731db4ad9673ae3a9b8fc3f7b1")
BAD_SHA = ("b9357f98371f1e0baabb8bb334d00cf98779b83"
           "6d3613bdf60ae24f3d9b1f471")
WARN_SHA = ("db62e65b4b0332f142af2b21bc6bf928072b516"
            "bed8f9fa8eed9a0a96a67e7be")
COMPILE_SHA = ("776770fba94fbd1ced37d168cfad9e6c46ab8"
               "69f78114a1a529292320ebf3c9b")
AT_SHA = ("7de310f90e33250765575d8e0d4f9a1f0de654520"
          "e05fbfceab7d5d6d82eb706")
SVG_SHA = ("88678fef92f439ccde5247ef7be1cb3b79e126"
           "8f2f438063af35a597c9b44aec")
CHAPTERS_SHA = ("5a42ff26c8ec1582f51ad52bad79b9f48b74f"
                "cf58d922fdfa8e35f11c48061f6")
MANIFEST_SHA = ("ac68911aaaf1d7ecd921d9c4a100189b341cb"
                "53e2a8085efc2ccddf1c80a4c03")
EXPORT_JSON_SHA = ("837446ab7f47a2da0043c7fb5db2b4a118c2"
                   "18ac43eeee9752649a8100b99595")
EXPORT_CSV_SHA = ("e5580872625443850c9784d2dc9c4eff17f4e"
                  "5f55400ea56c7fcb74f9cf3142b")
PNG_SHA = ("e445e05c83037cbe85244ae974354a0818d5cee8"
           "0634cf0af86af06054907f1c")


def intake():
    fields = []
    for name, label, required in (
            ("goal", "Goal", True),
            ("format", "Format", True),
            ("length", "Length", True),
            ("music", "Music", False)):
        fields.append({"field": name, "label": label,
                       "required": required,
                       "asked_count": 1,
                       "answered": True,
                       "settled": True})
    return {"route": "talking-head",
            "recipe": "harbour-short",
            "fields": fields}


_STAGE_ROWS = [
    ("s1", "Survey footage", "survey"),
    ("s2", "Draft plan", "plan"),
    ("s3", "First draft", "draft"),
    ("s4", "Survey audit", "audit"),
    ("s5", "User gate check", "other"),
    ("s6", "Apply one edit", "apply"),
    ("s7", "Captions", "caption"),
    ("s8", "Titles", "other"),
    ("s9", "Duck music", "mix"),
    ("s10", "Colour pass", "colour"),
    ("s11", "Critic audit", "audit"),
    ("s12", "Final QA", "other"),
    ("s13", "Export final", "export")]


def stages():
    return [{"id": sid, "label": label, "kind": kind,
             "status": "done", "required": True,
             "evidence": {"label": label + " proof",
                          "hash": "ev%02d" % (i + 1)},
             "skip_reason": ""}
            for i, (sid, label, kind)
            in enumerate(_STAGE_ROWS)]


def plan():
    return {"id": "plan1", "cut_count": 18,
            "checked_before_apply": True,
            "check_errors": 0, "applied": True,
            "applied_as_one_edit": True,
            "undoable": True,
            "includes": {"captions": True,
                         "titles": True,
                         "ducking": True},
            "batched_calls": 3,
            "individual_calls": 42}


def audits():
    return [
        {"id": "a1", "kind": "survey",
         "label": "Footage survey", "verdict": "pass",
         "findings": [{"id": "f1", "severity": "minor",
                       "resolved": True,
                       "label": "room tone"}]},
        {"id": "a2", "kind": "critic",
         "label": "Draft critic", "verdict": "pass",
         "findings": []}]


def user_gates():
    return [
        {"id": "g1", "label": "Approve plan",
         "before_stage": "s6", "status": "approved",
         "proceeded": True},
        {"id": "g2", "label": "Approve export",
         "before_stage": "s13", "status": "approved",
         "proceeded": True}]


def captions():
    return [{"start_s": 0.0, "end_s": 30.0,
             "text": "the harbour wakes before dawn"},
            {"start_s": 30.0, "end_s": 60.0,
             "text": "and the boats head home"}]


def probes():
    return [{"stage_id": "s6",
             "expect_status": "done"},
            {"stage_id": "s13",
             "expect_status": "done"}]


def bundle(**over):
    data = {"board": {"name": "editrun-demo"},
            "licence": "contract-only",
            "title": "editrun-demo",
            "intake": intake(), "stages": stages(),
            "duration_s": 60.0, "fps": 30,
            "plan": plan(), "audits": audits(),
            "user_gates": user_gates(),
            "probes": probes(),
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = editrun.editrun_compile(
            data["title"], data["intake"],
            data["stages"],
            **editrun._editrun_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    data = bundle()
    return ((data["title"], data["intake"],
             data["stages"]),
            editrun._editrun_kwargs(data))


def report_of(data):
    return editrun.editrun_report(
        editrun.editrun_plan(data))


def codes_of(data):
    return {f["code"] for f in editrun.editrun_check(
        editrun.editrun_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class EditrunCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = editrun.editrun_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["stages"], 13)
        self.assertEqual(st["stages_done"], 13)
        self.assertEqual(st["checklist_pct"], 100.0)
        self.assertEqual(st["plan_cuts"], 18)
        self.assertEqual(st["call_saving"], 39)
        self.assertEqual(out["frames"], 1800)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_intake_rows(self):
        args, kwargs = args_kwargs()
        out = editrun.editrun_compile(*args, **kwargs)
        self.assertEqual(out["intake"]["route"],
                         "talking-head")
        self.assertEqual(out["stats"]["intake_fields"],
                         4)

    def test_at_s6_state(self):
        args, kwargs = args_kwargs()
        state = editrun.editrun_at(*args, 5, **kwargs)
        self.assertEqual(state["sha256"], AT_SHA)
        self.assertEqual(state["stage"], "s6")
        self.assertEqual(state["evidence_hash"], "ev06")
        self.assertEqual(state["done_up_to"], 6)
        self.assertEqual(state["caption"]["word"],
                         "before")

    def test_at_by_id(self):
        args, kwargs = args_kwargs()
        state = editrun.editrun_at(*args, "s13",
                                   **kwargs)
        self.assertEqual(state["index"], 12)
        self.assertEqual(
            state["checklist_pct_up_to"], 100.0)

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        first = editrun.editrun_at(*args, 5, **kwargs)
        second = editrun.editrun_at(*args, 5, **kwargs)
        self.assertEqual(first, second)

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            editrun.editrun_at(*args, 13, **kwargs)
        with self.assertRaises(ValueError):
            editrun.editrun_at(*args, "nope", **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            editrun.editrun_compile("", intake(),
                                    stages())
        with self.assertRaises(ValueError):
            editrun.editrun_compile("x", "nope",
                                    stages())
        with self.assertRaises(ValueError):
            editrun.editrun_compile("x", intake(),
                                    "nope")

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            editrun.editrun_svg_text(*args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            editrun.editrun_chapters_text(*args,
                                          **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            editrun.editrun_manifest_text(*args,
                                          **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            editrun.editrun_export_json_text(*args,
                                             **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            editrun.editrun_export_csv_text(*args,
                                            **kwargs)), EXPORT_CSV_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        csv_text = editrun.editrun_export_csv_text(
            *args, **kwargs)
        self.assertIn("5,s6,apply,done,True,"
                      "Apply one edit proof,ev06",
                      csv_text)
        chapters = editrun.editrun_chapters_text(
            *args, **kwargs)
        self.assertIn("00:55 s13 Export final export "
                      "done", chapters)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = editrun.editrun_png_bytes(*args, **kwargs)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class EditrunGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["editrun_ready"])
        self.assertEqual(report["errors"], 0)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"editrun-licence",
             "editrun-caption-coverage"})

    def test_warn_report(self):
        rows = stages()
        rows[12]["label"] = ""
        report = report_of(bundle(stages=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["editrun_ready"])

    def test_duplicate_block(self):
        rows = stages()
        rows[1]["id"] = "s1"
        self.assertIn("editrun-duplicate-id",
                      codes_of(bundle(stages=rows)))

    def test_intake_reasked_block(self):
        data = intake()
        data["fields"][0]["asked_count"] = 2
        self.assertIn("editrun-intake",
                      codes_of(bundle(intake=data)))

    def test_intake_unanswered_block(self):
        data = intake()
        data["fields"][0]["answered"] = False
        data["fields"][0]["settled"] = False
        self.assertIn("editrun-intake",
                      codes_of(bundle(intake=data)))

    def test_intake_route_missing_block(self):
        data = intake()
        data["route"] = ""
        self.assertIn("editrun-intake",
                      codes_of(bundle(intake=data)))

    def test_stage_no_evidence_block(self):
        rows = stages()
        rows[0]["evidence"] = {"label": "", "hash": ""}
        self.assertIn("editrun-stages",
                      codes_of(bundle(stages=rows)))

    def test_stage_order_break_block(self):
        rows = stages()
        rows[0]["status"] = "pending"
        self.assertIn("editrun-stages",
                      codes_of(bundle(stages=rows)))

    def test_failed_stage_block(self):
        rows = stages()
        rows[12]["status"] = "failed"
        self.assertIn("editrun-stages",
                      codes_of(bundle(stages=rows)))

    def test_plan_unchecked_block(self):
        data = plan()
        data["checked_before_apply"] = False
        self.assertIn("editrun-plan-check",
                      codes_of(bundle(plan=data)))

    def test_plan_dirty_check_block(self):
        data = plan()
        data["check_errors"] = 1
        self.assertIn("editrun-plan-check",
                      codes_of(bundle(plan=data)))

    def test_plan_not_one_undoable_block(self):
        data = plan()
        data["undoable"] = False
        self.assertIn("editrun-plan-apply",
                      codes_of(bundle(plan=data)))

    def test_plan_missing_captions_block(self):
        data = plan()
        data["includes"]["captions"] = False
        self.assertIn("editrun-plan-apply",
                      codes_of(bundle(plan=data)))

    def test_plan_includes_warn(self):
        data = plan()
        data["includes"]["titles"] = False
        self.assertIn("editrun-plan-includes",
                      codes_of(bundle(plan=data)))

    def test_audit_fail_blocks_export(self):
        rows = audits()
        rows[1]["verdict"] = "fail"
        self.assertIn("editrun-audits",
                      codes_of(bundle(audits=rows)))

    def test_audit_critical_open_block(self):
        rows = audits()
        rows[0]["findings"][0]["severity"] = "critical"
        rows[0]["findings"][0]["resolved"] = False
        self.assertIn("editrun-audits",
                      codes_of(bundle(audits=rows)))

    def test_missing_audit_warns(self):
        self.assertIn("editrun-missing-audit",
                      codes_of(bundle(
                          audits=audits()[:1])))

    def test_user_gate_breach_block(self):
        rows = user_gates()
        rows[0]["status"] = "pending"
        self.assertIn("editrun-user-gates",
                      codes_of(bundle(user_gates=rows)))

    def test_user_gate_bad_stage_block(self):
        rows = user_gates()
        rows[0]["before_stage"] = "nope"
        self.assertIn("editrun-user-gates",
                      codes_of(bundle(user_gates=rows)))

    def test_probe_mismatch_and_unknown_block(self):
        self.assertIn("editrun-probe-mismatch",
                      codes_of(bundle(probes=[
                          {"stage_id": "s6",
                           "expect_status":
                               "pending"}])))
        self.assertIn("editrun-unknown-probe",
                      codes_of(bundle(probes=[
                          {"stage_id": "nope",
                           "expect_status": "done"}])))

    def test_format_and_empty_block(self):
        self.assertIn("editrun-format",
                      codes_of(bundle(fps=12)))
        self.assertIn("editrun-empty",
                      codes_of(bundle(stages=[])))

    def test_timeline_and_fast_caption(self):
        rows = [{"start_s": 0.0, "end_s": 70.0,
                 "text": "one two three four five six "
                         "seven eight nine ten"}]
        codes = codes_of(bundle(captions=rows))
        self.assertIn("editrun-timeline-outside", codes)

    def test_board_and_status_block(self):
        self.assertIn("editrun-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("editrun-output-failed",
                      codes_of(bundle(status="failed")))
        self.assertIn("editrun-status-unknown",
                      codes_of(bundle(status="odd")))

    def test_invalid_input_blocks(self):
        data = bundle()
        data["intake"] = "nope"
        data["rendered"] = {"stale": True}
        self.assertIn("editrun-invalid-input",
                      codes_of(data))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("editrun-rendered-mismatch",
                      codes_of(data))

    def test_skipped_no_reason_warns(self):
        rows = stages()
        rows[12]["status"] = "skipped"
        self.assertIn("editrun-skipped-no-reason",
                      codes_of(bundle(stages=rows)))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT", captions=[])
        data["accepted"] = [
            {"code": "editrun-licence",
             "reason": "contract checked by hand"}]
        report = report_of(data)
        self.assertEqual(report["errors"], 1)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        coverage = editrun.editrun_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "intake", "stages", "plan",
             "audits", "gates", "totals"])

    def test_text_and_check(self):
        plan_dict = editrun.editrun_plan(bundle())
        check = editrun.editrun_check(plan_dict)
        self.assertTrue(check["ok"])
        text = editrun.editrun_text(plan_dict)
        self.assertIn("editrun: 0 error(s)", text)
        self.assertIn("SHIPS", text)

    def test_handler_measure_and_declared(self):
        handler = editrun.HANDLERS["film.editrun"]
        data = bundle()
        del data["rendered"]
        measured = handler(data)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["editrun_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = editrun.HANDLERS["film.editrun"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/editrun_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 299)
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
            report_sha(demo["editrun_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["editrun_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["editrun_failure"]),
            BAD_SHA)


class EditrunRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.editrun", editrun.HANDLERS)
        self.assertIn("film.editrun", editrun.INFO)
        if "film.editrun" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 411)
            plan_dict = core.plan(
                "جولة تحرير مرحلية استقبال قائمة مراحل "
                "دليل خطة تدقيق بوابات مستخدم editrun "
                "bashcut")
            ids = [s["id"] for s in plan_dict["steps"]]
            self.assertIn("film.editrun", ids)


class EditrunExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = captions()[:1]
        out = editrun.editrun_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_no_captions_zero_coverage(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = []
        out = editrun.editrun_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)

    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = editrun.editrun_compile(*args, **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = stages()
        snapshot = copy.deepcopy(rows)
        editrun.editrun_compile(
            "editrun-demo", intake(), rows,
            **editrun._editrun_kwargs(bundle()))
        self.assertEqual(rows, snapshot)

    def test_call_saving_measured(self):
        args, kwargs = args_kwargs()
        out = editrun.editrun_compile(*args, **kwargs)
        self.assertEqual(out["stats"]["batched_calls"],
                         3)
        self.assertEqual(
            out["stats"]["individual_calls"], 42)

    def test_probe_statuses(self):
        args, kwargs = args_kwargs()
        out = editrun.editrun_compile(*args, **kwargs)
        self.assertTrue(all(r["passed"]
                            for r in out["probes"]))

    def test_unlabelled_stage_warns(self):
        rows = stages()
        rows[0]["label"] = ""
        self.assertIn("editrun-unlabelled",
                      codes_of(bundle(stages=rows)))


if __name__ == "__main__":
    unittest.main()
