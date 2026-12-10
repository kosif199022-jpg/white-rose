"""اختبارات بوابة film.brushstudio (استوديو الفرش).

لوحة إثبات القلم الحي نفسها (فجر 32×24، 3 فرش،
3 ضربات بتناظرين، ملاحظتا معاينة، بيني 8 إطارات)؛
قاموس التقرير وهاشاته معاد إنتاجها حرفيًا: الجيدة
sha e5727da8… والتحذيرية 330be122… والسيئة خطآن
بنفس الأكواد والرسائل والحقائق، وقاموس السجل
مطابق.
"""
import hashlib
import json
import unittest

from white_rose import brushstudio, core

PEN_GOOD_SHA = ("e5727da8e1ab1550e1fe796e7de61708203dce7"
                "314fdd5b5b41901e7ee8d5584")
PEN_WARN_SHA = ("330be1228863e127f495863f75d6db081ca64fe"
                "8e5dfa10c184bc71c450dca0e")
PEN_PICTURE_SHA = ("f31eda24cd74c164a2b72576affadb50c9486"
                   "4db3efe276f4a4757401cf3f8c0")


def canvas():
    return {"width": 32, "height": 24,
            "background": "#101018"}


def brushes():
    return [
        {"name": "ink", "size": 2.0, "opacity": 0.9,
         "hardness": 0.8, "spacing": 0.25},
        {"name": "chalk", "size": 3.0, "opacity": 0.7,
         "hardness": 0.3, "spacing": 0.4,
         "texture": "chalk", "pressure_curve": "soft"},
        {"name": "spray", "size": 4.0, "opacity": 0.5,
         "hardness": 0.1, "spacing": 0.5,
         "texture": "spray", "pressure_curve": "firm"}]


def strokes():
    return [
        {"name": "sun arc", "brush": "ink",
         "colour": "#F2C14E", "symmetry": "vertical",
         "points": [[4, 18, 0.5], [8, 6, 1.0],
                    [12, 4, 0.8]]},
        {"name": "ground", "brush": "chalk",
         "colour": "#E4572E",
         "points": [[2, 21, 0.6], [16, 22, 0.9],
                    [30, 21, 0.6]]},
        {"name": "dawn haze", "brush": "spray",
         "colour": "#7FB2E5", "symmetry": "horizontal",
         "points": [[6, 3, 0.7], [16, 2, 0.9],
                    [26, 3, 0.7]]}]


def preview():
    return {"url": "http://localhost:8766",
            "feedback": [
                {"kind": "click", "x": 0.25, "y": 0.25,
                 "note": "sun here"},
                {"kind": "box",
                 "rect": [0.0, 0.75, 1.0, 0.25],
                 "note": "ground band"}]}


def tween():
    return {"brush": "ink",
            "from_points": [[4, 18, 0.5], [12, 4, 0.8]],
            "to_points": [[20, 18, 0.5], [12, 10, 1.0]],
            "colour_from": "#F2C14E",
            "colour_to": "#E4572E",
            "frames": 8, "easing": "ease-in-out"}


def bundle(rendered=None, **over):
    out = {"film": {"name": "dawn-studio"},
           "licence": "MIT", "canvas": canvas(),
           "brushes": brushes(), "strokes": strokes(),
           "preview": preview(), "tween": tween(),
           "exports": ["png", "svg", "apng"],
           "status": "completed", "accepted": []}
    out.update(over)
    if rendered is None:
        try:
            rendered = brushstudio.brushstudio_compile(
                out["canvas"], out["brushes"],
                out["strokes"], preview=out["preview"],
                tween=out["tween"],
                exports=out["exports"])
        except ValueError:
            rendered = {"stale": True}
    out["rendered"] = rendered
    return out


def report(**kw):
    return brushstudio.brushstudio_report(
        brushstudio.brushstudio_plan(bundle(**kw)))


def codes(result):
    return {f["code"] for f in result["findings"]}


