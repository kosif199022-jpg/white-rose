"""اختبارات بوابة film.liveface (وجه الحديث
الحي المتدفق، run167).

ورقة إثبات القلم الحي نفسها (liveface-demo:
121 إطارًا، 10fps، 12 ثانية، استباق 80ms،
كمون 60/150ms على الجهاز، رمش 3 أحداث
15/دقيقة، عدم تطابق 0%، مجسّات 3/3، تعليقات
100%)؛ حقائق الإثبات معاد إنتاجها: عند 2.02
الإطار f21 مهيمن aa زمن فم 2.1، جاهز للشحن.
التجميع 64ce38c8… والجيدة befc49f1… والسيئة
a1cf16ad… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية e3dc2f0b… (إطار أخير بلا وسم)
وat 2.02 ‏987e5571… وSVG ‏4ef23dd3… والفصول
2c6f1804… والبيان ec9cb2da… وتصدير JSON
‏75fe02f7… وCSV ‏10dc5a50… وتقرير القلم
84a8d922… وdemo القلم 5ca2e8c6… كلها مطابقة
للقلم. PNG الخام 1958ae13… وورقة القلم
المنشورة مركّبة e6d11134….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, liveface

GOOD_SHA = ("befc49f1dcabca4ecd1716fb997f3bb2d87"
            "faca2f864bb3a64e568dc5bfe2284")
BAD_SHA = ("a1cf16adc0cf5979c2449e3321b6281f6f6"
           "ec24d6573b4be106a26f8270a1943")
WARN_SHA = ("e3dc2f0b010497beea2e6ed89754c1732e08"
            "606d2f9d829e0ee14ca95d17acac")
COMPILE_SHA = ("64ce38c865f11d4b66d0965fa2c862e2c7"
               "f30a3014230ae3883475de710b7576")
AT_SHA = ("987e5571aac40830bd7037c6898ea357f71ac"
          "6253e7d989a1643a393e5a89798")
SVG_SHA = ("4ef23dd345f39d1540eb81014c594ebf80fc1"
           "c4aca7234ca66498c89420c451a")
CHAPTERS_SHA = ("2c6f18048476ef45100b0c051919d5db00"
                "8ea42a0cf252a4f48fb720c5c428b0")
MANIFEST_SHA = ("ec9cb2da5e8cb89bd5fc938f7302203762"
                "b49943573f09c29b7124d8e887744c")
EXPORT_JSON_SHA = ("75fe02f74249ab649ac068787b817197"
                   "970cd7b5d40440e0d5d04f2b109566af")
EXPORT_CSV_SHA = ("10dc5a5069ab0736156775191d11f6e46"
                  "a2e2114311463a82ab525472b38cff9")
PNG_SHA = ("1958ae13d9b67333d4a366195f84f057004af"
           "01510d5873d569cd520c31e3593")


def frames():
    cycle = ["aa", "E", "I", "O", "U", "aa", "E",
             "PP"]
    rows = []
    for i in range(121):
        shape = cycle[i % len(cycle)]
        rows.append({
            "id": "f%d" % i, "label": "Frame %d" % i,
            "t_s": round(i * 0.1, 6),
            "visemes": {shape: 0.8, "sil": 0.2},
            "blink": 0.9 if i in (30, 31, 70, 71,
                                  110) else 0.05,
            "brow": 0.2 if i % 16 < 8 else -0.1,
            "gaze": [0.1, 0.0],
            "audio_rms": 0.01 if shape == "PP"
            else 0.3})
    return rows


def probes():
    return [{"t_s": 0.02, "expect_viseme": "E"},
            {"t_s": 2.02, "expect_viseme": "aa"},
            {"t_s": 6.02, "expect_viseme": "aa"}]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "the harbour wakes at dawn"},
            {"start_s": 6, "end_s": 12,
             "text": "every line tells a story"}]


def bundle(**over):
    data = {"board": {"name": "liveface-demo"},
            "licence": "contract-only",
            "title": "liveface-demo",
            "frames": frames(), "duration_s": 12.0,
            "probes": probes(),
            "captions": captions(), "fps": 10,
            "anticipation_ms": 80, "smoothing": 0.5,
            "latency_ms": 60, "max_latency_ms": 150,
            "on_device": True,
            "server_required": False,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            liveface.liveface_compile(
                data["title"], data["frames"],
                data["duration_s"],
                **liveface._liveface_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("liveface-demo", frames(), 12.0),
            {"probes": probes(),
             "captions": captions(), "fps": 10,
             "anticipation_ms": 80, "smoothing": 0.5,
             "latency_ms": 60, "max_latency_ms": 150,
             "on_device": True,
             "server_required": False})


def report_of(data):
    return liveface.liveface_report(
        liveface.liveface_plan(data))


def codes_of(data):
    return {f["code"] for f in
            liveface.liveface_check(
                liveface.liveface_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class LivefaceCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = liveface.liveface_compile(
            *args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["frames"], 121)
        self.assertEqual(st["blink_events"], 3)
        self.assertEqual(st["blink_rate_per_min"],
                         15.0)
        self.assertEqual(st["sync_mismatch_share"],
                         0.0)
        self.assertEqual(st["probes_passed"], 3)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_viseme_mix_and_mouth(self):
        args, kwargs = args_kwargs()
        out = liveface.liveface_compile(
            *args, **kwargs)
        st = out["stats"]
        self.assertEqual(st["viseme_mix"]["aa"], 31)
        self.assertEqual(st["viseme_mix"]["PP"], 15)
        self.assertEqual(st["mouth_open_max"], 0.8)
        self.assertEqual(st["mouth_open_mean"],
                         0.507438)
        self.assertEqual(
            out["latency_headroom_ms"], 90.0)

    def test_at_202_state(self):
        args, kwargs = args_kwargs()
        hit = liveface.liveface_at(
            *args, 2.02, **kwargs)
        self.assertEqual(report_sha(hit), AT_SHA)
        self.assertEqual(hit["frame"], "f21")
        self.assertEqual(hit["dominant"], "aa")
        self.assertEqual(hit["mouth_t_s"], 2.1)
        self.assertEqual(hit["mouth_open"], 0.8)

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        first = liveface.liveface_at(
            *args, 5.37, **kwargs)
        liveface.liveface_at(*args, 1.0, **kwargs)
        again = liveface.liveface_at(
            *args, 5.37, **kwargs)
        self.assertEqual(first, again)

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            liveface.liveface_at(
                *args, 13.0, **kwargs)
        with self.assertRaises(ValueError):
            liveface.liveface_at(
                *args, -1.0, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            liveface.liveface_compile("", frames(),
                                      12.0)
        with self.assertRaises(ValueError):
            liveface.liveface_compile(
                "t", frames(), 0)
        with self.assertRaises(ValueError):
            liveface.liveface_compile(
                "t", "nope", 12.0)
        with self.assertRaises(ValueError):
            liveface.liveface_compile(
                "t", ["nope"], 12.0)

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            liveface.liveface_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            liveface.liveface_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            liveface.liveface_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            liveface.liveface_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            liveface.liveface_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_sheet_contents(self):
        args, kwargs = args_kwargs()
        payload = json.loads(
            liveface.liveface_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["frames"], 121)
        self.assertEqual(payload["blink_events"], 3)
        self.assertTrue(payload["ship_ready"])
        csv_text = liveface.liveface_export_csv_text(
            *args, **kwargs)
        self.assertIn("f21,Frame 21,2.1,aa,0.8",
                      csv_text)
        svg = liveface.liveface_svg_text(
            *args, **kwargs)
        self.assertIn('id="frame-f120"', svg)
        self.assertIn('id="blink-f30"', svg)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = liveface.liveface_png_bytes(
            *args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class LivefaceGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["ok"])
        self.assertTrue(report["liveface_ready"])

    def test_bad_report(self):
        report = report_of(bundle(
            licence="MIT", captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertFalse(report["liveface_ready"])

    def test_warn_report(self):
        rows = frames()
        rows[-1]["label"] = ""
        report = report_of(bundle(frames=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["liveface_ready"])

    def test_sync_mismatch_blocks(self):
        rows = frames()
        for row in rows:
            row["visemes"] = {"PP": 0.8, "sil": 0.2}
            row["audio_rms"] = 0.3
        self.assertIn("liveface-sync-mismatch",
                      codes_of(bundle(frames=rows)))

    def test_stream_blocked(self):
        self.assertIn("liveface-stream-blocked",
                      codes_of(bundle(
                          server_required=True)))
        self.assertIn("liveface-stream-blocked",
                      codes_of(bundle(
                          on_device=False)))
        self.assertIn("liveface-stream-blocked",
                      codes_of(bundle(
                          latency_ms=200)))

    def test_probe_mismatch_and_unknown_block(self):
        bad = [{"t_s": 2.02, "expect_viseme": "PP"}]
        self.assertIn("liveface-probe-mismatch",
                      codes_of(bundle(probes=bad)))
        unknown = [{"t_s": 2.02,
                    "expect_viseme": "XX"}]
        self.assertIn("liveface-unknown-ref",
                      codes_of(bundle(
                          probes=unknown)))

    def test_held_shut_blocks(self):
        rows = frames()
        for row in rows[10:20]:
            row["blink"] = 0.9
        self.assertIn("liveface-held-shut",
                      codes_of(bundle(frames=rows)))

    def test_bad_weights_block(self):
        rows = frames()
        rows[1]["visemes"] = {"aa": 0.9, "E": 0.9}
        self.assertIn("liveface-bad-input",
                      codes_of(bundle(frames=rows)))
        rows = frames()
        rows[1]["visemes"] = {"XX": 0.5}
        self.assertIn("liveface-bad-input",
                      codes_of(bundle(frames=rows)))

    def test_duplicate_and_outside_block(self):
        rows = frames()
        rows[8]["id"] = "f0"
        self.assertIn("liveface-duplicate-id",
                      codes_of(bundle(frames=rows)))
        rows = frames()
        rows[8]["t_s"] = 0.0
        self.assertIn("liveface-duplicate-time",
                      codes_of(bundle(frames=rows)))
        rows = frames()
        rows[8]["t_s"] = 99.0
        self.assertIn("liveface-outside",
                      codes_of(bundle(frames=rows)))

    def test_bad_item_and_format_block(self):
        rows = frames()
        rows[1]["blink"] = 2.0
        self.assertIn("liveface-bad-input",
                      codes_of(bundle(frames=rows)))
        self.assertIn("liveface-format", codes_of(
            bundle(anticipation_ms=300)))
        self.assertIn("liveface-format", codes_of(
            bundle(smoothing=2.0)))
        self.assertIn("liveface-empty", codes_of(
            bundle(frames=[])))

    def test_warnings(self):
        rows = frames()
        rows[1]["label"] = "Frame 0"
        self.assertIn("liveface-duplicate-label",
                      codes_of(bundle(frames=rows)))
        rows = list(reversed(frames()))
        self.assertIn("liveface-unsorted",
                      codes_of(bundle(frames=rows)))
        self.assertIn(
            "liveface-anticipation-high",
            codes_of(bundle(anticipation_ms=200)))
        self.assertIn("liveface-latency-tight",
                      codes_of(bundle(
                          latency_ms=140)))

    def test_no_blink_and_dropped_warn(self):
        rows = frames()
        for row in rows:
            row["blink"] = 0.05
        self.assertIn("liveface-no-blink",
                      codes_of(bundle(frames=rows)))
        rows = frames()[::10]
        self.assertIn("liveface-dropped",
                      codes_of(bundle(frames=rows)))

    def test_timeline_and_fast_caption(self):
        caps = [{"start_s": 10, "end_s": 99,
                 "text": "late"}]
        self.assertIn("liveface-timeline-outside",
                      codes_of(bundle(captions=caps)))
        fast = [{"start_s": 0, "end_s": 12,
                 "text": "word " * 200}]
        self.assertIn("liveface-fast-caption",
                      codes_of(bundle(captions=fast)))

    def test_board_and_status_block(self):
        self.assertIn("liveface-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("liveface-output-failed",
                      codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        self.assertIn("liveface-invalid-input",
                      codes_of(bundle(duration_s=0)))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("liveface-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT")
        data["accepted"] = [{
            "code": "liveface-licence",
            "reason": "owner accepted"}]
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = liveface.liveface_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(cov["guarantees"], [
            "declared", "frames", "visemes", "sync",
            "behaviour", "stream", "exports"])

    def test_text_and_check(self):
        plan = liveface.liveface_plan(bundle())
        text = liveface.liveface_text(plan)
        self.assertIn("SHIPS", text)
        check = liveface.liveface_check(plan)
        self.assertTrue(check["liveface_ready"])
        self.assertTrue(check["complete"])
        self.assertTrue(check["liveface_verified"])

    def test_handler_measure_and_declared(self):
        handler = liveface.HANDLERS["film.liveface"]
        measured = handler({
            "board": {"name": "liveface-demo"},
            "licence": "contract-only",
            "title": "liveface-demo",
            "frames": frames(), "duration_s": 12.0,
            "probes": probes(),
            "captions": captions(), "fps": 10})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["liveface_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertEqual(declared["capability"],
                         "film.liveface")

    def test_handler_rejects(self):
        handler = liveface.HANDLERS["film.liveface"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/liveface_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 289)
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
            report_sha(demo["liveface_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["liveface_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["liveface_failure"]),
            BAD_SHA)


class LivefaceRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.liveface",
                      liveface.HANDLERS)
        self.assertIn("film.liveface",
                      liveface.INFO)
        if "film.liveface" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 291)
            plan = core.plan(
                "وجه حي متدفق إطارات شكل فم رمش "
                "حواجب نظرة تزامن شفاه استباق كمون "
                "جهاز liveface streaming talking "
                "face viseme dominant mouth blink "
                "lip sync anticipation latency")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.liveface", ids)


class LivefaceExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = captions()[:1]
        out = liveface.liveface_compile(
            *args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_no_captions_zero_coverage(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = []
        out = liveface.liveface_compile(
            *args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)

    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = liveface.liveface_compile(
            *args, **kwargs)
        self.assertEqual(out["stats"]["probes"], 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = frames()
        snapshot = copy.deepcopy(rows)
        liveface.liveface_compile(
            "liveface-demo", rows, 12.0,
            probes=probes(), captions=captions())
        self.assertEqual(rows, snapshot)

    def test_status_unknown_blocks(self):
        self.assertIn(
            "liveface-status-unknown",
            codes_of(bundle(status="shipped")))

    def test_frantic_blink_warns(self):
        rows = frames()
        for i, row in enumerate(rows):
            row["blink"] = 0.9 if i % 2 == 0 else 0.05
        self.assertIn("liveface-frantic-blink",
                      codes_of(bundle(frames=rows)))


if __name__ == "__main__":
    unittest.main()
