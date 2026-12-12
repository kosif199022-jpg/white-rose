"""اختبارات بوابة film.camdirector (مخرج الكاميرا
والأقنعة، run141).

مسرح وأقنعة ولقطات وتعليقات إثبات القلم الحي
نفسها (director-demo: 3 عناصر مسرح، 3 أقنعة
2.39/9:16/1:1، لقطتان، 6 ثوانٍ عند 24fps)؛
حقائق الإثبات معاد إنتاجها: 5 إطارات مفتاحية،
144 إطارًا، أدنى هامش قناع 0.02631، تعليقات
100%، at(1.5) كاميرا [0.25, 1.6, 8.25] وبعد
26mm. التجميع 72110a75… والجيدة be954dcd…
والسيئة 03aa00db… (رخصة MIT وتعليقات فارغة،
خطآن) والتحذيرية 7631dfbd… (مسرح بلا عناوين)
وat(4.0) 933d7fe0… وSVG 754ca5b9… والفصول
f282625a… والبيان 055435dc… ومسار JSON
f3ad8ae1… وCSV 33ca1a4f… كلها مطابقة للقلم.
PNG الخام 7f150352… وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import camdirector, core

GOOD_SHA = ("be954dcd4fe3263ab467676aef96fc1139d2c"
            "05135c7262b28186c9a0fccb2ec")
BAD_SHA = ("03aa00dbd0afa76c884f6a444ba76a122f6bb2"
           "1372031d27f1407076f945e647")
WARN_SHA = ("7631dfbd0088569711481cc44b6eded69df218"
            "21afeb3d12c1715c7ee450d2c6")
COMPILE_SHA = ("72110a7539276e1d0fa10171be3461052059"
               "15c2ddf5d7bf652d3cf55069e23d")
AT_SHA = ("933d7fe04224f3c73f89eac74d19d26ad7a30208"
          "4e8ad670ecca0af38cecf3e1")
SVG_SHA = ("754ca5b9337985cae3724b2d02ae999d8cb778c"
           "cc3991e16c9cb05201054d142")
CHAPTERS_SHA = ("f282625a5e9c4022fa8c72e9aed8e49bb9c"
                "941533c2e57d4814f2b0ae9e4a190")
MANIFEST_SHA = ("055435dcad8e6e56d3fb08c4015a888c7cb"
                "8d29041d57f751bbccaced3b9cc73")
TRACK_JSON_SHA = ("f3ad8ae14a3e877313f47ff7a9b0ad6a18"
                  "641dda50b589597e8002d971404ae7")
TRACK_CSV_SHA = ("33ca1a4f1c914c3c92726d0761da6a3574a"
                 "ae370a65c88ac0700ec6c3cbbc7de")
PNG_SHA = ("7f150352b2fa8e8f1c4f186f351eb5ef7763058"
           "d54d87edc92c7cd963d8ce163")


def stage():
    return [
        {"id": "hero", "label": "hero on stage",
         "position": [-1, 0, 0], "height": 1.7,
         "radius": 0.35},
        {"id": "partner", "label": "partner on stage",
         "position": [1, 0, -0.5], "height": 1.65,
         "radius": 0.35},
        {"id": "table", "label": "table prop",
         "position": [0, 0, -1], "height": 0.9,
         "radius": 0.5}]


def masks():
    return [
        {"id": "wide", "label": "2.39 wide mask",
         "aspect": "2.39:1", "inset": 0.05},
        {"id": "vertical", "label": "9:16 vertical mask",
         "aspect": "9:16", "inset": 0.05},
        {"id": "square", "label": "1:1 square mask",
         "aspect": 1.0, "inset": 0.05}]


def shots():
    return [
        {"id": "s1", "label": "wide push in",
         "subjects": ["hero", "partner", "table"],
         "masks": ["wide", "vertical"],
         "duration_s": 3, "camera_keyframes": [
             {"t": 0, "position": [0, 1.6, 9],
              "look_at": [0, 0.9, 0], "focal_mm": 24,
              "easing": "smooth"},
             {"t": 3, "position": [0.5, 1.6, 7.5],
              "look_at": [0, 0.9, 0],
              "focal_mm": 28}]},
        {"id": "s2", "label": "hero close move",
         "subjects": ["hero"],
         "masks": ["wide", "square"],
         "duration_s": 3, "camera_keyframes": [
             {"t": 0, "position": [2.2, 1.6, 6.5],
              "look_at": [-1, 0.9, 0], "focal_mm": 32,
              "easing": "ease_out"},
             {"t": 1.5, "position": [1.9, 1.55, 6.2],
              "look_at": [-1, 0.9, 0], "focal_mm": 36,
              "easing": "smooth"},
             {"t": 3, "position": [1.6, 1.6, 6],
              "look_at": [-1, 0.9, 0],
              "focal_mm": 40}]}]


def captions():
    return [{"start_s": 0, "end_s": 3,
             "text": "they meet on stage"},
            {"start_s": 3, "end_s": 6,
             "text": "camera moves closer now"}]


def bundle(**over):
    data = {"board": {"name": "director-demo"},
            "licence": "contract-only",
            "title": "director-demo",
            "stage": stage(), "masks": masks(),
            "shots": shots(), "duration_s": 6.0,
            "fps": 24, "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            camdirector.camdirector_compile(
                data["title"], data["stage"],
                data["masks"], data["shots"],
                data["duration_s"], fps=data["fps"],
                captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("director-demo", stage(), masks(),
             shots(), 6.0),
            {"fps": 24, "captions": captions()})


def report_of(data):
    return camdirector.camdirector_report(
        camdirector.camdirector_plan(data))


def codes_of(data):
    return {f["code"] for f in
            camdirector.camdirector_check(
                camdirector.camdirector_plan(data))
            ["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class CamdirectorCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        req = camdirector.camdirector_compile(
            *args, **kwargs)
        self.assertEqual(req["sha256"], COMPILE_SHA)
        st = req["stats"]
        self.assertEqual(
            (st["stage"], st["masks"], st["shots"],
             st["keyframes"], st["total_frames"],
             st["shot_frames"]), (3, 3, 2, 5, 144, 144))
        self.assertEqual(st["out_of_mask"], [])
        self.assertEqual(st["out_of_frame"], [])
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["min_mask_margin"], 0.02631)

    def test_mask_rects(self):
        args, kwargs = args_kwargs()
        req = camdirector.camdirector_compile(
            *args, **kwargs)
        by_id = {m["id"]: m for m in req["masks"]}
        self.assertGreater(by_id["vertical"]["rect"][0],
                           0.35)
        self.assertGreater(by_id["wide"]["rect"][1],
                           0.15)
        self.assertLess(
            by_id["square"]["area_fraction"], 0.51)
        self.assertEqual(by_id["wide"]["aspect"], 2.39)

    def test_framing_samples(self):
        args, kwargs = args_kwargs()
        req = camdirector.camdirector_compile(
            *args, **kwargs)
        hero = req["shots"][0]["framing"][0]
        self.assertEqual(hero["subject"], "hero")
        self.assertTrue(hero["in_frame"])
        self.assertTrue(all(hero["masks"].values()))
        self.assertGreater(hero["frame_fraction"], 0.1)

    def test_move_metrics(self):
        args, kwargs = args_kwargs()
        req = camdirector.camdirector_compile(
            *args, **kwargs)
        self.assertAlmostEqual(
            req["shots"][0]["camera_path"], 1.581139,
            places=6)
        self.assertAlmostEqual(
            req["shots"][0]["zoom_ratio"], 28 / 24,
            places=6)
        self.assertGreater(
            req["stats"]["max_camera_speed"], 0)

    def test_at_lookup(self):
        args, kwargs = args_kwargs()
        hit = camdirector.camdirector_at(
            *args, 1.5, **kwargs)
        self.assertEqual(hit["camera"], [0.25, 1.6, 8.25])
        self.assertEqual(hit["focal_mm"], 26.0)
        hit = camdirector.camdirector_at(
            *args, 4.0, **kwargs)
        self.assertEqual(hit["shot"], "s2")
        self.assertEqual(hit["focal_mm"], 35.555556)
        self.assertEqual(report_sha(hit), AT_SHA)

    def test_at_end_and_range(self):
        args, kwargs = args_kwargs()
        last = camdirector.camdirector_at(
            *args, 6.0, **kwargs)
        self.assertEqual(last["shot"], "s2")
        for bad_t in (-1.0, 7.0):
            with self.assertRaises(ValueError):
                camdirector.camdirector_at(
                    *args, bad_t, **kwargs)

    def test_at_queue_gap(self):
        rows = shots()
        rows[1] = dict(rows[1], duration_s=2)
        with self.assertRaises(ValueError):
            camdirector.camdirector_at(
                "director-demo", stage(), masks(), rows,
                6.0, 5.5, fps=24, captions=captions())

    def test_easing_forms(self):
        for easing in ("linear", "smooth", "ease_in",
                       "ease_out"):
            rows = shots()
            rows[0]["camera_keyframes"][0]["easing"] = \
                easing
            req = camdirector.camdirector_compile(
                "t", stage(), masks(), rows, 6.0,
                captions=captions())
            self.assertEqual(
                req["stats"]["bad_keyframes"], [])

    def test_defaults_and_forms(self):
        rows = stage()
        rows[0] = {"id": "hero", "label": "hero",
                   "position": {"x": -1, "y": 0, "z": 0}}
        req = camdirector.camdirector_compile(
            "t", rows, masks(), shots(), 6.0,
            captions=captions())
        self.assertEqual(req["stage"][0]["height"], 1.7)
        self.assertEqual(req["stage"][0]["radius"], 0.35)

    def test_structural_refusals(self):
        args, kwargs = args_kwargs()
        for bad in (("",) + args[1:],
                    args[:4] + (0,)):
            with self.assertRaises(ValueError):
                camdirector.camdirector_compile(
                    *bad, **kwargs)
        with self.assertRaises(ValueError):
            camdirector.camdirector_compile(
                *args, fps=0, captions=kwargs["captions"])
        with self.assertRaises(ValueError):
            camdirector.camdirector_compile(
                *args, frame_aspect=0,
                captions=kwargs["captions"])
        with self.assertRaises(ValueError):
            camdirector.camdirector_compile(
                "t", "x", masks(), shots(), 6.0)

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            camdirector.camdirector_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            camdirector.camdirector_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            camdirector.camdirector_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_track_contents(self):
        args, kwargs = args_kwargs()
        track = camdirector.camdirector_track_json_text(
            *args, **kwargs)
        self.assertEqual(text_sha(track), TRACK_JSON_SHA)
        payload = json.loads(track)
        self.assertEqual(payload["total_frames"], 144)
        self.assertEqual(len(payload["frames"]), 144)
        self.assertEqual(payload["frames"][72]["shot"],
                         "s2")
        csv_text = camdirector.camdirector_track_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv_text),
                         TRACK_CSV_SHA)
        self.assertTrue(
            csv_text.splitlines()[0].startswith("frame,"))
        self.assertIn("72,3.000,s2", csv_text)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = camdirector.camdirector_png_bytes(
            *args, **kwargs)
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class CamdirectorGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"camdirector-licence",
             "camdirector-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        rows = stage()
        for row in rows:
            row["label"] = ""
        report = report_of(bundle(stage=rows))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_board_and_empty(self):
        codes = codes_of(bundle(
            board={}, stage=[], masks=[], shots=[]))
        self.assertIn("camdirector-board-undeclared",
                      codes)
        self.assertIn("camdirector-empty-stage", codes)

    def test_duplicate_id(self):
        rows = stage()
        rows[1] = dict(rows[1], id="hero")
        codes = codes_of(bundle(stage=rows,
                                captions=[]))
        self.assertIn("camdirector-duplicate-id", codes)
        self.assertIn("camdirector-caption-coverage",
                      codes)

    def test_bad_keyframe_and_focal(self):
        rows = shots()
        rows[0]["camera_keyframes"][0]["focal_mm"] = 2
        rows[1]["camera_keyframes"][0]["easing"] = \
            "bounce"
        codes = codes_of(bundle(shots=rows))
        self.assertIn("camdirector-bad-focal", codes)
        self.assertIn("camdirector-bad-keyframe", codes)

    def test_unknown_refs(self):
        rows = shots()
        rows[0] = dict(rows[0],
                       subjects=["hero", "ghost"],
                       masks=["wide", "imax"])
        codes = codes_of(bundle(shots=rows))
        self.assertIn("camdirector-unknown-subject",
                      codes)
        self.assertIn("camdirector-unknown-mask", codes)

    def test_out_of_mask(self):
        rows = masks()
        rows[1] = dict(rows[1], aspect="9:21")
        self.assertIn("camdirector-out-of-mask",
                      codes_of(bundle(masks=rows)))

    def test_out_of_frame(self):
        rows = shots()
        for key in rows[1]["camera_keyframes"]:
            key["look_at"] = [8, 0.9, 0]
        self.assertIn("camdirector-out-of-frame",
                      codes_of(bundle(shots=rows)))

    def test_queue_gap_and_overlap(self):
        rows = shots()
        rows[1] = dict(rows[1], start_s=3.5)
        self.assertIn("camdirector-shot-queue",
                      codes_of(bundle(shots=rows)))
        rows = shots()
        rows[1] = dict(rows[1], duration_s=2)
        self.assertIn("camdirector-shot-queue",
                      codes_of(bundle(shots=rows)))

    def test_timeline_outside(self):
        rows = shots()
        rows[0]["camera_keyframes"].append(
            {"t": 4, "position": [0, 1.6, 7],
             "look_at": [0, 0.9, 0], "focal_mm": 28})
        self.assertIn("camdirector-timeline-outside",
                      codes_of(bundle(shots=rows)))

    def test_fast_and_zoom_warn(self):
        rows = shots()
        rows[0]["camera_keyframes"][1]["position"] = \
            [12, 1.6, 7.5]
        rows[0]["camera_keyframes"][1]["focal_mm"] = 80
        codes = codes_of(bundle(shots=rows))
        self.assertIn("camdirector-fast-camera", codes)
        self.assertIn("camdirector-big-zoom", codes)

    def test_unused_and_small_warn(self):
        rows = stage() + [
            {"id": "extra", "label": "extra prop",
             "position": [-6, 0, -4], "height": 1.0,
             "radius": 0.3}]
        shot_rows = shots()
        shot_rows[0]["camera_keyframes"][0][
            "focal_mm"] = 8
        shot_rows[0]["camera_keyframes"][1][
            "focal_mm"] = 8
        codes = codes_of(bundle(stage=rows,
                                shots=shot_rows))
        self.assertIn("camdirector-unused", codes)
        self.assertIn("camdirector-small-subject", codes)

    def test_fast_caption_warn(self):
        caps = [{"start_s": 0, "end_s": 6,
                 "text": "one two three four five six "
                         "seven eight nine ten eleven "
                         "twelve thirteen fourteen "
                         "fifteen sixteen seventeen "
                         "eighteen nineteen twenty "
                         "twentyone twentytwo "
                         "twentythree twentyfour "
                         "twentyfive"}]
        self.assertIn("camdirector-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        self.assertIn("camdirector-rendered-mismatch",
                      codes_of(data))
        data = bundle()
        del data["rendered"]
        report = report_of(data)
        self.assertFalse(report["complete"])
        self.assertFalse(report["camdirector_ready"])

    def test_status_and_invalid_input(self):
        self.assertIn("camdirector-output-failed",
                      codes_of(bundle(status="failed")))
        self.assertIn("camdirector-status-unknown",
                      codes_of(bundle(status="weird")))
        self.assertIn("camdirector-invalid-input",
                      codes_of(bundle(title="")))

    def test_waiver(self):
        rows = stage()
        for row in rows:
            row["label"] = ""
        data = bundle(stage=rows, accepted=[
            {"code": "camdirector-unlabelled",
             "reason": "labels in host"}])
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = camdirector.camdirector_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(cov["guarantees"], [
            "declared", "stage", "camera", "masks",
            "shots", "track", "captioned"])

    def test_text_and_check(self):
        plan = camdirector.camdirector_plan(bundle())
        check = camdirector.camdirector_check(plan)
        self.assertTrue(check["ok"])
        self.assertIn(
            "SHIPS", camdirector.camdirector_text(plan))

    def test_handler_measure_and_declared(self):
        out = camdirector.HANDLERS["film.camdirector"](
            {"board": {"name": "director-demo"},
             "licence": "contract-only",
             "title": "director-demo",
             "stage": stage(), "masks": masks(),
             "shots": shots(), "duration_s": 6.0,
             "fps": 24, "captions": captions()})
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rendered"]["sha256"],
                         COMPILE_SHA)
        out = camdirector.HANDLERS["film.camdirector"](
            bundle())
        self.assertEqual(out["mode"], "declared")

    def test_handler_rejects(self):
        with self.assertRaises(ValueError):
            camdirector.HANDLERS["film.camdirector"]("x")
        with self.assertRaises(ValueError):
            camdirector.HANDLERS["film.camdirector"](
                {"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/camdirector_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 263)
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
            report_sha(demo["camdirector_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["camdirector_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["camdirector_failure"]),
            BAD_SHA)


class CamdirectorRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.camdirector",
                      camdirector.HANDLERS)
        self.assertIn("film.camdirector",
                      camdirector.INFO)
        if "film.camdirector" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 362)
            plan = core.plan(
                "مخرج كاميرا أقنعة تأطير مسرح مسار "
                "كاميرا camdirector masks framing "
                "track focal")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.camdirector", ids)


class CamdirectorExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        out = camdirector.camdirector_compile(
            "t", stage(), masks(), shots(), 6.0,
            captions=captions()[:1])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_focal_boundaries(self):
        for focal, bad in ((8, []), (300, []),
                           (7.9, ["s1@0.0"]),
                           (301, ["s1@0.0"])):
            rows = shots()
            rows[0]["camera_keyframes"][0][
                "focal_mm"] = focal
            out = camdirector.camdirector_compile(
                "t", stage(), masks(), rows, 6.0,
                captions=captions())
            self.assertEqual(
                out["stats"]["bad_focal"], bad)

    def test_bad_stage_and_no_keyframes(self):
        rows = stage() + [{"id": "ghost",
                           "label": "ghost prop",
                           "position": [0, 0, -2],
                           "height": 0}]
        shot_rows = shots()
        shot_rows[1]["camera_keyframes"] = []
        out = camdirector.camdirector_compile(
            "t", rows, masks(), shot_rows, 6.0,
            captions=captions())
        self.assertEqual(out["stats"]["bad_stage"],
                         ["ghost"])
        self.assertIn("ghost", out["stats"]["unused"])
        self.assertIn("s2:none",
                      out["stats"]["bad_keyframes"])

    def test_declared_start_tiling(self):
        rows = shots()
        rows[0]["start_s"] = 0
        rows[1]["start_s"] = 3
        out = camdirector.camdirector_compile(
            "t", stage(), masks(), rows, 6.0,
            captions=captions())
        self.assertEqual(out["stats"]["queue_issues"],
                         [])

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)


if __name__ == "__main__":
    unittest.main()
