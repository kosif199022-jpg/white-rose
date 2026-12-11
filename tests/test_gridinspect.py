"""اختبارات بوابة film.gridinspect (فحص بشبكة مغطاة).

عناصر إثبات القلم الحي نفسها (لوحة فجر 800×480،
خلية 40، رقعة #sun x=120)؛ قاموس التقرير وهاشاته
وSVG وPNG معاد إنتاجها حرفيًا: الجيدة sha
2f044f1a… والتحذيرية 6fa5fd2a… (خارج الشبكة)
والسيئة b37c36f9… (خطآن).
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, gridinspect

PEN_GOOD_SHA = ("2f044f1a1ab8024db32913b1368053da24555"
                "0a77c02ab38fc828dbd6950a67b")
PEN_WARN_SHA = ("6fa5fd2abe2c3f98e2d1f92ed219bba5d38b0"
                "db0c4278c9dbbe61756895b3ed2")
PEN_BAD_SHA = ("b37c36f9dc200072a8da34fb158664e172442e"
               "677e04fd14cccbc620467626c0")
PEN_SVG_SHA = ("f9a12a99d777b293ac58857ee561f1ecbc264e"
               "9335dc429a2a544be4fca9249c")
PEN_PNG_SHA = ("a0db4794589949bc61789d3fd49430740eebc7"
               "215e5c3d8ba5e645be55125c35")
CANVAS = {"w": 800, "h": 480}
PATCH = [{"id": "#sun", "set": {"x": 120}}]


def elements():
    return [
        {"id": "sun", "kind": "circle", "x": 80, "y": 40,
         "w": 120, "h": 120, "label": "Sun",
         "fill": "#F2C14E"},
        {"id": "title", "kind": "text", "x": 240, "y": 40,
         "w": 320, "h": 40, "label": "Dawn",
         "fill": "#EDEDF2"},
        {"id": "hill", "kind": "rect", "x": 40, "y": 320,
         "w": 320, "h": 120, "label": "Hill",
         "fill": "#4E9B47"},
        {"id": "house", "kind": "rect", "x": 440,
         "y": 240, "w": 160, "h": 160, "label": "House",
         "fill": "#C96F4A"},
        {"id": "tree", "kind": "rect", "x": 640, "y": 200,
         "w": 80, "h": 200, "label": "Tree",
         "fill": "#2E7D5B"}]


def bundle(**over):
    data = {"film": {"name": "dawn-canvas"},
            "licence": "contract-only",
            "canvas": dict(CANVAS), "elements": elements(),
            "cell": 40, "major_every": 4,
            "patches": copy.deepcopy(PATCH),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = gridinspect.gridinspect_compile(
            data["canvas"], data["elements"],
            data.get("cell", 40),
            data.get("major_every", 4),
            data.get("patches"))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def codes(result, severity=None):
    return {f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity}


class GridinspectCompileTests(unittest.TestCase):
    def test_proof_patch_and_cells(self):
        req = gridinspect.gridinspect_compile(
            dict(CANVAS), elements(), 40, 4,
            copy.deepcopy(PATCH))
        self.assertEqual(req["sha256"], PEN_GOOD_SHA)
        st = req["stats"]
        self.assertEqual((st["cols"], st["rows"]), (20, 12))
        self.assertEqual(st["col_labels"][0], "A")
        self.assertEqual(st["col_labels"][-1], "T")
        self.assertEqual(st["elements"], 5)
        self.assertEqual(st["patches_applied"], 1)
        self.assertEqual(st["off_grid"], [])
        self.assertEqual(st["out_of_canvas"], [])
        self.assertEqual(st["occupied_cells"], 67)
        self.assertEqual(st["coverage_share"], 0.2792)
        sun = req["elements"][0]
        self.assertEqual(sun["x"], 120.0)
        self.assertEqual(sun["cell_from"], "D2")
        self.assertEqual(sun["cell_to"], "F4")
        self.assertEqual(sun["cells_spanned"], 9)

    def test_off_grid_snap_target(self):
        req = gridinspect.gridinspect_compile(
            dict(CANVAS), elements(), 40, 4,
            [{"id": "tree", "set": {"x": 647}}])
        self.assertEqual(req["sha256"], PEN_WARN_SHA)
        self.assertEqual(req["stats"]["off_grid"], ["tree"])
        tree = [e for e in req["elements"]
                if e["id"] == "tree"][0]
        self.assertEqual(tree["grid_deviation"], 7.0)
        self.assertEqual(tree["snap_to"], [640.0, 200.0])

    def test_overlap_measured(self):
        data = elements()
        data[4]["x"] = 480
        data[4]["y"] = 240
        req = gridinspect.gridinspect_compile(
            dict(CANVAS), data, 40, 4)
        overlaps = req["stats"]["overlaps"]
        self.assertEqual(len(overlaps), 1)
        self.assertEqual(
            (overlaps[0]["a"], overlaps[0]["b"]),
            ("house", "tree"))
        self.assertEqual(overlaps[0]["area"], 12800.0)
        self.assertEqual(overlaps[0]["share_of_smaller"],
                         0.8)
        self.assertEqual(req["stats"]["max_overlap_share"],
                         0.8)

    def test_reading_order_and_margins(self):
        req = gridinspect.gridinspect_compile(
            dict(CANVAS), elements(), 40, 4,
            copy.deepcopy(PATCH))
        st = req["stats"]
        self.assertEqual(
            st["reading_order"],
            ["sun", "title", "tree", "house", "hill"])
        self.assertEqual(
            st["margins"],
            {"left": 40.0, "top": 40.0, "right": 80.0,
             "bottom": 40.0})
        self.assertEqual(st["aligned_y"],
                         {"40.0": ["sun", "title"]})
        self.assertEqual(st["empty_share"], 0.7208)

    def test_invalid_inputs_refused(self):
        good = elements()
        dup = elements() + [dict(elements()[0])]
        for canvas, els, cell, patches in (
                (dict(CANVAS), [], 40, None),
                (dict(CANVAS), dup, 40, None),
                (dict(CANVAS), good, 2, None),
                (dict(CANVAS), good, 40,
                 [{"id": "ghost", "set": {"x": 0}}]),
                (dict(CANVAS), good, 40,
                 [{"id": "sun",
                   "set": {"opacity": 0.5}}]),
                ({"w": 10, "h": 480}, good, 40, None)):
            with self.assertRaises(ValueError):
                gridinspect.gridinspect_compile(
                    canvas, els, cell, 4, patches)

    def test_svg_and_png(self):
        svg = gridinspect.gridinspect_svg_text(
            dict(CANVAS), elements(), 40, 4,
            copy.deepcopy(PATCH))
        self.assertEqual(
            hashlib.sha256(svg.encode()).hexdigest(),
            PEN_SVG_SHA)
        self.assertEqual(svg.count("<line"), 34)
        self.assertIn("#sun D2", svg)
        self.assertIn(">T<", svg)
        png = gridinspect.gridinspect_png_bytes(
            dict(CANVAS), elements(), 40, 4,
            copy.deepcopy(PATCH))
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PEN_PNG_SHA)


class GridinspectGateTests(unittest.TestCase):
    def test_good_ships(self):
        result = gridinspect.gridinspect_check(
            gridinspect.gridinspect_plan(bundle()))
        self.assertTrue(result["ok"])
        self.assertTrue(result["gridinspect_ready"])
        self.assertEqual(
            (result["errors"], result["warnings"]), (0, 0))
        self.assertEqual(result["facts"]["sha256"],
                         PEN_GOOD_SHA)

    def test_bad_blocks(self):
        result = gridinspect.gridinspect_check(
            gridinspect.gridinspect_plan(bundle(
                licence="GPL-3.0",
                patches=[{"id": "sun",
                          "set": {"x": 760}}])))
        self.assertFalse(result["ok"])
        self.assertEqual(result["errors"], 2)
        self.assertEqual(result["warnings"], 0)
        self.assertEqual(
            codes(result, "error"),
            {"gridinspect-licence",
             "gridinspect-out-of-canvas"})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_BAD_SHA)

    def test_warn_off_grid(self):
        result = gridinspect.gridinspect_check(
            gridinspect.gridinspect_plan(bundle(
                patches=[{"id": "tree",
                          "set": {"x": 647}}])))
        self.assertTrue(result["ok"])
        self.assertEqual(codes(result, "warning"),
                         {"gridinspect-off-grid"})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_undeclared_film_and_status(self):
        result = gridinspect.gridinspect_check(
            gridinspect.gridinspect_plan(bundle(
                film={}, status="failed")))
        self.assertIn("gridinspect-film-undeclared",
                      codes(result, "error"))
        self.assertIn("gridinspect-output-failed",
                      codes(result, "error"))
        result = gridinspect.gridinspect_check(
            gridinspect.gridinspect_plan(bundle(
                status="shipped")))
        self.assertIn("gridinspect-status-unknown",
                      codes(result, "error"))

    def test_overlap_heavy_and_unlabelled(self):
        data = elements()
        data[4]["x"] = 480
        data[4]["y"] = 240
        data[0]["label"] = ""
        result = gridinspect.gridinspect_check(
            gridinspect.gridinspect_plan(bundle(
                elements=data, patches=[])))
        self.assertIn("gridinspect-overlap-heavy",
                      codes(result, "error"))
        self.assertIn("gridinspect-unlabelled",
                      codes(result, "warning"))

    def test_rendered_mismatch_and_incomplete(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                elements=[])
        result = gridinspect.gridinspect_check(
            gridinspect.gridinspect_plan(data))
        self.assertIn("gridinspect-rendered-mismatch",
                      codes(result, "error"))
        self.assertFalse(result["gridinspect_ready"])
        data = bundle()
        del data["rendered"]
        result = gridinspect.gridinspect_check(
            gridinspect.gridinspect_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["gridinspect_ready"])

    def test_invalid_input_finding(self):
        result = gridinspect.gridinspect_check(
            gridinspect.gridinspect_plan(bundle(
                patches=[{"id": "ghost",
                          "set": {"x": 0}}])))
        self.assertIn("gridinspect-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        waived = gridinspect.gridinspect_check(
            gridinspect.gridinspect_plan(bundle(
                patches=[{"id": "tree",
                          "set": {"x": 647}}],
                accepted=[{
                    "code": "gridinspect-off-grid",
                    "reason": "tree leans"}])))
        self.assertEqual(waived["warnings"], 0)
        self.assertEqual(waived["waived"],
                         ["gridinspect-off-grid"])
        bad = gridinspect.gridinspect_check(
            gridinspect.gridinspect_plan(bundle(
                patches=[{"id": "tree",
                          "set": {"x": 647}}],
                accepted=[
                    {"code": "gridinspect-off-grid"},
                    {"code": "gridinspect-nope",
                     "reason": "x"}])))
        self.assertIn("gridinspect-accept-no-reason",
                      codes(bad, "error"))
        self.assertIn("gridinspect-accept-unknown-code",
                      codes(bad, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = gridinspect.gridinspect_plan(
            bundle(licence="GPL-3.0"))
        plan["findings"] = []
        self.assertEqual(
            gridinspect.gridinspect_check(plan)["errors"],
            1)
        with self.assertRaises(ValueError):
            gridinspect.gridinspect_check(
                {"kind": "readback"})
        with self.assertRaises(ValueError):
            gridinspect.gridinspect_plan("nope")

    def test_report_and_text(self):
        plan = gridinspect.gridinspect_plan(bundle())
        self.assertEqual(
            gridinspect.gridinspect_report(plan)["by_code"],
            {})
        self.assertIn(
            "SHIPS", gridinspect.gridinspect_text(plan))
        coverage = gridinspect.gridinspect_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][0],
                         "declared")


class GridinspectRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.gridinspect", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 244)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.gridinspect"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["gridinspect_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.gridinspect"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.gridinspect")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.gridinspect"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/gridinspect_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 207)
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
            demo["gridinspect_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(
            demo["gridinspect_failure"]["errors"], 2)
        self.assertEqual(
            demo["gridinspect_failure"]["facts"]["sha256"],
            PEN_BAD_SHA)


if __name__ == "__main__":
    unittest.main()
