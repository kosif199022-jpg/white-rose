"""اختبارات بوابة film.coordgrid (تثبيت شبكة الإحداثيات).

عناصر إثبات القلم الحي نفسها (شبكة فجر 10×8: عنوان
ومصغّرة وزر نشر ونقاط ممركزة)؛ قاموس التقرير
وهاشاته وSVG معاد إنتاجها حرفيًا: الجيدة ca9b352e…
والسيئة a706e1b6… (خطآن) والتحذيرية da291a7d…
(ثقة منخفضة).
"""
import copy
import hashlib
import json
import unittest

from white_rose import coordgrid, core

PEN_GOOD_SHA = ("ca9b352ea0c75a71b2c049e2aeeb419336331"
                "6e35bf16ca4df546277b4b365ca")
PEN_BAD_SHA = ("a706e1b680389dd7f3c6d3f827e509782044a"
               "7d678fe6f2918bbf3001549e603")
PEN_WARN_SHA = ("da291a7d92f859b1be78c1be7b4ecb94c7771d"
                "c704e86186814f1bcb0e923d17")
PEN_GRID_SHA = ("de981347312c86baf6a4a37d9db4551788ed7"
                "9be650d19487d3c322a5d50fb09")
PEN_SVG_SHA = ("30fcd01baa668e2230b8e38759d7d74498632b"
               "0300ff9757e81fcd92c665765f")
PNG_SHA = ("d0922fc4aceaff95a622a873a362d29c2e5f59f12"
           "6da68c28313a7c16ef0bbfd")


def viewport():
    return {"width": 1000, "height": 800}


def targets():
    return [
        {"id": "title", "label": "Title", "x": 100,
         "y": 60, "w": 400, "h": 60},
        {"id": "thumb", "label": "Thumbnail", "x": 120,
         "y": 240, "w": 240, "h": 180},
        {"id": "publish", "label": "Publish", "x": 720,
         "y": 640, "w": 200, "h": 80}]


def picks():
    return [
        {"target": "title", "x": 300, "y": 90,
         "cell": "D1", "confidence": 0.95},
        {"target": "thumb", "x": 240, "y": 330,
         "cell": "C4", "confidence": 0.9},
        {"target": "publish", "x": 820, "y": 680,
         "cell": "I7", "confidence": 0.92}]


