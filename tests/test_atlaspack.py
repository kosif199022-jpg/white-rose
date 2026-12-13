"""اختبارات بوابة film.atlaspack (وصفة قابلة
للتحرير إلى حزمة تصدير موثّقة).

مقطع إثبات القلم الحي نفسه
(atlaspack-harbour-lantern-demo: 6 إطارات و5
فريدة واسم مستعار واحد وورقة 144x104 وإعادة
بناء 6/6 وAPNG 6/6)؛ حقائق الإثبات معاد
إنتاجها بالهاش: التجميع والبيان وتصدير JSON
بصيغة حزمة القلم وCSV والمشروع والأطلس وورقة
PNG وAPNG الحركتين كلها مطابقة لملفات القلم
المنشورة. السيئة رخصة MIT ومصيّر سحابي،
والتحذيرية خاصة بالوردة (سقف هدر رخو؛ القلم
لا تحذير عنده) وموثّقتان.
"""
import copy
import hashlib
import json
import unittest
from unittest import mock

from white_rose import atlaspack

GOOD_SHA = "5a1ae67f84631805ba281723694322f08b349b2f0f883775c625f600121b6484"
BAD_SHA = "14a214f9017b6c713442ce09973d93fcf96a1cfad38d20bf5180b04165204f0c"
WARN_SHA = "88a8782411345a94c7f88418106a3549d0b5ef6921ce1997c86a028d4bb3db3c"
COMPILE_SHA = "c5f7e078ab75e679401e1b470371fa3d1f06e5b50743c6383f83a8a181027f4a"
MANIFEST_SHA = "f3bf4fa6"
EXPORT_JSON_SHA = "478ac240"
EXPORT_CSV_SHA = "a0fcf5dc"
PROJECT_SHA = "bd395979"
ATLAS_SHA = "9e5a4bbf"
PNG_SHA = "37b33fe2d3d2f6c5452d734fe2532cabbc4179dc43e1cc1c93fb5f450132df0c"
APNG_IDLE_SHA = "b337fe6d"
APNG_FLARE_SHA = "f1efa3f3"


def bundle(mutate=None):
    data = copy.deepcopy(atlaspack.atlaspack_demo_bundle())
    if mutate is not None:
        mutate(data)
    try:
        data["measures"] = atlaspack.atlaspack_measure(data)
        data["outputs"] = atlaspack.atlaspack_outputs(data)
    except (ValueError, TypeError, KeyError):
        pass
    compiled = atlaspack._atlaspack_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def loose_waste(data):
    data["ceilings"]["max_waste_ratio"] = 0.60


