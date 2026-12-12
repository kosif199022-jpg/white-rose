"""اختبارات بوابة film.moviebarcode (باركود لوني، run149).

عينات وتعليقات إثبات القلم الحي نفسها
(barcode-demo: 6 عينات، 12 ثانية)؛ حقائق
الإثبات معاد إنتاجها: تبليط 100%، متوسط تشبع
0.630854، قطع مفاجئ 0، تعليقات 100%،
at(5)=m3 ‏#2E7FA8. التجميع 56da269f… والجيدة
9fb0e9db… والسيئة 848d9a77… (رخصة MIT
وتعليقات فارغة، خطآن) والتحذيرية 59766204…
(عينات بلا عناوين) وat(5) ‏45194366… وSVG
‏51ebf02c… والفصول 5bb6c1c4… والبيان
72fc538a… ومسار JSON ‏e229cb5b… وCSV
‏96ba9d57… وتقرير القلم 60e2683f… وdemo
القلم f6e66ec4… كلها مطابقة للقلم. PNG الخام
742c1b2e… وورقة القلم المنشورة مركّبة
f230aa7e….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, moviebarcode

GOOD_SHA = ("9fb0e9dba07055c78a9dee2e16d890a34b041bb"
            "dadf28687d205c33e799d1ae7")
BAD_SHA = ("848d9a7722275a004d01c48b4895b10c9309d8f83"
           "7a525bde8e5b1917e2f7a1a")
WARN_SHA = ("59766204f582f8c0af892e4c820ee8b3c3d8c851"
            "b242d0cd6376ddf95a83c9c0")
COMPILE_SHA = ("56da269f0da630ff6e827c427d229c06dce7c"
               "25000f9da7df668ee1bd48cf15c")
AT_SHA = ("45194366a133be90d35292f61837ac13c85c5485b"
          "447aca7fa802d6d51c9f13f")
SVG_SHA = ("51ebf02ce066e02e263f1a0e4a059fb3e5547ccc"
           "fcb369fe5affc6042d6572c6")
CHAPTERS_SHA = ("5bb6c1c499898332e150d5545ecfd77d7e43"
                "e0f9b86defc675bcd995fd614612")
MANIFEST_SHA = ("72fc538a21e7322d33fcf9c593f24772f502"
                "fc014dd34e2edad57e6758ea3952")
TRACK_JSON_SHA = ("e229cb5b40c94a45a81c39a241f2ce1a5d0"
                  "145f6671ba960d71afaaaa77ecfa1")
TRACK_CSV_SHA = ("96ba9d571beb7bf2173bbc7502bb32f3017b"
                 "05a70196d7e4ac73d5c66a2fa7d3")
PNG_SHA = ("742c1b2e8e3fd9f8b2c48db73a41cf513d2d6b68"
           "6eb6a3829376895be62c9d9a")


def samples():
    rows = [("night open", "#20306E"),
            ("street blue", "#2B4C9B"),
            ("river teal", "#2E7FA8"),
            ("market green", "#35A58C"),
            ("garden light", "#7FB069"),
            ("sunset gold", "#E9C46A")]
    return [{"id": "m%d" % (i + 1), "label": label,
             "start_s": i * 2, "end_s": i * 2 + 2,
             "color": colour, "dominant": colour,
             "dominant_weight": 0.6}
            for i, (label, colour) in enumerate(rows)]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "night colours drift toward dawn"},
            {"start_s": 6, "end_s": 12,
             "text": "gold light closes the piece"}]


def bundle(**over):
    data = {"barcode": {"name": "barcode-demo"},
            "licence": "contract-only",
            "title": "barcode-demo",
            "samples": samples(), "duration_s": 12.0,
            "captions": captions(),
            "abrupt_delta": 0.45,
            "low_saturation": 0.12,
            "strip_width_px": 1000,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            moviebarcode.moviebarcode_compile(
                data["title"], data["samples"],
                data["duration_s"],
                captions=data["captions"],
                abrupt_delta=data["abrupt_delta"],
                low_saturation=data["low_saturation"],
                strip_width_px=data["strip_width_px"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("barcode-demo", samples(), 12.0),
            {"captions": captions(),
             "abrupt_delta": 0.45,
             "low_saturation": 0.12,
             "strip_width_px": 1000})


def report_of(data):
    return moviebarcode.moviebarcode_report(
        moviebarcode.moviebarcode_plan(data))


def codes_of(data):
    return {f["code"] for f in
            moviebarcode.moviebarcode_check(
                moviebarcode.moviebarcode_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class MoviebarcodeCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = moviebarcode.moviebarcode_compile(
            *args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["samples"], 6)
        self.assertEqual(st["tiling_coverage"], 1.0)
        self.assertEqual(st["mean_saturation"], 0.630854)
        self.assertEqual(st["abrupt_cuts"], [])
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["gaps"], [])
        self.assertEqual(st["overlaps"], [])

    def test_colour_derivation(self):
        args, kwargs = args_kwargs()
        out = moviebarcode.moviebarcode_compile(
            *args, **kwargs)
        first = out["samples"][0]
        self.assertEqual(first["color"], "#20306E")
        self.assertEqual(first["rgb"], [32, 48, 110])
        self.assertEqual(first["family"], "blue")
        self.assertEqual(first["temperature"], "cool")
        self.assertEqual(out["samples"][-1]["family"],
                         "orange")
        self.assertEqual(
            out["samples"][-1]["temperature"], "warm")
        self.assertEqual(len(out["stats"]
                             ["hue_histogram"]), 12)
        self.assertAlmostEqual(
            sum(out["stats"]["hue_histogram"]), 1.0,
            places=5)

    def test_strip_geometry_and_clusters(self):
        args, kwargs = args_kwargs()
        out = moviebarcode.moviebarcode_compile(
            *args, **kwargs)
        self.assertEqual(out["samples"][0]["strip_x_px"],
                         0.0)
        self.assertAlmostEqual(
            out["samples"][0]["strip_width_px"],
            1000 / 6, places=5)
        self.assertEqual(len(out["transitions"]), 5)
        self.assertTrue(out["clusters"])
        self.assertAlmostEqual(
            sum(c["share"] for c in out["clusters"]),
            1.0, places=5)

    def test_at_lookup(self):
        args, kwargs = args_kwargs()
        out = moviebarcode.moviebarcode_at(
            *args, 5.0, **kwargs)
        self.assertEqual(report_sha(out), AT_SHA)
        self.assertEqual(out["sample"]["id"], "m3")
        self.assertEqual(out["sample"]["color"],
                         "#2E7FA8")

    def test_at_range_and_gap(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            moviebarcode.moviebarcode_at(
                *args, 12.5, **kwargs)
        with self.assertRaises(ValueError):
            moviebarcode.moviebarcode_at(
                *args, -1, **kwargs)
        gap = moviebarcode.moviebarcode_at(
            "barcode-demo", samples()[:2], 12.0, 8.0,
            **kwargs)
        self.assertIsNone(gap["sample"])

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            moviebarcode.moviebarcode_compile(
                "", samples(), 12.0)
        with self.assertRaises(ValueError):
            moviebarcode.moviebarcode_compile(
                "x", samples(), 0)
        with self.assertRaises(ValueError):
            moviebarcode.moviebarcode_compile(
                "x", samples(), 12.0, abrupt_delta=0)
        with self.assertRaises(ValueError):
            moviebarcode.moviebarcode_compile(
                "x", samples(), 12.0, low_saturation=2)
        with self.assertRaises(ValueError):
            moviebarcode.moviebarcode_compile(
                "x", samples(), 12.0, strip_width_px=5)
        with self.assertRaises(ValueError):
            moviebarcode.moviebarcode_compile(
                "x", "nope", 12.0)
        with self.assertRaises(ValueError):
            moviebarcode.moviebarcode_compile(
                "x", [{"id": "a"}], 12.0)
        with self.assertRaises(ValueError):
            moviebarcode.moviebarcode_compile(
                "x", samples(), 12.0,
                captions=[{"start_s": 2, "end_s": 1,
                           "text": "bad"}])

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            moviebarcode.moviebarcode_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            moviebarcode.moviebarcode_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            moviebarcode.moviebarcode_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_track_contents(self):
        args, kwargs = args_kwargs()
        sheet = moviebarcode.moviebarcode_track_json_text(
            *args, **kwargs)
        self.assertEqual(text_sha(sheet), TRACK_JSON_SHA)
        payload = json.loads(sheet)
        self.assertEqual(payload["samples"], 6)
        self.assertEqual(len(payload["track"]), 6)
        csv_text = \
            moviebarcode.moviebarcode_track_csv_text(
                *args, **kwargs)
        self.assertEqual(text_sha(csv_text),
                         TRACK_CSV_SHA)
        lines = csv_text.splitlines()
        self.assertTrue(lines[0].startswith("id,label,"))
        self.assertEqual(len(lines), 7)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = moviebarcode.moviebarcode_png_bytes(
            *args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class MoviebarcodeGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertTrue(report["moviebarcode_ready"])
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"moviebarcode-licence",
             "moviebarcode-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        rows = samples()
        for row in rows:
            row["label"] = ""
        report = report_of(bundle(samples=rows))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_bad_colour_blocks(self):
        rows = samples()
        rows[0]["color"] = "blue-ish"
        self.assertIn("moviebarcode-bad-color",
                      codes_of(bundle(samples=rows)))

    def test_bad_sample_blocks(self):
        rows = samples()
        rows[0]["dominant_weight"] = 1.5
        self.assertIn("moviebarcode-bad-sample",
                      codes_of(bundle(samples=rows)))

    def test_duplicate_and_empty_blocks(self):
        rows = samples()
        rows[1]["id"] = "m1"
        self.assertIn("moviebarcode-duplicate-id",
                      codes_of(bundle(samples=rows)))
        self.assertIn("moviebarcode-empty",
                      codes_of(bundle(samples=[])))

    def test_timeline_outside_blocks(self):
        rows = samples()
        rows[-1]["end_s"] = 13
        self.assertIn("moviebarcode-timeline-outside",
                      codes_of(bundle(samples=rows)))

    def test_gap_and_overlap_warn(self):
        self.assertIn(
            "moviebarcode-gap",
            codes_of(bundle(samples=samples()[:4])))
        rows = samples()
        rows.append(dict(rows[0], id="m7",
                         label="night again"))
        self.assertIn("moviebarcode-overlap",
                      codes_of(bundle(samples=rows)))

    def test_abrupt_and_low_sat_warn(self):
        rows = samples()
        rows[-1]["color"] = "#FFFFFF"
        rows[-1]["dominant"] = "#FFFFFF"
        codes = codes_of(bundle(samples=rows))
        self.assertIn(
            "moviebarcode-abrupt-transition", codes)
        grey = [dict(r, color="#808080",
                     dominant="#808080")
                for r in samples()]
        self.assertIn(
            "moviebarcode-low-saturation-run",
            codes_of(bundle(samples=grey)))

    def test_duplicate_label_warns(self):
        rows = samples()
        rows[1]["label"] = "night open"
        self.assertIn("moviebarcode-duplicate-label",
                      codes_of(bundle(samples=rows)))

    def test_fast_caption_warns(self):
        caps = [{"start_s": 0, "end_s": 6,
                 "text": " ".join(["word"] * 25)},
                {"start_s": 6, "end_s": 12,
                 "text": "gold light closes the piece"}]
        self.assertIn("moviebarcode-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_barcode_and_status_block(self):
        self.assertIn(
            "moviebarcode-barcode-undeclared",
            codes_of(bundle(barcode={})))
        self.assertIn("moviebarcode-status-unknown",
                      codes_of(bundle(status="shipped")))
        self.assertIn("moviebarcode-output-failed",
                      codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        self.assertIn("moviebarcode-invalid-input",
                      codes_of(bundle(duration_s=-1)))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("moviebarcode-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        rows = samples()
        for row in rows:
            row["label"] = ""
        data = bundle(samples=rows, accepted=[{
            "code": "moviebarcode-unlabelled",
            "reason": "labels in host sheet"}])
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        coverage = moviebarcode.moviebarcode_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "samples", "colour", "barcode",
             "signature", "transitions", "captioned"])

    def test_text_and_check(self):
        plan = moviebarcode.moviebarcode_plan(bundle())
        check = moviebarcode.moviebarcode_check(plan)
        self.assertTrue(check["ok"])
        self.assertIn(
            "SHIPS", moviebarcode.moviebarcode_text(plan))

    def test_handler_measure_and_declared(self):
        handler = moviebarcode.HANDLERS[
            "film.moviebarcode"]
        measured = handler({
            "barcode": {"name": "barcode-demo"},
            "licence": "contract-only",
            "title": "barcode-demo",
            "samples": samples(), "duration_s": 12.0,
            "captions": captions()})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["ok"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertTrue(declared["ok"])

    def test_handler_rejects(self):
        handler = moviebarcode.HANDLERS[
            "film.moviebarcode"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/moviebarcode_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 272)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["moviebarcode_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["moviebarcode_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["moviebarcode_failure"]),
            BAD_SHA)


class MoviebarcodeRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.moviebarcode",
                      moviebarcode.HANDLERS)
        self.assertIn("film.moviebarcode",
                      moviebarcode.INFO)
        if "film.moviebarcode" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 369)
            plan = core.plan(
                "باركود لوني ألوان متوسطة عينات "
                "moviebarcode barcode colour samples "
                "hue histogram clusters transitions")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.moviebarcode", ids)


class MoviebarcodeExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, _ = args_kwargs()
        out = moviebarcode.moviebarcode_compile(
            *args, captions=captions()[:1])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_duration_form_and_aliases(self):
        rows = [{"id": "a", "label": "one",
                 "start_s": 0, "duration_s": 6,
                 "colour": "#FF0000"},
                {"id": "b", "label": "two",
                 "start": 6, "end": 12,
                 "average": "#0000FF"}]
        out = moviebarcode.moviebarcode_compile(
            "alias", rows, 12.0, captions=captions())
        self.assertEqual(out["stats"]["samples"], 2)
        self.assertEqual(out["stats"]
                         ["tiling_coverage"], 1.0)

    def test_at_end(self):
        args, kwargs = args_kwargs()
        out = moviebarcode.moviebarcode_at(
            *args, 12.0, **kwargs)
        self.assertEqual(out["sample"]["id"], "m6")

    def test_neutral_and_dark_shares(self):
        rows = [{"id": "a", "label": "black",
                 "start_s": 0, "end_s": 6,
                 "color": "#000000"},
                {"id": "b", "label": "white",
                 "start_s": 6, "end_s": 12,
                 "color": "#FFFFFF"}]
        out = moviebarcode.moviebarcode_compile(
            "mono", rows, 12.0, captions=captions())
        self.assertEqual(
            [r["family"] for r in out["samples"]],
            ["neutral", "neutral"])
        self.assertEqual(out["stats"]["dark_share"], 0.5)
        self.assertEqual(out["stats"]["bright_share"],
                         0.5)

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)


if __name__ == "__main__":
    unittest.main()
