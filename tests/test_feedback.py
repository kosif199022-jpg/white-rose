"""اختبارات بوابة film.feedback (دورة ملاحظات المعاينة).

دورة إثبات القلم الحي نفسه (فجر 720×1280، 4
ملاحظات إنسان أُغلقت كلها بدليل)؛ قاموس التقرير
وهاشاته معاد إنتاجها حرفيًا: الجيدة sha 6fc7c666…
والسيئة 5ab83088… (3 أخطاء) والتحذيرية
2f7569d6… وقاموس الدورة وSVG مطابقان.
"""
import hashlib
import json
import unittest

from white_rose import core, feedback

PEN_GOOD_SHA = ("6fc7c666fde0395f774078ffe86d3c6feaef72"
                "bce3ce4a5dde06b9f378a71417")
PEN_BAD_SHA = ("5ab83088742d485e9476ca5b3ac29ec2f16a08a"
               "65a00465f207f0259f184b07a")
PEN_WARN_SHA = ("2f7569d6194a8fceb975e99185f3becbe452bdd"
                "df4fcc03ccb77a713118f9980")
PEN_SVG_SHA = ("5f6607cbd987446e0e7f63bbdc45e479e535183"
               "64f069d9240586e8377536fd2")


def canvas():
    return {"width": 720, "height": 1280}


def items():
    return [
        {"id": "f1", "kind": "click", "x": 0.50, "y": 0.62,
         "text": "sun disc too low behind hill",
         "severity": "must", "author": "human",
         "picture_sha": "pic-v1", "seq": 1},
        {"id": "f2", "kind": "box",
         "rect": {"x": 0.10, "y": 0.08, "w": 0.30,
                  "h": 0.12},
         "text": "title letters crowded here",
         "severity": "should", "author": "human",
         "picture_sha": "pic-v1", "seq": 2},
        {"id": "f3", "kind": "click", "x": 0.78, "y": 0.30,
         "text": "add one more bird", "severity": "nice",
         "author": "human", "picture_sha": "pic-v2",
         "seq": 3},
        {"id": "f4", "kind": "note", "x": 0.50, "y": 0.90,
         "text": "caption sits too close to edge",
         "severity": "must", "author": "human",
         "picture_sha": "pic-v2", "seq": 4}]


def resolutions():
    return [
        {"id": "f1", "action": "fixed",
         "note": "raised sun 60px", "by": "agent",
         "after_picture_sha": "pic-v2"},
        {"id": "f2", "action": "fixed",
         "note": "letter spacing widened", "by": "agent",
         "after_picture_sha": "pic-v2"},
        {"id": "f3", "action": "wontfix",
         "note": "one bird keeps the dawn quiet",
         "by": "agent"},
        {"id": "f4", "action": "fixed",
         "note": "caption lifted into safe area",
         "by": "agent", "after_picture_sha": "pic-v3"}]


