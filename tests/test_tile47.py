"""اختبارات بوابة film.tile47 (أطلس بلاطات
تلقائية من 47 بلاطة).

مقطع إثبات القلم الحي نفسه
(tile47-harbour-island-demo: خريطة 14x10 و52 خلية
ممتلئة و17 قناعًا مميزًا ومعزولة واحدة و76 زوج
درز بصفر عدم تطابق وخريطة 224x160 وأطلس
128x96)؛ حقائق الإثبات معاد إنتاجها بالهاش:
التجميع والبيان وتصدير JSON بصيغة حزمة القلم
وCSV والمواصفة وجدول الأقنعة وخريطة PNG وأطلس
PNG كلها مطابقة لملفات القلم المنشورة. السيئة
رخصة MIT ومصيّر سحابي، والتحذيرية خاصة بالوردة
(سقف معزولة رخو؛ القلم لا تحذير عنده)
وموثّقتان.
"""
import copy
import hashlib
import json
import unittest
from unittest import mock

from white_rose import tile47

GOOD_SHA = "bd1f105c3e0afd5b116b59a3c32daacd628c3b22dea2a25bbee53dc8009c0386"
BAD_SHA = "c0696fff45a9c6cfb237dc484a30c47f2cfaafb55504a77803d22dad47853b55"
WARN_SHA = "ddca54041ee2b398c3f95922d1aa69a8143b9d7a2c33fe9e90db35dbc6baba1a"
COMPILE_SHA = "ec0a42cd7116eddc0ab75a7d7ee762e1ef68822325015e5b9b2a2d9b55e98312"
MANIFEST_SHA = "c2be744c"
EXPORT_JSON_SHA = "05db3a63"
EXPORT_CSV_SHA = "6b3330d1"
SPEC_SHA = "7605ffad"
MASKS_SHA = "08c3104f"
MAP_PNG_SHA = "a3bf0d94b540e2ea8f718e8f0c9b67e1103dbfc1f250a6e287fca218f16cd68d"
ATLAS_PNG_SHA = "a1704b3239b21c6a0d424059f3d9d78395fcd6cc302618eb995823d967023cb4"


def bundle(mutate=None):
    data = copy.deepcopy(tile47.tile47_demo_bundle())
    if mutate is not None:
        mutate(data)
    try:
        data["measures"] = tile47.tile47_measure(data)
        data["outputs"] = tile47.tile47_outputs(data)
    except (ValueError, TypeError, KeyError):
        pass
    compiled = tile47._tile47_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def loose_isolated(data):
    data["constraints"]["max_isolated"] = 4


