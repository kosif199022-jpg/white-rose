"""اختبارات بوابة film.shipflow (خط تسليم واحد).

تشغيل إثبات القلم الحي نفسه (shipflow-demo: 4 خطوات
معلّم منها 2 والاستئناف review وتصنيف incomplete)؛
حقائق الإثبات معاد إنتاجها بالهاش: التجميع والجيدة
والسيئة (رخصة MIT وترقية عنصر أجنبي) وSVG والبيان
وتصدير JSON/CSV ولوحة PNG كلها مطابقة لملفات إثبات
القلم المنشورة. التحذيرية خاصة بالوردة (كل الخطوات
ذاتية بلا تسليم بشري؛ القلم لا تحذير عنده) وموثّقة.
عدّاد core.HANDLERS وربط core يحدّثهما الوالد
مركزيًا (355 بعد الشرائح الثلاث) فلا عدّاد هنا.
"""
import copy
import hashlib
import json
import unittest

from white_rose import shipflow

GOOD_SHA = "1f3d8c2ad3625413dd9d404e97bd89f7fd2a9e3c737b087ae8187b0ce3c71889"
BAD_SHA = "6448a4f445461bc4d878e3eb4a8f4de4968d022b2111638599e28b8e663d83a1"
WARN_SHA = "39f9a4bc7619dac7eb9d81e5c4020e07b64858c136636f2dfed4a5ec83b25fd5"
COMPILE_SHA = "ca834de7e98c32d111b840d7f7cc9955b7075391bab01f363afd6a2887ff6131"
SVG_SHA = "0ca2808a"
MANIFEST_SHA = "fef991ec"
EXPORT_JSON_SHA = "58366a14"
EXPORT_CSV_SHA = "e3ebd04a"
PNG_SHA = "4d6931c3985723f9e98a32edd98585b89b1e5853e604689a2c053938b32f1469"

CONFIG = {"hash": "cfg42", "base_branch": "main",
          "validation": ["pytest -q", "py_compile"],
          "labels": ["qa-passed", "reviewed"]}
STEPS = [
    {"id": "plan", "name": "auto-plan",
     "autonomous": True, "prompted": False,
     "config_hash": "cfg42", "checked": True,
     "checkpoint": "c001"},
    {"id": "build", "name": "auto-implement",
     "autonomous": True, "prompted": False,
     "config_hash": "cfg42", "checked": True,
     "checkpoint": "c002"},
    {"id": "review", "name": "review-handoff",
     "autonomous": False,
     "handoff": "human reviews the diff",
     "config_hash": "cfg42", "checked": False,
     "checkpoint": ""},
    {"id": "merge", "name": "auto-merge",
     "autonomous": True, "prompted": False,
     "config_hash": "cfg42", "checked": False,
     "checkpoint": ""}]
DISPATCH = {"diagnosis": "implementation done, review open",
            "classification": "incomplete",
            "chain": ["continue", "fix", "qa", "merge"],
            "creates_pr": False, "implements": [],
            "resume_step": "review"}
MERGE = {"qa_passed": True, "qa_at": 20,
         "review_approved": True,
         "validation_passed": True, "merged_at": 25,
         "labels": ["qa-passed", "reviewed"]}
INSTALL = {"items": [
    {"name": "skill-a", "owned": True,
     "action": "upgrade", "locally_edited": True,
     "hash_before": "h1", "hash_after": "h1"},
    {"name": "skill-foreign", "owned": False,
     "action": "skip"},
    {"name": "skill-old", "owned": True,
     "action": "remove", "symlink_to_owned": True}]}


