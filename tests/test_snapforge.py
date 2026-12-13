"""اختبارات بوابة film.snapforge (التقاط العيّنات
الخشنة إلى شبكة حقيقية).

مقطع إثبات القلم الحي نفسه
(snapforge-lantern-demo: شبكة 12x10 و3 إطارات
و165 عيّنة و3 منظّفة وورقة 288x80)؛ حقائق
الإثبات معاد إنتاجها بالهاش: التجميع والبيان
وتصدير JSON بصيغة حزمة القلم وCSV وورقة PNG
وصفحة الاختيار كلها مطابقة لملفات القلم
المنشورة (بصمة utf8 كبصمة القلم، فلا تهرّب
شرطة صفحة الاختيار). السيئة رخصة MIT ومصيّر
سحابي، والتحذيرية خاصة بالوردة (سقف التقاط
رخو؛ القلم لا تحذير عنده) وموثّقتان.
blob 1d1a8de4.
"""
import copy
import hashlib
import json
import unittest

from white_rose import snapforge

GOOD_SHA = "29ab6b4da347775620e1136694f746d6bb95326a81bca2989f96de6df0a73a5d"
BAD_SHA = "6242acb795a769c05155289aec651febe97685b57c35f5eef00e37e6e941b005"
WARN_SHA = "30b14009a56cbb43373e7d06681e9bda997a53bf173c2314e5bf8bc08db14477"
COMPILE_SHA = "0cdcb1b58adb8bcff9af695b2cbdc46984f61e75a291c22ffda8ad50511cdfbc"
MANIFEST_SHA = "d8fb8a7d"
EXPORT_JSON_SHA = "4a36548d"
EXPORT_CSV_SHA = "0ba2cdc6"
PICK_SHA = "ebd4cee4"
PNG_SHA = "45990f9a0fda5459dd76e745c9c3f915e4f7e96d67a50436d4847013042c5f90"


def bundle(mutate=None):
    data = copy.deepcopy(snapforge.snapforge_demo_bundle())
    if mutate is not None:
        mutate(data)
    try:
        data["measures"] = snapforge.snapforge_measure(data)
        data["outputs"] = snapforge.snapforge_outputs(data)
    except (ValueError, TypeError, KeyError):
        pass
    compiled = snapforge._snapforge_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def loose_snap(data):
    data["ceilings"]["max_snap"] = 0.4


