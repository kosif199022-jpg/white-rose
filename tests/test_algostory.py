"""اختبارات بوابة film.algostory (قصص الخوارزميات).

عناصر إثبات القلم الحي نفسها (فرز فقاعي فجر:
[5,2,4,1] في 11 خطوة حتى المرتب)؛ قاموس التقرير
وهاشاته وSVG معاد إنتاجها حرفيًا: الجيدة 54500ac9…
والسيئة c28d608a… (خطآن) والتحذيرية a417105f…
(إطار صامت).
"""
import copy
import hashlib
import json
import unittest

from white_rose import algostory, core

PEN_GOOD_SHA = ("54500ac9cca348f6858867a97773a49e9acbac"
                "6cd35bce6a705d3e5273e232df")
PEN_BAD_SHA = ("c28d608ae58b70fa8629ee68ff256cac2879d0"
               "2331acf5584fba933929384d33")
PEN_WARN_SHA = ("a417105f00b0aaf6eab5e40c43db700bceeb1c"
                "7c10c3493bbdc4bc616301199f")
PEN_STORY_SHA = ("4d7a54636fc09968450e0d5d8a0daa63197a18"
                 "629813ca8bcd5995efb47c40c3")
PEN_SVG_SHA = ("3c15fd01f5a23b62fc074cf1d1c0ed71e2e8d23"
               "8398597fe4a57e38d8ec78ce1")
PNG_SHA = ("f37d4c789ac5510602d9a6af273a40dcf69397167"
           "1f1e508c089acfbcdf9feb1")


def steps():
    return [
        {"id": "c1", "op": "compare", "indices": [0, 1],
         "label": "pass1-a", "narration": "five before two",
         "duration_s": 1.2},
        {"id": "s1", "op": "swap", "indices": [0, 1],
         "label": "pass1-b", "narration": "swap them",
         "duration_s": 1.2},
        {"id": "c2", "op": "compare", "indices": [1, 2],
         "label": "pass1-c",
         "narration": "five before four",
         "duration_s": 1.2},
        {"id": "s2", "op": "swap", "indices": [1, 2],
         "label": "pass1-d", "narration": "swap again",
         "duration_s": 1.2},
        {"id": "c3", "op": "compare", "indices": [2, 3],
         "label": "pass1-e",
         "narration": "five before one",
         "duration_s": 1.2},
        {"id": "s3", "op": "swap", "indices": [2, 3],
         "label": "pass1-f",
         "narration": "five sinks last",
         "duration_s": 1.2},
        {"id": "c4", "op": "compare", "indices": [1, 2],
         "label": "pass2-a",
         "narration": "four before one",
         "duration_s": 1.2},
        {"id": "s4", "op": "swap", "indices": [1, 2],
         "label": "pass2-b", "narration": "one rises",
         "duration_s": 1.2},
        {"id": "c5", "op": "compare", "indices": [0, 1],
         "label": "pass2-c",
         "narration": "two before one",
         "duration_s": 1.2},
        {"id": "s5", "op": "swap", "indices": [0, 1],
         "label": "pass2-d", "narration": "final swap",
         "duration_s": 1.2},
        {"id": "done", "op": "mark",
         "indices": [0, 1, 2, 3], "label": "sorted",
         "narration": "sorted at dawn",
         "duration_s": 1.2}]


