"""اختبارات بوابة film.camkey (الكاميرا ذات
الإطارات المفتاحية، run 105).

إطارات وتعليقات إثبات القلم الحي نفسها (عرض فجر:
واسع وبحث ونشر)؛ قاموس التقرير وهاشاته وSVG
والفصول والبيان معاد إنتاجها حرفيًا: الجيدة
10c079f2… والسيئة bcaaceb3… (خطآن) والتحذيرية
42946b7c… (إطارات بلا عناوين). PNG الخام
1b473926… وورقة القلم المنشورة مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import camkey, core

PEN_GOOD_SHA = ("10c079f2f39f895cd9812b1934948e62198"
                "a849b341e5155953e27e7709fb52d")
PEN_BAD_SHA = ("bcaaceb313071362b1c3b1cdc09aa4e5a5f"
               "c463e357a6724f3159185b0426bfa")
PEN_WARN_SHA = ("42946b7c5a8e8bf10f63bad9a5273032ef6"
                "c96c5d33eb67240aaeb7b35046769")
PEN_COMPILE_SHA = ("c991d4b3c18425ae33fdfcebb0886ede2"
                   "d1cf17af29cf25a3e11c9fd8dd34cf1")
PEN_BAD_FACTS_SHA = ("d00e280fc2e21e675724a8fbf8ed58c"
                     "df19e28158d388c20a635db52d6f3ab19")
PEN_WARN_FACTS_SHA = ("f3debadfc06117224c4156995f33e86"
                      "0f37a203af34d10192ff50e8873fed573")
PEN_SVG_SHA = ("37084f4c1dd06c48befcee5161769c6e6dda"
               "7062e3587f80f18d8432f3be8ebd")
PEN_CHAPTERS_SHA = ("29fada78e5df2177bf62662a6a785ef2"
                    "b250e240ea5d73f328f2728d19a0654e")
PEN_MANIFEST_SHA = ("286fd70a7ef3e983af5656e525f4a757"
                    "abaf44cc10d2cdb9d1249d78f5f5e65c")
PNG_SHA = ("1b473926d06d2ff50d4fdb415320c9061c839e7a"
           "237f5f1ae15d8f2643150bbd")

ROWS = [
    (0.0, [960, 540], 1.0, 0.0, "smoothstep", "wide"),
    (2.0, [960, 540], 1.0, 0.0, "ease-in-out",
     "wide-hold"),
    (5.0, [560, 360], 1.8, -4.0, "smoothstep",
     "search"),
    (7.5, [560, 360], 1.8, -4.0, "cubic-bezier",
     "search-hold"),
    (10.0, [1400, 700], 2.0, 3.0, "smoothstep",
     "publish"),
    (12.5, [1400, 700], 2.0, 3.0, "linear",
     "publish-hold"),
    (14.0, [960, 540], 1.0, 0.0, "smoothstep",
     "wide-out")]


def keyframes():
    out = []
    for t, centre, zoom, rot, easing, label in ROWS:
        kf = {"t_s": t, "centre": list(centre),
              "zoom": zoom, "rotation_deg": rot,
              "easing": easing, "label": label,
              "focus": list(centre)}
        if easing == "cubic-bezier":
            kf["bezier"] = [0.42, 0.0, 0.58, 1.0]
        out.append(kf)
    return out


def captions():
    return [
        {"start_s": 0, "end_s": 4.5,
         "text": "open the dawn panel"},
        {"start_s": 4.5, "end_s": 9,
         "text": "type the caption text"},
        {"start_s": 9, "end_s": 14,
         "text": "publish the reel now"}]


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "MIT",
            "title": "dawn-demo",
            "keyframes": keyframes(),
            "duration_s": 14.0, "fps": 30,
            "width": 1920, "height": 1080,
            "max_zoom": 4.0,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = camkey.camkey_compile(
            data["title"], data["keyframes"],
            data["duration_s"], fps=data["fps"],
            width=data["width"],
            height=data["height"],
            max_zoom=data["max_zoom"],
            captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class CamkeyCompileTests(unittest.TestCase):
    def compile(self, **kw):
        kw.setdefault("captions", captions())
        return camkey.camkey_compile(
            "dawn-demo", keyframes(), 14.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        st = self.compile()["stats"]
        self.assertEqual(
            (st["keyframes"], st["segments"],
             st["frames"]), (7, 6, 420))
        self.assertEqual(st["containment"], 1.0)
        self.assertEqual(st["clamped_frames"], 0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["dwell_segments"], 3)
        self.assertEqual(st["dwell_s"], 7.0)
        self.assertEqual(st["easings"]["cubic-bezier"], 1)

    def test_segment_labels(self):
        labels = [s["label"]
                  for s in self.compile()["segments"]]
        self.assertEqual(
            labels, ["wide-hold", "search",
                     "search-hold", "publish",
                     "publish-hold", "wide-out"])

    def test_easing_shapes_differ(self):
        def mid(easing):
            kf = [{"t_s": 0, "centre": [400, 540],
                   "zoom": 1.0, "easing": easing,
                   "label": "a"},
                  {"t_s": 4, "centre": [1400, 540],
                   "zoom": 2.0, "label": "b"}]
            return camkey.camkey_at("x", kf, 4.0, 1.0)
        linear = mid("linear")
        self.assertEqual(linear["centre"][0], 650.0)
        self.assertLess(mid("ease-in")["centre"][0],
                        linear["centre"][0])
        self.assertGreater(mid("ease-out")["centre"][0],
                           linear["centre"][0])

    def test_log_zoom_midpoint(self):
        kf = [{"t_s": 0, "centre": [960, 540],
               "zoom": 1.0, "easing": "linear",
               "label": "a"},
              {"t_s": 4, "centre": [960, 540],
               "zoom": 2.0, "label": "b"}]
        self.assertAlmostEqual(
            camkey.camkey_at("x", kf, 4.0, 2.0)["zoom"],
            2 ** 0.5, places=6)

    def test_bezier_and_rotation(self):
        kf = [{"t_s": 0, "centre": [960, 540],
               "zoom": 1.5, "rotation_deg": -10,
               "easing": "cubic-bezier",
               "bezier": [0.42, 0.0, 0.58, 1.0],
               "label": "a"},
              {"t_s": 4, "centre": [960, 540],
               "zoom": 1.5, "rotation_deg": 10,
               "label": "b"}]
        hit = camkey.camkey_at("x", kf, 4.0, 2.0)
        self.assertAlmostEqual(hit["rotation_deg"], 0.0,
                               places=2)
        req = camkey.camkey_compile("x", kf, 4.0)
        self.assertEqual(
            req["stats"]["max_rotation_deg"], 10.0)

    def test_at_dwell(self):
        at = camkey.camkey_at(
            "dawn-demo", keyframes(), 14.0, 6.0,
            captions=captions())
        self.assertEqual(at["frame"], 180)
        self.assertEqual(at["centre"], [560.0, 360.0])
        self.assertEqual(at["zoom"], 1.8)
        self.assertEqual(at["segment"], "seg-3")

    def test_at_out_of_range(self):
        for bad_t in (-1.0, 14.0, 99.0):
            with self.assertRaises(ValueError):
                camkey.camkey_at(
                    "dawn-demo", keyframes(), 14.0, bad_t)

    def test_crop_clamped_and_path(self):
        kf = [{"t_s": 0, "centre": [200, 200],
               "zoom": 2.0, "easing": "linear",
               "label": "corner"},
              {"t_s": 4, "centre": [1700, 900],
               "zoom": 2.0, "label": "far"}]
        req = camkey.camkey_compile("x", kf, 4.0)
        for sample in req["samples"]:
            left, top, w, h = sample["crop"]
            self.assertGreaterEqual(left, 0)
            self.assertGreaterEqual(top, 0)
            self.assertLessEqual(left + w, 1920 + 1e-6)
            self.assertLessEqual(top + h, 1080 + 1e-6)
        self.assertGreater(
            req["stats"]["clamped_frames"], 0)
        self.assertGreater(
            req["stats"]["path_length_px"], 1600)
        self.assertGreater(
            req["segments"][0]["peak_speed_px_s"], 0)

    def test_invalid_inputs(self):
        for args, kw in [
                (("", keyframes(), 14.0), {}),
                (("t", keyframes(), 0), {}),
                (("t", "nope", 14.0), {}),
                (("t", [{"t_s": 99,
                         "centre": [960, 540]}], 14.0),
                 {}),
                (("t", [{"t_s": 1, "centre": [960, 540],
                         "easing": "bounce"}], 14.0),
                 {}),
                (("t", [{"t_s": 1, "centre": [960, 540],
                         "zoom": 0}], 14.0), {}),
                (("t", keyframes(), 14.0),
                 {"max_zoom": 0.5})]:
            with self.assertRaises(ValueError):
                camkey.camkey_compile(*args, **kw)

    def test_svg_chapters_manifest_png(self):
        svg = camkey.camkey_svg_text(
            "dawn-demo", keyframes(), 14.0,
            captions=captions())
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        chapters = camkey.camkey_chapters_text(
            "dawn-demo", keyframes(), 14.0,
            captions=captions())
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        manifest = camkey.camkey_manifest_text(
            "dawn-demo", keyframes(), 14.0,
            captions=captions())
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        png = camkey.camkey_png_bytes(
            "dawn-demo", keyframes(), 14.0,
            captions=captions())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class CamkeyGateTests(unittest.TestCase):
    def report(self, **over):
        return camkey.camkey_report(
            camkey.camkey_plan(bundle(**over)))

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["camkey_ready"])
        self.assertEqual(report_sha(report),
                         PEN_GOOD_SHA)

    def test_bad_pen_sha(self):
        rows = keyframes()
        rows.insert(6, {"t_s": 13.0,
                        "centre": [2100, 540],
                        "zoom": 1.5, "label": "off-frame",
                        "focus": [2100, 540]})
        report = self.report(licence="GPL-3.0",
                             keyframes=rows)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_BAD_SHA)

    def test_warn_pen_sha(self):
        rows = [dict(k, label="") for k in keyframes()]
        report = self.report(keyframes=rows)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_WARN_SHA)

    def test_board_and_status(self):
        report = self.report(board={}, status="weird")
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("camkey-board-undeclared", codes)
        self.assertIn("camkey-status-unknown", codes)

    def test_failed_status(self):
        codes = {f["code"] for f in
                 self.report(status="failed")
                 ["findings"]}
        self.assertIn("camkey-output-failed", codes)

    def test_no_keyframes_and_captions(self):
        report = self.report(keyframes=[], captions=[])
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("camkey-no-keyframes", codes)
        self.assertIn("camkey-caption-coverage", codes)

    def test_outside_and_containment_block(self):
        rows = keyframes()
        rows.insert(6, {"t_s": 13.0,
                        "centre": [2100, 540],
                        "zoom": 1.5, "label": "off",
                        "focus": [2100, 540]})
        codes = {f["code"] for f in
                 self.report(keyframes=rows)["findings"]}
        self.assertIn("camkey-keyframe-outside", codes)
        kf = [{"t_s": 0, "centre": [1500, 540],
               "zoom": 2.5, "label": "a",
               "focus": [300, 540]},
              {"t_s": 4, "centre": [1500, 540],
               "zoom": 2.5, "label": "b",
               "focus": [300, 540]}]
        report = self.report(
            keyframes=kf, duration_s=4.0,
            captions=[{"start_s": 0, "end_s": 4,
                       "text": "watch this"}])
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("camkey-containment", codes)

    def test_excessive_zoom_rotation_warn(self):
        rows = keyframes()
        rows[2]["zoom"] = 3.2
        rows[2]["rotation_deg"] = 20
        codes = {f["code"] for f in
                 self.report(keyframes=rows)["findings"]}
        self.assertIn("camkey-excessive-zoom", codes)
        self.assertIn("camkey-excessive-rotation", codes)

    def test_order_and_duplicate_warn(self):
        rows = keyframes()
        rows[1], rows[2] = rows[2], rows[1]
        rows.append(dict(rows[0]))
        req = camkey.camkey_compile(
            "dawn-demo", rows, 14.0,
            captions=captions())
        self.assertGreaterEqual(
            req["stats"]["out_of_order"], 1)
        self.assertGreaterEqual(
            req["stats"]["duplicate_times"], 1)
        codes = {f["code"] for f in
                 self.report(keyframes=rows)["findings"]}
        self.assertIn("camkey-out-of-order", codes)
        self.assertIn("camkey-duplicate-time", codes)

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                sha256="0" * 64)
        report = camkey.camkey_report(
            camkey.camkey_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("camkey-rendered-mismatch", codes)

    def test_waiver_exact_code_reason(self):
        rows = [dict(k, label="") for k in keyframes()]
        report = self.report(
            keyframes=rows,
            accepted=[{"code": "camkey-unlabelled",
                       "reason": "chapters not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["camkey-unlabelled"])

    def test_waiver_without_reason_errors(self):
        rows = [dict(k, label="") for k in keyframes()]
        report = self.report(
            keyframes=rows,
            accepted=[{"code": "camkey-unlabelled"}])
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("camkey-accept-no-reason", codes)

    def test_check_rejects_foreign_plan(self):
        with self.assertRaises(ValueError):
            camkey.camkey_check({"kind": "edgesettle"})

    def test_coverage_six(self):
        cov = camkey.camkey_coverage()
        self.assertEqual((cov["total"],
                          cov["enforced"]), (6, 6))
        self.assertEqual(cov["guarantees"][2],
                         "interpolated")

    def test_text(self):
        text = camkey.camkey_text(
            camkey.camkey_plan(bundle()))
        self.assertIn("SHIPS", text)


class CamkeyRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 301)
        self.assertIn("film.camkey", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "كاميرا إطارات مفتاحية بتخفيف ودوران "
            "وتركيز camkey")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.camkey", ids)

    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = camkey.HANDLERS["film.camkey"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["camkey_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = camkey.HANDLERS["film.camkey"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.camkey")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            camkey.HANDLERS["film.camkey"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/camkey_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 231)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["camkey_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["camkey_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["camkey_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["camkey_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