def report_of(data):
    return snapforge.snapforge_report(
        snapforge.snapforge_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class SnapforgeCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["grid"], [12, 10])
        self.assertEqual(out["frames"], 3)
        self.assertEqual(out["samples"], 165)
        self.assertEqual(out["cleaned"], 3)
        self.assertEqual(out["outside_changes"], 0)
        self.assertEqual(out["chosen"], "lantern-b")

    def test_snap_and_lock_recover_grid(self):
        data = bundle()
        frames, st = snapforge.snapforge_frames(data)
        self.assertLessEqual(st["max_snap"], 0.25)
        self.assertLessEqual(st["max_palette_dist"], 16.0)
        self.assertEqual(frames[0][0], ".....KK.....")
        self.assertEqual(st["cleaned"], 3)
        self.assertEqual(st["duplicates"], 0)

    def test_measure_proof(self):
        m = snapforge.snapforge_measure(bundle())
        self.assertEqual(m["max_snap"], 0.198)
        self.assertEqual(m["max_palette_dist"], 8.77)
        self.assertEqual(m["off_palette"], 165)
        self.assertEqual(m["min_mask_change"], 4)
        self.assertEqual(m["max_mask_change"], 5)
        self.assertEqual(m["candidates"], 3)
        self.assertEqual(
            (m["render_w"], m["render_h"]), (288, 80))

    def test_exports_proof(self):
        data = bundle()
        pen = copy.deepcopy(data)
        for key in ("board", "licence", "rendered",
                    "status", "accepted"):
            pen.pop(key)
        pen["licence"] = pen.pop("snapforge_licence")
        pairs = (
            (snapforge.snapforge_manifest_text(data),
             MANIFEST_SHA),
            (snapforge.snapforge_export_json_text(data),
             EXPORT_JSON_SHA),
            (snapforge.snapforge_export_json_text(pen),
             EXPORT_JSON_SHA),
            (snapforge.snapforge_export_csv_text(data),
             EXPORT_CSV_SHA),
            (snapforge.snapforge_pick_html(data),
             PICK_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("frames,3",
                      snapforge.snapforge_export_csv_text(data))
        self.assertIn(
            "grid 12x10 frames 3 samples 165 cleaned 3 "
            "outside 0 chosen lantern-b",
            snapforge.snapforge_manifest_text(data))
        self.assertIn(
            'data-candidate="lantern-b" '
            'aria-pressed="true"',
            snapforge.snapforge_pick_html(data))

    def test_png_proof(self):
        data = bundle()
        png = snapforge.snapforge_png_bytes(data)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertEqual(
            png, snapforge.snapforge_png_bytes(
                copy.deepcopy(data)))
        from PIL import Image
        import io
        img = Image.open(io.BytesIO(png))
        self.assertEqual(img.size, (288, 80))

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            snapforge.snapforge_compile("", {})
        with self.assertRaises(ValueError):
            snapforge.snapforge_frames({})


class SnapforgeGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["snapforge_ready"])

        def cloud(data):
            data["renderer"] = "cloud-snapforge"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(loose_snap))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("snapforge-loose-snap",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_snap_duplicate_and_off_grid_block(self):
        def duplicate(data):
            data["frames_samples"][0].append(
                list(data["frames_samples"][0][0]))
        rep = report_of(bundle(duplicate))
        self.assertIn("snapforge-snap", rep["by_code"])
        self.assertFalse(rep["ok"])

        data = bundle()
        data["frames_samples"][0].append(
            [999.0, 5.0, [255, 214, 96]])
        rep = report_of(data)
        self.assertIn("snapforge-snap", rep["by_code"])
        self.assertIn("outside the",
                      rep["findings"][-1]["message"])

        def tight(data):
            data["ceilings"]["max_snap"] = 0.05
        rep = report_of(bundle(tight))
        self.assertIn("snapforge-snap", rep["by_code"])

    def test_lock_and_cleanup_block(self):
        def tight_lock(data):
            data["ceilings"]["max_palette_dist"] = 2.0
        rep = report_of(bundle(tight_lock))
        self.assertIn("snapforge-lock", rep["by_code"])

        def no_clean(data):
            data["ceilings"]["max_cleaned"] = 0
        rep = report_of(bundle(no_clean))
        self.assertIn("snapforge-cleanup", rep["by_code"])

    def test_mask_leak_and_stall_block(self):
        def leak(data):
            for s in data["frames_samples"][1]:
                if abs(s[0] - 45) < 5 and abs(s[1] - 15) < 5:
                    s[2] = [52, 96, 140]
        rep = report_of(bundle(leak))
        self.assertIn("snapforge-mask", rep["by_code"])
        self.assertFalse(rep["ok"])

        def stall(data):
            data["ceilings"]["min_mask_change"] = 99
        rep = report_of(bundle(stall))
        self.assertIn("snapforge-mask", rep["by_code"])

    def test_pick_block(self):
        def unchosen(data):
            data["chosen"] = "lantern-z"
        rep = report_of(bundle(unchosen))
        self.assertIn("snapforge-pick", rep["by_code"])

        def lonely(data):
            data["candidates"] = data["candidates"][:1]
            data["chosen"] = "lantern-a"
        rep = report_of(bundle(lonely))
        self.assertIn("snapforge-pick", rep["by_code"])

    def test_measures_and_outputs_block(self):
        data = bundle()
        data["measures"]["samples"] = 164
        rep = report_of(data)
        self.assertIn("snapforge-snap", rep["by_code"])

        data = bundle()
        data["outputs"]["pick"]["hash"] = "0" * 64
        rep = report_of(data)
        self.assertIn("snapforge-ship", rep["by_code"])

    def test_licence_local_block(self):
        def bundled(data):
            data["snapforge_licence"]["assets_bundled"] = True
        rep = report_of(bundle(bundled))
        self.assertIn("snapforge-licence", rep["by_code"])

        def account(data):
            data["account"] = "someone"
            data["remote_asset"] = "https://example.invalid"
        rep = report_of(bundle(account))
        self.assertIn("snapforge-local", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["frames"] = 99
        rep = report_of(data)
        self.assertIn("snapforge-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["snapforge_verified"])

    def test_accepted_waiver(self):
        data = bundle(loose_snap)
        data["accepted"] = [{
            "code": "snapforge-loose-snap",
            "reason": "loose snap accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "snapforge-loose-snap"}]
        rep = report_of(data)
        self.assertIn("snapforge-accept-no-reason",
                      rep["by_code"])

    def test_coverage_eight(self):
        cov = snapforge.snapforge_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"], [
            "snap", "lock", "cleanup", "mask", "pick",
            "licence", "local", "ship"])

    def test_text_and_check(self):
        plan = snapforge.snapforge_plan(bundle())
        check = snapforge.snapforge_check(plan)
        self.assertTrue(check["ok"])
        text = snapforge.snapforge_text(plan)
        self.assertIn("snapforge_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            snapforge.snapforge_check({})
        self.assertEqual(str(ctx.exception),
                         "not a snapforge_plan dict")

    def test_handler_measure_and_declared(self):
        handler = snapforge.HANDLERS["film.snapforge"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["snapforge_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["snapforge_ready"])

    def test_handler_rejects(self):
        handler = snapforge.HANDLERS["film.snapforge"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class SnapforgeRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.snapforge", snapforge.HANDLERS)
        self.assertIn("film.snapforge", snapforge.INFO)
        self.assertEqual(snapforge.CAPABILITY,
                         "film.snapforge")
        from white_rose import core
        self.assertEqual(len(core.HANDLERS), 412)
        self.assertIn("film.snapforge", core.HANDLERS)

    def test_factory_binding(self):
        self.assertEqual(snapforge.snapforge_check.__name__,
                         "snapforge_check")
        self.assertEqual(snapforge.snapforge_check.__module__,
                         "white_rose.snapforge")
        self.assertIn("snapforge_plan",
                      snapforge.snapforge_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/snapforge_demo.json",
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
            report_sha(demo["snapforge_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["snapforge_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["snapforge_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
