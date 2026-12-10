"""اختبارات بوابة تعبئة القلم film.penfill
(دلتا القلم بعد b5c5292 حتى 192b57c، ثم الثقوب
والتقاطع بعد dd94dfe حتى fb2fbb1)."""

import hashlib
import json
import unittest

from white_rose import core, penfill

POLY = [(60, 40), (180, 20), (260, 90), (230, 220),
        (120, 260), (40, 180), (90, 120)]
SQUARE = [(0, 0), (100, 0), (100, 100), (0, 100)]


def bundle(stroke=3.0, meas=None, **over):
    base = {"film": {"name": "dua-reel-v3"},
            "source": {"polygon": POLY, "spacing": 14.0,
                       "angle_deg": 35.0,
                       "stroke_width": stroke},
            "measured": meas if meas is not None
            else penfill.penfill_hatch(POLY, 14.0, 35.0, stroke)}
    base.update(over)
    return base


def codes(plan):
    return [f["code"] for f in plan["findings"]]


class HatchTests(unittest.TestCase):
    def test_square_exact_pen_reference(self):
        m = penfill.penfill_hatch(SQUARE, 10.0, 0.0, 2.0)
        self.assertEqual(m["segment_count"], 10)
        self.assertEqual(m["line_count"], 10)
        self.assertEqual(m["total_length"], 1000.0)
        self.assertEqual(m["pen_up_travel"], 90.0)
        self.assertEqual(m["segments"][0], [[0.0, 0.0], [100.0, 0.0]])
        self.assertEqual(m["segments"][1],
                         [[100.0, 10.0], [0.0, 10.0]])
        self.assertEqual(m["ink_coverage"], 0.2)
        self.assertEqual(m["area"], 10000.0)
        self.assertEqual(m["status"], "completed")

    def test_concave_reference_facts(self):
        m = penfill.penfill_hatch(POLY, 14.0, 35.0, 3.0)
        self.assertEqual(m["segment_count"], 17)
        self.assertEqual(m["line_count"], 17)
        self.assertEqual(m["ink_coverage"], 0.2144)
        self.assertEqual(m["area"], 35550.0)
        self.assertEqual(m["total_length"], 2540.4525)

    def test_u_notch_splits(self):
        u = [(0, 0), (30, 0), (30, 60), (70, 60), (70, 0),
             (100, 0), (100, 100), (0, 100)]
        m = penfill.penfill_hatch(u, 20.0, 0.0, 2.0)
        top = [s for s in m["segments"] if s[0][1] == 20.0]
        self.assertEqual(len(top), 2)
        for seg in m["segments"]:
            mid_x = (seg[0][0] + seg[1][0]) / 2
            if seg[0][1] < 60:
                self.assertFalse(30 < mid_x < 70)

    def test_boustrophedon_alternates(self):
        m = penfill.penfill_hatch(SQUARE, 25.0, 0.0, 2.0)
        self.assertEqual(m["segments"][0][0][0], 0.0)
        self.assertEqual(m["segments"][1][0][0], 100.0)
        self.assertEqual(m["segments"][2][0][0], 0.0)

    def test_angle_wraps_180(self):
        a = penfill.penfill_hatch(POLY, 14.0, 35.0, 3.0)
        b = penfill.penfill_hatch(POLY, 14.0, 215.0, 3.0)
        self.assertEqual(a["segments"], b["segments"])
        self.assertEqual(b["angle_deg"], 35.0)
        self.assertEqual(a["sha256"], b["sha256"])

    def test_vertical_angle(self):
        # عند 90° يقع خط على الحافة فيُحسب: 11/1100،
        # مطابق لمرجع القلم نفسه.
        m = penfill.penfill_hatch(SQUARE, 10.0, 90.0, 2.0)
        self.assertEqual(m["segment_count"], 11)
        self.assertEqual(m["total_length"], 1100.0)

    def test_ink_scales_with_stroke(self):
        thin = penfill.penfill_hatch(POLY, 14.0, 35.0, 3.0)
        thick = penfill.penfill_hatch(POLY, 14.0, 35.0, 9.0)
        self.assertEqual(thick["ink_coverage"], 0.6432)
        self.assertAlmostEqual(thick["ink_coverage"],
                               3 * thin["ink_coverage"], places=3)

    def test_ink_capped_at_one(self):
        m = penfill.penfill_hatch(SQUARE, 2.0, 0.0, 50.0)
        self.assertEqual(m["ink_coverage"], 1.0)

    def test_sha_deterministic_and_sensitive(self):
        a = penfill.penfill_hatch(POLY, 14.0, 35.0, 3.0)
        b = penfill.penfill_hatch(POLY, 14.0, 35.0, 3.0)
        c = penfill.penfill_hatch(POLY, 15.0, 35.0, 3.0)
        self.assertEqual(a["sha256"], b["sha256"])
        self.assertNotEqual(a["sha256"], c["sha256"])
        self.assertEqual(len(a["sha256"]), 64)

    def test_invalid_raises(self):
        with self.assertRaises(ValueError):
            penfill.penfill_hatch([(0, 0), (1, 1)])
        with self.assertRaises(ValueError):
            penfill.penfill_hatch(SQUARE, 1.0)
        with self.assertRaises(ValueError):
            penfill.penfill_hatch(SQUARE, 201.0)
        with self.assertRaises(ValueError):
            penfill.penfill_hatch(SQUARE, 10.0, 0.0, 0.1)
        with self.assertRaises(ValueError):
            penfill.penfill_hatch(SQUARE, 10.0, 0.0, 51.0)
        with self.assertRaises(ValueError):
            penfill.penfill_hatch([(0, 0), (10, 10), (20, 20)])

    def test_defaults(self):
        m = penfill.penfill_hatch(POLY)
        self.assertEqual((m["spacing"], m["angle_deg"],
                          m["stroke_width"]), (14.0, 35.0, 3.0))