def report_of(data):
    return tile47.tile47_report(
        tile47.tile47_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class Tile47CompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["filled"], 52)
        self.assertEqual(out["distinct_masks"], 17)
        self.assertEqual(out["canonical_tiles"], 47)
        self.assertEqual(out["seam_mismatches"], 0)

    def test_canonical_set_is_exactly_47(self):
        masks = tile47.tile47_canonical_masks()
        self.assertEqual(len(masks), 47)
        self.assertEqual(len(set(masks)), 47)
        self.assertEqual(masks[0], 0)
        self.assertEqual(masks[-1], 255)
        for raw in range(256):
            self.assertIn(tile47.tile47_reduce(raw), masks)

    def test_corner_needs_both_edges(self):
        self.assertEqual(tile47.tile47_reduce(2), 0)
        self.assertEqual(tile47.tile47_reduce(2 | 1 | 4), 7)
        self.assertEqual(tile47.tile47_reduce(2 | 1), 1)
        self.assertEqual(tile47.tile47_reduce(255), 255)

    def test_masks_match_grid(self):
        data = bundle()
        masks = tile47.tile47_masks(data)
        self.assertEqual(len(masks), 52)
        # عوامة وحيدة عند (11,2): جار قطري SW فقط
        # (خام 32) يسقطه الاختزال -> بلاطة معزولة 0.
        self.assertEqual(masks[(11, 2)], (32, 0, 0))
        for raw, reduced, idx in masks.values():
            self.assertEqual(reduced,
                             tile47.tile47_reduce(raw))
            self.assertEqual(
                tile47.tile47_canonical_masks()[idx],
                reduced)

    def test_measure_proof(self):
        m = tile47.tile47_measure(bundle())
        self.assertEqual((m["cols"], m["rows"]), (14, 10))
        self.assertEqual(m["filled"], 52)
        self.assertEqual(m["empty"], 88)
        self.assertEqual(m["isolated"], 1)
        self.assertEqual(m["seam_pairs"], 76)
        self.assertEqual(m["seam_mismatches"], 0)
        self.assertEqual(m["fill_pixels"], 9240)
        self.assertEqual(m["edge_pixels"], 1014)
        self.assertEqual((m["map_w"], m["map_h"]),
                         (224, 160))
        self.assertEqual((m["atlas_w"], m["atlas_h"]),
                         (128, 96))

    def test_seams_and_shape(self):
        data = bundle()
        full = tile47.tile47_tile_pixels(data, 255)
        self.assertTrue(all(px[3] for row in full
                            for px in row))
        lone = tile47.tile47_tile_pixels(data, 0)
        self.assertEqual(lone[0][0][3], 0)
        self.assertEqual(lone[8][8][3], 255)
        notch = tile47.tile47_tile_pixels(data, 1 | 4)
        self.assertEqual(notch[0][15][3], 0)
        self.assertEqual(notch[8][15][3], 255)

    def test_exports_proof(self):
        data = bundle()
        pen = copy.deepcopy(data)
        for key in ("board", "licence", "rendered",
                    "status", "accepted"):
            pen.pop(key)
        pen["licence"] = pen.pop("tile47_licence")
        pairs = (
            (tile47.tile47_manifest_text(data),
             MANIFEST_SHA),
            (tile47.tile47_export_json_text(pen),
             EXPORT_JSON_SHA),
            (tile47.tile47_export_csv_text(data),
             EXPORT_CSV_SHA),
            (tile47.tile47_spec_text(data), SPEC_SHA),
            (tile47.tile47_masks_text(data), MASKS_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("filled,52",
                      tile47.tile47_export_csv_text(data))
        self.assertIn(
            "x,y,mask_raw,mask_reduced,tile_index",
            tile47.tile47_masks_text(data))
        self.assertIn("filled 52 distinct 17 canonical 47",
                      tile47.tile47_manifest_text(data))

    def test_png_proof(self):
        data = bundle()
        for blob, want, size in (
                (tile47.tile47_map_bytes(data),
                 MAP_PNG_SHA, (224, 160)),
                (tile47.tile47_atlas_bytes(data),
                 ATLAS_PNG_SHA, (128, 96))):
            self.assertTrue(blob.startswith(b"\x89PNG"))
            self.assertEqual(
                hashlib.sha256(blob).hexdigest(), want)
            from PIL import Image
            import io
            self.assertEqual(
                Image.open(io.BytesIO(blob)).size, size)
        self.assertEqual(
            tile47.tile47_map_bytes(data),
            tile47.tile47_map_bytes(copy.deepcopy(data)))
        self.assertEqual(
            tile47.tile47_atlas_bytes(data),
            tile47.tile47_atlas_bytes(copy.deepcopy(data)))

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            tile47.tile47_compile("", {})
        with self.assertRaises(ValueError):
            tile47.tile47_measure({})


class Tile47GateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["tile47_ready"])

        def cloud(data):
            data["renderer"] = "cloud-tile47"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(loose_isolated))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("tile47-loose-isolated",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_mask_and_canonical_block(self):
        data = bundle()
        data["measures"]["filled"] = 51
        rep = report_of(data)
        self.assertIn("tile47-mask", rep["by_code"])
        self.assertFalse(rep["ok"])

        data = bundle()
        data["measures"]["canonical_tiles"] = 46
        rep = report_of(data)
        self.assertIn("tile47-canonical", rep["by_code"])

        def bad_symbol(data):
            data["grid"][0] = "x" + data["grid"][0][1:]
        with self.assertRaises(ValueError):
            tile47.tile47_measure(bundle(bad_symbol))

        def small_tile(data):
            data["tile"] = 3
        with self.assertRaises(ValueError):
            tile47.tile47_measure(bundle(small_tile))

        def empty(data):
            data["grid"] = ["...", "..."]
        with self.assertRaises(ValueError):
            tile47.tile47_measure(bundle(empty))

    def test_seam_and_shape_block(self):
        data = bundle()
        real = tile47.tile47_measure(data)
        broken = dict(real, seam_mismatches=3)
        with mock.patch.object(
                tile47, "tile47_measure",
                return_value=broken):
            rep = report_of(data)
        self.assertIn("tile47-seam", rep["by_code"])

        def flat_colours(data):
            data["colours"]["edge"] = list(
                data["colours"]["fill"])
        rep = report_of(bundle(flat_colours))
        self.assertIn("tile47-shape", rep["by_code"])
        self.assertFalse(rep["ok"])

    def test_limits_block(self):
        def tight(data):
            data["constraints"]["max_isolated"] = 0
        rep = report_of(bundle(tight))
        self.assertIn("tile47-limits", rep["by_code"])
        self.assertFalse(rep["ok"])

        def high_floor(data):
            data["constraints"]["min_distinct_masks"] = 47
        rep = report_of(bundle(high_floor))
        self.assertIn("tile47-limits", rep["by_code"])

    def test_deterministic_block(self):
        data = bundle()
        real = tile47.tile47_map_bytes(data)
        calls = {"n": 0}

        def flaky(_bundle):
            calls["n"] += 1
            return real if calls["n"] % 2 else real + b"x"
        with mock.patch.object(
                tile47, "tile47_map_bytes",
                side_effect=flaky):
            rep = report_of(data)
        self.assertIn("tile47-deterministic",
                      rep["by_code"])

    def test_licence_local_block(self):
        def bundled(data):
            data["tile47_licence"]["assets_bundled"] = True
        rep = report_of(bundle(bundled))
        self.assertIn("tile47-licence", rep["by_code"])

        def wrong_code(data):
            data["tile47_licence"]["code"] = "GPL"
        rep = report_of(bundle(wrong_code))
        self.assertIn("tile47-licence", rep["by_code"])

        def account(data):
            data["account"] = "someone"
            data["remote_asset"] = "https://example.invalid"
        rep = report_of(bundle(account))
        self.assertIn("tile47-local", rep["by_code"])

    def test_outputs_and_rendered_block(self):
        data = bundle()
        data["outputs"]["map"]["hash"] = "0" * 64
        rep = report_of(data)
        self.assertIn("tile47-ship", rep["by_code"])

        data = bundle()
        data["rendered"]["filled"] = 99
        rep = report_of(data)
        self.assertIn("tile47-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["tile47_verified"])

    def test_accepted_waiver(self):
        data = bundle(loose_isolated)
        data["accepted"] = [{
            "code": "tile47-loose-isolated",
            "reason": "loose isolated ceiling accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "tile47-loose-isolated"}]
        rep = report_of(data)
        self.assertIn("tile47-accept-no-reason",
                      rep["by_code"])
        data["accepted"] = [{
            "code": "tile47-nope", "reason": "x"}]
        rep = report_of(data)
        self.assertIn("tile47-accept-unknown-code",
                      rep["by_code"])

    def test_coverage_nine(self):
        cov = tile47.tile47_coverage()
        self.assertEqual(cov["total"], 9)
        self.assertEqual(cov["enforced"], 9)
        self.assertEqual(cov["guarantees"], [
            "mask", "canonical", "seam", "shape",
            "limits", "deterministic", "licence",
            "local", "ship"])

    def test_text_and_check(self):
        plan = tile47.tile47_plan(bundle())
        check = tile47.tile47_check(plan)
        self.assertTrue(check["ok"])
        text = tile47.tile47_text(plan)
        self.assertIn("tile47_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            tile47.tile47_check({})
        self.assertEqual(str(ctx.exception),
                         "not a tile47_plan dict")

    def test_handler_measure_and_declared(self):
        handler = tile47.HANDLERS["film.tile47"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["tile47_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["tile47_ready"])

    def test_handler_rejects(self):
        handler = tile47.HANDLERS["film.tile47"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class Tile47RegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.tile47", tile47.HANDLERS)
        self.assertIn("film.tile47", tile47.INFO)
        self.assertEqual(tile47.CAPABILITY, "film.tile47")
        from white_rose import core
        self.assertEqual(len(core.HANDLERS), 411)
        self.assertIn("film.tile47", core.HANDLERS)

    def test_factory_binding(self):
        self.assertEqual(tile47.tile47_check.__name__,
                         "tile47_check")
        self.assertEqual(tile47.tile47_check.__module__,
                         "white_rose.tile47")
        self.assertIn("tile47_plan",
                      tile47.tile47_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/tile47_demo.json",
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
            report_sha(demo["tile47_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["tile47_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["tile47_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