def bundle(**over):
    data = {"film": {"name": "dawn-grid"},
            "licence": "contract-only",
            "viewport": viewport(), "targets": targets(),
            "picks": picks(), "cols": 10, "rows": 8,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = coordgrid.coordgrid_compile(
            data["viewport"], data["targets"],
            data.get("picks"), data.get("cols", 10),
            data.get("rows", 8))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    bad = picks()
    bad[2] = {"target": "publish", "x": 100, "y": 100,
              "cell": "B2", "confidence": 0.9}
    return bundle(licence="GPL-3.0", picks=bad)


def warn_bundle():
    low = picks()
    low[0] = dict(low[0], confidence=0.4)
    return bundle(picks=low)


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class CoordgridCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        report = coordgrid.coordgrid_report(
            coordgrid.coordgrid_plan(bundle()))
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["coordgrid_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_GRID_SHA)
        self.assertEqual(report["facts"]["hits"], 3)
        self.assertEqual(report["facts"]["accuracy"], 1.0)

    def test_pen_proof_bad_exact(self):
        report = coordgrid.coordgrid_report(
            coordgrid.coordgrid_plan(bad_bundle()))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            coordgrid.coordgrid_text(
                coordgrid.coordgrid_plan(bad_bundle())),
            "coordgrid: 2 error(s), 0 warning(s), "
            "coordgrid_ready=False — BLOCKED\n"
            "[coordgrid-licence] licence 'GPL-3.0' is "
            "not contract-only (source licence "
            "unverified)\n"
            "[coordgrid-miss] pick(s) outside their "
            "target: ['publish']")

    def test_pen_proof_warn_exact(self):
        report = coordgrid.coordgrid_report(
            coordgrid.coordgrid_plan(warn_bundle()))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)

    def test_cells_and_centres(self):
        compiled = coordgrid.coordgrid_compile(
            viewport(), targets(), picks(), 10, 8)
        self.assertEqual(
            [p["cell"] for p in compiled["picks"]],
            ["D1", "C4", "I7"])
        self.assertEqual(
            compiled["targets"][0]["centre"], [300.0, 90.0])
        self.assertEqual(
            compiled["targets"][2]["centre_cell"], "I7")
        self.assertEqual(compiled["stats"]["accuracy"], 1.0)
        self.assertEqual(compiled["cell"],
                         {"w": 100.0, "h": 100.0})

    def test_svg_and_png_hashes(self):
        svg = coordgrid.coordgrid_svg_text(
            viewport(), targets(), picks(), 10, 8)
        self.assertEqual(
            hashlib.sha256(svg.encode()).hexdigest(),
            PEN_SVG_SHA)
        png = coordgrid.coordgrid_png_bytes(
            viewport(), targets(), picks(), 10, 8)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))

    def test_ambiguous_and_cell_mismatch(self):
        overlap = targets() + [
            {"id": "card", "label": "Card", "x": 200,
             "y": 40, "w": 300, "h": 100}]
        claimed = picks()
        claimed[0] = dict(claimed[0], cell="A1")
        result = coordgrid.coordgrid_check(
            coordgrid.coordgrid_plan(bundle(
                targets=overlap, picks=claimed + [
                    {"target": "card", "x": 250, "y": 90,
                     "cell": "C1", "confidence": 0.9}])))
        self.assertIn("coordgrid-ambiguous",
                      codes(result, "error"))
        self.assertIn("coordgrid-cell-mismatch",
                      codes(result, "error"))

    def test_unpicked_duplicate_out_of_viewport(self):
        stray = picks()[:2] + [
            {"target": "title", "x": 1500, "y": 90,
             "confidence": 0.9}]
        result = coordgrid.coordgrid_check(
            coordgrid.coordgrid_plan(bundle(picks=stray)))
        self.assertIn("coordgrid-unpicked",
                      codes(result, "error"))
        self.assertIn("coordgrid-duplicate-pick",
                      codes(result, "error"))
        self.assertIn("coordgrid-out-of-viewport",
                      codes(result, "error"))

    def test_tiny_near_edge_off_centre_warnings(self):
        small = targets() + [
            {"id": "dot", "label": "Dot", "x": 10,
             "y": 700, "w": 20, "h": 20}]
        edge = picks()
        edge[0] = {"target": "title", "x": 104, "y": 90,
                   "cell": "B1", "confidence": 0.9}
        result = coordgrid.coordgrid_check(
            coordgrid.coordgrid_plan(bundle(
                targets=small,
                picks=edge + [
                    {"target": "dot", "x": 20, "y": 710,
                     "cell": "A8", "confidence": 0.9}])))
        self.assertIn("coordgrid-tiny-target",
                      codes(result, "warning"))
        self.assertIn("coordgrid-near-edge",
                      codes(result, "warning"))
        self.assertIn("coordgrid-off-centre",
                      codes(result, "warning"))

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            coordgrid.coordgrid_compile(
                {"width": 0, "height": 10}, targets())
        with self.assertRaises(ValueError):
            coordgrid.coordgrid_compile(
                viewport(), targets(), picks(), cols=27)
        with self.assertRaises(ValueError):
            coordgrid.coordgrid_compile(
                viewport(), targets() + [targets()[0]])
        with self.assertRaises(ValueError):
            coordgrid.coordgrid_compile(
                viewport(), targets(),
                [{"target": "ghost", "x": 1, "y": 1}])
        with self.assertRaises(ValueError):
            coordgrid.coordgrid_compile(
                viewport(),
                [dict(targets()[0], x=900)])
        with self.assertRaises(ValueError):
            coordgrid.coordgrid_compile(
                viewport(), targets(),
                [dict(picks()[0], confidence=1.5)])

    def test_bbox_and_hash_prefix_ids(self):
        boxed = [{"id": "#" + t["id"],
                  "label": t["label"],
                  "bbox": {"x": t["x"], "y": t["y"],
                           "w": t["w"], "h": t["h"]}}
                 for t in targets()]
        compiled = coordgrid.coordgrid_compile(
            viewport(), boxed, picks(), 10, 8)
        self.assertEqual(compiled["sha256"], PEN_GRID_SHA)