def bundle(licence="contract-only", steps=None,
           dispatch=None, merge=None, install=None):
    steps = copy.deepcopy(STEPS if steps is None else steps)
    dispatch = copy.deepcopy(
        DISPATCH if dispatch is None else dispatch)
    merge = copy.deepcopy(MERGE if merge is None else merge)
    install = copy.deepcopy(
        INSTALL if install is None else install)
    return {"board": {"name": "shipflow-demo"},
            "licence": licence, "title": "shipflow-demo",
            "config": copy.deepcopy(CONFIG),
            "steps": steps, "dispatch": dispatch,
            "merge": merge, "install": install,
            "rendered": shipflow.shipflow_compile(
                "shipflow-demo", copy.deepcopy(CONFIG),
                steps, dispatch, merge, install),
            "status": "completed", "accepted": []}


def report_of(data):
    return shipflow.shipflow_report(
        shipflow.shipflow_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def proof_args():
    return ("shipflow-demo", copy.deepcopy(CONFIG),
            copy.deepcopy(STEPS), copy.deepcopy(DISPATCH),
            copy.deepcopy(MERGE), copy.deepcopy(INSTALL))


def warn_steps():
    steps = copy.deepcopy(STEPS)
    steps[2].update({"name": "auto-review",
                     "autonomous": True, "prompted": False})
    del steps[2]["handoff"]
    return steps


class ShipflowCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = shipflow.shipflow_compile(*proof_args())
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertEqual(out["stats"]["checked"], 2)
        self.assertEqual(out["stats"]["resume_step"],
                         "review")
        self.assertEqual(out["stats"]["chain"],
                         ["continue", "fix", "qa", "merge"])
        self.assertEqual(out["stats"]["touched"],
                         ["skill-a", "skill-old"])
        self.assertEqual(out["stats"]["skipped"],
                         ["skill-foreign"])
        self.assertTrue(out["stats"]["ship_ready"])

    def test_resume_and_chain_units(self):
        resume, problems = shipflow.shipflow_resume_point(
            copy.deepcopy(STEPS))
        self.assertEqual(resume, "review")
        self.assertEqual(problems, [])
        self.assertEqual(
            shipflow.shipflow_expected_chain("broken"),
            ["fix", "qa", "merge"])
        self.assertEqual(
            shipflow.shipflow_expected_chain("nope"), [])
        self.assertEqual(len(shipflow.SHIPFLOW_CHAINS), 5)

    def test_exports_proof(self):
        cases = (
            (shipflow.shipflow_svg_text, SVG_SHA),
            (shipflow.shipflow_manifest_text, MANIFEST_SHA),
            (shipflow.shipflow_export_json_text,
             EXPORT_JSON_SHA),
            (shipflow.shipflow_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*proof_args()).encode()).hexdigest()
            self.assertTrue(digest.startswith(want), fn)

    def test_png_board(self):
        png = shipflow.shipflow_png_bytes(*proof_args())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            shipflow.shipflow_compile(
                "", CONFIG, STEPS)
        with self.assertRaises(ValueError):
            shipflow.shipflow_compile("x", {}, STEPS)
        with self.assertRaises(ValueError):
            shipflow.shipflow_compile("x", CONFIG, [])
        with self.assertRaises(ValueError):
            shipflow.shipflow_compile(
                "x", CONFIG, STEPS, width=100, height=100)

    def test_deepcopy_isolation(self):
        steps = copy.deepcopy(STEPS)
        dispatch = copy.deepcopy(DISPATCH)
        snapshot = copy.deepcopy((steps, dispatch))
        out = shipflow.shipflow_compile(
            "shipflow-demo", copy.deepcopy(CONFIG), steps,
            dispatch, copy.deepcopy(MERGE),
            copy.deepcopy(INSTALL))
        out["dispatch"]["chain"].append("mutated")
        self.assertEqual((steps, dispatch), snapshot)


class ShipflowGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["shipflow_ready"])

        install = copy.deepcopy(INSTALL)
        install["items"][1]["action"] = "upgrade"
        bad = report_of(bundle(licence="MIT",
                               install=install))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(steps=warn_steps()))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertTrue(warn["ok"])

    def test_config_and_autonomy_block(self):
        steps = copy.deepcopy(STEPS)
        steps[1]["config_hash"] = "other"
        rep = report_of(bundle(steps=steps))
        self.assertIn("shipflow-config", rep["by_code"])
        steps = copy.deepcopy(STEPS)
        steps[0]["prompted"] = True
        steps[2]["handoff"] = ""
        rep = report_of(bundle(steps=steps))
        self.assertIn("shipflow-autonomy", rep["by_code"])

    def test_resume_and_dispatch_block(self):
        steps = copy.deepcopy(STEPS)
        steps[3]["checked"] = True
        steps[3]["checkpoint"] = "c004"
        rep = report_of(bundle(steps=steps))
        self.assertIn("shipflow-resume", rep["by_code"])
        dispatch = copy.deepcopy(DISPATCH)
        dispatch["chain"] = ["merge"]
        dispatch["creates_pr"] = True
        dispatch["implements"] = ["fix"]
        rep = report_of(bundle(dispatch=dispatch))
        self.assertIn("shipflow-dispatch", rep["by_code"])

    def test_qagate_and_ownership_block(self):
        merge = copy.deepcopy(MERGE)
        merge["qa_passed"] = False
        merge["merged_at"] = 10
        merge["labels"] = []
        rep = report_of(bundle(merge=merge))
        self.assertIn("shipflow-qagate", rep["by_code"])
        install = copy.deepcopy(INSTALL)
        install["items"][1]["action"] = "upgrade"
        install["items"][0]["hash_after"] = "clobbered"
        rep = report_of(bundle(install=install))
        self.assertIn("shipflow-ownership", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("shipflow-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["shipflow_verified"])

    def test_accepted_waiver(self):
        data = bundle(steps=warn_steps())
        data["accepted"] = [{
            "code": "shipflow-no-handoff",
            "reason": "fully autonomous run reviewed"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)

    def test_coverage_nine(self):
        cov = shipflow.shipflow_coverage()
        self.assertEqual(cov["total"], 9)
        self.assertEqual(cov["enforced"], 9)
        self.assertEqual(cov["guarantees"],
                         ["declared", "config", "autonomy",
                          "resume", "dispatch", "qagate",
                          "ownership", "rendered", "ship"])

    def test_text_and_check(self):
        plan = shipflow.shipflow_plan(bundle())
        check = shipflow.shipflow_check(plan)
        self.assertTrue(check["ok"])
        text = shipflow.shipflow_text(plan)
        self.assertIn("shipflow_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            shipflow.shipflow_check({})
        self.assertEqual(str(ctx.exception),
                         "not a shipflow_plan dict")

    def test_handler_measure_and_declared(self):
        handler = shipflow.HANDLERS["film.shipflow"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["shipflow_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = shipflow.HANDLERS["film.shipflow"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class ShipflowRegistryTests(unittest.TestCase):
    def test_registered(self):
        # ربط core وعدّاد HANDLERS=355 عند الوالد مركزيًا.
        self.assertIn("film.shipflow", shipflow.HANDLERS)
        self.assertIn("film.shipflow", shipflow.INFO)

    def test_factory_binding(self):
        self.assertEqual(shipflow.shipflow_check.__name__,
                         "shipflow_check")
        self.assertEqual(shipflow.shipflow_check.__module__,
                         "white_rose.shipflow")
        self.assertIn("shipflow_plan",
                      shipflow.shipflow_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/shipflow_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 355)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(demo["sample_application"]["sha256"],
                         COMPILE_SHA)
        self.assertEqual(report_sha(demo["shipflow_success"]),
                         GOOD_SHA)
        self.assertEqual(
            report_sha(demo["shipflow_warnings"]), WARN_SHA)
        self.assertEqual(report_sha(demo["shipflow_failure"]),
                         BAD_SHA)


if __name__ == "__main__":
    unittest.main()
