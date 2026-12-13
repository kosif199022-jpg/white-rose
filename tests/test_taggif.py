"""اختبارات بوابة film.taggif (تصدير GIF بألوان
دقيقة ووسوم إطارات).

حقائق إثبات القلم الحي (دلتا e6478dc) معاد
إنتاجها: 4 إطارات مصدر، خلية 41x73، وسم bob
pingpong بترتيب [0,1,2,3,2,1] ومدد
[160,120,160,120,160,120] مجموعها 840، ووسم
rewind عكسي [3,2,1,0] مجموعه 560، مقياس 4
فمقاس GIF ‏164x292، 4 ألوان معتمة وشفافية
وألفا نصفية صفر. إطارات الوردة اصطناعية
(مستطيلات معلنة) فبايتات GIF وبصماتها بصمات
تنفيذ الوردة نفسها، لا بصمات القلم
(e4c8bf7c.../f2444ca2... لإطاراته هو). السيئة
رخصة MIT ومصيّر سحابي، والتحذيرية خاصة بالوردة
(سقف ألوان رخو فوق لوحة GIF؛ القلم لا تحذير
عنده) وموثّقتان.
"""
import copy
import hashlib
import io
import json
import unittest
from unittest import mock

from white_rose import taggif

GOOD_SHA = "716f74134ff5f01bde6b58df483beecfd7e05675e3cd5afe9406f1c445cbe2dc"
BAD_SHA = "276497dcf84343e1847dfea10d3251b92c13d8291138aca31a513e79ca2a2335"
WARN_SHA = "1290e2219da9935d74ba5261304a7117aa5f5a8a8dd03f236aad4540bf7fccb1"
COMPILE_SHA = "6398e7348a937a8ccb5ee24d581d970cb947edcabfb811a18e60f18ba7cb0054"
MANIFEST_SHA = "402b1aff"
EXPORT_JSON_SHA = "422852cf"
EXPORT_CSV_SHA = "9ffb9b17"
SPEC_SHA = "6e9c3253"
SHEET_PNG_SHA = "c59898f1c56a9ef8bfe888b7f5a96a36bd4e01db6bff53638aef0d26f9d07594"
BOB_GIF_SHA = "7a9fd9dc6dab58b9e3614b2e8cf1ebc221ac99c9b3ec3ef98eb74f3d385b1acb"
REWIND_GIF_SHA = "e9bc20851221f214edaee08828177c663ccb6dc22b31be6fa11cfe5513f51dd5"


def bundle(mutate=None):
    data = copy.deepcopy(taggif.taggif_demo_bundle())
    if mutate is not None:
        mutate(data)
    try:
        data["measures"] = taggif.taggif_measure(data)
        data["outputs"] = taggif.taggif_outputs(data)
    except (ValueError, TypeError, KeyError):
        pass
    try:
        compiled = taggif._taggif_compile_bundle(data)
    except (ValueError, TypeError, KeyError):
        compiled = {"compile_hash": "uncompilable"}
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def loose_colours(data):
    data["constraints"]["max_colours"] = 999