def report_of(data):
    return atlaspack.atlaspack_report(
        atlaspack.atlaspack_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class AtlaspackCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["frames"], 6)
        self.assertEqual(out["unique"], 5)
        self.assertEqual(out["aliases"], 1)
        self.assertEqual(
            (out["sheet_w"], out["sheet_h"]), (144, 104))

    def test_trim_alias_and_atlas_entry(self):
        data = bundle()
        atlas = atlaspack.atlaspack_atlas(data)
        # idle2 repeats idle0: same rect, own duration
        self.assertEqual(atlas["frames"]["idle2"]["frame"],
                         atlas["frames"]["idle0"]["frame"])
        self.assertEqual(
            atlas["frames"]["idle2"]["duration_ms"], 320)
        entry = atlas["frames"]["idle0"]
        self.assertTrue(entry["trimmed"])
        self.assertEqual(entry["sourceSize"],
                         {"w": 64, "h": 64})
        self.assertLess(entry["frame"]["w"], 64)
        self.assertEqual(entry["pivot"],
                         {"x": 0.5, "y": 0.875})
        self.assertEqual(atlas["meta"]["size"],
                         {"w": data["measures"]["sheet_w"],
                          "h": data["measures"]["sheet_h"]})
        self.assertEqual(
            atlas["animations"]["flare"]["loop"], 2)

    def test_measure_proof(self):
        m = atlaspack.atlaspack_measure(bundle())
        self.assertEqual(m["animations"], 2)
        self.assertEqual(m["roundtrip_exact"], 6)
        self.assertEqual(m["apng_exact"], 6)
        self.assertEqual(m["apng_frames"], 6)
        self.assertEqual(m["waste_ratio"], 0.326923)
        self.assertEqual(m["total_duration_ms"], 1040)
        self.assertEqual(m["colours_used"], 4)
        self.assertEqual(
            (m["scale"], m["columns"], m["padding"]),
            (4, 3, 1))

    def test_exports_proof(self):
        data = bundle()
        pen = copy.deepcopy(data)
        for key in ("board", "licence", "rendered",
                    "status", "accepted"):
            pen.pop(key)
        pen["licence"] = pen.pop("atlaspack_licence")
        pairs = (
            (atlaspack.atlaspack_manifest_text(data),
             MANIFEST_SHA),
            (atlaspack.atlaspack_export_json_text(pen),
             EXPORT_JSON_SHA),
            (atlaspack.atlaspack_export_json_text(data),
             EXPORT_JSON_SHA),
            (atlaspack.atlaspack_export_csv_text(data),
             EXPORT_CSV_SHA),
            (atlaspack.atlaspack_project_text(data),
             PROJECT_SHA),
            (atlaspack.atlaspack_atlas_text(data),
             ATLAS_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("frames,6",
                      atlaspack.atlaspack_export_csv_text(data))
        self.assertIn("frames 6 unique 5 aliases 1",
                      atlaspack.atlaspack_manifest_text(data))
        self.assertIn("apng_flare",
                      atlaspack.atlaspack_outputs(data))

    def test_png_proof(self):
        data = bundle()
        png = atlaspack.atlaspack_png_bytes(data)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertEqual(
            png, atlaspack.atlaspack_png_bytes(
                copy.deepcopy(data)))
        self.assertEqual(atlaspack.atlaspack_roundtrip(data), 6)
        from PIL import Image
        import io
        img = Image.open(io.BytesIO(png))
        self.assertEqual(img.size, (144, 104))

    def test_apng_decodes_with_timing(self):
        data = bundle()
        idle = atlaspack.atlaspack_apng_bytes(data, "idle")
        flare = atlaspack.atlaspack_apng_bytes(data, "flare")
        self.assertTrue(hashlib.sha256(idle).hexdigest()
                        .startswith(APNG_IDLE_SHA))
        self.assertTrue(hashlib.sha256(flare).hexdigest()
                        .startswith(APNG_FLARE_SHA))
        parsed = atlaspack.atlaspack_apng_parse(idle)
        self.assertEqual(parsed["plays"], 0)
        self.assertEqual(parsed["delays_ms"],
                         [160, 160, 320])
        self.assertEqual(len(parsed["frames"]), 3)
        frames, _order = atlaspack.atlaspack_frames(data)
        self.assertEqual(
            parsed["frames"][0],
            tuple(tuple(r) for r in frames["idle0"]))
        parsed = atlaspack.atlaspack_apng_parse(flare)
        self.assertEqual(parsed["plays"], 2)
        self.assertEqual(parsed["delays_ms"], [80, 80, 240])
        bad = bytearray(idle)
        bad[-20] ^= 0xFF
        with self.assertRaises(ValueError):
            atlaspack.atlaspack_apng_parse(bytes(bad))

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            atlaspack.atlaspack_compile("", {})
        with self.assertRaises(ValueError):
            atlaspack.atlaspack_frames({})
        with self.assertRaises(ValueError):
            atlaspack.atlaspack_apng_bytes(bundle(), "nope")


class AtlaspackGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["atlaspack_ready"])

        def cloud(data):
            data["renderer"] = "cloud-atlaspack"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(loose_waste))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("atlaspack-loose-waste",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_recipe_and_trim_block(self):
        data = bundle()
        data["frames"][0]["ops"][0]["stamp"] = "nope"
        rep = report_of(data)
        self.assertIn("atlaspack-recipe", rep["by_code"])
        self.assertIn("unknown symbol",
                      rep["findings"][0]["message"])
        self.assertFalse(rep["ok"])

        data = bundle()
        data["animations"]["idle"]["frames"][0] = "ghost"
        rep = report_of(data)
        self.assertIn("atlaspack-recipe", rep["by_code"])
        self.assertIn("unknown frame",
                      rep["findings"][0]["message"])

        data = bundle()
        data["frames"][0]["ops"] = []
        rep = report_of(data)
        self.assertIn("atlaspack-trim", rep["by_code"])
        self.assertIn("all transparent",
                      rep["findings"][0]["message"])

    def test_pack_atlas_apng_block(self):
        def tight(data):
            data["ceilings"]["max_waste_ratio"] = 0.10
        rep = report_of(bundle(tight))
        self.assertIn("atlaspack-pack", rep["by_code"])
        self.assertFalse(rep["ok"])

        data = bundle()
        data["measures"]["roundtrip_exact"] = 5
        rep = report_of(data)
        self.assertIn("atlaspack-atlas", rep["by_code"])

        data = bundle()
        data["measures"]["apng_exact"] = 5
        rep = report_of(data)
        self.assertIn("atlaspack-apng", rep["by_code"])

    def test_deterministic_blocks(self):
        real = atlaspack.atlaspack_png_bytes
        calls = []

        def flaky(data):
            calls.append(1)
            return real(data) + bytes([len(calls) % 2])

        with mock.patch.object(
                atlaspack, "atlaspack_png_bytes", flaky):
            rep = report_of(bundle())
        self.assertIn("atlaspack-deterministic",
                      rep["by_code"])

    def test_measures_and_outputs_block(self):
        data = bundle()
        data["measures"]["unique"] = 4
        rep = report_of(data)
        self.assertIn("atlaspack-recipe", rep["by_code"])

        data = bundle()
        data["outputs"]["sheet"]["hash"] = "0" * 64
        rep = report_of(data)
        self.assertIn("atlaspack-ship", rep["by_code"])

        data = bundle()
        data["outputs"]["apng_idle"]["file"] = "x.apng"
        rep = report_of(data)
        self.assertIn("atlaspack-ship", rep["by_code"])

    def test_licence_local_block(self):
        def bundled(data):
            data["atlaspack_licence"]["assets_bundled"] = True
        rep = report_of(bundle(bundled))
        self.assertIn("atlaspack-licence", rep["by_code"])

        def wrong_code(data):
            data["atlaspack_licence"]["code"] = "GPL"
        rep = report_of(bundle(wrong_code))
        self.assertIn("atlaspack-licence", rep["by_code"])

        def account(data):
            data["account"] = "someone"
            data["remote_asset"] = "https://example.invalid"
        rep = report_of(bundle(account))
        self.assertIn("atlaspack-local", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["frames"] = 99
        rep = report_of(data)
        self.assertIn("atlaspack-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["atlaspack_verified"])

    def test_accepted_waiver(self):
        data = bundle(loose_waste)
        data["accepted"] = [{
            "code": "atlaspack-loose-waste",
            "reason": "loose waste accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "atlaspack-loose-waste"}]
        rep = report_of(data)
        self.assertIn("atlaspack-accept-no-reason",
                      rep["by_code"])
        data["accepted"] = [{
            "code": "atlaspack-nope", "reason": "x"}]
        rep = report_of(data)
        self.assertIn("atlaspack-accept-unknown-code",
                      rep["by_code"])

    def test_coverage_nine(self):
        cov = atlaspack.atlaspack_coverage()
        self.assertEqual(cov["total"], 9)
        self.assertEqual(cov["enforced"], 9)
        self.assertEqual(cov["guarantees"], [
            "recipe", "trim", "pack", "atlas", "apng",
            "deterministic", "licence", "local", "ship"])

    def test_text_and_check(self):
        plan = atlaspack.atlaspack_plan(bundle())
        check = atlaspack.atlaspack_check(plan)
        self.assertTrue(check["ok"])
        text = atlaspack.atlaspack_text(plan)
        self.assertIn("atlaspack_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            atlaspack.atlaspack_check({})
        self.assertEqual(str(ctx.exception),
                         "not an atlaspack_plan dict")

    def test_handler_measure_and_declared(self):
        handler = atlaspack.HANDLERS["film.atlaspack"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["atlaspack_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["atlaspack_ready"])

    def test_handler_rejects(self):
        handler = atlaspack.HANDLERS["film.atlaspack"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class AtlaspackRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.atlaspack", atlaspack.HANDLERS)
        self.assertIn("film.atlaspack", atlaspack.INFO)
        self.assertEqual(atlaspack.CAPABILITY,
                         "film.atlaspack")
        from white_rose import core
        self.assertEqual(len(core.HANDLERS), 408)
        self.assertIn("film.atlaspack", core.HANDLERS)

    def test_factory_binding(self):
        self.assertEqual(atlaspack.atlaspack_check.__name__,
                         "atlaspack_check")
        self.assertEqual(atlaspack.atlaspack_check.__module__,
                         "white_rose.atlaspack")
        self.assertIn("atlaspack_plan",
                      atlaspack.atlaspack_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/atlaspack_demo.json",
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
            report_sha(demo["atlaspack_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["atlaspack_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["atlaspack_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
