"""اختبارات بوابة doodla (film.doodla).

الحالة الجيدة والتحذيرية والسيئة بأرقام مرجع القلم
حرفيًا (دلتا deterministic-sketch بعد 6744dca حتى
e5f290f): الجيدة 6 ضربات مرسومة/حبر معاينة 5128
وحصة 0.034776 ونسبة حبر 4.3746 وهاش إثبات
0cff7758، التحذيرية اهتزاز 12 وحبر 6607 ونسبة
4.313 وهاش c3034aff وتحذير واحد، والسيئة 4 أخطاء
بنفس الأكواد والرسائل والحقائق.
"""

import copy
import hashlib
import json
import math
import unittest

from white_rose import core, doodla
from white_rose.doodla import (sketch_png, sketch_proof,
                               sketch_render)

PEN_GOOD_SHA = ("0cff7758fbba3ded8f75e7ce2e519ce08bedc5"
                "a1565740c2422f489f4c3858e4")
PEN_WARN_SHA = ("c3034aff92766e8fefa2661511468f59a9a624"
                "41fb563600cb1b45201dd818a4")
PEN_GOOD_PNG = ("bc1065e1187f02e4eb2ed91caab8c60a908525b"
                "2972202c64f743a22d27b77f2")
PEN_FINAL_PNG = ("50655c1de8cf6ba1d8c0b5dfcbd64d1fd18607"
                 "fc929fd49998cce04ec3d015b7")


def dawn_props(jitter=1.5):
    def arc(cx, cy, r, a0, a1, n=40):
        return [[cx + r * math.cos(a0 + (a1 - a0) * i
                                   / (n - 1)),
                 cy + r * math.sin(a0 + (a1 - a0) * i
                                   / (n - 1))]
                for i in range(n)]
    return {"width": 512, "height": 288,
            "background": [250, 247, 240], "strokes": [
        {"id": "sun", "points": arc(256, 210, 70,
                                    math.pi, 2 * math.pi),
         "width": 5, "colour": [190, 60, 50],
         "jitter": jitter, "passes": 2, "reveal": [0, 2]},
        {"id": "hill-l",
         "points": [[0, 240], [120, 205], [260, 238],
                    [512, 215]],
         "width": 4, "colour": [60, 70, 90],
         "jitter": 1.0, "reveal": [0.5, 2.5]},
        {"id": "hill-r",
         "points": [[0, 262], [180, 232], [360, 258],
                    [512, 240]],
         "width": 4, "colour": [40, 90, 70],
         "jitter": 1.0, "passes": 2, "reveal": [1, 3]},
        {"id": "bird1", "points": [[150, 80], [170, 66],
                                   [190, 80]],
         "width": 3, "colour": [40, 32, 48],
         "jitter": 0.8, "reveal": [1.5, 2.2]},
        {"id": "bird2", "points": [[320, 60], [338, 48],
                                   [356, 60]],
         "width": 3, "colour": [40, 32, 48],
         "jitter": 0.8, "reveal": [1.8, 2.5]},
        {"id": "rays", "points": [[256, 120], [256, 92]],
         "width": 3, "colour": [220, 150, 40],
         "jitter": 0.5, "reveal": [2, 2.8]}]}


def bundle(props=None, rendered=None, seed=7, time_s=3.0,
           film=None, source=None):
    props = dawn_props() if props is None else props
    if rendered is None:
        rendered = sketch_proof(props, seed, time_s)
    return {"film": ({"name": "dawn-sketch-v1"}
                     if film is None else film),
            "source": ("dawn props 2026-12-10"
                       if source is None else source),
            "props": props, "seed": seed,
            "time_s": time_s, "rendered": rendered,
            "status": rendered.get("status"),
            "accepted": []}


def bad_bundle():
    rendered = copy.deepcopy(sketch_proof(
        dawn_props(), 7, 3.0))
    rendered["preview"]["png_sha256"] = "0" * 64
    rendered["sha256"] = "0" * 64
    rendered["status"] = "failed"
    return bundle(rendered=rendered, film={"name": ""},
                  source="")


def codes(result):
    return [f["code"] for f in result["findings"]]


