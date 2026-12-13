"""اختبارات بوابة film.gridpix (مواصفة شبكة دقيقة
قابلة للتحرير إلى أصل بكسل موثّق).

مقطع إثبات القلم الحي نفسه
(gridpix-harbour-buoy-demo: 16x16 و5 ألوان
و78 بكسلًا معتمًا ومعاينة 128x128 وتعديل
18 بكسلًا)؛ حقائق الإثبات معاد إنتاجها بالهاش:
التجميع والبيان وتصدير JSON بصيغة حزمة القلم
وCSV والمواصفة والتخطيط وPNGات الأصلي
والمعاينة والمعدّل كلها مطابقة لملفات القلم
المنشورة. السيئة رخصة MIT ومصيّر سحابي،
والتحذيرية خاصة بالوردة (سقف ألوان رخو؛ القلم
لا تحذير عنده) وموثّقتان.
"""
import copy
import hashlib
import json
import unittest

from white_rose import gridpix

GOOD_SHA = "60ec1e0d35678804a735605a64922ec84cbd9aeb1c2d27e9df3beeed0ca9b30a"
BAD_SHA = "33341c4af04edc5945ab60e63a6995fdf256af29f5503ea46b784a0415dd4a23"
WARN_SHA = "133b4e55f7252f57a8501ee13a8edcde237a509022f42167f1510a436f820af5"
COMPILE_SHA = "e38af1180d843064e089c09d7d93cd6a59277651dc30cb496b8267ad7f14effb"
MANIFEST_SHA = "c6e3e550"
EXPORT_JSON_SHA = "6339fcebe120af59efcea18a23fc93d81a7ca697995eb0b4e21f1b8a6b0138a0"
EXPORT_CSV_SHA = "5959f755"
SPEC_SHA = "c05f5da0"
LAYOUT_SHA = "fa2ff668"
PNG_SHA = "247cf24c6c9a344ec8f4ebb6ce2bb32fb164990286cebac9cb1b58cd3fa892f6"
PREVIEW_SHA = "997aa1dced9711f6cefd2c8d50667e321f5c860821505123bf16051a3eb6c7f0"
EDITED_SHA = "aaec2a63b0f7c0721dd41647275119ae2c309031ee0c30bfce60d25943d259c0"


def bundle(mutate=None):
    data = copy.deepcopy(gridpix.gridpix_demo_bundle())
    if mutate is not None:
        mutate(data)
    try:
        data["measures"] = gridpix.gridpix_measure(data)
        data["outputs"] = gridpix.gridpix_outputs(data)
    except (ValueError, TypeError, KeyError):
        pass
    try:
        compiled = gridpix._gridpix_compile_bundle(data)
    except (ValueError, TypeError, KeyError):
        compiled = data["rendered"]
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def loose_colours(data):
    data["constraints"]["max_colors"] = 12


