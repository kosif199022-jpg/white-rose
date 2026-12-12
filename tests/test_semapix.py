"""اختبارات بوابة film.semapix (مصدر بكسل
بمناطق دلالية مسماة).

مقطع إثبات القلم الحي نفسه
(semapix-lantern-demo: سبرايتان و9 مناطق و109
بكسلات معتمة وتداخل 37 وورقة 176x112)؛ حقائق
الإثبات معاد إنتاجها بالهاش: التجميع والبيان
وتصدير JSON بصيغة حزمة القلم وCSV والمصدر
القانوني وورقة PNG كلها مطابقة لملفات القلم
المنشورة. السيئة رخصة MIT ومصيّر سحابي،
والتحذيرية خاصة بالوردة (سقف تداخل رخو أكبر من
ضعف المقاس؛ القلم لا تحذير عنده) وموثّقتان.
"""
import copy
import hashlib
import json
import unittest

from white_rose import semapix

GOOD_SHA = "8de194f37c36298b8994137d352290a77d9c66827790b6e8b90c387bcda729a9"
BAD_SHA = "f2c6a06f25a7a1041a9018afda4fd378e93ffd83a7288a1bf3b35186afd7d412"
WARN_SHA = "621f591c00e3f651302bc06495ff2ac11c4244766913bae257ebb1de1dcf028b"
COMPILE_SHA = "344d5a674298f31ed660f9eb354d7e562467788152e36db72093120ece9a54ff"
MANIFEST_SHA = "48be6027"
EXPORT_JSON_SHA = "47fed7b9"
EXPORT_CSV_SHA = "952064f9"
SOURCE_SHA = "580d3642"
PNG_SHA = "5902fefcd7afd2c29d45b9b5279c6ebb1b3fd6ef4fc8fc9a5782095799548dd4"


def bundle(mutate=None):
    data = copy.deepcopy(semapix.semapix_demo_bundle())
    if mutate is not None:
        mutate(data)
    try:
        data["measures"] = semapix.semapix_measure(data)
        data["outputs"] = semapix.semapix_outputs(data)
        compiled = semapix._semapix_compile_bundle(data)
        data["compile_hash"] = compiled["compile_hash"]
        data["rendered"] = compiled
    except (ValueError, TypeError, KeyError):
        pass
    data["status"] = "completed"
    data["accepted"] = []
    return data


def edit_stream(data, fn):
    recs = [json.loads(x)
            for x in data["stream"].splitlines()
            if x.strip()]
    fn(recs)
    data["stream"] = "\n".join(
        json.dumps(r) for r in recs) + "\n"


def loose_overlap(data):
    data["ceilings"]["max_overlap"] = 200