class RenderTests(unittest.TestCase):
    def test_pen_good_proof_verbatim(self):
        proof = sketch_proof(dawn_props(), 7, 3.0)
        self.assertEqual(proof["sha256"], PEN_GOOD_SHA)
        self.assertEqual(proof["ink_ratio"], 4.3746)
        self.assertEqual(proof["status"], "completed")
        preview, final = proof["preview"], proof["final"]
        self.assertEqual(preview["png_sha256"],
                         PEN_GOOD_PNG)
        self.assertEqual(final["png_sha256"],
                         PEN_FINAL_PNG)
        self.assertEqual(
            (preview["width_px"], preview["height_px"],
             preview["strokes_total"],
             preview["strokes_drawn"],
             preview["points_drawn"],
             preview["length_doc"],
             preview["ink_pixels"],
             preview["ink_share"],
             preview["ink_bbox"],
             preview["png_bytes"]),
            (512, 288, 6, 6, 56, 1379.242, 5128,
             0.034776, [0, 46, 511, 264], 2670))
        self.assertEqual(
            (final["width_px"], final["height_px"],
             final["ink_pixels"], final["ink_share"],
             final["ink_bbox"], final["png_bytes"]),
            (1024, 576, 22433, 0.038033,
             [0, 93, 1023, 528], 6456))

    def test_pen_warn_proof_verbatim(self):
        proof = sketch_proof(dawn_props(jitter=12.0),
                             7, 3.0)
        self.assertEqual(proof["sha256"], PEN_WARN_SHA)
        self.assertEqual(proof["ink_ratio"], 4.313)
        self.assertEqual(proof["preview"]["ink_pixels"],
                         6607)
        self.assertEqual(proof["preview"]["ink_share"],
                         0.044807)
        self.assertEqual(proof["final"]["ink_pixels"],
                         28496)

    def test_deterministic_same_input_same_hash(self):
        a = sketch_render(dawn_props(), 7, 3.0)
        b = sketch_render(dawn_props(), 7, 3.0)
        self.assertEqual(a, b)
        self.assertEqual(
            hashlib.sha256(sketch_png(
                dawn_props(), 7, 3.0)).hexdigest(),
            a["png_sha256"])

    def test_seed_changes_pixels(self):
        a = sketch_render(dawn_props(), 7, 3.0)
        b = sketch_render(dawn_props(), 8, 3.0)
        self.assertNotEqual(a["png_sha256"],
                            b["png_sha256"])

    def test_reveal_partial_and_empty(self):
        early = sketch_render(dawn_props(), 7, 0.0)
        self.assertEqual(early["strokes_drawn"], 0)
        self.assertEqual(early["ink_pixels"], 0)
        self.assertIsNone(early["ink_bbox"])
        mid = sketch_render(dawn_props(), 7, 1.0)
        self.assertGreater(mid["strokes_drawn"], 0)
        self.assertLess(mid["length_doc"], 1379.242)

    def test_scale_bounds(self):
        with self.assertRaises(ValueError):
            sketch_render(dawn_props(), 7, 3.0, scale=0.01)
        with self.assertRaises(ValueError):
            sketch_png(dawn_props(), 7, 3.0, scale=9.0)

    def test_props_budgets_refuse(self):
        props = dawn_props()
        props["strokes"] = props["strokes"] * 50
        with self.assertRaises(ValueError):
            sketch_proof(props, 7, 3.0)
        props = dawn_props()
        props["width"] = 8
        with self.assertRaises(ValueError):
            sketch_proof(props, 7, 3.0)
        props = dawn_props()
        props["strokes"][0]["jitter"] = 99
        with self.assertRaises(ValueError):
            sketch_proof(props, 7, 3.0)
        props = dawn_props()
        props["strokes"][1]["id"] = "sun"
        with self.assertRaises(ValueError):
            sketch_proof(props, 7, 3.0)
        props = dawn_props()
        props["strokes"][0]["reveal"] = [2, 2]
        with self.assertRaises(ValueError):
            sketch_proof(props, 7, 3.0)


