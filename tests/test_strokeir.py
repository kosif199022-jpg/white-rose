"""اختبارات بوابة film.strokeir (تمثيل ضربات القلم الوسيط).

ضربات إثبات القلم الحي نفسها (نور بضغط جيدة، وبلا ضغط
تحذيرية)؛ قاموس التقرير وهاشاته معاد إنتاجها حرفيًا:
الجيدة sha ‏2aaa0269… والتحذيرية ddcf14d1… والسيئة
4 أخطاء بنفس الأكواد والرسائل والحقائق.
"""
import copy
import hashlib
import json
import math
import unittest

from white_rose import core, strokeir

PEN_GOOD_SHA = ("2aaa02698de01e12b1594f425236d26551cc0408"
                "ca25640b3b93f78ff8d28dd1")
PEN_WARN_SHA = ("ddcf14d1cae6f7e01cb126bffd018872aab29aa"
                "acc3e9a5a0a33e1ea618ab7ff")
SOURCE = {"engine": "living-pen stroke-ir (own code)",
          "licence": "MIT", "weights_licence": "none-used"}


def nur(pressure=True):
    strokes, clock = [], 0.0

    def add(points):
        nonlocal clock
        stroke = []
        for i, (x, y) in enumerate(points):
            point = {"x": round(x, 1), "y": round(y, 1),
                     "t": round(clock + i * 0.045, 3)}
            if pressure:
                point["pressure"] = round(
                    0.45 + 0.35 * math.sin(
                        math.pi * i / max(len(points) - 1, 1)),
                    3)
            stroke.append(point)
        clock += len(points) * 0.045 + 0.15
        strokes.append(stroke)

    add([(565 - 190 * u, 150 + 125 * math.sin(math.pi * u))
         for u in [i / 16 for i in range(17)]])
    add([(455 + 9 * i, 100 - 7 * i) for i in range(4)])
    add([(300 + 44 * math.cos(2 * math.pi * i / 14),
          165 + 44 * math.sin(2 * math.pi * i / 14))
         for i in range(15)])
    add([(300 - 95 * u, 209 + 55 * math.sin(math.pi * u / 2))
         for u in [i / 8 for i in range(9)]])
    add([(155 - 85 * u, 150 + 135 * u * u)
         for u in [i / 10 for i in range(11)]])
    return strokes


def bundle(strokes=None, rendered=None, film=None,
           source=None, **extra):
    strokes = nur() if strokes is None else strokes
    source = SOURCE if source is None else source
    if rendered is None:
        rendered = strokeir.stroke_ir_compile(
            strokes, source=source)
    out = {"film": ({"name": "dua-v1"} if film is None
                    else film),
           "source": source, "strokes": strokes,
           "params": {}, "rendered": rendered,
           "status": rendered.get("status"),
           "accepted": []}
    out.update(extra)
    return out


def codes(report):
    return [f["code"] for f in report["findings"]]


