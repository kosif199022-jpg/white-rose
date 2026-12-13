"""اختبارات بوابة film.pixforge (سبرايتات من
وصفات قابلة لإعادة الإنتاج).

مقطع إثبات القلم الحي نفسه
(pixforge-lantern-demo: سبرايت 12x12 بمقياس 8
فيصيّر 96x96 و7 ألوان مستعملة وصفر معزولة و8
إطارات وميض بأدنى فرق 8 ودرزا بلاط صفر و5
أوامر)؛ حقائق الإثبات معاد إنتاجها بالهاش:
التجميع وبصمة الوصفة والبيان وتصدير JSON بصيغة
حزمة القلم وCSV وسبرايت PNG وورقة مؤثرات PNG
كلها مطابقة لملفات القلم المنشورة. السيئة رخصة
MIT ومصيّر سحابي، والتحذيرية خاصة بالوردة (سقف
ألوان رخو؛ القلم لا تحذير عنده) وموثّقتان.
"""
import copy
import hashlib
import json
import unittest
from unittest import mock

from white_rose import pixforge

GOOD_SHA = "dbb93daad6c2b268c6c36cc96863c1dcfb296b323bf55f210c46510146a0519d"
BAD_SHA = "2a9cf76ee296970917a066d5eb2e7fd5b794bf17afb3703fd94ffb5c94ad1a04"
WARN_SHA = "bb4342508eca2d21779935fdf366dc06fef15931e23c1e00d2b10a547cc51c08"
COMPILE_SHA = "21abb7af3aeef992a100b523c4b7e8e025797b5c7c1edcc5675bd8688663e8e3"
RECIPE_SHA = "3bdd08628a08f89416fa02e225299bec8c4789b23bba9bb404c5fd0580781413"
MANIFEST_SHA = "94d92a95"
EXPORT_JSON_SHA = "79466670"
EXPORT_CSV_SHA = "9c92b658"
SPRITE_PNG_SHA = "0e6f49ac26e528b1e5613f7c533a0dd0f5acbb2675fce29868b04a51eafbdf31"
VFX_PNG_SHA = "b007a8be5a7c7fcddaf5a284da8d3322ced2490c42304263a2dce2d8a5996f5d"


def bundle(mutate=None):
    data = copy.deepcopy(pixforge.pixforge_demo_bundle())
    if mutate is not None:
        mutate(data)
    try:
        measured = pixforge.pixforge_measure(data)
        data["measures"] = {
            k: measured[k]
            for k in pixforge.PIXFORGE_MEASURE_KEYS}
        data["outputs"] = pixforge.pixforge_outputs(data)
    except (ValueError, TypeError, KeyError):
        pass
    data["recipe_hash"] = pixforge.pixforge_recipe_hash(data)
    compiled = pixforge._pixforge_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def loose_colours(data):
    data["recipe"]["max_colours"] = 10


