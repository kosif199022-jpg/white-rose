"""اختبارات بوابة film.patchsmith (تحريك بكسل
برقَع إحداثية).

مقطع إثبات القلم الحي نفسه
(patchsmith-sailboat-demo: إطار 14x11 و7 إطارات
و26 رقعة واضطراب أقصى 5 ووميض 7 وورقة 588x66)؛
حقائق الإثبات معاد إنتاجها بالهاش: التجميع
والإيصال والبيان وتصدير JSON بصيغة حزمة القلم
وCSV وورقة PNG كلها مطابقة لملفات القلم
المنشورة. السيئة رخصة MIT ومصيّر سحابي،
والتحذيرية خاصة بالوردة (سقف اضطراب رخو؛ القلم
لا تحذير عنده) وموثّقتان.
"""
import copy
import hashlib
import json
import unittest

from white_rose import patchsmith

GOOD_SHA = "5f4333a7260fcc262c3e5183d7370127c56bc25682980560ab01057895bc6122"
BAD_SHA = "22372ca07d5f9f9154edd6a29f7c2cfebf7c44cdb2564c781ed399d56f8a08e0"
WARN_SHA = "7b39cf0bdc4de061c1b17d50d167f6e7f4e471f702609abd2b85aab7d2a2b779"
COMPILE_SHA = "8143494b9e88e98f283ce700d7104c9c270d22760e40695ef50f8be326c4f6d9"
RECEIPT_SHA = "c8d8e9b38e398434b1ee6f07326c9274a09f7fa03b25f1c928f1fedbf81b9c2c"
MANIFEST_SHA = "9c60343a"
EXPORT_JSON_SHA = "021c650c"
EXPORT_CSV_SHA = "f51f245e"
PNG_SHA = "17b1b72cdf529c9da0478769aa223b2fe6765784ce1f4b3443b4159d3eed986a"


def bundle(mutate=None):
    data = copy.deepcopy(patchsmith.patchsmith_demo_bundle())
    if mutate is not None:
        mutate(data)
    try:
        data["measures"] = patchsmith.patchsmith_measure(data)
        data["pass_receipt"] = \
            patchsmith.patchsmith_receipt(data)
        data["outputs"] = patchsmith.patchsmith_outputs(data)
    except (ValueError, TypeError, KeyError):
        pass
    compiled = patchsmith._patchsmith_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def loose_churn(data):
    data["ceilings"]["max_churn"] = 100


