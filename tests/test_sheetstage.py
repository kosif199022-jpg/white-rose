"""اختبارات بوابة film.sheetstage (مسرح ورقة
سبرايت ومقاطع).

مقطع إثبات القلم الحي نفسه
(sheetstage-walker-demo: ورقة 4x2 و8 إطارات
8x10 و3 مقاطع و3 مواضع و6 عينات وتغطية 8%
و6 إطارات مميزة ومعتمات 48 ومشهد 216x96 وورقة
192x120)؛ حقائق الإثبات معاد إنتاجها بالهاش:
التجميع والبيان وتصدير JSON بصيغة حزمة القلم
وCSV والمواصفة ومشهد PNG وورقة PNG كلها مطابقة
لملفات القلم المنشورة. السيئة رخصة MIT ومصيّر
سحابي، والتحذيرية خاصة بالوردة (أرضية مقاطع
رخوة؛ القلم لا تحذير عنده) وموثّقتان.
"""
import copy
import hashlib
import json
import unittest
from unittest import mock

from white_rose import sheetstage

GOOD_SHA = "6a2c625c6c6253a90e7fdcf6a375873135b632cc89070d7a165676574f4d3c8f"
BAD_SHA = "f33ba33817c833015e0a90d34e9420f6407f61ee4fcf1efdd083146e2da8a189"
WARN_SHA = "ddc79eee97a951ccca756dcf4edba2e07f22caf50353f9d5a0400437bb813c41"
COMPILE_SHA = "d10aee6d9fa048151a273d28429f91a99a6a497824fb75d9ad4a2f0fda2496b0"
MANIFEST_SHA = "21881808"
EXPORT_JSON_SHA = "b0f804b0"
EXPORT_CSV_SHA = "28ca565e"
SPEC_SHA = "117aa2e9"
SCENE_PNG_SHA = "ff5606af4ea560e35e114ffc1585c73e68e61ecb8af09c6b25ecedb7e3980fa9"
SHEET_PNG_SHA = "0ce3027e227f77f75b47cd174ba30fae3f74a1ab1f0ebabefb8a01fbfb64fc2f"


def bundle(mutate=None):
    data = copy.deepcopy(sheetstage.sheetstage_demo_bundle())
    if mutate is not None:
        mutate(data)
    try:
        data["measures"] = sheetstage.sheetstage_measure(data)
        data["outputs"] = sheetstage.sheetstage_outputs(data)
    except (ValueError, TypeError, KeyError):
        pass
    compiled = sheetstage._sheetstage_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def loose_clips(data):
    data["constraints"]["min_clips"] = 1


