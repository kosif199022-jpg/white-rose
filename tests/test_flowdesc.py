"""اختبارات بوابة film.flowdesc (وصف منطق سير العمل).

عناصر إثبات القلم الحي نفسها (تدفق فجر: Brief إلى
Publish وقرار متفرع)؛ قاموس التقرير وهاشاته وSVG
معاد إنتاجها حرفيًا: الجيدة sha 7baa8d8a… والسيئة
417375f4… (خطآن وتحذير) والتحذيرية a4b55047…
(ملاحظة بلا عنوان)، ونص audit run 78 الحرفي.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, flowdesc

PEN_GOOD_SHA = ("7baa8d8a0e011fc67f25967f67c00ce2c1bd"
                "389cfed0c138fde368ab91f652a4")
PEN_BAD_SHA = ("417375f4b893a06ebb9bdd75d5f7db26f959b"
               "a2169c7d298f702c0c064bad823")
PEN_WARN_SHA = ("a4b550471cf05985f43f85216a54d4e66ffd"
                "e6182e4d20de9e448d3cbe65ee8c")
PEN_FLOW_SHA = ("3db037d03a250f207fb6996f576ad77c142f"
                "886e567d6919d0e039000a81767d")
PEN_SVG_SHA = ("35f6d93e42f91d36531ea972cff8d48f05df7"
               "e21b7bf9bc6a574fe098c2a07f9")
PNG_SHA = ("c9afe20f6daddb87d4a6d25c91607bce054fac1c"
           "c130ed70a044808abf47de5d")


def nodes():
    return [
        {"id": "brief", "kind": "card", "role": "start",
         "label": "Brief", "x": 0, "y": 0},
        {"id": "shots", "kind": "card", "role": "step",
         "label": "Shots", "x": 200, "y": 0},
        {"id": "ok", "kind": "shape", "role": "decision",
         "label": "Approved?", "x": 400, "y": 0},
        {"id": "render", "kind": "card", "role": "step",
         "label": "Render", "x": 600, "y": 0},
        {"id": "revise", "kind": "sticky", "role": "step",
         "label": "Revise", "x": 600, "y": 160},
        {"id": "publish", "kind": "card", "role": "end",
         "label": "Publish", "x": 800, "y": 80}]


def edges():
    return [{"from": "brief", "to": "shots"},
            {"from": "shots", "to": "ok"},
            {"from": "ok", "to": "render", "label": "yes"},
            {"from": "ok", "to": "revise", "label": "no"},
            {"from": "render", "to": "publish"},
            {"from": "revise", "to": "publish"}]


def bundle(**over):
    data = {"film": {"name": "dawn-flow"},
            "licence": "MIT",
            "nodes": nodes(), "edges": edges(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = flowdesc.flowdesc_compile(
            data["nodes"], data.get("edges"))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    return bundle(
        licence="GPL-3.0",
        edges=[e for e in edges()
               if e.get("label") != "no"])


def warn_bundle():
    return bundle(nodes=nodes() + [
        {"id": "blank", "kind": "note", "role": "note",
         "label": "", "x": 0, "y": 300}])


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class FlowdescCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        plan = flowdesc.flowdesc_plan(bundle())
        report = flowdesc.flowdesc_report(plan)
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["flowdesc_ready"])
        self.assertEqual(
            report["facts"]["sha256"], PEN_FLOW_SHA)
        self.assertEqual(report["facts"]["numbered"], 6)
        self.assertEqual(
            report["facts"]["longest_path"],
            ["brief", "shots", "ok", "render", "publish"])

    def test_pen_proof_bad_exact(self):
        report = flowdesc.flowdesc_report(
            flowdesc.flowdesc_plan(bad_bundle()))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(
            flowdesc.flowdesc_text(
                flowdesc.flowdesc_plan(bad_bundle())),
            "flowdesc: 2 error(s), 1 warning(s), "
            "flowdesc_ready=False — BLOCKED\n"
            "[flowdesc-licence] licence 'GPL-3.0' "
            "is not MIT\n"
            "[flowdesc-decision-gap] decision(s) "
            "without two labelled branches: ['ok']\n"
            "[flowdesc-unreachable] node(s) unreachable "
            "from start: ['revise']")

    def test_pen_proof_warn_exact(self):
        report = flowdesc.flowdesc_report(
            flowdesc.flowdesc_plan(warn_bundle()))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)

    def test_flow_text_numbered(self):
        compiled = flowdesc.flowdesc_compile(
            nodes(), edges())
        lines = compiled["flow_text"].splitlines()
        self.assertEqual(len(lines), 6)
        self.assertTrue(lines[0].startswith(
            "1. [start] Brief -> shots"))
        self.assertIn("render (yes)", lines[2])
        self.assertIn("revise (no)", lines[2])

    def test_svg_and_png_hashes(self):
        svg = flowdesc.flowdesc_svg_text(nodes(), edges())
        self.assertEqual(
            hashlib.sha256(svg.encode()).hexdigest(),
            PEN_SVG_SHA)
        png = flowdesc.flowdesc_png_bytes(nodes(), edges())
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))

    def test_cycle_named_never_numbered(self):
        cyclic = edges() + [{"from": "publish",
                             "to": "brief"}]
        compiled = flowdesc.flowdesc_compile(
            nodes(), cyclic)
        self.assertEqual(compiled["stats"]["numbered"], 0)
        self.assertEqual(
            len(compiled["stats"]["in_cycle"]), 6)
        result = flowdesc.flowdesc_check(
            flowdesc.flowdesc_plan(bundle(edges=cyclic)))
        self.assertIn("flowdesc-cycle",
                      codes(result, "error"))

    def test_gaps_measured(self):
        extra = nodes() + [
            {"id": "lost", "kind": "card", "role": "step",
             "label": "Shots", "x": 0, "y": 400}]
        compiled = flowdesc.flowdesc_compile(
            extra, edges())
        self.assertEqual(compiled["stats"]["orphans"],
                         ["lost"])
        self.assertEqual(compiled["stats"]["dead_ends"],
                         ["lost"])
        self.assertEqual(
            compiled["stats"]["duplicate_labels"],
            {"shots": ["shots", "lost"]})
        result = flowdesc.flowdesc_check(
            flowdesc.flowdesc_plan(bundle(nodes=extra)))
        self.assertIn("flowdesc-orphans",
                      codes(result, "warning"))
        self.assertIn("flowdesc-dead-ends",
                      codes(result, "warning"))
        self.assertIn("flowdesc-duplicate-labels",
                      codes(result, "warning"))

    def test_no_start_no_end(self):
        plain = [dict(n, role="step") for n in nodes()]
        result = flowdesc.flowdesc_check(
            flowdesc.flowdesc_plan(bundle(nodes=plain)))
        self.assertIn("flowdesc-no-start",
                      codes(result, "error"))
        self.assertIn("flowdesc-no-end",
                      codes(result, "error"))

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            flowdesc.flowdesc_compile([])
        with self.assertRaises(ValueError):
            flowdesc.flowdesc_compile(
                nodes() + [nodes()[0]], edges())
        with self.assertRaises(ValueError):
            flowdesc.flowdesc_compile(
                nodes(), [{"from": "brief",
                           "to": "ghost"}])
        with self.assertRaises(ValueError):
            flowdesc.flowdesc_compile(
                nodes(), [{"from": "brief",
                           "to": "brief"}])
        with self.assertRaises(ValueError):
            flowdesc.flowdesc_compile(
                [dict(nodes()[0], role="boss")], [])
        with self.assertRaises(ValueError):
            flowdesc.flowdesc_compile(
                [dict(nodes()[0], kind="blob")], [])
        with self.assertRaises(ValueError):
            flowdesc.flowdesc_compile(
                nodes(), edges() + [edges()[0]])

    def test_hash_prefix_ids(self):
        hashed = [dict(n, id="#" + n["id"])
                  for n in nodes()]
        compiled = flowdesc.flowdesc_compile(
            hashed, edges())
        self.assertEqual(compiled["sha256"], PEN_FLOW_SHA)


class FlowdescGateTests(unittest.TestCase):
    def test_licence_and_film(self):
        result = flowdesc.flowdesc_check(
            flowdesc.flowdesc_plan(bundle(
                film={}, licence="GPL-3.0")))
        self.assertIn("flowdesc-film-undeclared",
                      codes(result, "error"))
        self.assertIn("flowdesc-licence",
                      codes(result, "error"))

    def test_status(self):
        for status, code in (
                ("failed", "flowdesc-output-failed"),
                ("weird", "flowdesc-status-unknown")):
            result = flowdesc.flowdesc_check(
                flowdesc.flowdesc_plan(
                    bundle(status=status)))
            self.assertIn(code, codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["stats"]["numbered"] = 5
        result = flowdesc.flowdesc_check(
            flowdesc.flowdesc_plan(data))
        self.assertIn("flowdesc-rendered-mismatch",
                      codes(result, "error"))
        data = bundle()
        del data["rendered"]
        result = flowdesc.flowdesc_check(
            flowdesc.flowdesc_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["flowdesc_ready"])

    def test_invalid_input_finding(self):
        result = flowdesc.flowdesc_check(
            flowdesc.flowdesc_plan(bundle(
                edges=[{"from": "brief",
                        "to": "ghost"}])))
        self.assertIn("flowdesc-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        waived = flowdesc.flowdesc_check(
            flowdesc.flowdesc_plan(bundle(
                nodes=nodes() + [
                    {"id": "blank", "kind": "note",
                     "role": "note", "label": "",
                     "x": 0, "y": 300}],
                accepted=[{
                    "code": "flowdesc-unlabelled",
                    "reason": "blank note is intentional"}])))
        self.assertEqual(waived["warnings"], 0)
        self.assertEqual(waived["waived"],
                         ["flowdesc-unlabelled"])
        bad = flowdesc.flowdesc_check(
            flowdesc.flowdesc_plan(bundle(
                nodes=nodes() + [
                    {"id": "blank", "kind": "note",
                     "role": "note", "label": "",
                     "x": 0, "y": 300}],
                accepted=[
                    {"code": "flowdesc-unlabelled"},
                    {"code": "flowdesc-nope",
                     "reason": "x"}])))
        self.assertIn("flowdesc-accept-no-reason",
                      codes(bad, "error"))
        self.assertIn("flowdesc-accept-unknown-code",
                      codes(bad, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = flowdesc.flowdesc_plan(
            bundle(licence="GPL-3.0"))
        plan["findings"] = []
        self.assertEqual(
            flowdesc.flowdesc_check(plan)["errors"], 1)
        with self.assertRaises(ValueError):
            flowdesc.flowdesc_check({"kind": "gridinspect"})
        with self.assertRaises(ValueError):
            flowdesc.flowdesc_plan("nope")

    def test_report_text_coverage(self):
        plan = flowdesc.flowdesc_plan(bundle())
        self.assertEqual(
            flowdesc.flowdesc_report(plan)["by_code"], {})
        self.assertEqual(
            flowdesc.flowdesc_text(plan),
            "flowdesc: 0 error(s), 0 warning(s), "
            "flowdesc_ready=True — SHIPS")
        coverage = flowdesc.flowdesc_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][0],
                         "declared")


class FlowdescRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.flowdesc", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 352)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.flowdesc"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["flowdesc_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_FLOW_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.flowdesc"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.flowdesc")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.flowdesc"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/flowdesc_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 208)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_FLOW_SHA)
        self.assertEqual(
            demo["flowdesc_warnings"]["warnings"], 1)
        self.assertEqual(
            report_sha(demo["flowdesc_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["flowdesc_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["flowdesc_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