class CompileTests(unittest.TestCase):
    def test_pen_good_facts(self):
        ir = strokeir.stroke_ir_compile(nur(), source=SOURCE)
        self.assertEqual(ir["sha256"], PEN_GOOD_SHA)
        self.assertEqual(ir["stroke_count"], 5)
        self.assertEqual(ir["point_count"], 56)
        self.assertEqual(ir["duration_s"], 3.075)
        self.assertEqual(ir["arc_length"], 910.242)
        self.assertEqual(ir["width_mode"], "pressure")
        self.assertEqual(ir["max_speed"], 635.08)
        self.assertEqual(ir["bbox"], [70.0, 79.0, 565.0, 285.0])
        self.assertEqual(ir["licence_flags"], [])

    def test_speed_mode_when_no_pressure(self):
        ir = strokeir.stroke_ir_compile(
            nur(pressure=False), source=SOURCE)
        self.assertEqual(ir["sha256"], PEN_WARN_SHA)
        self.assertEqual(ir["width_mode"], "speed")

    def test_mixed_mode(self):
        strokes = nur()
        del strokes[0][0]["pressure"]
        ir = strokeir.stroke_ir_compile(strokes, source=SOURCE)
        self.assertEqual(ir["width_mode"], "mixed")

    def test_tuple_points_and_synthesised_time(self):
        ir = strokeir.stroke_ir_compile(
            [[(0, 0), (26, 0), (52, 0)],
             [(0, 50), (26, 50), (52, 50)]],
            source=SOURCE, smoothing_window=1)
        self.assertEqual(ir["stroke_count"], 2)
        self.assertGreater(ir["duration_s"], 0)
        self.assertEqual(ir["width_mode"], "speed")

    def test_pen_up_splits_stroke(self):
        strokes = [[{"x": 0, "y": 0, "t": 0.0},
                    {"x": 10, "y": 0, "t": 0.1},
                    {"x": 20, "y": 0, "t": 0.2,
                     "pen_down": False},
                    {"x": 30, "y": 0, "t": 0.3},
                    {"x": 40, "y": 0, "t": 0.4}],
                   [{"x": 0, "y": 50, "t": 0.5},
                    {"x": 10, "y": 50, "t": 0.6}]]
        ir = strokeir.stroke_ir_compile(strokes, source=SOURCE)
        self.assertEqual(ir["stroke_count"], 3)
        self.assertEqual(ir["pen_up_points"], 1)

    def test_smoothing_preserves_endpoints(self):
        ir = strokeir.stroke_ir_compile(nur(), source=SOURCE)
        first = ir["strokes"][0]["points"][0]
        self.assertEqual((first["x"], first["y"]), (565.0, 150.0))

    def test_baseline_levelling(self):
        ir = strokeir.stroke_ir_compile(
            nur(), source=SOURCE, baseline_y=300.0)
        self.assertNotEqual(ir["baseline_offset"], 0.0)
        self.assertAlmostEqual(ir["bbox"][3], 300.0, delta=30.0)

    def test_svg_animated_timing(self):
        ir = strokeir.stroke_ir_compile(nur(), source=SOURCE)
        self.assertIn("<svg", ir["svg"])
        self.assertIn("stroke-dashoffset", ir["svg"])
        self.assertEqual(ir["svg"].count("<path"), 5)

    def test_outline_is_ribbon_polygon(self):
        ir = strokeir.stroke_ir_compile(nur(), source=SOURCE)
        for stroke in ir["strokes"]:
            self.assertEqual(len(stroke["outline"]),
                             2 * len(stroke["points"]))

    def test_png_bytes_deterministic(self):
        a = strokeir.stroke_ir_png_bytes(nur(), source=SOURCE)
        b = strokeir.stroke_ir_png_bytes(nur(), source=SOURCE)
        self.assertEqual(a, b)
        self.assertTrue(a.startswith(b"\x89PNG"))

    def test_pressure_range_refused(self):
        strokes = nur()
        strokes[0][0]["pressure"] = 1.5
        with self.assertRaises(ValueError):
            strokeir.stroke_ir_compile(strokes, source=SOURCE)

    def test_time_order_refused(self):
        strokes = nur()
        strokes[0][3]["t"] = 0.0
        with self.assertRaises(ValueError):
            strokeir.stroke_ir_compile(strokes, source=SOURCE)

    def test_zero_dt_movement_refused(self):
        strokes = [[{"x": 0, "y": 0, "t": 0.0},
                    {"x": 10, "y": 0, "t": 0.0}],
                   [{"x": 0, "y": 50, "t": 0.0},
                    {"x": 10, "y": 50, "t": 0.1}]]
        with self.assertRaises(ValueError):
            strokeir.stroke_ir_compile(strokes, source=SOURCE)

    def test_budgets_refuse_never_truncate(self):
        with self.assertRaises(ValueError):
            strokeir.stroke_ir_compile(
                [[(0, 0), (1, 1)]] * 65, source=SOURCE)
        with self.assertRaises(ValueError):
            strokeir.stroke_ir_compile(
                [[(i, 0) for i in range(4097)]],
                source=SOURCE)

    def test_width_params_validated(self):
        with self.assertRaises(ValueError):
            strokeir.stroke_ir_compile(
                nur(), source=SOURCE, min_width=20.0)
        with self.assertRaises(ValueError):
            strokeir.stroke_ir_compile(
                nur(), source=SOURCE, smoothing_window=4)

    def test_licence_flags_recorded(self):
        ir = strokeir.stroke_ir_compile(
            nur(), source={"engine": "x", "licence": "?",
                           "weights_licence": "unknown"})
        self.assertEqual(ir["licence_flags"],
                         ["engine-licence-unknown",
                          "weights-unlicensed"])