def report_of(data):
    return gridpix.gridpix_report(
        gridpix.gridpix_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class GridpixCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual((out["width"], out["height"]),
                         (16, 16))
        self.assertEqual(out["colours"], 5)
        self.assertEqual(out["edit_changed"], 18)

    def test_render_commands_rasterise(self):
        grid = gridpix.gridpix_render(bundle())
        self.assertEqual(grid[1][7], "Y")
        self.assertEqual(grid[5][7], "B")
        self.assertEqual(grid[11][3], "R")
        self.assertEqual(grid[9][5], "W")
        self.assertIsNone(grid[0][0])

    def test_layout_recomputes(self):
        layout = gridpix.gridpix_layout(bundle())
        self.assertEqual(layout["bbox"],
                         {"x": 1, "y": 1, "w": 13, "h": 13})
        self.assertEqual(sum(layout["symbols"].values()),
                         layout["opaque"])
        self.assertEqual(layout["opaque"], 78)
        self.assertEqual(layout["alpha_values"], [0, 255])
        self.assertIn('"components": 1',
                      gridpix.gridpix_layout_text(bundle()))

    def test_measure_proof(self):
        m = gridpix.gridpix_measure(bundle())
        self.assertEqual(m["components"], 1)
        self.assertEqual(m["isolated"], 0)
        self.assertTrue(m["binary_alpha"])
        self.assertTrue(m["native_exact"])
        self.assertEqual(m["preview_blocks_exact"], 256)
        self.assertEqual(
            (m["preview_w"], m["preview_h"]), (128, 128))
        self.assertEqual(m["edit_outside_diff"], 0)
        self.assertEqual(m["commands"], 12)

    def test_exports_proof(self):
        data = bundle()
        pairs = (
            (gridpix.gridpix_manifest_text(data),
             MANIFEST_SHA),
            (gridpix.gridpix_export_csv_text(data),
             EXPORT_CSV_SHA),
            (gridpix.gridpix_spec_text(data), SPEC_SHA),
            (gridpix.gridpix_project_text(data), SPEC_SHA),
            (gridpix.gridpix_layout_text(data),
             LAYOUT_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertEqual(hashlib.sha256(
            gridpix.gridpix_export_json_text(data)
            .encode()).hexdigest(), EXPORT_JSON_SHA)
        self.assertIn("colours,5",
                      gridpix.gridpix_export_csv_text(data))
        self.assertIn("size 16x16 colours 5",
                      gridpix.gridpix_manifest_text(data))

    def test_png_proof(self):
        data = bundle()
        for blob, want, size in (
                (gridpix.gridpix_png_bytes(data), PNG_SHA,
                 (16, 16)),
                (gridpix.gridpix_preview_bytes(data),
                 PREVIEW_SHA, (128, 128)),
                (gridpix.gridpix_png_bytes(data, edited=True),
                 EDITED_SHA, (16, 16))):
            self.assertTrue(blob.startswith(b"\x89PNG"))
            self.assertEqual(
                hashlib.sha256(blob).hexdigest(), want)
            from PIL import Image
            import io
            self.assertEqual(
                Image.open(io.BytesIO(blob)).size, size)
        preview = gridpix.gridpix_preview_bytes(data)
        from PIL import Image
        import io
        img = Image.open(io.BytesIO(preview))
        self.assertEqual(img.getpixel((0, 0)),
                         (0x17, 0x20, 0x33, 255))

    def test_region_edit_only_inside(self):
        data = bundle()
        edit = gridpix.gridpix_edit(data)
        self.assertEqual(edit["changed"], 18)
        self.assertEqual(edit["outside_diff"], 0)
        before = gridpix.gridpix_render(data)
        for y, row in enumerate(before):
            for x, sym in enumerate(row):
                if not (1 <= x < 15 and 8 <= y < 15):
                    self.assertEqual(edit["grid"][y][x], sym)
        self.assertEqual(before[11][3], "R")
        self.assertEqual(edit["grid"][11][3], "T")

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            gridpix.gridpix_compile("", {})
        with self.assertRaises(ValueError):
            gridpix.gridpix_render({})


class GridpixGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["gridpix_ready"])

        def cloud(data):
            data["renderer"] = "cloud-gridpix"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(loose_colours))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("gridpix-loose-colours",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_spec_blocks(self):
        def unknown(data):
            data["commands"][0]["sym"] = "Z"
        rep = report_of(bundle(unknown))
        self.assertIn("gridpix-spec", rep["by_code"])
        self.assertIn("not in palette",
                      rep["findings"][0]["message"])

        def outside(data):
            data["commands"].append(
                {"op": "pixel", "x": 99, "y": 0, "sym": "K"})
        rep = report_of(bundle(outside))
        self.assertIn("outside the canvas",
                      " ".join(f["message"]
                               for f in rep["findings"]))

        def fractional(data):
            data["commands"].append(
                {"op": "pixel", "x": 1.5, "y": 0,
                 "sym": "K"})
        rep = report_of(bundle(fractional))
        self.assertIn("integer only",
                      " ".join(f["message"]
                               for f in rep["findings"]))

    def test_limits_block(self):
        def tight(data):
            data["constraints"]["max_colors"] = 4
        rep = report_of(bundle(tight))
        self.assertIn("gridpix-limits", rep["by_code"])
        self.assertIn("colours 5",
                      " ".join(f["message"]
                               for f in rep["findings"]))

        def stray(data):
            data["commands"].append(
                {"op": "pixel", "x": 0, "y": 0, "sym": "K"})
        rep = report_of(bundle(stray))
        msgs = " ".join(f["message"]
                        for f in rep["findings"])
        self.assertIn("components 2", msgs)
        self.assertIn("isolated", msgs)

        def soft_alpha(data):
            data["palette"]["Y"] = [246, 190, 60, 128]
        rep = report_of(bundle(soft_alpha))
        self.assertIn("alpha is not binary",
                      " ".join(f["message"]
                               for f in rep["findings"]))

    def test_preview_edit_layout_deterministic_block(self):
        data = bundle()
        data["measures"]["preview_blocks_exact"] = 255
        self.assertIn("gridpix-preview",
                      report_of(data)["by_code"])
        data = bundle()
        data["measures"]["edit_outside_diff"] = 1
        self.assertIn("gridpix-edit",
                      report_of(data)["by_code"])
        data = bundle()
        data["measures"]["opaque"] = 77
        self.assertIn("gridpix-layout",
                      report_of(data)["by_code"])
        data = bundle()
        data["measures"]["native_exact"] = False
        self.assertIn("gridpix-deterministic",
                      report_of(data)["by_code"])

        def noop_edit(data):
            data["edit"]["map"] = {"Y": "T"}
        rep = report_of(bundle(noop_edit))
        self.assertIn("changes nothing",
                      " ".join(f["message"]
                               for f in rep["findings"]))

    def test_measures_and_outputs_block(self):
        data = bundle()
        data["measures"]["commands"] = 11
        self.assertIn("gridpix-spec",
                      report_of(data)["by_code"])
        data = bundle()
        data["outputs"]["native"]["hash"] = "0" * 64
        self.assertIn("gridpix-ship",
                      report_of(data)["by_code"])

    def test_licence_local_block(self):
        def bundled(data):
            data["gridpix_licence"]["assets_bundled"] = True
        self.assertIn("gridpix-licence",
                      report_of(bundle(bundled))["by_code"])

        def account(data):
            data["account"] = "someone"
            data["remote_asset"] = "https://example.invalid"
        self.assertIn("gridpix-local",
                      report_of(bundle(account))["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["colours"] = 99
        rep = report_of(data)
        self.assertIn("gridpix-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["gridpix_verified"])

    def test_accepted_waiver(self):
        data = bundle(loose_colours)
        data["accepted"] = [{
            "code": "gridpix-loose-colours",
            "reason": "loose ceiling accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "gridpix-loose-colours"}]
        rep = report_of(data)
        self.assertIn("gridpix-accept-no-reason",
                      rep["by_code"])

    def test_coverage_nine(self):
        cov = gridpix.gridpix_coverage()
        self.assertEqual(cov["total"], 9)
        self.assertEqual(cov["enforced"], 9)
        self.assertEqual(cov["guarantees"], [
            "spec", "limits", "preview", "edit", "layout",
            "deterministic", "licence", "local", "ship"])

    def test_text_and_check(self):
        plan = gridpix.gridpix_plan(bundle())
        check = gridpix.gridpix_check(plan)
        self.assertTrue(check["ok"])
        text = gridpix.gridpix_text(plan)
        self.assertIn("gridpix_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            gridpix.gridpix_check({})
        self.assertEqual(str(ctx.exception),
                         "not a gridpix_plan dict")

    def test_handler_measure_and_declared(self):
        handler = gridpix.HANDLERS["film.gridpix"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["gridpix_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["gridpix_ready"])

    def test_handler_rejects(self):
        handler = gridpix.HANDLERS["film.gridpix"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class GridpixRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.gridpix", gridpix.HANDLERS)
        self.assertIn("film.gridpix", gridpix.INFO)
        self.assertEqual(gridpix.CAPABILITY,
                         "film.gridpix")
        from white_rose import core
        self.assertEqual(len(core.HANDLERS), 411)
        self.assertIn("film.gridpix", core.HANDLERS)

    def test_factory_binding(self):
        self.assertEqual(gridpix.gridpix_check.__name__,
                         "gridpix_check")
        self.assertEqual(gridpix.gridpix_check.__module__,
                         "white_rose.gridpix")
        self.assertIn("gridpix_plan",
                      gridpix.gridpix_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/gridpix_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 389)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["compile_hash"],
            COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["gridpix_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["gridpix_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["gridpix_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