class GateTests(unittest.TestCase):
    def test_good_ready(self):
        r = penfill.penfill_check(penfill.penfill_plan(bundle()))
        self.assertTrue(r["ok"])
        self.assertEqual(r["errors"], 0)
        self.assertTrue(r["penfill_ready"])
        self.assertTrue(r["penfill_verified"])
        self.assertEqual(r["facts"]["segment_count"], 17)
        self.assertEqual(r["facts"]["ink_coverage"], 0.2144)

    def test_bad_blocked_eight_errors(self):
        d = {"film": {"name": ""},
             "source": {"polygon": [(0, 0), (200, 200),
                                    (200, 0), (0, 200)],
                        "spacing": 1.0, "angle_deg": 35.0,
                        "stroke_width": 3.0},
             "measured": {"status": "failed",
                          "segments": [[[-50, -50], [500, 500]]],
                          "sha256": "0" * 64},
             "accepted": []}
        r = penfill.penfill_check(penfill.penfill_plan(d))
        self.assertEqual(r["errors"], 8)
        self.assertFalse(r["penfill_ready"])
        self.assertFalse(r["ok"])

    def test_warn_dense_ships_not_ready(self):
        r = penfill.penfill_check(
            penfill.penfill_plan(bundle(stroke=9.0)))
        self.assertTrue(r["ok"])
        self.assertEqual(r["warnings"], 1)
        self.assertEqual(r["findings"][0]["code"],
                         "penfill-ink-dense")
        self.assertFalse(r["penfill_ready"])
        self.assertFalse(r["penfill_verified"])

    def test_tamper_segments_blocked(self):
        meas = penfill.penfill_hatch(POLY, 14.0, 35.0, 3.0)
        meas["segments"] = [list(s) for s in meas["segments"]]
        meas["segments"][0] = [[0.0, 0.0], [5.0, 5.0]]
        found = codes(penfill.penfill_plan(bundle(meas=meas)))
        self.assertIn("penfill-segments-bad", found)
        self.assertIn("penfill-containment-bad", found)

    def test_sha_mismatch(self):
        meas = penfill.penfill_hatch(POLY, 14.0, 35.0, 3.0)
        meas["sha256"] = "f" * 64
        self.assertIn("penfill-sha-mismatch",
                      codes(penfill.penfill_plan(bundle(meas=meas))))

    def test_film_undeclared(self):
        self.assertIn("penfill-film-undeclared", codes(
            penfill.penfill_plan(bundle(film={"name": "  "}))))

    def test_geometry_small_area(self):
        tiny = [(0, 0), (5, 0), (5, 5), (0, 5)]
        d = bundle()
        d["source"]["polygon"] = tiny
        d["measured"] = penfill.penfill_hatch(tiny, 14.0, 35.0, 3.0)
        self.assertIn("penfill-geometry-bad",
                      codes(penfill.penfill_plan(d)))

    def test_params_bad_types(self):
        d = bundle()
        d["source"]["spacing"] = "wide"
        self.assertIn("penfill-params-bad",
                      codes(penfill.penfill_plan(d)))
        d = bundle()
        d["source"]["stroke_width"] = True
        self.assertIn("penfill-params-bad",
                      codes(penfill.penfill_plan(d)))

    def test_status_unknown_and_failed(self):
        meas = penfill.penfill_hatch(POLY, 14.0, 35.0, 3.0)
        meas["status"] = "running"
        self.assertIn("penfill-status-unknown",
                      codes(penfill.penfill_plan(bundle(meas=meas))))
        meas["status"] = "failed"
        self.assertIn("penfill-output-failed",
                      codes(penfill.penfill_plan(bundle(meas=meas))))

    def test_ink_too_sparse(self):
        # خط واحد رفيع في مساحة كبيرة: حبر تحت 1%.
        big = [(0, 0), (1000, 0), (1000, 1000), (0, 1000)]
        d = {"film": {"name": "x"},
             "source": {"polygon": big, "spacing": 200.0,
                        "angle_deg": 0.0, "stroke_width": 0.5},
             "measured": penfill.penfill_hatch(big, 200.0, 0.0, 0.5)}
        self.assertIn("penfill-ink-bad",
                      codes(penfill.penfill_plan(d)))

    def test_ink_too_dense_error(self):
        d = bundle(stroke=9.0)
        d["source"]["spacing"] = 4.0
        d["measured"] = penfill.penfill_hatch(POLY, 4.0, 35.0, 9.0)
        self.assertIn("penfill-ink-bad",
                      codes(penfill.penfill_plan(d)))

    def test_accepted_with_reason_waives(self):
        d = bundle(stroke=9.0)
        d["accepted"] = [{"code": "penfill-ink-dense",
                          "reason": "معطف غامق مقصود"}]
        plan = penfill.penfill_plan(d)
        self.assertEqual(plan["waived"], ["penfill-ink-dense"])
        self.assertEqual(plan["warnings"], 0)
        # التحذير المعفيّ لا يعيد التحقق/الجاهزية.
        self.assertFalse(plan["penfill_ready"])

    def test_accepted_no_reason_and_unknown(self):
        d = bundle(stroke=9.0)
        d["accepted"] = [{"code": "penfill-ink-dense", "reason": ""},
                         {"code": "penfill-nope", "reason": "x"}]
        found = codes(penfill.penfill_plan(d))
        self.assertIn("penfill-accept-no-reason", found)
        self.assertIn("penfill-accept-unknown-code", found)

    def test_check_rejects_non_plan(self):
        with self.assertRaises(ValueError):
            penfill.penfill_check({"kind": "other"})
        with self.assertRaises(ValueError):
            penfill.penfill_plan("nope")

    def test_report_and_text(self):
        report = penfill.penfill_report(
            penfill.penfill_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn("SHIPS", report["text"])
        bad = penfill.penfill_report(penfill.penfill_plan(
            bundle(film={"name": ""})))
        self.assertIn("BLOCKED", bad["text"])
        self.assertEqual(bad["by_code"]["penfill-film-undeclared"], 1)

    def test_coverage_six_guarantees(self):
        cov = penfill.penfill_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        self.assertEqual(cov["guarantees"],
                         ["declared", "geometry", "params",
                          "segments", "containment", "output"])
        self.assertEqual(penfill.PENFILL_STATUSES,
                         ("completed", "failed"))
        self.assertEqual(penfill.PENFILL_INK_MAX, 0.90)
        self.assertEqual(penfill.PENFILL_INK_WARN, 0.55)
        self.assertEqual(penfill.PENFILL_INK_MIN, 0.01)


HOLE = [(30, 30), (70, 30), (70, 70), (30, 70)]
POLY_HOLE = [(140, 100), (200, 100), (200, 170), (140, 170)]


def bundle_hc(stroke=3.0, meas=None, **over):
    base = {"film": {"name": "dua-reel-v3"},
            "source": {"polygon": POLY, "spacing": 14.0,
                       "angle_deg": 35.0,
                       "stroke_width": stroke,
                       "holes": [POLY_HOLE], "passes": 2},
            "measured": meas if meas is not None
            else penfill.penfill_hatch(
                POLY, 14.0, 35.0, stroke,
                holes=[POLY_HOLE], passes=2)}
    base.update(over)
    return base


class HolesCrosshatchTests(unittest.TestCase):
    def test_square_hole_exact(self):
        # صفوف y=30..60 تنقسم حول الثقب 40x40:
        # 10 خطوط، 14 مقطعًا، طول 1000-4*40، صافي 8400.
        m = penfill.penfill_hatch(SQUARE, 10.0, 0.0, 2.0,
                                  holes=[HOLE])
        self.assertEqual(m["segment_count"], 14)
        self.assertEqual(m["line_count"], 10)
        self.assertEqual(m["total_length"], 840.0)
        self.assertEqual(m["pen_up_travel"], 250.0)
        self.assertEqual(m["area"], 8400.0)
        self.assertEqual(m["ink_coverage"], 0.2)
        self.assertEqual(m["pass_segment_counts"], [14])
        self.assertEqual(m["passes"], 1)
        row = [s for s in m["segments"] if s[0][1] == 40.0]
        self.assertEqual(row, [[[0.0, 40.0], [30.0, 40.0]],
                               [[70.0, 40.0], [100.0, 40.0]]])
        for seg in m["segments"]:
            mid = ((seg[0][0] + seg[1][0]) / 2,
                   (seg[0][1] + seg[1][1]) / 2)
            self.assertFalse(30 < mid[0] < 70
                             and 30 < mid[1] < 70)

    def test_square_crosshatch_exact(self):
        # تمريرة 0°: 10 مقاطع/1000؛ تمريرة 90°: 11/1100
        # (خط على الحافة كما في مرجع القلم).
        m = penfill.penfill_hatch(SQUARE, 10.0, 0.0, 2.0,
                                  passes=2)
        self.assertEqual(m["segment_count"], 21)
        self.assertEqual(m["line_count"], 21)
        self.assertEqual(m["total_length"], 2100.0)
        self.assertEqual(m["pen_up_travel"], 324.5362)
        self.assertEqual(m["area"], 10000.0)
        self.assertEqual(m["ink_coverage"], 0.42)
        self.assertEqual(m["pass_segment_counts"], [10, 11])
        self.assertEqual(m["holes"], [])
        # أول 10 أفقية، وباقيها رأسية عند +90°.
        self.assertTrue(all(s[0][1] == s[1][1]
                            for s in m["segments"][:10]))
        self.assertTrue(all(s[0][0] == s[1][0]
                            for s in m["segments"][10:]))

    def test_square_hole_and_crosshatch_exact(self):
        m = penfill.penfill_hatch(SQUARE, 10.0, 0.0, 2.0,
                                  holes=[HOLE], passes=2)
        self.assertEqual(m["segment_count"], 30)
        self.assertEqual(m["line_count"], 21)
        self.assertEqual(m["total_length"], 1740.0)
        self.assertEqual(m["pen_up_travel"], 684.5362)
        self.assertEqual(m["area"], 8400.0)
        self.assertEqual(m["ink_coverage"], 0.4143)
        self.assertEqual(m["pass_segment_counts"], [14, 16])

    def test_default_shape_unchanged(self):
        # بلا ثقوب وبتمريرة واحدة: لا حقول جديدة، والهاش
        # هو هاش ما قبل دلتا الثقوب حرفيًا.
        m = penfill.penfill_hatch(POLY, 14.0, 35.0, 3.0)
        self.assertNotIn("holes", m)
        self.assertNotIn("passes", m)
        self.assertNotIn("pass_segment_counts", m)
        self.assertEqual(
            m["sha256"],
            "19d42a57672a458d984d1e31985be03e79114316633ad"
            "56280fe11c2ab7d1a94")
        plan = penfill.penfill_plan(bundle())
        self.assertNotIn("holes", plan["source"])
        self.assertNotIn("passes", plan["source"])
        self.assertNotIn("hole_count", plan["facts"])

    def test_poly_holes_crosshatch_facts(self):
        m = penfill.penfill_hatch(POLY, 14.0, 35.0, 3.0,
                                  holes=[POLY_HOLE], passes=2)
        self.assertEqual(m["segment_count"], 48)
        self.assertEqual(m["line_count"], 34)
        self.assertEqual(m["total_length"], 4482.8625)
        self.assertEqual(m["area"], 31350.0)
        self.assertEqual(m["ink_coverage"], 0.429)
        self.assertEqual(m["pass_segment_counts"], [24, 24])

    def test_gate_holes_crosshatch_ready(self):
        r = penfill.penfill_check(
            penfill.penfill_plan(bundle_hc()))
        self.assertTrue(r["ok"])
        self.assertTrue(r["penfill_ready"])
        self.assertEqual(r["facts"]["hole_count"], 1)
        self.assertEqual(r["facts"]["passes"], 2)
        self.assertEqual(r["facts"]["pass_segment_counts"],
                         [24, 24])
        self.assertEqual(r["facts"]["area"], 31350.0)

    def test_gate_warn_dense_crosshatch(self):
        r = penfill.penfill_check(
            penfill.penfill_plan(bundle_hc(stroke=5.0)))
        self.assertTrue(r["ok"])
        self.assertEqual(r["warnings"], 1)
        self.assertEqual(r["findings"][0]["code"],
                         "penfill-ink-dense")
        self.assertFalse(r["penfill_ready"])

    def test_hole_validation_raises(self):
        bad_holes = [
            [[(30, 30), (70, 70)]],                    # <3 نقاط
            [[(30, 30), (70, 70), (70, 30), (30, 70)]],  # ذاتي
            [[(30, 30), (50, 30), (70, 30)]],          # مساحة 0
            [[(90, 90), (120, 90), (120, 120),
              (90, 120)]],                             # خارج
            [[(0, 30), (40, 30), (40, 70),
              (0, 70)]],                               # على الحد
            [HOLE, [(50, 50), (90, 50), (90, 90),
                    (50, 90)]],                        # تداخل
            "nope",                                    # ليست قائمة
            [[(30, 30), "x", (70, 70)]],               # نقطة فاسدة
        ]
        for holes in bad_holes:
            with self.assertRaises(ValueError, msg=repr(holes)):
                penfill.penfill_hatch(SQUARE, 10.0, 0.0, 2.0,
                                      holes=holes)
        self.assertEqual(
            penfill.penfill_hatch(SQUARE, 10.0, 0.0, 2.0,
                                  holes=None)["segment_count"],
            10)

    def test_passes_validation_raises(self):
        for passes in (0, 3, True, "2"):
            with self.assertRaises(ValueError, msg=repr(passes)):
                penfill.penfill_hatch(SQUARE, 10.0, 0.0, 2.0,
                                      passes=passes)

    def test_gate_holes_bad(self):
        d = bundle_hc()
        d["source"]["holes"] = [[(90, 90), (400, 90),
                                 (400, 400), (90, 400)]]
        found = codes(penfill.penfill_plan(d))
        self.assertIn("penfill-holes-bad", found)
        self.assertIn("penfill-segments-bad", found)

    def test_gate_passes_bad(self):
        d = bundle_hc()
        d["source"]["passes"] = 3
        self.assertIn("penfill-params-bad",
                      codes(penfill.penfill_plan(d)))

    def test_gate_segment_through_hole_blocked(self):
        # مقطع يعبر داخل الثقب: احتواء مكسور ولو طابق الهاش.
        meas = penfill.penfill_hatch(
            SQUARE, 10.0, 0.0, 2.0, holes=[HOLE], passes=2)
        meas["segments"] = [list(s) for s in meas["segments"]]
        meas["segments"][0] = [[0.0, 50.0], [100.0, 50.0]]
        d = {"film": {"name": "x"},
             "source": {"polygon": SQUARE, "spacing": 10.0,
                        "angle_deg": 0.0, "stroke_width": 2.0,
                        "holes": [HOLE], "passes": 2},
             "measured": meas}
        found = codes(penfill.penfill_plan(d))
        self.assertIn("penfill-containment-bad", found)
        self.assertIn("penfill-segments-bad", found)

    def test_sha_sensitive_to_holes_and_passes(self):
        base = penfill.penfill_hatch(SQUARE, 10.0, 0.0, 2.0)
        hole = penfill.penfill_hatch(SQUARE, 10.0, 0.0, 2.0,
                                     holes=[HOLE])
        cross = penfill.penfill_hatch(SQUARE, 10.0, 0.0, 2.0,
                                      passes=2)
        again = penfill.penfill_hatch(SQUARE, 10.0, 0.0, 2.0,
                                      holes=[HOLE], passes=2)
        self.assertEqual(
            len({base["sha256"], hole["sha256"],
                 cross["sha256"], again["sha256"]}), 4)
        self.assertEqual(again["sha256"],
                         penfill.penfill_hatch(
                             SQUARE, 10.0, 0.0, 2.0,
                             holes=[HOLE], passes=2)["sha256"])

    def test_handler_holes_crosshatch(self):
        out = core.execute("film.penfill", {
            "film": {"name": "x"}, "polygon": SQUARE,
            "spacing": 10.0, "angle_deg": 0.0,
            "stroke_width": 2.0, "holes": [HOLE],
            "passes": 2})["result"]
        self.assertEqual(out["mode"], "hatch")
        self.assertTrue(out["penfill_ready"])
        self.assertEqual(len(out["segments"]), 30)
        self.assertEqual(out["facts"]["hole_count"], 1)
        self.assertEqual(out["hatch"]["pass_segment_counts"],
                         [14, 16])

    def test_coverage_crosshatch_covered(self):
        cov = penfill.penfill_coverage()
        stages = {p["stage"]: p["status"]
                  for p in cov["pipeline"]}
        self.assertEqual(stages["crosshatch"], "covered")
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)


