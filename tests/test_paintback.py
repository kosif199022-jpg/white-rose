"""اختبارات بوابة film.paintback (لوحة تعيد الصورة).

لوحة إثبات القلم الحي نفسها (فجر 24×18، 7 خطوات
تؤكّد كل صورة معادة)؛ قاموس التقرير وهاشاته معاد
إنتاجها حرفيًا: الجيدة sha 66ed0499… والتحذيرية
a85ae77b… والسيئة خطآن بنفس الأكواد والرسائل
والحقائق، وقاموس السجل مطابق.
"""
import hashlib
import json
import unittest

from white_rose import core, paintback

PEN_GOOD_SHA = ("66ed0499ad453cca13707cf4cca3e59e5c57f4"
                "2011b0f327edf631641bb446d2")
PEN_WARN_SHA = ("a85ae77b42cdf9535ea6f5e240d2e734839ebc"
                "373b38ba7ad667b056dbf61dcc")
PEN_PICTURE_SHA = ("7fe03cd4b6870248e0798678ca51dddb6943"
                   "f11301a3f4ea7bca8ec6ca09909a")


def canvas():
    return {"width": 24, "height": 18,
            "background": "#101018",
            "layers": [
                {"name": "human-sketch",
                 "author": "human", "locked": True},
                {"name": "paint", "author": "agent"}]}


def steps(seen=True):
    out = [
        {"tool": "fill", "name": "sky", "layer": "paint",
         "rect": [0, 0, 24, 10], "colour": "#2A4A7F"},
        {"tool": "brush", "name": "sun arc",
         "layer": "paint", "colour": "#F2C14E",
         "radius": 1.6,
         "points": [[4, 8, 0.5], [8, 4, 0.9],
                    [12, 3, 1.0], [16, 4, 0.9],
                    [20, 8, 0.5]]},
        {"tool": "add_layer", "name": "glow"},
        {"tool": "brush", "name": "glow stroke",
         "layer": "glow", "colour": "#E4572E",
         "radius": 2.2,
         "points": [[12, 5, 0.4], [12, 7, 0.6]]},
        {"tool": "filter", "name": "soften glow",
         "layer": "glow", "kind": "blur"},
        {"tool": "brush", "name": "bad stroke",
         "layer": "paint", "colour": "#000000",
         "radius": 3.0,
         "points": [[2, 16, 1.0], [22, 16, 1.0]]},
        {"tool": "undo", "name": "undo bad stroke"},
    ]
    if seen:
        first = paintback.paintback_compile(
            canvas(), out,
            live_view="http://localhost:8765")
        out[0]["seen_sha"] = \
            first["initial_picture_sha256"]
        for i in range(1, len(out)):
            out[i]["seen_sha"] = \
                first["journal"][i - 1]["picture_sha256"]
    return out


def bundle(steps_in=None, rendered=None, **over):
    out = {"film": {"name": "dawn-paint"},
           "licence": "MIT", "canvas": canvas(),
           "steps": steps() if steps_in is None
           else steps_in,
           "live_view": "http://localhost:8765",
           "status": "completed", "accepted": []}
    out.update(over)
    if rendered is None:
        try:
            rendered = paintback.paintback_compile(
                out["canvas"], out["steps"],
                live_view=out["live_view"])
        except ValueError:
            rendered = {"stale": True}
    out["rendered"] = rendered
    return out


def report(**kw):
    return paintback.paintback_report(
        paintback.paintback_plan(bundle(**kw)))


def codes(result):
    return {f["code"] for f in result["findings"]}