class BrushstudioCompileTests(unittest.TestCase):
    def test_pen_facts(self):
        r = brushstudio.brushstudio_compile(
            canvas(), brushes(), strokes(),
            preview=preview(), tween=tween(),
            exports=["png", "svg", "apng"])
        self.assertEqual(
            (r["stroke_count"], r["brush_count"],
             r["symmetry_strokes"]),
            (3, 3, 2))
        self.assertEqual(r["unused_brushes"], [])
        self.assertEqual(r["preview"]["clicks_on_ink"], 1)
        self.assertEqual(r["preview"]["blank_feedback"], 0)
        self.assertEqual(r["preview"]["feedback_count"], 2)
        self.assertEqual(r["tween"]["frames"], 8)
        self.assertEqual(r["tween"]["distinct_frames"], 8)
        self.assertEqual(r["final_ink_coverage"], 0.3672)
        self.assertEqual(r["final_picture_sha256"],
                         PEN_PICTURE_SHA)
        self.assertEqual(r["sha256"], PEN_GOOD_SHA)

    def test_symmetry_mirrors_counted(self):
        r = brushstudio.brushstudio_compile(
            canvas(), brushes(), strokes())
        sun, ground, haze = r["journal"]
        self.assertEqual(sun["mirrored_stamps"],
                         sun["stamps"] * 2)
        self.assertEqual(ground["mirrored_stamps"],
                         ground["stamps"])
        self.assertEqual(haze["mirrored_stamps"],
                         haze["stamps"] * 2)

    def test_undeclared_brush_and_bad_symmetry(self):
        bad = strokes()
        bad[0]["brush"] = "nope"
        with self.assertRaisesRegex(ValueError,
                                    "not in the library"):
            brushstudio.brushstudio_compile(
                canvas(), brushes(), bad)
        bad = strokes()
        bad[0]["symmetry"] = "spiral"
        with self.assertRaisesRegex(ValueError,
                                    "symmetry"):
            brushstudio.brushstudio_compile(
                canvas(), brushes(), bad)

    def test_brush_library_validation(self):
        dup = brushes() + [dict(brushes()[0])]
        with self.assertRaisesRegex(ValueError, "unique"):
            brushstudio.brushstudio_compile(
                canvas(), dup, strokes())
        bad = brushes()
        bad[0]["texture"] = "velvet"
        with self.assertRaisesRegex(ValueError, "texture"):
            brushstudio.brushstudio_compile(
                canvas(), bad, strokes())
        bad = brushes()
        bad[0]["size"] = 99
        with self.assertRaisesRegex(ValueError,
                                    "brush size"):
            brushstudio.brushstudio_compile(
                canvas(), bad, strokes())

    def test_preview_localhost_and_feedback_bounds(self):
        bad = preview()
        bad["url"] = "http://example.com:8766"
        with self.assertRaisesRegex(ValueError,
                                    "localhost only"):
            brushstudio.brushstudio_compile(
                canvas(), brushes(), strokes(),
                preview=bad)
        bad = preview()
        bad["feedback"] = [
            {"kind": "box", "rect": [0.9, 0.9, 0.5, 0.5]}]
        with self.assertRaisesRegex(ValueError,
                                    "inside the preview"):
            brushstudio.brushstudio_compile(
                canvas(), brushes(), strokes(),
                preview=bad)

    def test_tween_validation(self):
        bad = tween()
        bad["to_points"] = [[20, 18, 0.5]]
        with self.assertRaisesRegex(ValueError,
                                    "equal point counts"):
            brushstudio.brushstudio_compile(
                canvas(), brushes(), strokes(), tween=bad)
        bad = tween()
        bad["frames"] = 99
        with self.assertRaisesRegex(ValueError,
                                    "tween frames"):
            brushstudio.brushstudio_compile(
                canvas(), brushes(), strokes(), tween=bad)

    def test_exports_subset_unique(self):
        with self.assertRaisesRegex(ValueError, "exports"):
            brushstudio.brushstudio_compile(
                canvas(), brushes(), strokes(),
                exports=["png", "png"])
        with self.assertRaisesRegex(ValueError, "exports"):
            brushstudio.brushstudio_compile(
                canvas(), brushes(), strokes(),
                exports=["tiff"])

    def test_svg_from_strokes(self):
        svg = brushstudio.brushstudio_svg_text(
            canvas(), brushes(), strokes())
        self.assertTrue(svg.startswith(
            '<svg xmlns="http://www.w3.org/2000/svg"'))
        # 2 (vertical) + 1 + 2 (horizontal) polylines.
        self.assertEqual(svg.count("<polyline"), 5)
        self.assertIn('stroke="#F2C14E"', svg)

    def test_png_sheet(self):
        png = brushstudio.brushstudio_png_bytes(
            canvas(), brushes(), strokes(),
            preview=preview(), tween=tween(),
            exports=["png", "svg", "apng"])
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")