def report_of(data):
    return pixforge.pixforge_report(
        pixforge.pixforge_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class PixforgeCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["recipe_hash"], RECIPE_SHA)
        self.assertEqual(out["sprite"], [12, 12])
        self.assertEqual(out["render"], [96, 96])
        self.assertEqual(out["palette_used"], 7)
        self.assertEqual(out["vfx_frames"], 8)

    def test_measure_proof(self):
        m = pixforge.pixforge_measure(bundle())
        self.assertEqual((m["sprite_w"], m["sprite_h"]),
                         (12, 12))
        self.assertEqual(m["scale"], 8)
        self.assertEqual((m["render_w"], m["render_h"]),
                         (96, 96))
        self.assertEqual(m["palette_used"], 7)
        self.assertEqual(m["palette_unused"], 0)
        self.assertEqual(m["isolated"], 0)
        self.assertEqual(m["vfx_frames"], 8)
        self.assertEqual(m["vfx_min_diff"], 8)
        self.assertEqual(m["tile_seam_x"], 0)
        self.assertEqual(m["tile_seam_y"], 0)
        self.assertEqual(m["commands"], 5)

    def test_sprite_pixels_and_nearest_scale(self):
        data = bundle()
        pixels = pixforge.pixforge_sprite_pixels(data)
        self.assertEqual((len(pixels[0]), len(pixels)),
                         (12, 12))
        self.assertEqual(pixels[0][0], (0, 0, 0, 0))
        from PIL import Image
        import io
        img = Image.open(io.BytesIO(
            pixforge.pixforge_png_bytes(data)))
        self.assertEqual(img.size, (96, 96))
        px = img.convert("RGBA").load()
        self.assertEqual(px[40, 40], px[47, 47])

    def test_vfx_frames_move_all_kinds(self):
        data = bundle()
        frames = pixforge.pixforge_vfx_frames(data)
        self.assertEqual(len(frames), 8)
        self.assertEqual((len(frames[0][0]), len(frames[0])),
                         (24, 24))
        for first, second in zip(frames, frames[1:]):
            self.assertNotEqual(first, second)
        for kind in ("ring", "burst"):
            other = copy.deepcopy(data)
            other["vfx"]["kind"] = kind
            made = pixforge.pixforge_vfx_frames(other)
            self.assertNotEqual(made[0], made[1])
            self.assertTrue(pixforge.pixforge_vfx_png_bytes(
                other).startswith(b"\x89PNG"))

    def test_exports_proof(self):
        data = bundle()
        pen = copy.deepcopy(data)
        for key in ("board", "licence", "rendered",
                    "status", "accepted"):
            pen.pop(key)
        pen["licence"] = pen.pop("pixforge_licence")
        pairs = (
            (pixforge.pixforge_manifest_text(data),
             MANIFEST_SHA),
            (pixforge.pixforge_export_json_text(pen),
             EXPORT_JSON_SHA),
            (pixforge.pixforge_export_csv_text(data),
             EXPORT_CSV_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("palette_used,7",
                      pixforge.pixforge_export_csv_text(data))
        self.assertIn(
            "sprite 12x12 render 96x96",
            pixforge.pixforge_manifest_text(data))

    def test_png_proof(self):
        data = bundle()
        for blob, want, size in (
                (pixforge.pixforge_png_bytes(data),
                 SPRITE_PNG_SHA, (96, 96)),
                (pixforge.pixforge_vfx_png_bytes(data),
                 VFX_PNG_SHA, (768, 96))):
            self.assertTrue(blob.startswith(b"\x89PNG"))
            self.assertEqual(
                hashlib.sha256(blob).hexdigest(), want)
            from PIL import Image
            import io
            self.assertEqual(
                Image.open(io.BytesIO(blob)).size, size)
        self.assertEqual(
            pixforge.pixforge_png_bytes(data),
            pixforge.pixforge_png_bytes(copy.deepcopy(data)))
        self.assertEqual(
            pixforge.pixforge_vfx_png_bytes(data),
            pixforge.pixforge_vfx_png_bytes(
                copy.deepcopy(data)))

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            pixforge.pixforge_compile("", {})
        with self.assertRaises(ValueError):
            pixforge.pixforge_measure({})


class PixforgeGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["pixforge_ready"])

        def cloud(data):
            data["renderer"] = "cloud-pixforge"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(loose_colours))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("pixforge-loose-colours",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_recipe_and_inspect_block(self):
        data = bundle()
        data["measures"]["palette_used"] = 6
        rep = report_of(data)
        self.assertIn("pixforge-inspect", rep["by_code"])
        self.assertFalse(rep["ok"])

        def bad_symbol(data):
            data["recipe"]["grid"][0] = \
                "Z" + data["recipe"]["grid"][0][1:]
        with self.assertRaises(ValueError):
            pixforge.pixforge_measure(bundle(bad_symbol))

        def bad_scale(data):
            data["recipe"]["scale"] = 0
        with self.assertRaises(ValueError):
            pixforge.pixforge_measure(bundle(bad_scale))

        def dead_and_cap(data):
            data["recipe"]["palette"]["Z"] = [1, 2, 3, 255]
            data["recipe"]["max_colours"] = 3
        rep = report_of(bundle(dead_and_cap))
        self.assertIn("pixforge-inspect", rep["by_code"])
        messages = " ".join(f["message"]
                            for f in rep["findings"])
        self.assertIn("dead colours", messages)
        self.assertIn("cap 3", messages)

        def stray(data):
            data["recipe"]["grid"][0] = \
                "W" + data["recipe"]["grid"][0][1:]
            data["recipe"]["max_isolated"] = 0
        rep = report_of(bundle(stray))
        self.assertIn("pixforge-inspect", rep["by_code"])
        self.assertIn("isolated pixels", " ".join(
            f["message"] for f in rep["findings"]))

    def test_vfx_tile_commands_block(self):
        data = bundle()
        real = pixforge.pixforge_measure(data)
        frozen = dict(real, vfx_min_diff=0)
        with mock.patch.object(
                pixforge, "pixforge_measure",
                return_value=frozen):
            rep = report_of(data)
        self.assertIn("pixforge-vfx", rep["by_code"])

        def seam(data):
            row = list(data["tile"]["grid"][3])
            row[0] = "c" if row[0] != "c" else "a"
            data["tile"]["grid"][3] = "".join(row)
        rep = report_of(bundle(seam))
        self.assertIn("pixforge-tile", rep["by_code"])
        self.assertIn("seams measure", " ".join(
            f["message"] for f in rep["findings"]))

        def short_commands(data):
            data["commands"] = data["commands"][:-1]
        rep = report_of(bundle(short_commands))
        self.assertIn("pixforge-commands", rep["by_code"])

    def test_deterministic_block(self):
        data = bundle()
        real = pixforge.pixforge_png_bytes(data)
        calls = {"n": 0}

        def flaky(_bundle):
            calls["n"] += 1
            return real if calls["n"] % 2 else real + b"x"
        with mock.patch.object(
                pixforge, "pixforge_png_bytes",
                side_effect=flaky):
            rep = report_of(data)
        self.assertIn("pixforge-deterministic",
                      rep["by_code"])

        data = bundle()
        data["recipe_hash"] = "0" * 64
        rep = report_of(data)
        self.assertIn("pixforge-deterministic",
                      rep["by_code"])

    def test_licence_local_block(self):
        def bundled(data):
            data["pixforge_licence"]["assets_bundled"] = True
        rep = report_of(bundle(bundled))
        self.assertIn("pixforge-licence", rep["by_code"])

        def wrong_code(data):
            data["pixforge_licence"]["code"] = "GPL"
        rep = report_of(bundle(wrong_code))
        self.assertIn("pixforge-licence", rep["by_code"])

        def account(data):
            data["account"] = "someone"
            data["remote_asset"] = "https://example.invalid"
        rep = report_of(bundle(account))
        self.assertIn("pixforge-local", rep["by_code"])

    def test_outputs_and_rendered_block(self):
        data = bundle()
        data["outputs"]["sprite"]["hash"] = "0" * 64
        rep = report_of(data)
        self.assertIn("pixforge-ship", rep["by_code"])

        data = bundle()
        data["rendered"]["palette_used"] = 99
        rep = report_of(data)
        self.assertIn("pixforge-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["pixforge_verified"])

    def test_accepted_waiver(self):
        data = bundle(loose_colours)
        data["accepted"] = [{
            "code": "pixforge-loose-colours",
            "reason": "loose colour cap accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "pixforge-loose-colours"}]
        rep = report_of(data)
        self.assertIn("pixforge-accept-no-reason",
                      rep["by_code"])
        data["accepted"] = [{
            "code": "pixforge-nope", "reason": "x"}]
        rep = report_of(data)
        self.assertIn("pixforge-accept-unknown-code",
                      rep["by_code"])

    def test_coverage_nine(self):
        cov = pixforge.pixforge_coverage()
        self.assertEqual(cov["total"], 9)
        self.assertEqual(cov["enforced"], 9)
        self.assertEqual(cov["guarantees"], [
            "recipe", "vfx", "inspect", "tile",
            "commands", "deterministic", "licence",
            "local", "ship"])

    def test_text_and_check(self):
        plan = pixforge.pixforge_plan(bundle())
        check = pixforge.pixforge_check(plan)
        self.assertTrue(check["ok"])
        text = pixforge.pixforge_text(plan)
        self.assertIn("pixforge_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            pixforge.pixforge_check({})
        self.assertEqual(str(ctx.exception),
                         "not a pixforge_plan dict")

    def test_handler_measure_and_declared(self):
        handler = pixforge.HANDLERS["film.pixforge"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["pixforge_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["pixforge_ready"])

    def test_handler_rejects(self):
        handler = pixforge.HANDLERS["film.pixforge"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class PixforgeRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.pixforge", pixforge.HANDLERS)
        self.assertIn("film.pixforge", pixforge.INFO)
        self.assertEqual(pixforge.CAPABILITY, "film.pixforge")
        from white_rose import core
        self.assertEqual(len(core.HANDLERS), 394)
        self.assertIn("film.pixforge", core.HANDLERS)

    def test_factory_binding(self):
        self.assertEqual(pixforge.pixforge_check.__name__,
                         "pixforge_check")
        self.assertEqual(pixforge.pixforge_check.__module__,
                         "white_rose.pixforge")
        self.assertIn("pixforge_plan",
                      pixforge.pixforge_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/pixforge_demo.json",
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
            report_sha(demo["pixforge_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["pixforge_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["pixforge_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