def report_of(data):
    return sheetstage.sheetstage_report(
        sheetstage.sheetstage_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class SheetstageCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["frames"], 8)
        self.assertEqual(out["clips"], 3)
        self.assertEqual(out["coverage_pct"], 8)
        self.assertEqual(out["distinct_frames_shown"], 6)

    def test_loop_modes_exact(self):
        data = bundle()
        self.assertEqual(
            [sheetstage.sheetstage_frame_at(
                data, "walk", t / 8) for t in range(6)],
            [0, 1, 2, 3, 0, 1])
        self.assertEqual(
            [sheetstage.sheetstage_frame_at(
                data, "idle", t / 4) for t in range(8)],
            [4, 5, 6, 7, 6, 5, 4, 5])
        self.assertEqual(
            [sheetstage.sheetstage_frame_at(
                data, "land", t / 12) for t in range(6)],
            [6, 7, 4, 4, 4, 4])
        with self.assertRaises(ValueError):
            sheetstage.sheetstage_frame_at(data, "nope", 0)

    def test_measure_proof(self):
        m = sheetstage.sheetstage_measure(bundle())
        self.assertEqual((m["sheet_cols"], m["sheet_rows"]),
                         (4, 2))
        self.assertEqual((m["cell_w"], m["cell_h"]), (8, 10))
        self.assertEqual(m["placements"], 3)
        self.assertEqual(m["samples"], 6)
        self.assertEqual(m["opaque_min"], 48)
        self.assertEqual(m["opaque_max"], 48)
        self.assertEqual(m["overlap_max"], 0)
        self.assertEqual(m["overlap_pct"], 0)
        self.assertEqual(m["loop_clips_ok"], 1)
        self.assertEqual(m["once_clips_ok"], 1)
        self.assertEqual(m["pingpong_clips_ok"], 1)
        self.assertEqual(m["tags"], 5)
        self.assertEqual((m["img_w"], m["img_h"]), (216, 96))

    def test_frame_pixels_palette(self):
        data = bundle()
        frame = sheetstage.sheetstage_frame_pixels(data, 0)
        self.assertEqual((len(frame), len(frame[0])), (10, 8))
        colours = {px for row in frame for px in row if px[3]}
        self.assertEqual(len(colours), 3)
        with self.assertRaises(ValueError):
            sheetstage.sheetstage_frame_pixels(data, 8)

    def test_z_order_wins_overlap(self):
        def overlap(data):
            data["placements"] = [
                {"clip": "idle", "x": 4, "y": 4, "z": 1,
                 "at_s": 0},
                {"clip": "walk", "x": 4, "y": 4, "z": 2,
                 "at_s": 0}]
            data["sample_times"] = [0]
        data = bundle(overlap)
        scene = sheetstage.sheetstage_scene_pixels(data, 0)
        frame = sheetstage.sheetstage_frame_pixels(data, 0)
        scale = data["stage"]["scale"]
        for cy in range(10):
            for cx in range(8):
                if frame[cy][cx][3]:
                    self.assertEqual(
                        scene[(4 + cy) * scale]
                        [(4 + cx) * scale],
                        frame[cy][cx])
        m = sheetstage.sheetstage_measure(data)
        self.assertGreater(m["overlap_max"], 0)

    def test_scene_animates_over_samples(self):
        data = bundle()
        later = copy.deepcopy(data)
        later["sample_times"] = [0.5]
        self.assertNotEqual(
            sheetstage.sheetstage_scene_bytes(data),
            sheetstage.sheetstage_scene_bytes(later))
        px = sheetstage.sheetstage_scene_pixels(data, 0)
        self.assertEqual(px[0][0], (24, 28, 40, 255))
        self.assertEqual((len(px[0]), len(px)), (216, 96))

    def test_exports_proof(self):
        data = bundle()
        pen = copy.deepcopy(data)
        for key in ("board", "licence", "rendered",
                    "status", "accepted"):
            pen.pop(key)
        pen["licence"] = pen.pop("sheetstage_licence")
        pairs = (
            (sheetstage.sheetstage_manifest_text(data),
             MANIFEST_SHA),
            (sheetstage.sheetstage_export_json_text(pen),
             EXPORT_JSON_SHA),
            (sheetstage.sheetstage_export_csv_text(data),
             EXPORT_CSV_SHA),
            (sheetstage.sheetstage_spec_text(data), SPEC_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("coverage_pct,8",
                      sheetstage.sheetstage_export_csv_text(
                          data))
        self.assertIn(
            "frames 8 clips 3 coverage_pct 8 distinct 6",
            sheetstage.sheetstage_manifest_text(data))

    def test_png_proof(self):
        data = bundle()
        for blob, want, size in (
                (sheetstage.sheetstage_scene_bytes(data),
                 SCENE_PNG_SHA, (216, 96)),
                (sheetstage.sheetstage_sheet_bytes(data),
                 SHEET_PNG_SHA, (192, 120))):
            self.assertTrue(blob.startswith(b"\x89PNG"))
            self.assertEqual(
                hashlib.sha256(blob).hexdigest(), want)
            from PIL import Image
            import io
            self.assertEqual(
                Image.open(io.BytesIO(blob)).size, size)
        self.assertEqual(
            sheetstage.sheetstage_scene_bytes(data),
            sheetstage.sheetstage_scene_bytes(
                copy.deepcopy(data)))
        self.assertEqual(
            sheetstage.sheetstage_sheet_bytes(data),
            sheetstage.sheetstage_sheet_bytes(
                copy.deepcopy(data)))

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            sheetstage.sheetstage_compile("", {})
        with self.assertRaises(ValueError):
            sheetstage.sheetstage_measure({})


class SheetstageGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["sheetstage_ready"])

        def cloud(data):
            data["renderer"] = "cloud-sheetstage"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(loose_clips))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("sheetstage-loose-clips",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_slice_and_metadata_block(self):
        data = bundle()
        data["frames"] = data["frames"][:-1]
        rep = report_of(data)
        self.assertIn("sheetstage-slice", rep["by_code"])
        self.assertFalse(rep["ok"])

        data = bundle()
        data["clips"][0]["loop"] = "forever"
        rep = report_of(data)
        self.assertIn("sheetstage-metadata", rep["by_code"])

        data = bundle()
        data["clips"][1]["name"] = "walk"
        rep = report_of(data)
        self.assertIn("sheetstage-metadata", rep["by_code"])

        data = bundle()
        data["clips"][0]["frames"] = [0, 99]
        rep = report_of(data)
        self.assertIn("sheetstage-metadata", rep["by_code"])

        data = bundle()
        data["clips"][0]["tags"] = []
        rep = report_of(data)
        self.assertIn("sheetstage-metadata", rep["by_code"])

    def test_measure_timing_composite_block(self):
        data = bundle()
        data["measures"]["coverage_pct"] = 9
        rep = report_of(data)
        self.assertIn("sheetstage-measure", rep["by_code"])
        self.assertFalse(rep["ok"])

        data = bundle()
        real = sheetstage.sheetstage_measure(data)
        broken = dict(real, loop_clips_ok=0)
        with mock.patch.object(
                sheetstage, "sheetstage_measure",
                return_value=broken):
            rep = report_of(data)
        self.assertIn("sheetstage-timing", rep["by_code"])

        broken = dict(real, distinct_frames_shown=1)
        with mock.patch.object(
                sheetstage, "sheetstage_measure",
                return_value=broken):
            rep = report_of(data)
        self.assertIn("sheetstage-composite", rep["by_code"])

    def test_limits_block_and_loose_overlap(self):
        def high_coverage(data):
            data["constraints"]["min_coverage_pct"] = 50
        rep = report_of(bundle(high_coverage))
        self.assertIn("sheetstage-limits", rep["by_code"])
        self.assertFalse(rep["ok"])

        def high_clips(data):
            data["constraints"]["min_clips"] = 9
        rep = report_of(bundle(high_clips))
        self.assertIn("sheetstage-limits", rep["by_code"])

        def tight_overlap(data):
            data["constraints"]["max_overlap_pct"] = -1
        rep = report_of(bundle(tight_overlap))
        self.assertIn("sheetstage-limits", rep["by_code"])

        def loose_overlap(data):
            data["constraints"]["max_overlap_pct"] = 40
        rep = report_of(bundle(loose_overlap))
        self.assertIn("sheetstage-loose-overlap",
                      rep["by_code"])
        self.assertTrue(rep["ok"])

    def test_deterministic_block(self):
        data = bundle()
        real = sheetstage.sheetstage_scene_bytes(data)
        calls = {"n": 0}

        def flaky(_bundle):
            calls["n"] += 1
            return real if calls["n"] % 2 else real + b"x"
        with mock.patch.object(
                sheetstage, "sheetstage_scene_bytes",
                side_effect=flaky):
            rep = report_of(data)
        self.assertIn("sheetstage-deterministic",
                      rep["by_code"])

    def test_licence_local_block(self):
        def bundled(data):
            data["sheetstage_licence"]["assets_bundled"] = True
        rep = report_of(bundle(bundled))
        self.assertIn("sheetstage-licence", rep["by_code"])

        def wrong_code(data):
            data["sheetstage_licence"]["code"] = "GPL"
        rep = report_of(bundle(wrong_code))
        self.assertIn("sheetstage-licence", rep["by_code"])

        def account(data):
            data["account"] = "someone"
            data["remote_asset"] = "https://example.invalid"
        rep = report_of(bundle(account))
        self.assertIn("sheetstage-local", rep["by_code"])

    def test_outputs_and_rendered_block(self):
        data = bundle()
        data["outputs"]["scene"]["hash"] = "0" * 64
        rep = report_of(data)
        self.assertIn("sheetstage-ship", rep["by_code"])

        data = bundle()
        data["rendered"]["frames"] = 99
        rep = report_of(data)
        self.assertIn("sheetstage-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["sheetstage_verified"])

    def test_accepted_waiver(self):
        data = bundle(loose_clips)
        data["accepted"] = [{
            "code": "sheetstage-loose-clips",
            "reason": "loose clips floor accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "sheetstage-loose-clips"}]
        rep = report_of(data)
        self.assertIn("sheetstage-accept-no-reason",
                      rep["by_code"])
        data["accepted"] = [{
            "code": "sheetstage-nope", "reason": "x"}]
        rep = report_of(data)
        self.assertIn("sheetstage-accept-unknown-code",
                      rep["by_code"])

    def test_coverage_ten(self):
        cov = sheetstage.sheetstage_coverage()
        self.assertEqual(cov["total"], 10)
        self.assertEqual(cov["enforced"], 10)
        self.assertEqual(cov["guarantees"], [
            "slice", "metadata", "timing", "composite",
            "measure", "limits", "deterministic", "licence",
            "local", "ship"])

    def test_text_and_check(self):
        plan = sheetstage.sheetstage_plan(bundle())
        check = sheetstage.sheetstage_check(plan)
        self.assertTrue(check["ok"])
        text = sheetstage.sheetstage_text(plan)
        self.assertIn("sheetstage_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            sheetstage.sheetstage_check({})
        self.assertEqual(str(ctx.exception),
                         "not a sheetstage_plan dict")

    def test_handler_measure_and_declared(self):
        handler = sheetstage.HANDLERS["film.sheetstage"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["sheetstage_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["sheetstage_ready"])

    def test_handler_rejects(self):
        handler = sheetstage.HANDLERS["film.sheetstage"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class SheetstageRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.sheetstage", sheetstage.HANDLERS)
        self.assertIn("film.sheetstage", sheetstage.INFO)
        self.assertEqual(sheetstage.CAPABILITY,
                         "film.sheetstage")
        from white_rose import core
        self.assertEqual(len(core.HANDLERS), 394)
        self.assertIn("film.sheetstage", core.HANDLERS)

    def test_factory_binding(self):
        self.assertEqual(sheetstage.sheetstage_check.__name__,
                         "sheetstage_check")
        self.assertEqual(
            sheetstage.sheetstage_check.__module__,
            "white_rose.sheetstage")
        self.assertIn("sheetstage_plan",
                      sheetstage.sheetstage_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/sheetstage_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 394)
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
            report_sha(demo["sheetstage_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["sheetstage_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["sheetstage_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