class RegistryTests(unittest.TestCase):
    def test_registered_159(self):
        ids = {c["id"] for c in core.capabilities()}
        self.assertIn("film.penfill", ids)
        self.assertEqual(len(core.HANDLERS), 218)

    def test_handler_hatch_mode(self):
        out = core.execute("film.penfill", {
            "film": {"name": "dua-reel-v3"}, "polygon": POLY,
            "spacing": 14.0, "angle_deg": 35.0,
            "stroke_width": 3.0})["result"]
        self.assertEqual(out["mode"], "hatch")
        self.assertTrue(out["penfill_ready"])
        self.assertEqual(len(out["segments"]), 17)

    def test_handler_declared_mode(self):
        out = core.execute("film.penfill", bundle())["result"]
        self.assertEqual(out["mode"], "declared")
        self.assertTrue(out["ok"])

    def test_handler_needs_polygon_or_measured(self):
        with self.assertRaises(ValueError):
            core.execute("film.penfill", {"film": {"name": "x"}})

    def test_plan_selects_penfill(self):
        steps = core.plan("تظليل مضلع hatch penfill")["steps"]
        self.assertIn("film.penfill", [s["id"] for s in steps])

    def test_demo_json_hash(self):
        with open("examples/penfill_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 158)
        self.assertTrue(demo["penfill_success"]["penfill_ready"])
        self.assertEqual(demo["penfill_warnings"]["warnings"], 1)
        self.assertEqual(demo["penfill_failure"]["errors"], 8)
        hc = demo["penfill_holes_crosshatch"]
        self.assertTrue(hc["penfill_ready"])
        self.assertEqual(hc["facts"]["segment_count"], 48)
        self.assertEqual(hc["facts"]["hole_count"], 1)
        self.assertEqual(hc["facts"]["passes"], 2)
        self.assertEqual(hc["facts"]["pass_segment_counts"],
                         [24, 24])
        self.assertEqual(
            demo["penfill_holes_crosshatch_sample"]
            ["segment_count"], 48)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)


if __name__ == "__main__":
    unittest.main()