class PaintbackCompileTests(unittest.TestCase):
    def test_pen_facts(self):
        r = paintback.paintback_compile(
            canvas(), steps(),
            live_view="http://localhost:8765")
        self.assertEqual(
            (r["step_count"], r["blind_steps"],
             r["seen_steps"], r["undo_count"],
             r["noop_steps"], r["human_layer_count"]),
            (7, 0, 7, 1, 2, 1))
        self.assertEqual(r["blind_ratio"], 0.0)
        self.assertEqual(r["final_ink_coverage"], 0.5556)
        self.assertEqual(r["final_picture_sha256"],
                         PEN_PICTURE_SHA)
        self.assertEqual(r["sha256"], PEN_GOOD_SHA)
        self.assertEqual(r["layer_names"],
                         ["human-sketch", "paint", "glow"])

    def test_seen_chain_and_stale_refused(self):
        stale = steps()
        stale[1]["seen_sha"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "stale"):
            paintback.paintback_compile(canvas(), stale)
        blind = paintback.paintback_compile(
            canvas(), steps(seen=False))
        self.assertEqual(
            (blind["blind_steps"], blind["blind_ratio"]),
            (6, 1.0))

    def test_human_locked_and_unknown_refused(self):
        bad = [{"tool": "brush", "name": "x",
                "layer": "human-sketch",
                "colour": "#000000",
                "points": [[1, 1, 1.0]]}]
        with self.assertRaisesRegex(ValueError,
                                    "human/locked"):
            paintback.paintback_compile(canvas(), bad)
        bad[0]["layer"] = "nope"
        with self.assertRaisesRegex(ValueError, "unknown"):
            paintback.paintback_compile(canvas(), bad)

    def test_undo_empty_and_localhost_only(self):
        with self.assertRaisesRegex(ValueError,
                                    "empty stack"):
            paintback.paintback_compile(
                canvas(), [{"tool": "undo", "name": "u"}])
        with self.assertRaisesRegex(ValueError,
                                    "localhost only"):
            paintback.paintback_compile(
                canvas(), steps(),
                live_view="http://example.com:8765")

    def test_filters_and_fill(self):
        out = [
            {"tool": "fill", "name": "base",
             "layer": "paint", "rect": [0, 0, 4, 4],
             "colour": "#FF0000"},
            {"tool": "filter", "name": "inv",
             "layer": "paint", "kind": "invert"},
        ]
        r = paintback.paintback_compile(canvas(), out)
        self.assertEqual(r["final_pixels"][0][0], "#00FFFF")
        self.assertEqual(
            r["journal"][0]["change_bbox"], [0, 0, 3, 3])

    def test_bad_canvas_and_steps_raise(self):
        bad = canvas()
        bad["width"] = 2
        with self.assertRaisesRegex(ValueError, "4..256"):
            paintback.paintback_compile(bad, steps())
        with self.assertRaisesRegex(ValueError, "steps"):
            paintback.paintback_compile(canvas(), [])
        with self.assertRaisesRegex(ValueError, "tool"):
            paintback.paintback_compile(
                canvas(), [{"tool": "spray", "name": "s"}])

    def test_png_sheet(self):
        png = paintback.paintback_png_bytes(
            canvas(), steps(),
            live_view="http://localhost:8765")
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")


class PaintbackGateTests(unittest.TestCase):
    def test_good_ships_pen(self):
        result = report()
        self.assertTrue(result["ok"])
        self.assertEqual(result["warnings"], 0)
        self.assertTrue(result["paintback_ready"])
        self.assertTrue(result["paintback_verified"])
        self.assertEqual(result["facts"]["sha256"],
                         PEN_GOOD_SHA)

    def test_bad_pen_exact(self):
        result = report(steps_in=steps(seen=False),
                        licence="GPL-3.0")
        self.assertEqual(result["errors"], 2)
        self.assertEqual(codes(result), {
            "paintback-licence", "paintback-blind-batch"})

    def test_warn_pen_exact(self):
        result = report(live_view=None)
        self.assertTrue(result["ok"])
        self.assertEqual(result["warnings"], 1)
        self.assertEqual(codes(result),
                         {"paintback-no-live-view"})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_licence_and_film(self):
        self.assertIn("paintback-licence",
                      codes(report(licence="Apache-2.0")))
        self.assertIn("paintback-film-undeclared",
                      codes(report(film={})))

    def test_rendered_mismatch(self):
        bad = bundle()
        bad["rendered"] = dict(bad["rendered"],
                               step_count=99)
        result = paintback.paintback_report(
            paintback.paintback_plan(bad))
        self.assertEqual(codes(result),
                         {"paintback-rendered-mismatch"})

    def test_status_failed_and_unknown(self):
        self.assertEqual(codes(report(status="failed")),
                         {"paintback-output-failed"})
        self.assertEqual(codes(report(status="weird")),
                         {"paintback-status-unknown"})

    def test_accepted_waives(self):
        result = report(
            live_view=None,
            accepted=[{"code": "paintback-no-live-view",
                       "reason": "reviewed the journal"}])
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["waived"],
                         ["paintback-no-live-view"])

    def test_accepted_needs_reason_and_real_code(self):
        result = report(
            live_view=None,
            accepted=[{"code": "paintback-no-live-view"},
                      {"code": "paintback-nope",
                       "reason": "x"}])
        self.assertIn("paintback-accept-no-reason",
                      codes(result))
        self.assertIn("paintback-accept-unknown-code",
                      codes(result))

    def test_coverage_six(self):
        cov = paintback.paintback_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (6, 6))
        self.assertEqual(cov["guarantees"], [
            "declared", "picture-back", "seen-before-next",
            "human-locked", "undoable", "live-local"])

    def test_plan_not_dict_and_check_kind(self):
        with self.assertRaises(ValueError):
            paintback.paintback_plan("nope")
        with self.assertRaises(ValueError):
            paintback.paintback_check({"kind": "cosprite"})

    def test_check_rederives(self):
        plan = paintback.paintback_plan(
            bundle(licence="GPL-3.0"))
        plan["findings"] = []
        self.assertEqual(
            paintback.paintback_check(plan)["errors"], 1)


class PaintbackRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.paintback", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 285)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.paintback"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["paintback_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.paintback"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.paintback")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.paintback"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/paintback_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 192)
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
            demo["paintback_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(
            demo["paintback_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