class GateTests(unittest.TestCase):
    def test_good_ships(self):
        result = doodla.doodla_check(
            doodla.doodla_plan(bundle()))
        self.assertTrue(result["ok"])
        self.assertEqual(
            (result["errors"], result["warnings"]), (0, 0))
        self.assertTrue(result["doodla_ready"])
        self.assertTrue(result["complete"])
        self.assertTrue(result["doodla_verified"])
        self.assertEqual(result["facts"], {
            "stroke_count": 6, "strokes_drawn": 6,
            "ink_pixels": 5128, "ink_share": 0.034776,
            "ink_ratio": 4.3746, "length_doc": 1379.242,
            "sha256": PEN_GOOD_SHA})

    def test_warn_jitter_only(self):
        result = doodla.doodla_check(doodla.doodla_plan(
            bundle(props=dawn_props(jitter=12.0))))
        self.assertTrue(result["ok"])
        self.assertEqual(
            (result["errors"], result["warnings"]), (0, 1))
        self.assertEqual(codes(result),
                         ["doodla-jitter-high"])
        self.assertFalse(result["doodla_ready"])
        self.assertFalse(result["doodla_verified"])
        self.assertEqual(result["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_bad_four_errors_pen_codes(self):
        result = doodla.doodla_check(
            doodla.doodla_plan(bad_bundle()))
        self.assertFalse(result["ok"])
        self.assertEqual(
            (result["errors"], result["warnings"]), (4, 0))
        self.assertEqual(codes(result), [
            "doodla-film-undeclared",
            "doodla-source-undeclared",
            "doodla-rendered-mismatch",
            "doodla-output-failed"])
        self.assertFalse(result["doodla_ready"])
        self.assertEqual(result["facts"]["sha256"],
                         "0" * 64)

    def test_undeclared_props_seed_time(self):
        b = bundle()
        b["props"] = None
        b["seed"] = None
        b["time_s"] = None
        result = doodla.doodla_check(
            doodla.doodla_plan(b))
        self.assertEqual(codes(result), [
            "doodla-props-undeclared",
            "doodla-seed-undeclared",
            "doodla-time-undeclared"])

    def test_invalid_props(self):
        props = dawn_props()
        props["strokes"][0]["width"] = 100
        b = bundle()
        b["props"] = props
        result = doodla.doodla_check(
            doodla.doodla_plan(b))
        self.assertIn("doodla-invalid-input",
                      codes(result))

    def test_too_few_strokes(self):
        props = dawn_props()
        props["strokes"] = props["strokes"][:2]
        result = doodla.doodla_check(doodla.doodla_plan(
            bundle(props=props)))
        self.assertIn("doodla-too-few-strokes",
                      codes(result))

    def test_empty_ink_at_time_zero(self):
        result = doodla.doodla_check(doodla.doodla_plan(
            bundle(time_s=0.0)))
        self.assertIn("doodla-empty-ink", codes(result))

    def test_status_unknown(self):
        b = bundle()
        b["status"] = "running"
        b["rendered"]["status"] = "running"
        result = doodla.doodla_check(
            doodla.doodla_plan(b))
        self.assertIn("doodla-status-unknown",
                      codes(result))

    def test_accepted_waives_but_not_verified(self):
        b = bundle(props=dawn_props(jitter=12.0))
        b["accepted"] = [{
            "code": "doodla-jitter-high",
            "reason": "heavy hand is the look"}]
        result = doodla.doodla_check(
            doodla.doodla_plan(b))
        self.assertEqual(result["waived"],
                         ["doodla-jitter-high"])
        self.assertEqual(result["warnings"], 0)
        self.assertFalse(result["doodla_verified"])
        self.assertFalse(result["doodla_ready"])

    def test_accepted_needs_reason_and_real_code(self):
        b = bundle(props=dawn_props(jitter=12.0))
        b["accepted"] = [
            {"code": "doodla-jitter-high", "reason": ""},
            {"code": "doodla-nope", "reason": "x"}]
        result = doodla.doodla_check(
            doodla.doodla_plan(b))
        self.assertIn("doodla-accept-no-reason",
                      codes(result))
        self.assertIn("doodla-accept-unknown-code",
                      codes(result))

    def test_check_rejects_foreign_plan(self):
        with self.assertRaises(ValueError):
            doodla.doodla_check({"kind": "foldkey"})

    def test_coverage_six_guarantees(self):
        c = doodla.doodla_coverage()
        self.assertEqual((c["total"], c["enforced"]),
                         (6, 6))
        self.assertEqual(
            c["guarantees"],
            ["declared", "deterministic", "scale",
             "facts", "ink", "output"])

    def test_report_and_text(self):
        rep = doodla.doodla_report(
            doodla.doodla_plan(bundle()))
        self.assertEqual(rep["by_code"], {})
        self.assertIn("SHIPS", rep["text"])
        bad = doodla.doodla_report(
            doodla.doodla_plan(bad_bundle()))
        self.assertIn("BLOCKED", bad["text"])
        self.assertEqual(
            bad["by_code"]["doodla-rendered-mismatch"], 1)


class HandlerTests(unittest.TestCase):
    def test_registered_in_core(self):
        self.assertIn("film.doodla", core.HANDLERS)
        self.assertIn("film.doodla", core.INFO)
        self.assertEqual(len(core.HANDLERS), 296)

    def test_handler_measure_mode(self):
        r = core.HANDLERS["film.doodla"]({
            "film": {"name": "dawn-sketch-v1"},
            "source": "dawn props 2026-12-10",
            "props": dawn_props(), "seed": 7,
            "time_s": 3.0})
        self.assertEqual(r["mode"], "measure")
        self.assertTrue(r["doodla_ready"])
        self.assertEqual(r["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_handler_declared_mode(self):
        r = core.HANDLERS["film.doodla"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("rendered", r)
        self.assertTrue(r["doodla_ready"])

    def test_handler_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.doodla"]({"film": {}})
        with self.assertRaises(ValueError):
            core.HANDLERS["film.doodla"](
                {"props": dawn_props()})

    def test_demo_file_hash(self):
        with open("examples/doodla_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 171)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
            separators=(",", ":")).encode(
                "utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_GOOD_SHA)


if __name__ == "__main__":
    unittest.main()
