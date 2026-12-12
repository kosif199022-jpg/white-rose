"""اختبارات بوابة film.foleychamber (غرفة الفولي،
run142).

مصادر وإشارات وتعليقات إثبات القلم الحي نفسها
(foley-demo: 3 مصادر، 3 إشارات، 6 ثوانٍ عند
24fps، غرفة افتراضية 6x8م وصدى 0.18/0.45)؛
حقائق الإثبات معاد إنتاجها: 6 إطارات مفتاحية،
144 إطارًا، ذروة مكس 0.688279، نشطان كحد أقصى،
تعليقات 100%، at(2.5) إطار 60. التجميع
ff665e60… والجيدة d4c572d4… والسيئة 9f846bbc…
(رخصة MIT وتعليقات فارغة، خطآن) والتحذيرية
5209beeb… (مصادر بلا عناوين) وat(2.5)
95894380… وSVG 299d9d9a… والفصول 8d4f7c23…
والبيان 58b0587f… ومسار JSON 0eab3722… وCSV
c7457821… كلها مطابقة للقلم. PNG الخام
ca95a11f… وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, foleychamber

GOOD_SHA = ("d4c572d4e2c9f65469ac6495ee0c91ca0109a3"
            "07413f3f64131209c055cf9b6d")
BAD_SHA = ("9f846bbcb32ef1edc9a7b4ee77d866b45f1926"
           "3569b6a21991dfd4a90b7ef3da")
WARN_SHA = ("5209beeb16414e7b70afb6a8366da72a7dbed6"
            "baa65a28ffd06292577713d287")
COMPILE_SHA = ("ff665e60c3650c2f6942644b6ad3ede3cf4"
               "194b62b635d614d69632b69d35ae9")
AT_SHA = ("95894380485d10e7cfd6cb16cc2309f993f3234"
          "1e9de744917404512f674f11e")
SVG_SHA = ("299d9d9a86ab8fa684868bcc617434f9de5ff7"
           "408b304d9b628bb2a05d75101c")
CHAPTERS_SHA = ("8d4f7c23c66eb00c018de4a020410ac3a17"
                "303f09cfd2c6650b5d9799f3fe0de")
MANIFEST_SHA = ("58b0587f3aa8450edbb4fcfb9fbe8634e78"
                "f4cc807dbeefec1be92a46e83c1ee")
TRACK_JSON_SHA = ("0eab37221d85b751c548f10be06f5e20e"
                  "2aef8e5f4a190a202ed429bd4e13dcc")
TRACK_CSV_SHA = ("c745782107063ccfa5423b7a93c478123c"
                 "2867d9167c9546004182fb3a31fee8")
PNG_SHA = ("ca95a11f5f59c5ec4b4f3b973df732d62719ab"
           "e94262ee46cb72dd21939a8414")


def sources():
    return [
        {"id": "squeak", "label": "cabinet squeak",
         "kind": "foley", "gain": 0.7},
        {"id": "steps", "label": "footsteps",
         "kind": "foley", "gain": 0.6},
        {"id": "bell", "label": "small bell",
         "kind": "prop", "gain": 0.5}]


def cues():
    return [
        {"id": "c1", "label": "squeak crosses",
         "source": "squeak", "start_s": 0,
         "duration_s": 3, "keyframes": [
             {"t": 0, "x": 1, "y": 6, "door": 0.2},
             {"t": 3, "x": 4, "y": 3, "door": 1.0}]},
        {"id": "c2", "label": "steps approach",
         "source": "steps", "start_s": 2,
         "duration_s": 3, "keyframes": [
             {"t": 0, "x": 5, "y": 7, "door": 0.5},
             {"t": 3, "x": 3.4, "y": 2, "door": 1.0}]},
        {"id": "c3", "label": "bell by door",
         "source": "bell", "start_s": 4.2,
         "duration_s": 1, "keyframes": [
             {"t": 0, "x": 3, "y": 7.5, "door": 0.8},
             {"t": 1, "x": 2.6, "y": 6.5,
              "door": 1.0}]}]


def captions():
    return [{"start_s": 0, "end_s": 3,
             "text": "a squeak crosses the room"},
            {"start_s": 3, "end_s": 6,
             "text": "steps approach the door"}]


def bundle(**over):
    data = {"board": {"name": "foley-demo"},
            "licence": "contract-only",
            "title": "foley-demo",
            "sources": sources(), "cues": cues(),
            "duration_s": 6.0, "fps": 24,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            foleychamber.foleychamber_compile(
                data["title"], data["sources"],
                data["cues"], data["duration_s"],
                fps=data["fps"],
                chamber=data.get("chamber"),
                captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("foley-demo", sources(), cues(), 6.0),
            {"fps": 24, "captions": captions()})


def report_of(data):
    return foleychamber.foleychamber_report(
        foleychamber.foleychamber_plan(data))


def codes_of(data):
    return {f["code"] for f in
            foleychamber.foleychamber_check(
                foleychamber.foleychamber_plan(data))
            ["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class FoleychamberCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        req = foleychamber.foleychamber_compile(
            *args, **kwargs)
        self.assertEqual(req["sha256"], COMPILE_SHA)
        st = req["stats"]
        self.assertEqual(
            (st["sources"], st["cues"], st["keyframes"],
             st["total_frames"], st["max_active"]),
            (3, 3, 6, 144, 2))
        self.assertEqual(st["clipping"], [])
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["mix_peak"], 0.688279)

    def test_pan_and_echo(self):
        args, kwargs = args_kwargs()
        req = foleychamber.foleychamber_compile(
            *args, **kwargs)
        c1 = req["cues"][0]
        self.assertLess(c1["pan_range"][0], 0)
        self.assertGreater(c1["pan_range"][1], 0)
        self.assertEqual(len(c1["echo_taps"]), 3)
        self.assertEqual(c1["echo_taps"][0]["delay_s"],
                         0.18)
        self.assertLess(c1["samples"][0]["brightness"],
                        c1["samples"][-1]["brightness"])

    def test_at_lookup(self):
        args, kwargs = args_kwargs()
        hit = foleychamber.foleychamber_at(
            *args, 2.5, **kwargs)
        self.assertEqual(hit["frame"], 60)
        self.assertEqual(
            [a["cue"] for a in hit["active"]],
            ["c1", "c2"])
        self.assertEqual(report_sha(hit), AT_SHA)

    def test_at_end_and_range(self):
        args, kwargs = args_kwargs()
        last = foleychamber.foleychamber_at(
            *args, 6.0, **kwargs)
        self.assertEqual(last["frame"], 143)
        for bad_t in (-1.0, 7.0):
            with self.assertRaises(ValueError):
                foleychamber.foleychamber_at(
                    *args, bad_t, **kwargs)

    def test_chamber_defaults(self):
        args, kwargs = args_kwargs()
        req = foleychamber.foleychamber_compile(
            *args, **kwargs)
        self.assertEqual(req["chamber"]["width_m"], 6.0)
        self.assertEqual(req["chamber"]["listener"],
                         [3.0, 0.0])
        self.assertEqual(req["chamber"]["door_x"], 3.0)

    def test_structural_refusals(self):
        args, kwargs = args_kwargs()
        for bad in (("",) + args[1:],
                    args[:3] + (0,)):
            with self.assertRaises(ValueError):
                foleychamber.foleychamber_compile(
                    *bad, **kwargs)
        with self.assertRaises(ValueError):
            foleychamber.foleychamber_compile(
                *args, fps=0, captions=kwargs["captions"])
        with self.assertRaises(ValueError):
            foleychamber.foleychamber_compile(
                "t", "x", cues(), 6.0)
        with self.assertRaises(ValueError):
            foleychamber.foleychamber_compile(
                "t", sources(), cues(), 6.0,
                chamber="x")

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            foleychamber.foleychamber_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            foleychamber.foleychamber_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            foleychamber.foleychamber_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_track_contents(self):
        args, kwargs = args_kwargs()
        track = foleychamber.foleychamber_track_json_text(
            *args, **kwargs)
        self.assertEqual(text_sha(track), TRACK_JSON_SHA)
        payload = json.loads(track)
        self.assertEqual(len(payload["frames"]), 144)
        self.assertEqual(payload["frames"][60]["active"],
                         ["c1", "c2"])
        csv_text = \
            foleychamber.foleychamber_track_csv_text(
                *args, **kwargs)
        self.assertEqual(text_sha(csv_text),
                         TRACK_CSV_SHA)
        self.assertIn("60,2.500,c1+c2", csv_text)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = foleychamber.foleychamber_png_bytes(
            *args, **kwargs)
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class FoleychamberGateTests(unittest.TestCase):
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
            {"foleychamber-licence",
             "foleychamber-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        rows = sources()
        for row in rows:
            row["label"] = ""
        report = report_of(bundle(sources=rows))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_board_and_empty(self):
        codes = codes_of(bundle(board={}, sources=[],
                                cues=[]))
        self.assertIn("foleychamber-board-undeclared",
                      codes)
        self.assertIn("foleychamber-empty-chamber",
                      codes)

    def test_duplicate_id(self):
        rows = sources()
        rows[1] = dict(rows[1], id="squeak")
        self.assertIn("foleychamber-duplicate-id",
                      codes_of(bundle(sources=rows)))

    def test_bad_chamber(self):
        codes = codes_of(bundle(chamber={
            "width_m": 6, "depth_m": 8,
            "echo_s": 0.18, "echo_decay": 1.5}))
        self.assertIn("foleychamber-bad-chamber", codes)

    def test_bad_keyframe(self):
        rows = cues()
        rows[0]["keyframes"][1]["door"] = 2.0
        self.assertIn("foleychamber-bad-keyframe",
                      codes_of(bundle(cues=rows)))

    def test_unknown_source(self):
        rows = cues()
        rows[0] = dict(rows[0], source="ghost")
        self.assertIn("foleychamber-unknown-source",
                      codes_of(bundle(cues=rows)))

    def test_out_of_chamber(self):
        rows = cues()
        rows[0]["keyframes"][0]["x"] = 99
        self.assertIn("foleychamber-out-of-chamber",
                      codes_of(bundle(cues=rows)))

    def test_clipping(self):
        src = sources()
        for row in src:
            row["gain"] = 1.5
        rows = cues()
        for cue in rows:
            for key in cue["keyframes"]:
                key["x"], key["y"] = 3, 0.5
                key["gain"] = 1.5
                key["door"] = 1.0
        self.assertIn(
            "foleychamber-clipping",
            codes_of(bundle(sources=src, cues=rows)))

    def test_timeline_outside(self):
        rows = cues()
        rows[2] = dict(rows[2], start_s=5.5)
        self.assertIn("foleychamber-timeline-outside",
                      codes_of(bundle(cues=rows)))

    def test_fast_and_muffled_warn(self):
        rows = cues()
        rows[0]["keyframes"] = [
            {"t": 0, "x": 0, "y": 0, "door": 0.0},
            {"t": 1, "x": 6, "y": 8, "door": 0.0},
            {"t": 3, "x": 6, "y": 8, "door": 0.0}]
        codes = codes_of(bundle(cues=rows))
        self.assertIn("foleychamber-fast-move", codes)
        self.assertIn("foleychamber-muffled", codes)

    def test_unused_and_quiet_warn(self):
        src = sources() + [
            {"id": "extra", "label": "extra prop",
             "kind": "prop", "gain": 0.5}]
        rows = cues()
        for key in rows[2]["keyframes"]:
            key["gain"] = 0.01
        codes = codes_of(bundle(sources=src, cues=rows))
        self.assertIn("foleychamber-unused", codes)
        self.assertIn("foleychamber-quiet", codes)

    def test_echo_tail_warn(self):
        rows = cues()
        rows[2] = dict(rows[2], start_s=5.0)
        self.assertIn("foleychamber-echo-tail",
                      codes_of(bundle(cues=rows)))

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
        self.assertIn("foleychamber-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        self.assertIn("foleychamber-rendered-mismatch",
                      codes_of(data))
        data = bundle()
        del data["rendered"]
        report = report_of(data)
        self.assertFalse(report["complete"])
        self.assertFalse(report["foleychamber_ready"])

    def test_status_and_invalid_input(self):
        self.assertIn("foleychamber-output-failed",
                      codes_of(bundle(status="failed")))
        self.assertIn("foleychamber-status-unknown",
                      codes_of(bundle(status="weird")))
        self.assertIn("foleychamber-invalid-input",
                      codes_of(bundle(title="")))

    def test_waiver(self):
        rows = sources()
        for row in rows:
            row["label"] = ""
        data = bundle(sources=rows, accepted=[
            {"code": "foleychamber-unlabelled",
             "reason": "labels in host"}])
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = foleychamber.foleychamber_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(cov["guarantees"], [
            "declared", "sources", "chamber",
            "movement", "stereo", "mix", "captioned"])

    def test_text_and_check(self):
        plan = foleychamber.foleychamber_plan(bundle())
        check = foleychamber.foleychamber_check(plan)
        self.assertTrue(check["ok"])
        self.assertIn(
            "SHIPS",
            foleychamber.foleychamber_text(plan))

    def test_handler_measure_and_declared(self):
        out = foleychamber.HANDLERS["film.foleychamber"](
            {"board": {"name": "foley-demo"},
             "licence": "contract-only",
             "title": "foley-demo",
             "sources": sources(), "cues": cues(),
             "duration_s": 6.0, "fps": 24,
             "captions": captions()})
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rendered"]["sha256"],
                         COMPILE_SHA)
        out = foleychamber.HANDLERS["film.foleychamber"](
            bundle())
        self.assertEqual(out["mode"], "declared")

    def test_handler_rejects(self):
        with self.assertRaises(ValueError):
            foleychamber.HANDLERS["film.foleychamber"](
                "x")
        with self.assertRaises(ValueError):
            foleychamber.HANDLERS["film.foleychamber"](
                {"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/foleychamber_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 264)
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
            report_sha(demo["foleychamber_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["foleychamber_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["foleychamber_failure"]),
            BAD_SHA)


class FoleychamberRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.foleychamber",
                      foleychamber.HANDLERS)
        self.assertIn("film.foleychamber",
                      foleychamber.INFO)
        if "film.foleychamber" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 377)
            plan = core.plan(
                "فولي غرفة صدى باب بان ستيريو "
                "foleychamber foley chamber echo "
                "stereo pan")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.foleychamber", ids)


class FoleychamberExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        out = foleychamber.foleychamber_compile(
            "t", sources(), cues(), 6.0,
            captions=captions()[:1])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_gain_boundaries(self):
        for gain, bad in ((1.5, []), (0.1, []),
                          (0, ["squeak"]),
                          (1.6, ["squeak"])):
            rows = sources()
            rows[0]["gain"] = gain
            out = foleychamber.foleychamber_compile(
                "t", rows, cues(), 6.0,
                captions=captions())
            self.assertEqual(
                out["stats"]["bad_sources"], bad)

    def test_no_keyframes(self):
        rows = cues()
        rows[0]["keyframes"] = []
        out = foleychamber.foleychamber_compile(
            "t", sources(), rows, 6.0,
            captions=captions())
        self.assertIn("c1", out["stats"]["bad_keyframes"])

    def test_custom_chamber(self):
        out = foleychamber.foleychamber_compile(
            "t", sources(), cues(), 6.0,
            chamber={"width_m": 10, "depth_m": 12,
                     "echo_s": 0.3, "echo_decay": 0.2,
                     "door_x": 5},
            captions=captions())
        self.assertEqual(out["chamber"]["listener"],
                         [5.0, 0.0])
        self.assertEqual(
            out["cues"][0]["echo_taps"][0]["delay_s"],
            0.3)

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)


if __name__ == "__main__":
    unittest.main()