class CoordgridGateTests(unittest.TestCase):
    def test_licence_and_film(self):
        result = coordgrid.coordgrid_check(
            coordgrid.coordgrid_plan(bundle(
                film={}, licence="MIT")))
        self.assertIn("coordgrid-film-undeclared",
                      codes(result, "error"))
        self.assertIn("coordgrid-licence",
                      codes(result, "error"))

    def test_status(self):
        for status, code in (
                ("failed", "coordgrid-output-failed"),
                ("weird", "coordgrid-status-unknown")):
            result = coordgrid.coordgrid_check(
                coordgrid.coordgrid_plan(
                    bundle(status=status)))
            self.assertIn(code, codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["stats"]["hits"] = 2
        result = coordgrid.coordgrid_check(
            coordgrid.coordgrid_plan(data))
        self.assertIn("coordgrid-rendered-mismatch",
                      codes(result, "error"))
        data = bundle()
        del data["rendered"]
        result = coordgrid.coordgrid_check(
            coordgrid.coordgrid_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["coordgrid_ready"])

    def test_invalid_input_finding(self):
        result = coordgrid.coordgrid_check(
            coordgrid.coordgrid_plan(bundle(
                picks=[{"target": "ghost", "x": 1,
                        "y": 1}])))
        self.assertIn("coordgrid-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        waived = coordgrid.coordgrid_check(
            coordgrid.coordgrid_plan(bundle(
                picks=[dict(picks()[0], confidence=0.4)]
                + picks()[1:],
                accepted=[{
                    "code": "coordgrid-low-confidence",
                    "reason": "zoom verified by hand"}])))
        self.assertEqual(waived["warnings"], 0)
        self.assertEqual(waived["waived"],
                         ["coordgrid-low-confidence"])
        bad = coordgrid.coordgrid_check(
            coordgrid.coordgrid_plan(bundle(
                picks=[dict(picks()[0], confidence=0.4)]
                + picks()[1:],
                accepted=[
                    {"code": "coordgrid-low-confidence"},
                    {"code": "coordgrid-nope",
                     "reason": "x"}])))
        self.assertIn("coordgrid-accept-no-reason",
                      codes(bad, "error"))
        self.assertIn("coordgrid-accept-unknown-code",
                      codes(bad, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = coordgrid.coordgrid_plan(
            bundle(licence="GPL-3.0"))
        plan["findings"] = []
        self.assertEqual(
            coordgrid.coordgrid_check(plan)["errors"], 1)
        with self.assertRaises(ValueError):
            coordgrid.coordgrid_check({"kind": "flowdesc"})
        with self.assertRaises(ValueError):
            coordgrid.coordgrid_plan("nope")

    def test_report_text_coverage(self):
        plan = coordgrid.coordgrid_plan(bundle())
        self.assertEqual(
            coordgrid.coordgrid_report(plan)["by_code"], {})
        self.assertEqual(
            coordgrid.coordgrid_text(plan),
            "coordgrid: 0 error(s), 0 warning(s), "
            "coordgrid_ready=True — SHIPS")
        coverage = coordgrid.coordgrid_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][0],
                         "declared")


class CoordgridRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.coordgrid", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 299)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.coordgrid"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["coordgrid_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_GRID_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.coordgrid"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.coordgrid")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.coordgrid"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/coordgrid_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 209)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_GRID_SHA)
        self.assertEqual(
            report_sha(demo["coordgrid_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["coordgrid_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["coordgrid_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