class BrushstudioGateTests(unittest.TestCase):
    def test_good_ships_pen(self):
        result = report()
        self.assertTrue(result["ok"])
        self.assertEqual(result["warnings"], 0)
        self.assertTrue(result["brushstudio_ready"])
        self.assertTrue(result["brushstudio_verified"])
        self.assertEqual(result["facts"]["sha256"],
                         PEN_GOOD_SHA)
        self.assertEqual(result["facts"]["tween_frames"], 8)
        self.assertEqual(
            result["facts"]["feedback_count"], 2)

    def test_bad_pen_exact(self):
        bad = preview()
        bad["feedback"] = [
            {"kind": "box", "rect": [0.9, 0.9, 0.5, 0.5]}]
        result = report(preview=bad, licence="GPL-3.0")
        self.assertEqual(result["errors"], 2)
        self.assertEqual(codes(result), {
            "brushstudio-licence",
            "brushstudio-invalid-input"})
        self.assertFalse(result["brushstudio_ready"])

    def test_warn_pen_exact(self):
        result = report(preview=None)
        self.assertTrue(result["ok"])
        self.assertEqual(result["warnings"], 1)
        self.assertEqual(codes(result),
                         {"brushstudio-no-preview"})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_licence_and_film(self):
        self.assertIn("brushstudio-licence",
                      codes(report(licence="Apache-2.0")))
        self.assertIn("brushstudio-film-undeclared",
                      codes(report(film={})))

    def test_unused_and_no_exports_warn(self):
        extra = brushes() + [{"name": "unused"}]
        result = report(brushes=extra, exports=[])
        self.assertIn("brushstudio-unused-brushes",
                      codes(result))
        self.assertIn("brushstudio-no-exports",
                      codes(result))

    def test_blank_feedback_warns(self):
        blank = preview()
        blank["feedback"] = [
            {"kind": "click", "x": 0.5, "y": 0.5,
             "note": "middle"}]
        result = report(preview=blank)
        self.assertIn("brushstudio-blank-feedback",
                      codes(result))

    def test_rendered_mismatch(self):
        bad = bundle()
        bad["rendered"] = dict(bad["rendered"],
                               stroke_count=99)
        result = brushstudio.brushstudio_report(
            brushstudio.brushstudio_plan(bad))
        self.assertEqual(codes(result),
                         {"brushstudio-rendered-mismatch"})

    def test_status_failed_and_unknown(self):
        self.assertEqual(codes(report(status="failed")),
                         {"brushstudio-output-failed"})
        self.assertEqual(codes(report(status="weird")),
                         {"brushstudio-status-unknown"})

    def test_accepted_waives(self):
        result = report(
            preview=None,
            accepted=[{"code": "brushstudio-no-preview",
                       "reason": "reviewed the journal"}])
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["waived"],
                         ["brushstudio-no-preview"])

    def test_accepted_needs_reason_and_real_code(self):
        result = report(
            preview=None,
            accepted=[{"code": "brushstudio-no-preview"},
                      {"code": "brushstudio-nope",
                       "reason": "x"}])
        self.assertIn("brushstudio-accept-no-reason",
                      codes(result))
        self.assertIn("brushstudio-accept-unknown-code",
                      codes(result))

    def test_coverage_six(self):
        cov = brushstudio.brushstudio_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (6, 6))
        self.assertEqual(cov["guarantees"], [
            "declared", "brush-library", "symmetry",
            "preview-feedback", "tween-frames",
            "export-declared"])

    def test_plan_not_dict_and_check_kind(self):
        with self.assertRaises(ValueError):
            brushstudio.brushstudio_plan("nope")
        with self.assertRaises(ValueError):
            brushstudio.brushstudio_check(
                {"kind": "paintback"})

    def test_check_rederives(self):
        plan = brushstudio.brushstudio_plan(
            bundle(licence="GPL-3.0"))
        plan["findings"] = []
        self.assertEqual(
            brushstudio.brushstudio_check(plan)["errors"],
            1)


class BrushstudioRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.brushstudio", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 229)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.brushstudio"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["brushstudio_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.brushstudio"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.brushstudio")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.brushstudio"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/brushstudio_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 193)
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
            demo["brushstudio_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(
            demo["brushstudio_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
