"""اختبارات بوابة film.liveboard (اللوحة المشتركة الحية).

عناصر إثبات القلم الحي نفسها (لوحة فجر: مشاركان
و5 عمليات تصل بترتيب مختلط)؛ قاموس التقرير وهاشاته
وSVG معاد إنتاجها حرفيًا: الجيدة b956571d…
والسيئة ac636114… (خطآن) والتحذيرية 115df11f…
(مشارك خامل).
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, liveboard

PEN_GOOD_SHA = ("b956571dbad3451c0fa4b8a385a0db02fba734"
                "3342d1c91df5dd4c600c18c9c2")
PEN_BAD_SHA = ("ac6361145d3eb0a77021538b02f6f5dc64e389b"
               "cab397f9596eb96ceb6f8cb08")
PEN_WARN_SHA = ("115df11f5182f852c190ddb965368ba1dc0ff8b"
                "ad45b887c58616c396f868391")
PEN_BOARD_SHA = ("3680cb919e44fee3637ad4e22c30b37b352ec4"
                 "c44cc42a184b5c8934d3c1b254")
PEN_SVG_SHA = ("ce55e4fe80c72e5f02837432462136b793072af"
               "3f79b7a3493352cbbb0426b5d")
PNG_SHA = ("76af4c11f43cda16b75648c5f8300ea9f27464c798"
           "a2b83b2f009d4587ff6dc4")


def people():
    return [{"id": "pen", "name": "Pen",
             "cursor": {"x": 300, "y": 200}},
            {"id": "rose", "name": "Rose",
             "cursor": {"x": 800, "y": 420}}]


def ops():
    return [
        {"id": "o3", "actor": "rose", "seq": 1,
         "lamport": 3, "op": "add", "base_version": 0,
         "element": {"id": "note", "kind": "note",
                     "x": 700, "y": 380, "w": 260,
                     "h": 120, "text": "dawn note"}},
        {"id": "o1", "actor": "pen", "seq": 1,
         "lamport": 1, "op": "add", "base_version": 0,
         "element": {"id": "title", "kind": "text",
                     "x": 80, "y": 60, "w": 520,
                     "h": 80, "text": "Dawn board"}},
        {"id": "o2", "actor": "pen", "seq": 2,
         "lamport": 2, "op": "add", "base_version": 0,
         "element": {"id": "sun", "kind": "rect",
                     "x": 180, "y": 220, "w": 220,
                     "h": 220, "text": "sun"}},
        {"id": "o4", "actor": "rose", "seq": 2,
         "lamport": 4, "op": "move", "base_version": 1,
         "element": {"id": "sun", "kind": "rect",
                     "x": 260, "y": 200, "w": 220,
                     "h": 220, "text": "sun"}},
        {"id": "o5", "actor": "pen", "seq": 3,
         "lamport": 5, "op": "update",
         "base_version": 1,
         "element": {"id": "title", "kind": "text",
                     "x": 80, "y": 60, "w": 520,
                     "h": 80, "text": "Dawn board v2"}}]


def bundle(**over):
    data = {"film": {"name": "dawn-board"},
            "licence": "MIT", "title": "dawn-board",
            "participants": people(), "ops": ops(),
            "width": 1280, "height": 720,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = liveboard.liveboard_compile(
            data["title"], data["participants"],
            data["ops"], data["width"], data["height"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    deletes = ops() + [
        {"id": "d1", "actor": "pen", "seq": 9,
         "lamport": 9, "op": "delete", "base_version": 2,
         "element": {"id": "title", "kind": "text"}},
        {"id": "d2", "actor": "rose", "seq": 9,
         "lamport": 10, "op": "delete",
         "base_version": 2,
         "element": {"id": "sun", "kind": "rect"}},
        {"id": "d3", "actor": "pen", "seq": 10,
         "lamport": 11, "op": "delete",
         "base_version": 1,
         "element": {"id": "note", "kind": "note"}}]
    return bundle(licence="GPL-3.0", ops=deletes)


def warn_bundle():
    return bundle(participants=people() + [
        {"id": "guest", "name": "Guest",
         "cursor": {"x": 100, "y": 600}}])


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class LiveboardCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        report = liveboard.liveboard_report(
            liveboard.liveboard_plan(bundle()))
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["liveboard_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BOARD_SHA)
        self.assertEqual(report["facts"]["elements"], 3)
        self.assertEqual(report["facts"]["ops_applied"], 5)

    def test_pen_proof_bad_exact(self):
        report = liveboard.liveboard_report(
            liveboard.liveboard_plan(bad_bundle()))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            liveboard.liveboard_text(
                liveboard.liveboard_plan(bad_bundle())),
            "liveboard: 2 error(s), 0 warning(s), "
            "liveboard_ready=False — BLOCKED\n"
            "[liveboard-licence] licence 'GPL-3.0' "
            "is not MIT\n"
            "[liveboard-empty-board] board converges "
            "to no elements")

    def test_pen_proof_warn_exact(self):
        report = liveboard.liveboard_report(
            liveboard.liveboard_plan(warn_bundle()))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)

    def test_arrival_order_never_changes_board(self):
        forward = liveboard.liveboard_compile(
            "dawn-board", people(), ops(), 1280, 720)
        shuffled = liveboard.liveboard_compile(
            "dawn-board", people(),
            list(reversed(ops())), 1280, 720)
        self.assertEqual(forward["sha256"], PEN_BOARD_SHA)
        self.assertEqual(shuffled["sha256"], PEN_BOARD_SHA)
        self.assertEqual(
            [a["id"] for a in forward["applied"]],
            ["o1", "o2", "o3", "o4", "o5"])

    def test_svg_and_png_hashes(self):
        svg = liveboard.liveboard_svg_text(
            "dawn-board", people(), ops(), 1280, 720)
        self.assertEqual(
            hashlib.sha256(svg.encode()).hexdigest(),
            PEN_SVG_SHA)
        png = liveboard.liveboard_png_bytes(
            "dawn-board", people(), ops(), 1280, 720)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))

    def test_duplicate_op_applied_once(self):
        result = liveboard.liveboard_check(
            liveboard.liveboard_plan(bundle(
                ops=ops() + [ops()[1]])))
        self.assertIn("liveboard-duplicate-op",
                      codes(result, "warning"))
        compiled = liveboard.liveboard_compile(
            "dawn-board", people(), ops() + [ops()[1]],
            1280, 720)
        self.assertEqual(compiled["stats"]["ops_applied"],
                         5)

    def test_conflict_and_post_delete(self):
        stale = ops() + [
            {"id": "x1", "actor": "pen", "seq": 9,
             "lamport": 9, "op": "update",
             "base_version": 0,
             "element": {"id": "title", "kind": "text",
                         "x": 80, "y": 60, "w": 520,
                         "h": 80, "text": "stale"}},
            {"id": "x2", "actor": "pen", "seq": 10,
             "lamport": 10, "op": "update",
             "base_version": 0,
             "element": {"id": "ghost", "kind": "text",
                         "x": 0, "y": 0, "w": 10,
                         "h": 10, "text": "boo"}}]
        result = liveboard.liveboard_check(
            liveboard.liveboard_plan(bundle(ops=stale)))
        self.assertIn("liveboard-conflict",
                      codes(result, "warning"))
        self.assertIn("liveboard-post-delete",
                      codes(result, "error"))

    def test_out_of_bounds_cursorless_unlabelled(self):
        messy_people = people() + [
            {"id": "bot", "name": "Bot"}]
        messy_ops = ops() + [
            {"id": "b1", "actor": "bot", "seq": 1,
             "lamport": 9, "op": "add", "base_version": 0,
             "element": {"id": "far", "kind": "note",
                         "x": 1200, "y": 700, "w": 200,
                         "h": 100, "text": ""}}]
        result = liveboard.liveboard_check(
            liveboard.liveboard_plan(bundle(
                participants=messy_people, ops=messy_ops)))
        self.assertIn("liveboard-out-of-bounds",
                      codes(result, "error"))
        self.assertIn("liveboard-no-cursor",
                      codes(result, "warning"))
        self.assertIn("liveboard-unlabelled",
                      codes(result, "warning"))

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            liveboard.liveboard_compile(
                "", people(), ops())
        with self.assertRaises(ValueError):
            liveboard.liveboard_compile(
                "t", [], ops())
        with self.assertRaises(ValueError):
            liveboard.liveboard_compile(
                "t", people() + [people()[0]], ops())
        with self.assertRaises(ValueError):
            liveboard.liveboard_compile(
                "t", people(),
                [dict(ops()[0], actor="ghost")])
        with self.assertRaises(ValueError):
            liveboard.liveboard_compile(
                "t", people(), [dict(ops()[0], op="jump")])
        with self.assertRaises(ValueError):
            liveboard.liveboard_compile(
                "t", people(),
                [dict(ops()[0], lamport=-1)])


class LiveboardGateTests(unittest.TestCase):
    def test_licence_and_film(self):
        result = liveboard.liveboard_check(
            liveboard.liveboard_plan(bundle(
                film={}, licence="GPL-3.0")))
        self.assertIn("liveboard-film-undeclared",
                      codes(result, "error"))
        self.assertIn("liveboard-licence",
                      codes(result, "error"))

    def test_status(self):
        for status, code in (
                ("failed", "liveboard-output-failed"),
                ("weird", "liveboard-status-unknown")):
            result = liveboard.liveboard_check(
                liveboard.liveboard_plan(
                    bundle(status=status)))
            self.assertIn(code, codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["stats"]["elements"] = 2
        result = liveboard.liveboard_check(
            liveboard.liveboard_plan(data))
        self.assertIn("liveboard-rendered-mismatch",
                      codes(result, "error"))
        data = bundle()
        del data["rendered"]
        result = liveboard.liveboard_check(
            liveboard.liveboard_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["liveboard_ready"])

    def test_invalid_input_finding(self):
        result = liveboard.liveboard_check(
            liveboard.liveboard_plan(bundle(
                ops=[dict(ops()[0], actor="ghost")])))
        self.assertIn("liveboard-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        waived = liveboard.liveboard_check(
            liveboard.liveboard_plan(bundle(
                participants=people() + [
                    {"id": "guest", "name": "Guest",
                     "cursor": {"x": 100, "y": 600}}],
                accepted=[{
                    "code": "liveboard-idle",
                    "reason": "guest is observing"}])))
        self.assertEqual(waived["warnings"], 0)
        self.assertEqual(waived["waived"],
                         ["liveboard-idle"])
        bad = liveboard.liveboard_check(
            liveboard.liveboard_plan(bundle(
                participants=people() + [
                    {"id": "guest", "name": "Guest",
                     "cursor": {"x": 100, "y": 600}}],
                accepted=[
                    {"code": "liveboard-idle"},
                    {"code": "liveboard-nope",
                     "reason": "x"}])))
        self.assertIn("liveboard-accept-no-reason",
                      codes(bad, "error"))
        self.assertIn("liveboard-accept-unknown-code",
                      codes(bad, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = liveboard.liveboard_plan(
            bundle(licence="GPL-3.0"))
        plan["findings"] = []
        self.assertEqual(
            liveboard.liveboard_check(plan)["errors"], 1)
        with self.assertRaises(ValueError):
            liveboard.liveboard_check(
                {"kind": "algostory"})
        with self.assertRaises(ValueError):
            liveboard.liveboard_plan("nope")

    def test_report_text_coverage(self):
        plan = liveboard.liveboard_plan(bundle())
        self.assertEqual(
            liveboard.liveboard_report(plan)["by_code"],
            {})
        self.assertEqual(
            liveboard.liveboard_text(plan),
            "liveboard: 0 error(s), 0 warning(s), "
            "liveboard_ready=True — SHIPS")
        coverage = liveboard.liveboard_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][0],
                         "declared")


class LiveboardRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.liveboard", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 299)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.liveboard"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["liveboard_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_BOARD_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.liveboard"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.liveboard")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.liveboard"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/liveboard_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 211)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_BOARD_SHA)
        self.assertEqual(
            report_sha(demo["liveboard_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["liveboard_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["liveboard_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