def report_of(data):
    return patchsmith.patchsmith_report(
        patchsmith.patchsmith_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class PatchsmithCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["receipt"], RECEIPT_SHA)
        self.assertEqual(out["frame"], [14, 11])
        self.assertEqual(out["frames"], 7)
        self.assertEqual(out["patches"], 26)
        self.assertEqual(out["max_churn"], 5)
        self.assertEqual(out["aba_pixels"], 7)

    def test_frames_derived_by_patches(self):
        data = bundle()
        frames = patchsmith.patchsmith_frames(data)
        self.assertEqual(frames[0], data["base"])
        cols = [f[9].index("Y") for f in frames[1:]]
        self.assertEqual(cols, sorted(cols))

    def test_measure_proof(self):
        m = patchsmith.patchsmith_measure(bundle())
        self.assertEqual(m["noop_patches"], 0)
        self.assertEqual(m["dup_patches"], 0)
        self.assertEqual(m["min_churn"], 2)
        self.assertEqual(m["anchor_moves"], 0)
        self.assertEqual(m["silhouette_drift"], 2)
        self.assertEqual(
            (m["render_w"], m["render_h"]), (588, 66))

    def test_exports_proof(self):
        data = bundle()
        pairs = (
            (patchsmith.patchsmith_manifest_text(data),
             MANIFEST_SHA),
            (patchsmith.patchsmith_export_json_text(data),
             EXPORT_JSON_SHA),
            (patchsmith.patchsmith_export_csv_text(data),
             EXPORT_CSV_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("frames,7",
                      patchsmith.patchsmith_export_csv_text(data))
        self.assertIn("frames 7 patches 26",
                      patchsmith.patchsmith_manifest_text(data))
        pen = json.loads(
            patchsmith.patchsmith_export_json_text(data))
        self.assertEqual(pen["licence"]["code"], "MIT")
        self.assertNotIn("board", pen)
        self.assertNotIn("patchsmith_licence", pen)

    def test_png_proof(self):
        data = bundle()
        png = patchsmith.patchsmith_png_bytes(data)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertEqual(
            png, patchsmith.patchsmith_png_bytes(
                copy.deepcopy(data)))
        from PIL import Image
        import io
        img = Image.open(io.BytesIO(png))
        self.assertEqual(img.size, (588, 66))

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            patchsmith.patchsmith_compile("", {})
        with self.assertRaises(ValueError):
            patchsmith.patchsmith_frames({})


class PatchsmithGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["patchsmith_ready"])

        def cloud(data):
            data["renderer"] = "cloud-patchsmith"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(loose_churn))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("patchsmith-loose-churn",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_patch_noop_dup_and_bounds_block(self):
        def noop_dup(data):
            data["patches"][0].append([7, 0, "K"])
            data["patches"][1].append([2, 9, "Y"])
        rep = report_of(bundle(noop_dup))
        self.assertIn("patchsmith-patch", rep["by_code"])
        self.assertFalse(rep["ok"])

        for patch in ([99, 0, "R"], [0, 0, "Z"]):
            data = bundle()
            data["patches"][0].append(patch)
            rep = report_of(data)
            self.assertIn("patchsmith-patch", rep["by_code"])
            self.assertIn("patches do not apply",
                          rep["findings"][0]["message"]
                          if rep["findings"][0]["code"]
                          == "patchsmith-patch" else
                          " ".join(f["message"]
                                   for f in rep["findings"]))

    def test_churn_ceiling_and_stall_block(self):
        def tight(data):
            data["ceilings"]["max_churn"] = 2
        rep = report_of(bundle(tight))
        self.assertIn("patchsmith-churn", rep["by_code"])

        def stall(data):
            data["patches"][2] = []
        rep = report_of(bundle(stall))
        self.assertIn("patchsmith-churn", rep["by_code"])
        self.assertIn("animation stalls",
                      " ".join(f["message"]
                               for f in rep["findings"]))

    def test_flicker_anchor_and_drift_block(self):
        def flicker(data):
            data["ceilings"]["max_aba"] = 0
        rep = report_of(bundle(flicker))
        self.assertIn("patchsmith-flicker", rep["by_code"])

        def anchor(data):
            data["patches"][0].append([7, 0, "R"])
        rep = report_of(bundle(anchor))
        self.assertIn("patchsmith-anchor", rep["by_code"])

        def drift(data):
            data["ceilings"]["max_drift"] = 1
        rep = report_of(bundle(drift))
        self.assertIn("patchsmith-anchor", rep["by_code"])

        def no_anchors(data):
            data["anchors"] = []
        rep = report_of(bundle(no_anchors))
        self.assertIn("patchsmith-anchor", rep["by_code"])

    def test_receipt_invalidation_blocks(self):
        data = bundle()
        self.assertEqual(data["pass_receipt"],
                         patchsmith.patchsmith_receipt(data))
        data["patches"][0][0][2] = "Y"
        rep = report_of(data)
        self.assertIn("patchsmith-receipt", rep["by_code"])
        self.assertFalse(rep["ok"])

    def test_measures_and_outputs_block(self):
        data = bundle()
        data["measures"]["frames"] = 99
        rep = report_of(data)
        self.assertIn("patchsmith-churn", rep["by_code"])

        data = bundle()
        data["outputs"]["sheet"]["hash"] = "0" * 64
        rep = report_of(data)
        self.assertIn("patchsmith-ship", rep["by_code"])

    def test_licence_local_and_scale_block(self):
        def bundled(data):
            data["patchsmith_licence"]["assets_bundled"] = True
        rep = report_of(bundle(bundled))
        self.assertIn("patchsmith-licence", rep["by_code"])

        def account(data):
            data["account"] = "someone"
            data["remote_asset"] = "https://example.invalid"
        rep = report_of(bundle(account))
        self.assertIn("patchsmith-local", rep["by_code"])

        def scale(data):
            data["scale"] = 0
        rep = report_of(bundle(scale))
        self.assertIn("patchsmith-base", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["frames"] = 99
        rep = report_of(data)
        self.assertIn("patchsmith-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["patchsmith_verified"])

    def test_accepted_waiver(self):
        data = bundle(loose_churn)
        data["accepted"] = [{
            "code": "patchsmith-loose-churn",
            "reason": "loose churn accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "patchsmith-loose-churn"}]
        rep = report_of(data)
        self.assertIn("patchsmith-accept-no-reason",
                      rep["by_code"])

    def test_coverage_nine(self):
        cov = patchsmith.patchsmith_coverage()
        self.assertEqual(cov["total"], 9)
        self.assertEqual(cov["enforced"], 9)
        self.assertEqual(cov["guarantees"], [
            "base", "patch", "churn", "flicker", "anchor",
            "receipt", "licence", "local", "ship"])

    def test_text_and_check(self):
        plan = patchsmith.patchsmith_plan(bundle())
        check = patchsmith.patchsmith_check(plan)
        self.assertTrue(check["ok"])
        text = patchsmith.patchsmith_text(plan)
        self.assertIn("patchsmith_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            patchsmith.patchsmith_check({})
        self.assertEqual(str(ctx.exception),
                         "not a patchsmith_plan dict")

    def test_handler_measure_and_declared(self):
        handler = patchsmith.HANDLERS["film.patchsmith"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["patchsmith_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["patchsmith_ready"])

    def test_handler_rejects(self):
        handler = patchsmith.HANDLERS["film.patchsmith"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class PatchsmithRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.patchsmith", patchsmith.HANDLERS)
        self.assertIn("film.patchsmith", patchsmith.INFO)
        self.assertEqual(patchsmith.CAPABILITY,
                         "film.patchsmith")
        from white_rose import core
        self.assertEqual(len(core.HANDLERS), 407)
        self.assertIn("film.patchsmith", core.HANDLERS)

    def test_factory_binding(self):
        self.assertEqual(patchsmith.patchsmith_check.__name__,
                         "patchsmith_check")
        self.assertEqual(
            patchsmith.patchsmith_check.__module__,
            "white_rose.patchsmith")
        self.assertIn("patchsmith_plan",
                      patchsmith.patchsmith_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/patchsmith_demo.json",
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
            report_sha(demo["patchsmith_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["patchsmith_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["patchsmith_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