def bundle(**over):
    data = {"film": {"name": "dawn-sort"},
            "licence": "MIT", "title": "bubble-dawn",
            "initial": [5, 2, 4, 1], "steps": steps(),
            "expect_sorted": True,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = algostory.algostory_compile(
            data["title"], data["initial"],
            data["steps"],
            data.get("expect_sorted", False))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    return bundle(licence="GPL-3.0", steps=steps()[:2])


def warn_bundle():
    silent = steps()
    silent[0] = dict(silent[0], narration="")
    return bundle(steps=silent)


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class AlgostoryCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        report = algostory.algostory_report(
            algostory.algostory_plan(bundle()))
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["algostory_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_STORY_SHA)
        self.assertEqual(report["facts"]["steps"], 11)
        self.assertTrue(report["facts"]["final_sorted"])

    def test_pen_proof_bad_exact(self):
        report = algostory.algostory_report(
            algostory.algostory_plan(bad_bundle()))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            algostory.algostory_text(
                algostory.algostory_plan(bad_bundle())),
            "algostory: 2 error(s), 0 warning(s), "
            "algostory_ready=False — BLOCKED\n"
            "[algostory-licence] licence 'GPL-3.0' "
            "is not MIT\n"
            "[algostory-not-sorted] story expects "
            "sorted but ends [2.0, 5.0, 4.0, 1.0] "
            "(4 inversions left)")

    def test_pen_proof_warn_exact(self):
        report = algostory.algostory_report(
            algostory.algostory_plan(warn_bundle()))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)

    def test_replay_frames(self):
        compiled = algostory.algostory_compile(
            "bubble-dawn", [5, 2, 4, 1], steps(), True)
        self.assertEqual(compiled["final"],
                         [1.0, 2.0, 4.0, 5.0])
        self.assertEqual(
            compiled["stats"]["initial_inversions"], 5)
        self.assertEqual(
            compiled["stats"]["final_inversions"], 0)
        self.assertEqual(compiled["frames"][1]["changed"],
                         [0, 1])
        self.assertEqual(compiled["frames"][0]["start_s"],
                         0.0)
        self.assertEqual(compiled["stats"]["duration_s"],
                         13.2)

    def test_svg_and_png_hashes(self):
        svg = algostory.algostory_svg_text(
            "bubble-dawn", [5, 2, 4, 1], steps(), True)
        self.assertEqual(
            hashlib.sha256(svg.encode()).hexdigest(),
            PEN_SVG_SHA)
        png = algostory.algostory_png_bytes(
            "bubble-dawn", [5, 2, 4, 1], steps(), True)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))

    def test_noop_fast_duplicate_warnings(self):
        noisy = [
            {"id": "w1", "op": "write", "indices": [0],
             "value": 5, "label": "same",
             "narration": "x" * 40, "duration_s": 1.0},
            {"id": "n1", "op": "note", "indices": [],
             "label": "same", "narration": "ok",
             "duration_s": 1.0}]
        result = algostory.algostory_check(
            algostory.algostory_plan(bundle(
                steps=noisy, expect_sorted=False)))
        self.assertIn("algostory-noop",
                      codes(result, "warning"))
        self.assertIn("algostory-fast-narration",
                      codes(result, "warning"))
        self.assertIn("algostory-duplicate-label",
                      codes(result, "warning"))

    def test_unnarrated_error(self):
        silent = [dict(s, narration="")
                  for s in steps()[:4]]
        result = algostory.algostory_check(
            algostory.algostory_plan(bundle(
                steps=silent, expect_sorted=False)))
        self.assertIn("algostory-unnarrated",
                      codes(result, "error"))

    def test_write_and_mark_ops(self):
        compiled = algostory.algostory_compile(
            "insert", [3, 1], [
                {"id": "w", "op": "write", "indices": [0],
                 "value": 0, "narration": "zero first",
                 "duration_s": 1.0},
                {"id": "m", "op": "mark",
                 "indices": [0, 1],
                 "narration": "done",
                 "duration_s": 1.0}], True)
        self.assertEqual(compiled["final"], [0.0, 1.0])
        self.assertTrue(compiled["stats"]["final_sorted"])

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            algostory.algostory_compile("", [1], steps())
        with self.assertRaises(ValueError):
            algostory.algostory_compile("t", [], steps())
        with self.assertRaises(ValueError):
            algostory.algostory_compile(
                "t", [1, 2], steps() + [steps()[0]])
        with self.assertRaises(ValueError):
            algostory.algostory_compile(
                "t", [1, 2],
                [dict(steps()[0], op="jump")])
        with self.assertRaises(ValueError):
            algostory.algostory_compile(
                "t", [1, 2],
                [dict(steps()[0], indices=[0, 0])])
        with self.assertRaises(ValueError):
            algostory.algostory_compile(
                "t", [1, 2],
                [dict(steps()[0], indices=[0, 9])])
        with self.assertRaises(ValueError):
            algostory.algostory_compile(
                "t", [1, "x"], steps())


class AlgostoryGateTests(unittest.TestCase):
    def test_licence_and_film(self):
        result = algostory.algostory_check(
            algostory.algostory_plan(bundle(
                film={}, licence="GPL-3.0")))
        self.assertIn("algostory-film-undeclared",
                      codes(result, "error"))
        self.assertIn("algostory-licence",
                      codes(result, "error"))

    def test_status(self):
        for status, code in (
                ("failed", "algostory-output-failed"),
                ("weird", "algostory-status-unknown")):
            result = algostory.algostory_check(
                algostory.algostory_plan(
                    bundle(status=status)))
            self.assertIn(code, codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["stats"]["steps"] = 10
        result = algostory.algostory_check(
            algostory.algostory_plan(data))
        self.assertIn("algostory-rendered-mismatch",
                      codes(result, "error"))
        data = bundle()
        del data["rendered"]
        result = algostory.algostory_check(
            algostory.algostory_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["algostory_ready"])

    def test_invalid_input_finding(self):
        result = algostory.algostory_check(
            algostory.algostory_plan(bundle(
                steps=[dict(steps()[0], op="jump")])))
        self.assertIn("algostory-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        waived = algostory.algostory_check(
            algostory.algostory_plan(bundle(
                steps=[dict(steps()[0], narration="")]
                + steps()[1:],
                accepted=[{
                    "code": "algostory-silent",
                    "reason": "cold open is intentional"}])))
        self.assertEqual(waived["warnings"], 0)
        self.assertEqual(waived["waived"],
                         ["algostory-silent"])
        bad = algostory.algostory_check(
            algostory.algostory_plan(bundle(
                steps=[dict(steps()[0], narration="")]
                + steps()[1:],
                accepted=[
                    {"code": "algostory-silent"},
                    {"code": "algostory-nope",
                     "reason": "x"}])))
        self.assertIn("algostory-accept-no-reason",
                      codes(bad, "error"))
        self.assertIn("algostory-accept-unknown-code",
                      codes(bad, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = algostory.algostory_plan(
            bundle(licence="GPL-3.0"))
        plan["findings"] = []
        self.assertEqual(
            algostory.algostory_check(plan)["errors"], 1)
        with self.assertRaises(ValueError):
            algostory.algostory_check(
                {"kind": "coordgrid"})
        with self.assertRaises(ValueError):
            algostory.algostory_plan("nope")

    def test_report_text_coverage(self):
        plan = algostory.algostory_plan(bundle())
        self.assertEqual(
            algostory.algostory_report(plan)["by_code"],
            {})
        self.assertEqual(
            algostory.algostory_text(plan),
            "algostory: 0 error(s), 0 warning(s), "
            "algostory_ready=True — SHIPS")
        coverage = algostory.algostory_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][0],
                         "declared")


class AlgostoryRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.algostory", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 381)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.algostory"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["algostory_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_STORY_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.algostory"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.algostory")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.algostory"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/algostory_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 210)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_STORY_SHA)
        self.assertEqual(
            report_sha(demo["algostory_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["algostory_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["algostory_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