class GateTests(unittest.TestCase):
    def test_pen_good_ships(self):
        report = strokeir.strokeir_report(
            strokeir.strokeir_plan(bundle()))
        self.assertTrue(report["ok"])
        self.assertTrue(report["strokeir_ready"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertEqual(
            report["text"],
            "strokeir: 0 error(s), 0 warning(s), "
            "strokeir_ready=True — SHIPS")

    def test_pen_warn_pressure_missing(self):
        report = strokeir.strokeir_report(
            strokeir.strokeir_plan(
                bundle(strokes=nur(pressure=False))))
        self.assertTrue(report["ok"])
        self.assertFalse(report["strokeir_ready"])
        self.assertEqual(codes(report),
                         ["strokeir-pressure-missing"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_pen_bad_four_errors(self):
        rendered = copy.deepcopy(
            strokeir.stroke_ir_compile(nur(), source=SOURCE))
        rendered["sha256"] = "0" * 64
        rendered["status"] = "failed"
        report = strokeir.strokeir_report(
            strokeir.strokeir_plan(bundle(
                rendered=rendered, film={"name": ""},
                source={"engine": "neural handwriting engine",
                        "licence": "MIT",
                        "weights_licence": "unknown"})))
        self.assertEqual(report["errors"], 4)
        self.assertEqual(codes(report), [
            "strokeir-film-undeclared",
            "strokeir-weights-unlicensed",
            "strokeir-rendered-mismatch",
            "strokeir-output-failed"])
        self.assertFalse(report["complete"])

    def test_undeclared_source_and_licence(self):
        report = strokeir.strokeir_report(
            strokeir.strokeir_plan(bundle(source={})))
        self.assertIn("strokeir-source-undeclared",
                      codes(report))
        self.assertIn("strokeir-licence-unknown",
                      codes(report))
        self.assertIn("strokeir-weights-unlicensed",
                      codes(report))

    def test_too_few_strokes_and_points(self):
        report = strokeir.strokeir_report(
            strokeir.strokeir_plan(bundle(
                strokes=[[(0, 0), (1, 1)]],
                rendered={"status": "completed"})))
        self.assertIn("strokeir-too-few-strokes",
                      codes(report))
        report = strokeir.strokeir_report(
            strokeir.strokeir_plan(bundle(
                strokes=[[(0, 0), (1, 1)], [(0, 5), (1, 6)]],
                rendered={"status": "completed"})))
        self.assertIn("strokeir-too-few-points",
                      codes(report))

    def test_invalid_input_codes(self):
        strokes = nur()
        strokes[0][0]["pressure"] = 2.0
        report = strokeir.strokeir_report(
            strokeir.strokeir_plan(bundle(
                strokes=strokes,
                rendered={"status": "completed"})))
        self.assertIn("strokeir-pressure-range",
                      codes(report))
        strokes = nur()
        strokes[0][3]["t"] = 0.0
        report = strokeir.strokeir_report(
            strokeir.strokeir_plan(bundle(
                strokes=strokes,
                rendered={"status": "completed"})))
        self.assertIn("strokeir-time-order", codes(report))

    def test_measured_mismatch(self):
        rendered = strokeir.stroke_ir_compile(
            nur(), source=SOURCE)
        rendered["arc_length"] = 1.0
        report = strokeir.strokeir_report(
            strokeir.strokeir_plan(bundle(rendered=rendered)))
        self.assertIn("strokeir-measured-mismatch",
                      codes(report))

    def test_status_unknown(self):
        report = strokeir.strokeir_report(
            strokeir.strokeir_plan(bundle(status="running")))
        self.assertIn("strokeir-status-unknown",
                      codes(report))

    def test_accepted_waiver_keeps_unverified(self):
        report = strokeir.strokeir_report(
            strokeir.strokeir_plan(bundle(
                strokes=nur(pressure=False),
                accepted=[{"code":
                           "strokeir-pressure-missing",
                           "reason": "speed width accepted"}])))
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["strokeir-pressure-missing"])
        self.assertFalse(report["strokeir_verified"])
        self.assertFalse(report["strokeir_ready"])

    def test_accepted_needs_reason_and_real_code(self):
        report = strokeir.strokeir_report(
            strokeir.strokeir_plan(bundle(
                strokes=nur(pressure=False),
                accepted=[{"code":
                           "strokeir-pressure-missing",
                           "reason": ""},
                          {"code": "strokeir-nope",
                           "reason": "x"}])))
        self.assertIn("strokeir-accept-no-reason",
                      codes(report))
        self.assertIn("strokeir-accept-unknown-code",
                      codes(report))

    def test_coverage_six_guarantees(self):
        cov = strokeir.strokeir_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        self.assertEqual(cov["guarantees"],
                         ["declared", "strokes", "timing",
                          "width", "licence", "output"])

    def test_plan_not_dict(self):
        with self.assertRaises(ValueError):
            strokeir.strokeir_plan("nope")


class HandlerTests(unittest.TestCase):
    def test_registered_in_core(self):
        self.assertIn("film.strokeir", core.HANDLERS)
        self.assertIn("film.strokeir", core.INFO)
        self.assertEqual(len(core.HANDLERS), 286)

    def test_handler_measure_mode(self):
        r = core.HANDLERS["film.strokeir"]({
            "film": {"name": "dua-v1"}, "source": SOURCE,
            "strokes": nur()})
        self.assertEqual(r["mode"], "measure")
        self.assertTrue(r["strokeir_ready"])
        self.assertEqual(r["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_handler_declared_mode(self):
        r = core.HANDLERS["film.strokeir"](bundle())
        self.assertEqual(r["mode"], "declared")
        self.assertNotIn("rendered", r)
        self.assertTrue(r["strokeir_ready"])

    def test_handler_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.strokeir"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/strokeir_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 174)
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