def bundle(**over):
    data = {"film": {"name": "dawn-feedback"},
            "licence": "MIT", "canvas": canvas(),
            "items": items(), "resolutions": resolutions(),
            "current_picture_sha": "pic-v3",
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = feedback.feedback_compile(
            data["canvas"], data["items"],
            data["resolutions"],
            data["current_picture_sha"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def codes(result, severity=None):
    return {f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity}


class FeedbackCompileTests(unittest.TestCase):
    def test_lifecycle_measured(self):
        req = feedback.feedback_compile(
            canvas(), items(), resolutions(), "pic-v3")
        st = req["stats"]
        self.assertEqual(st["total"], 4)
        self.assertEqual(st["resolved"], 4)
        self.assertEqual(st["open"], 0)
        self.assertEqual(st["resolution_rate"], 1.0)
        self.assertEqual(st["fixed"], 3)
        self.assertEqual(st["wontfix"], 1)
        self.assertEqual(st["evidence_missing"], 0)
        self.assertEqual(st["human"], 4)
        self.assertEqual(st["by_kind"],
                         {"click": 2, "box": 1, "note": 1})
        self.assertEqual(req["items"][1]["x"], 0.25)
        self.assertEqual(req["items"][1]["y"], 0.14)
        self.assertEqual(req["sha256"], PEN_GOOD_SHA)

    def test_deterministic(self):
        a = feedback.feedback_compile(
            canvas(), items(), resolutions(), "pic-v3")
        b = feedback.feedback_compile(
            canvas(), items(), resolutions(), "pic-v3")
        self.assertEqual(a, b)

    def test_evidence_rules(self):
        res = [{"id": "f1", "action": "fixed",
                "after_picture_sha": "pic-v1"},
               {"id": "f2", "action": "wontfix",
                "note": ""},
               {"id": "f3", "action": "duplicate",
                "duplicate_of": "nope"},
               {"id": "f4", "action": "duplicate",
                "duplicate_of": "f4"}]
        req = feedback.feedback_compile(
            canvas(), items(), res, "pic-v3")
        self.assertEqual(req["stats"]["evidence_missing"], 4)
        good = feedback.feedback_compile(
            canvas(), items(),
            [{"id": "f3", "action": "duplicate",
              "duplicate_of": "f1"}], "pic-v3")
        self.assertTrue(good["items"][2]["evidence_ok"])

    def test_stale_and_unpinned_measured(self):
        data = items()
        data[0] = dict(data[0], picture_sha=None)
        req = feedback.feedback_compile(
            canvas(), data, [], "pic-v9")
        st = req["stats"]
        self.assertEqual(st["unpinned"], 1)
        self.assertEqual(st["stale_open"], 3)
        self.assertEqual(st["open_must"], 2)
        self.assertEqual(st["oldest_open_age"], 3)
        self.assertEqual(st["resolution_rate"], 0.0)

    def test_near_duplicates_detected(self):
        data = items() + [
            {"id": "f5", "kind": "click", "x": 0.51,
             "y": 0.63,
             "text": "sun disc too low behind hill here",
             "severity": "should", "author": "human",
             "picture_sha": "pic-v3", "seq": 5}]
        req = feedback.feedback_compile(
            canvas(), data, resolutions(), "pic-v3")
        pairs = req["stats"]["near_duplicate_pairs"]
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0][:2], ["f1", "f5"])

    def test_empty_lifecycle(self):
        req = feedback.feedback_compile(canvas(), [], [])
        self.assertEqual(req["stats"]["total"], 0)
        self.assertEqual(req["stats"]["resolution_rate"], 1.0)
        result = feedback.feedback_check(
            feedback.feedback_plan(bundle(
                items=[], resolutions=[])))
        self.assertIn("feedback-none", codes(result,
                                             "warning"))

    def test_invalid_inputs_refused(self):
        with self.assertRaisesRegex(
                ValueError, "duplicate feedback id"):
            feedback.feedback_compile(
                canvas(), items() + [items()[0]])
        with self.assertRaisesRegex(
                ValueError, "unknown feedback"):
            feedback.feedback_compile(
                canvas(), items(),
                [{"id": "zz", "action": "fixed"}])
        with self.assertRaisesRegex(
                ValueError, "resolved twice"):
            feedback.feedback_compile(
                canvas(), items(),
                resolutions() + [resolutions()[0]])
        with self.assertRaisesRegex(
                ValueError, "outside 0..1"):
            feedback.feedback_compile(
                canvas(), [dict(items()[0], x=1.5)])
        with self.assertRaisesRegex(
                ValueError, "feedback kind"):
            feedback.feedback_compile(
                canvas(), [dict(items()[0], kind="pin")])
        with self.assertRaisesRegex(
                ValueError, "resolution action"):
            feedback.feedback_compile(
                canvas(), items(),
                [{"id": "f1", "action": "later"}])
        with self.assertRaisesRegex(
                ValueError, "feedback items 0..512"):
            feedback.feedback_compile(
                canvas(), [dict(items()[0], id="x%d" % i)
                           for i in range(513)])

    def test_svg_and_png_generated(self):
        svg = feedback.feedback_svg_text(
            canvas(), items(), resolutions(), "pic-v3")
        self.assertTrue(svg.startswith("<svg"))
        self.assertEqual(svg.count("<circle"), 4)
        self.assertNotIn("100%%", svg)
        self.assertEqual(
            hashlib.sha256(svg.encode()).hexdigest(),
            PEN_SVG_SHA)
        png = feedback.feedback_png_bytes(
            canvas(), items(), resolutions(), "pic-v3")
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        self.assertGreater(len(png), 2000)
        self.assertEqual(
            png, feedback.feedback_png_bytes(
                canvas(), items(), resolutions(), "pic-v3"))


class FeedbackGateTests(unittest.TestCase):
    def test_good_ships(self):
        result = feedback.feedback_check(
            feedback.feedback_plan(bundle()))
        self.assertTrue(result["ok"])
        self.assertEqual(result["warnings"], 0)
        self.assertTrue(result["feedback_ready"])
        self.assertEqual(result["coverage"]["total"], 6)
        self.assertEqual(result["facts"]["sha256"],
                         PEN_GOOD_SHA)

    def test_bad_blocks_three_errors(self):
        result = feedback.feedback_report(
            feedback.feedback_plan(bundle(
                resolutions=[{
                    "id": "f1", "action": "fixed",
                    "note": "done", "by": "agent",
                    "after_picture_sha": "pic-v1"}],
                licence="GPL-3.0")))
        self.assertEqual(result["errors"], 3)
        self.assertEqual(result["warnings"], 2)
        self.assertFalse(result["feedback_ready"])
        self.assertEqual(result["by_code"], {
            "feedback-licence": 1,
            "feedback-open-must": 1,
            "feedback-open-items": 1,
            "feedback-evidence": 1,
            "feedback-stale-open": 1})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_BAD_SHA)
        self.assertIn("BLOCKED", result["text"])

    def test_warn_open_nice_ships(self):
        result = feedback.feedback_check(
            feedback.feedback_plan(bundle(
                resolutions=resolutions()[:2]
                + [resolutions()[3]],
                current_picture_sha="pic-v2")))
        self.assertTrue(result["ok"])
        self.assertTrue(result["feedback_ready"])
        self.assertEqual(codes(result),
                         {"feedback-open-items"})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_open_must_blocks(self):
        result = feedback.feedback_check(
            feedback.feedback_plan(bundle(
                resolutions=resolutions()[1:])))
        self.assertEqual(result["errors"], 1)
        self.assertEqual(result["findings"][0]["code"],
                         "feedback-open-must")

    def test_evidence_missing_blocks(self):
        res = [{"id": "f1", "action": "fixed",
                "after_picture_sha": "pic-v1"}] \
            + resolutions()[1:]
        result = feedback.feedback_check(
            feedback.feedback_plan(bundle(resolutions=res)))
        self.assertEqual(result["errors"], 1)
        self.assertEqual(result["findings"][0]["code"],
                         "feedback-evidence")

    def test_stale_unpinned_near_duplicate_warn(self):
        data = items()
        data[0] = dict(data[0], picture_sha=None)
        data = data + [
            {"id": "f5", "kind": "click", "x": 0.79,
             "y": 0.31, "text": "add one more bird please",
             "severity": "nice", "author": "human",
             "picture_sha": "pic-v2", "seq": 5}]
        result = feedback.feedback_check(
            feedback.feedback_plan(bundle(
                items=data, resolutions=resolutions(),
                current_picture_sha="pic-v9")))
        self.assertIn("feedback-unpinned",
                      codes(result, "warning"))
        self.assertIn("feedback-stale-open",
                      codes(result, "warning"))
        self.assertIn("feedback-near-duplicates",
                      codes(result, "warning"))

    def test_tampered_rendered_blocks(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                current_picture_sha="pic-x")
        result = feedback.feedback_check(
            feedback.feedback_plan(data))
        self.assertEqual(result["errors"], 1)
        self.assertEqual(result["findings"][0]["code"],
                         "feedback-rendered-mismatch")

    def test_undeclared_film_and_status(self):
        result = feedback.feedback_check(
            feedback.feedback_plan(
                bundle(film={}, status="done")))
        self.assertIn("feedback-film-undeclared",
                      codes(result, "error"))
        self.assertIn("feedback-status-unknown",
                      codes(result, "error"))
        failed = feedback.feedback_check(
            feedback.feedback_plan(bundle(status="failed")))
        self.assertIn("feedback-output-failed",
                      codes(failed, "error"))

    def test_invalid_input_blocks(self):
        result = feedback.feedback_check(
            feedback.feedback_plan(bundle(
                items=[dict(items()[0], x=2.0)])))
        self.assertIn("feedback-invalid-input",
                      codes(result, "error"))
        self.assertFalse(result["feedback_ready"])

    def test_accepted_waiver_needs_reason_and_code(self):
        warn = dict(resolutions=resolutions()[:2]
                    + [resolutions()[3]],
                    current_picture_sha="pic-v2")
        waived = feedback.feedback_check(
            feedback.feedback_plan(bundle(
                accepted=[{
                    "code": "feedback-open-items",
                    "reason": "carry the bird note"}],
                **warn)))
        self.assertEqual(waived["warnings"], 0)
        self.assertEqual(waived["waived"],
                         ["feedback-open-items"])
        bad = feedback.feedback_check(
            feedback.feedback_plan(bundle(
                accepted=[{"code": "feedback-open-items"},
                          {"code": "feedback-nope",
                           "reason": "x"}],
                **warn)))
        self.assertIn("feedback-accept-no-reason",
                      codes(bad, "error"))
        self.assertIn("feedback-accept-unknown-code",
                      codes(bad, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = feedback.feedback_plan(
            bundle(licence="GPL-3.0"))
        plan["findings"] = []
        self.assertEqual(
            feedback.feedback_check(plan)["errors"], 1)
        with self.assertRaises(ValueError):
            feedback.feedback_check({"kind": "scatter"})
        with self.assertRaises(ValueError):
            feedback.feedback_plan("nope")

    def test_report_and_text(self):
        plan = feedback.feedback_plan(bundle())
        self.assertEqual(
            feedback.feedback_report(plan)["by_code"], {})
        self.assertIn("SHIPS", feedback.feedback_text(plan))
        coverage = feedback.feedback_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][0],
                         "declared")


class FeedbackRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.feedback", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 282)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.feedback"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["feedback_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.feedback"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"], "film.feedback")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.feedback"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/feedback_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 196)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_GOOD_SHA)
        self.assertEqual(
            demo["feedback_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(demo["feedback_failure"]["errors"], 3)
        self.assertEqual(
            demo["feedback_failure"]["facts"]["sha256"],
            PEN_BAD_SHA)


if __name__ == "__main__":
    unittest.main()