def report_of(data):
    return semapix.semapix_report(
        semapix.semapix_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class SemapixCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["sprites"], 2)
        self.assertEqual(out["regions"], 9)
        self.assertEqual(out["opaque"], 109)
        self.assertEqual(out["overlap"], 37)

    def test_regions_really_rasterise(self):
        data = bundle()
        grids, st, _p, _s = semapix.semapix_render(data)
        self.assertEqual(grids["lantern"][3],
                         "...KKKKKK...")
        self.assertIn("Y", grids["lantern"][6])
        self.assertEqual(st["segments"], 4)
        self.assertEqual(st["filled"], 118)
        self.assertEqual(st["lined"], 24)

    def test_measure_proof(self):
        m = semapix.semapix_measure(bundle())
        self.assertEqual(m["records"], 3)
        self.assertEqual(m["palettes"], 1)
        self.assertEqual(m["colors_used"], 6)
        self.assertEqual(m["strict_rejects"], 1)
        self.assertEqual(m["lenient_skipped"], 1)
        self.assertEqual(
            (m["render_w"], m["render_h"]), (176, 112))

    def test_exports_proof(self):
        data = bundle()
        pen = copy.deepcopy(data)
        for key in ("board", "licence", "rendered",
                    "status", "accepted"):
            pen.pop(key)
        pen["licence"] = pen.pop("semapix_licence")
        pairs = (
            (semapix.semapix_manifest_text(data),
             MANIFEST_SHA),
            (semapix.semapix_export_json_text(pen),
             EXPORT_JSON_SHA),
            (semapix.semapix_export_csv_text(data),
             EXPORT_CSV_SHA),
            (semapix.semapix_source_text(data),
             SOURCE_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("sprites,2",
                      semapix.semapix_export_csv_text(data))
        self.assertIn("sprites 2 regions 9 opaque 109 "
                      "overlap 37",
                      semapix.semapix_manifest_text(data))

    def test_png_proof(self):
        data = bundle()
        png = semapix.semapix_png_bytes(data)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertEqual(
            png, semapix.semapix_png_bytes(
                copy.deepcopy(data)))
        from PIL import Image
        import io
        img = Image.open(io.BytesIO(png))
        self.assertEqual(img.size, (176, 112))

    def test_source_roundtrip(self):
        data = bundle()
        src = semapix.semapix_source_text(data)
        _palettes, sprites, meta = semapix.semapix_parse(
            src, strict=True)
        self.assertEqual(sorted(sprites),
                         ["lantern", "moon"])
        self.assertEqual(meta["skipped"], 0)

        def canonical(d):
            d["stream"] = src
        self.assertEqual(
            semapix.semapix_png_bytes(data),
            semapix.semapix_png_bytes(bundle(canonical)))

    def test_strict_rejects_lenient_skips(self):
        data = bundle()
        with self.assertRaises(ValueError):
            semapix.semapix_parse(data["probe_stream"],
                                  strict=True)
        _p, _s, meta = semapix.semapix_parse(
            data["probe_stream"], strict=False)
        self.assertEqual(meta["skipped"], 1)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            semapix.semapix_compile("", {})
        with self.assertRaises(ValueError):
            semapix.semapix_parse("not json\n")
        with self.assertRaises(ValueError):
            semapix.semapix_render({})


class SemapixGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["semapix_ready"])

        def cloud(data):
            data["renderer"] = "cloud-semapix"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(loose_overlap))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("semapix-loose-overlap",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_stream_block(self):
        def duplicate(data):
            edit_stream(data, lambda recs: recs.append(
                dict(recs[1])))
        rep = report_of(bundle(duplicate))
        self.assertIn("semapix-stream", rep["by_code"])
        self.assertIn("duplicate sprite",
                      rep["findings"][0]["message"])
        data = bundle()
        data["measures"]["opaque"] = 108
        rep = report_of(data)
        self.assertIn("semapix-stream", rep["by_code"])

    def test_registry_block(self):
        def no_palette(data):
            edit_stream(data, lambda recs: recs[1].update(
                palette="no-such-pal"))
        rep = report_of(bundle(no_palette))
        self.assertIn("semapix-registry", rep["by_code"])
        self.assertIn("not in registry",
                      rep["findings"][0]["message"])

        def no_colour(data):
            edit_stream(
                data, lambda recs: recs[1]["regions"]
                ["flame"].update(color="Z"))
        rep = report_of(bundle(no_colour))
        self.assertIn("semapix-registry", rep["by_code"])
        self.assertIn("not in palette",
                      rep["findings"][0]["message"])

    def test_regions_block(self):
        def short_fill(data):
            edit_stream(
                data, lambda recs: recs[1]["regions"]
                ["flame"].update(fill=[[5, 5], [6, 5]]))
        rep = report_of(bundle(short_fill))
        self.assertIn("semapix-regions", rep["by_code"])
        self.assertIn("needs >=3 points",
                      rep["findings"][0]["message"])

        def outside(data):
            edit_stream(
                data, lambda recs: recs[1]["regions"]
                ["flame"].update(
                    fill=[[5, 5], [6, 5], [99, 8]]))
        rep = report_of(bundle(outside))
        self.assertIn("semapix-regions", rep["by_code"])
        self.assertIn("outside",
                      rep["findings"][0]["message"])

    def test_paint_block(self):
        def tight(data):
            data["ceilings"]["max_overlap"] = 5
        rep = report_of(bundle(tight))
        self.assertIn("semapix-paint", rep["by_code"])
        self.assertIn("buries another",
                      " ".join(f["message"]
                               for f in rep["findings"]))

        def bare(data):
            data["ceilings"]["min_opaque"] = 999
        rep = report_of(bundle(bare))
        self.assertIn("semapix-paint", rep["by_code"])
        self.assertIn("barely paint",
                      " ".join(f["message"]
                               for f in rep["findings"]))

    def test_strict_block(self):
        def no_probe(data):
            data["probe_stream"] = data["stream"]
        rep = report_of(bundle(no_probe))
        self.assertIn("semapix-strict", rep["by_code"])
        self.assertIn("strict mode accepted",
                      " ".join(f["message"]
                               for f in rep["findings"]))

    def test_licence_local_block(self):
        def bundled(data):
            data["semapix_licence"]["assets_bundled"] = True
        rep = report_of(bundle(bundled))
        self.assertIn("semapix-licence", rep["by_code"])

        def account(data):
            data["account"] = "someone"
            data["remote_asset"] = "https://example.invalid"
        rep = report_of(bundle(account))
        self.assertIn("semapix-local", rep["by_code"])

    def test_ship_and_rendered_mismatch_block(self):
        data = bundle()
        data["outputs"]["sheet"]["hash"] = "0" * 64
        rep = report_of(data)
        self.assertIn("semapix-ship", rep["by_code"])

        data = bundle()
        data["rendered"]["sprites"] = 99
        rep = report_of(data)
        self.assertIn("semapix-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["semapix_verified"])

    def test_accepted_waiver(self):
        data = bundle(loose_overlap)
        data["accepted"] = [{
            "code": "semapix-loose-overlap",
            "reason": "loose overlap accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "semapix-loose-overlap"}]
        rep = report_of(data)
        self.assertIn("semapix-accept-no-reason",
                      rep["by_code"])

    def test_coverage_eight(self):
        cov = semapix.semapix_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"], [
            "stream", "registry", "regions", "paint",
            "strict", "licence", "local", "ship"])

    def test_text_and_check(self):
        plan = semapix.semapix_plan(bundle())
        check = semapix.semapix_check(plan)
        self.assertTrue(check["ok"])
        text = semapix.semapix_text(plan)
        self.assertIn("semapix_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            semapix.semapix_check({})
        self.assertEqual(str(ctx.exception),
                         "not a semapix_plan dict")

    def test_handler_measure_and_declared(self):
        handler = semapix.HANDLERS["film.semapix"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["semapix_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["semapix_ready"])

    def test_handler_rejects(self):
        handler = semapix.HANDLERS["film.semapix"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class SemapixRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.semapix", semapix.HANDLERS)
        self.assertIn("film.semapix", semapix.INFO)
        self.assertEqual(semapix.CAPABILITY,
                         "film.semapix")
        from white_rose import core
        self.assertEqual(len(core.HANDLERS), 389)
        self.assertIn("film.semapix", core.HANDLERS)

    def test_factory_binding(self):
        self.assertEqual(semapix.semapix_check.__name__,
                         "semapix_check")
        self.assertEqual(semapix.semapix_check.__module__,
                         "white_rose.semapix")
        self.assertIn("semapix_plan",
                      semapix.semapix_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/semapix_demo.json",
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
            report_sha(demo["semapix_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["semapix_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["semapix_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