def report_of(data):
    return taggif.taggif_report(
        taggif.taggif_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def many_colours(count, transparent):
    rects = []
    if not transparent:
        rects.append({"box": [0, 0, 32, 16],
                      "colour": [1, 2, 3, 255]})
    for i in range(count):
        rects.append({"box": [i % 32, i // 32, 1, 1],
                      "colour": [i % 256, i // 256,
                                 (i * 7) % 256, 255]})
    return {"cell": {"w": 32, "h": 16},
            "frames": [{"rects": rects}],
            "tags": [{"name": "all", "from": 0, "to": 0,
                      "direction": "forward"}],
            "durations_ms": [100], "scale": 1, "loop": 0}


class TaggifCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["source_frames"], 4)
        self.assertEqual(out["tags"], 2)
        self.assertEqual(out["colours"], 4)
        self.assertEqual(out["total_ms_max"], 840)

    def test_measure_proof(self):
        m = taggif.taggif_measure(bundle())
        self.assertEqual((m["source_frames"], m["tags"]),
                         (4, 2))
        self.assertEqual((m["cell_w"], m["cell_h"]),
                         (41, 73))
        self.assertEqual((m["scale"], m["loop"]), (4, 0))
        self.assertEqual(m["colours"], 4)
        self.assertEqual(m["transparent"], 1)
        self.assertEqual(m["semi_alpha_px"], 0)
        self.assertEqual((m["ink_min"], m["ink_max"]),
                         (939, 939))
        self.assertEqual(m["played_frames_max"], 6)
        self.assertEqual((m["total_ms_max"],
                          m["total_ms_min"]), (840, 560))
        self.assertEqual(m["duration_min_ms"], 120)
        self.assertEqual(m["gif_bytes_total"], 11184)
        self.assertEqual(m["verified_tags"], 2)
        self.assertEqual((m["img_w"], m["img_h"]),
                         (668, 292))

    def test_tag_order_proof(self):
        data = bundle()
        self.assertEqual(
            taggif.taggif_tag_order(data, "bob"),
            [0, 1, 2, 3, 2, 1])
        self.assertEqual(
            taggif.taggif_tag_order(data, "rewind"),
            [3, 2, 1, 0])
        data["tags"].append(
            {"name": "fwd", "from": 1, "to": 3,
             "direction": "forward"})
        self.assertEqual(
            taggif.taggif_tag_order(data, "fwd"), [1, 2, 3])
        with self.assertRaises(ValueError):
            taggif.taggif_tag_order(data, "nope")

    def test_gif_proof(self):
        data = bundle()
        bob, report = taggif.taggif_export(data, "bob")
        self.assertTrue(bob.startswith(b"GIF8"))
        self.assertEqual(hashlib.sha256(bob).hexdigest(),
                         BOB_GIF_SHA)
        self.assertEqual(report["sha256"], BOB_GIF_SHA)
        self.assertEqual(report["bytes"], 6709)
        self.assertEqual(report["order"], [0, 1, 2, 3, 2, 1])
        self.assertEqual(report["durations_ms"],
                         [160, 120, 160, 120, 160, 120])
        self.assertEqual(report["total_ms"], 840)
        self.assertEqual(report["size"], [164, 292])
        self.assertEqual(report["colours"], 4)
        self.assertTrue(report["transparent"])
        self.assertEqual(
            report["semi_alpha_px_thresholded"], 0)
        self.assertTrue(report["verified"])
        rewind, report = taggif.taggif_export(data, "rewind")
        self.assertEqual(hashlib.sha256(rewind).hexdigest(),
                         REWIND_GIF_SHA)
        self.assertEqual(report["bytes"], 4475)
        self.assertEqual(report["durations_ms"],
                         [120, 160, 120, 160])
        self.assertEqual(report["total_ms"], 560)
        for tag in ("bob", "rewind"):
            self.assertEqual(
                taggif.taggif_export(data, tag)[0],
                taggif.taggif_export(
                    copy.deepcopy(data), tag)[0])

    def test_decoded_exact_colours(self):
        from PIL import Image
        data = bundle()
        blob, _r = taggif.taggif_export(data, "bob")
        gif = Image.open(io.BytesIO(blob))
        self.assertEqual(gif.n_frames, 6)
        self.assertEqual(gif.size, (164, 292))
        seen, durations, transparent = set(), [], False
        for i in range(gif.n_frames):
            gif.seek(i)
            durations.append(gif.info.get("duration"))
            for px in gif.convert("RGBA").getdata():
                if px[3] < 128:
                    transparent = True
                else:
                    seen.add(px[:3])
        self.assertEqual(durations,
                         [160, 120, 160, 120, 160, 120])
        self.assertTrue(transparent)
        self.assertEqual(seen, {(240, 200, 160),
                                (128, 32, 48),
                                (220, 170, 60),
                                (180, 30, 40)})

    def test_frame_pixels_and_sheet(self):
        data = bundle()
        frame = taggif.taggif_frame_pixels(data, 0)
        self.assertEqual((len(frame[0]), len(frame)),
                         (41, 73))
        self.assertEqual(frame[0][0], (0, 0, 0, 0))
        self.assertEqual(frame[12][14], (240, 200, 160, 255))
        blob = taggif.taggif_sheet_bytes(data)
        self.assertTrue(blob.startswith(b"\x89PNG"))
        self.assertEqual(hashlib.sha256(blob).hexdigest(),
                         SHEET_PNG_SHA)
        from PIL import Image
        self.assertEqual(
            Image.open(io.BytesIO(blob)).size, (668, 292))
        self.assertEqual(
            blob, taggif.taggif_sheet_bytes(
                copy.deepcopy(data)))

    def test_durations_centisecond_and_fps(self):
        data = bundle()
        data["durations_ms"] = [5, 15, 123, 127]
        _blob, report = taggif.taggif_export(data, "rewind")
        self.assertEqual(report["durations_ms"],
                         [130, 120, 20, 20])
        del data["durations_ms"]
        _blob, report = taggif.taggif_export(data, "rewind")
        self.assertEqual(report["durations_ms"],
                         [80, 80, 80, 80])
        data["fps"] = 10
        _blob, report = taggif.taggif_export(data, "rewind")
        self.assertEqual(report["durations_ms"],
                         [100, 100, 100, 100])

    def test_semi_alpha_counted(self):
        data = bundle()
        data["frames"][0]["rects"].append(
            {"box": [0, 0, 2, 2],
             "colour": [10, 20, 30, 100]})
        data["frames"][0]["rects"].append(
            {"box": [2, 0, 1, 1],
             "colour": [40, 50, 60, 200]})
        _blob, report = taggif.taggif_export(data, "rewind")
        self.assertEqual(
            report["semi_alpha_px_thresholded"], 5)
        # ألفا 100 شفافة و200 معتمة بلونها الدقيق
        self.assertEqual(report["colours"], 5)
        self.assertEqual(
            taggif.taggif_measure(data)["semi_alpha_px"], 5)

    def test_colour_limits_refuse(self):
        # 256 لونًا مع شفافية: رفض لا تكميم صامت
        with self.assertRaises(ValueError):
            taggif.taggif_export(
                many_colours(256, True), "all")
        # 255 مع شفافية يمرّ
        _blob, report = taggif.taggif_export(
            many_colours(255, True), "all")
        self.assertEqual(report["colours"], 255)
        self.assertTrue(report["transparent"])
        # بلا شفافية: 256 يمرّ و257 يرفض
        _blob, report = taggif.taggif_export(
            many_colours(255, False), "all")
        self.assertEqual(report["colours"], 256)
        self.assertFalse(report["transparent"])
        with self.assertRaises(ValueError):
            taggif.taggif_export(
                many_colours(256, False), "all")

    def test_scale_guards(self):
        for scale in (1, 2, 4, 8):
            data = bundle()
            data["scale"] = scale
            _blob, report = taggif.taggif_export(
                data, "rewind")
            self.assertEqual(report["size"],
                             [41 * scale, 73 * scale])
        for scale in (0, 3, 5, -2):
            data = bundle()
            data["scale"] = scale
            with self.assertRaises(ValueError):
                taggif.taggif_export(data, "bob")

    def test_exports_proof(self):
        data = bundle()
        pen = copy.deepcopy(data)
        for key in ("board", "licence", "rendered",
                    "status", "accepted"):
            pen.pop(key)
        pen["licence"] = pen.pop("taggif_licence")
        pairs = (
            (taggif.taggif_manifest_text(data),
             MANIFEST_SHA),
            (taggif.taggif_export_json_text(pen),
             EXPORT_JSON_SHA),
            (taggif.taggif_export_csv_text(data),
             EXPORT_CSV_SHA),
            (taggif.taggif_spec_text(data), SPEC_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("colours,4",
                      taggif.taggif_export_csv_text(data))
        self.assertIn("frames 4 tags 2 colours 4",
                      taggif.taggif_manifest_text(data))

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            taggif.taggif_compile("", {})
        with self.assertRaises(ValueError):
            taggif.taggif_measure({})
        with self.assertRaises(ValueError):
            taggif.taggif_export(bundle(), "nope")
        data = bundle()
        data["tags"][0]["direction"] = "sideways"
        with self.assertRaises(ValueError):
            taggif.taggif_export(data, "bob")
        data = bundle()
        data["tags"][0]["to"] = 9
        with self.assertRaises(ValueError):
            taggif.taggif_export(data, "bob")


class TaggifGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["taggif_ready"])
        self.assertEqual(good["warnings"], 0)

        def cloud(data):
            data["renderer"] = "cloud-taggif"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(loose_colours))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("taggif-loose-colours",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_tags_and_measure_block(self):
        data = bundle()
        data["measures"]["colours"] = 9
        rep = report_of(data)
        self.assertIn("taggif-measure", rep["by_code"])
        self.assertFalse(rep["ok"])

        def bad_range(data):
            data["tags"][0]["to"] = 9
        self.assertIn("taggif-tags",
                      report_of(bundle(bad_range))["by_code"])

        def dup(data):
            data["tags"][1]["name"] = "bob"
        self.assertIn("taggif-tags",
                      report_of(bundle(dup))["by_code"])

        def bad_dir(data):
            data["tags"][0]["direction"] = "sideways"
        self.assertIn("taggif-tags",
                      report_of(bundle(bad_dir))["by_code"])

    def test_report_tamper_blocks(self):
        data = bundle()
        real = {t: taggif.taggif_export(data, t)
                for t in ("bob", "rewind")}
        cases = (
            ("order", [0, 1, 2, 3, 3, 2, 1], "taggif-tags"),
            ("durations_ms", [15] * 6, "taggif-durations"),
            ("colours", 999, "taggif-colours"),
            ("semi_alpha_px_thresholded", 7,
             "taggif-alpha"),
            ("transparent", False, "taggif-transparency"),
            ("size", [41, 73], "taggif-scale"),
            ("verified", False, "taggif-verify"))
        for key, value, code in cases:
            def tampered(_bundle, tag_name, key=key,
                         value=value):
                blob, report = real[tag_name]
                report = dict(report)
                if tag_name == "bob":
                    report[key] = value
                return blob, report
            with mock.patch.object(
                    taggif, "taggif_export",
                    side_effect=tampered):
                rep = report_of(data)
            self.assertIn(code, rep["by_code"], key)

        def bad_scale(data):
            data["scale"] = 3
        rep = report_of(bundle(bad_scale))
        self.assertIn("taggif-scale", rep["by_code"])
        self.assertFalse(rep["ok"])

        def bad_durations(data):
            data["durations_ms"] = [100, 100]
        rep = report_of(bundle(bad_durations))
        self.assertIn("taggif-durations", rep["by_code"])

    def test_limits_block(self):
        def many_frames(data):
            data["constraints"]["min_frames"] = 99
        rep = report_of(bundle(many_frames))
        self.assertIn("taggif-limits", rep["by_code"])
        self.assertFalse(rep["ok"])

        def many_tags(data):
            data["constraints"]["min_tags"] = 99
        self.assertIn("taggif-limits",
                      report_of(bundle(many_tags))["by_code"])

        def few_colours(data):
            data["constraints"]["max_colours"] = 2
        self.assertIn("taggif-limits",
                      report_of(bundle(few_colours))["by_code"])

        def short_total(data):
            data["constraints"]["max_total_ms"] = 100
        self.assertIn("taggif-limits",
                      report_of(bundle(short_total))["by_code"])

    def test_deterministic_block(self):
        data = bundle()
        real = taggif.taggif_sheet_bytes(data)
        calls = {"n": 0}

        def flaky(_bundle):
            calls["n"] += 1
            return real if calls["n"] % 2 else real + b"x"
        with mock.patch.object(
                taggif, "taggif_sheet_bytes",
                side_effect=flaky):
            rep = report_of(data)
        self.assertIn("taggif-deterministic",
                      rep["by_code"])

    def test_licence_local_block(self):
        def bundled(data):
            data["taggif_licence"]["assets_bundled"] = True
        rep = report_of(bundle(bundled))
        self.assertIn("taggif-licence", rep["by_code"])

        def wrong_code(data):
            data["taggif_licence"]["code"] = "GPL"
        rep = report_of(bundle(wrong_code))
        self.assertIn("taggif-licence", rep["by_code"])

        def account(data):
            data["account"] = "someone"
            data["remote_asset"] = "https://example.invalid"
        rep = report_of(bundle(account))
        self.assertIn("taggif-local", rep["by_code"])

    def test_outputs_and_rendered_block(self):
        data = bundle()
        data["outputs"]["bob"]["hash"] = "0" * 64
        rep = report_of(data)
        self.assertIn("taggif-ship", rep["by_code"])

        data = bundle()
        data["rendered"]["colours"] = 99
        rep = report_of(data)
        self.assertIn("taggif-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["taggif_verified"])

    def test_accepted_waiver(self):
        data = bundle(loose_colours)
        data["accepted"] = [{
            "code": "taggif-loose-colours",
            "reason": "loose colour ceiling accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "taggif-loose-colours"}]
        rep = report_of(data)
        self.assertIn("taggif-accept-no-reason",
                      rep["by_code"])
        data["accepted"] = [{
            "code": "taggif-nope", "reason": "x"}]
        rep = report_of(data)
        self.assertIn("taggif-accept-unknown-code",
                      rep["by_code"])

    def test_coverage_twelve(self):
        cov = taggif.taggif_coverage()
        self.assertEqual(cov["total"], 12)
        self.assertEqual(cov["enforced"], 12)
        self.assertEqual(cov["guarantees"], [
            "tags", "durations", "colours", "alpha",
            "scale", "verify", "measure", "limits",
            "deterministic", "licence", "local", "ship"])

    def test_text_and_check(self):
        plan = taggif.taggif_plan(bundle())
        check = taggif.taggif_check(plan)
        self.assertTrue(check["ok"])
        text = taggif.taggif_text(plan)
        self.assertIn("taggif_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            taggif.taggif_check({})
        self.assertEqual(str(ctx.exception),
                         "not a taggif_plan dict")

    def test_handler_measure_and_declared(self):
        handler = taggif.HANDLERS["film.taggif"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["taggif_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["taggif_ready"])

        handler = taggif.HANDLERS["film.taggif"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class TaggifRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.taggif", taggif.HANDLERS)
        self.assertIn("film.taggif", taggif.INFO)
        self.assertEqual(taggif.CAPABILITY, "film.taggif")
        from white_rose import core
        self.assertEqual(len(core.HANDLERS), 411)
        self.assertIn("film.taggif", core.HANDLERS)

        self.assertEqual(taggif.taggif_check.__name__,
                         "taggif_check")
        self.assertEqual(taggif.taggif_check.__module__,
                         "white_rose.taggif")
        self.assertIn("taggif_plan",
                      taggif.taggif_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/taggif_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 399)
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
            report_sha(demo["taggif_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["taggif_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["taggif_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
