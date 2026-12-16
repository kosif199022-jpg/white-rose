"""اختبارات بوابة film.eventsfx (المؤثرات المُسجَّلة
على الأحداث، run145).

أصوات وأحداث وتعليقات إثبات القلم الحي نفسها
(sfx-demo: 4 أصوات، 11 حدثًا، 12 ثانية عند
24fps)؛ حقائق الإثبات معاد إنتاجها: 11 صوتًا
مُسجَّلًا، 9 بدائل مستخدمة، تعدد أقصى 2، انحراف
أقصى 30ms، هامش علوّ 17.01337dB، تغطية تعليقات
100%، at(2.6) نشط gust/door_open. التجميع
b8d9c91c… والجيدة 6d72df01… والسيئة e1d1a2d0…
(رخصة MIT وتعليقات فارغة، خطآن) والتحذيرية
6305f995… (أصوات وأحداث بلا عناوين) وat(2.6)
294afd65… وSVG ba3d6a77… والفصول d7741c2e…
والبيان dc6e9db4… ومسار JSON ‏7696e08f… وCSV
9b10934d… كلها مطابقة للقلم. PNG الخام
80b835c9… وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, eventsfx

GOOD_SHA = ("6d72df01b091283dace00a09ee1aa4cffeb83b4a68"
            "eec1fa8d0538a4432c6b66")
BAD_SHA = ("e1d1a2d01a5d2aab4b0e627395e6252d2b7c2d18b"
           "1920f7d0dfaf3a4929c79ac")
WARN_SHA = ("6305f995ec2657cd9aa492d8b5b668ad1fb450b5a"
            "20f050ae96b475fda6fcfe9")
COMPILE_SHA = ("b8d9c91ced351d4ca15876a9cf708c96f1271a"
               "ef9d76d43f86c042dd02d6f611")
AT_SHA = ("294afd65845eb0ed92612f9f192a3020a7010e373c"
          "45aaf600cad56ed98d3238")
SVG_SHA = ("ba3d6a776843e9f7ee4e4e6c91798d1e0f6db94b02"
           "ae65d31f80d99163875924")
CHAPTERS_SHA = ("d7741c2ef1f25ee461de0dc92cecfbe483bf93"
                "940a9c9a55b09c69ce5cb13910")
MANIFEST_SHA = ("dc6e9db48d0b839b1701f4497ea64eb845e9ae"
                "e81bd6550585aa63174d8a4f48")
TRACK_JSON_SHA = ("7696e08fb3022c6d5d8b6b8c09022edd5bd22"
                  "f820225495389c9593e0b62b6f8")
TRACK_CSV_SHA = ("9b10934d705f4d018f64059a81d54b939c3277"
                 "df40bc945d15a3d3233a687b83")
PNG_SHA = ("80b835c9e1cb9087b803c3e7f5f55356577b33da91"
           "e4ea45126d06dacae9fbdc")


def sounds():
    return [
        {"id": "wind", "label": "wind bed",
         "variations": 1, "duration_s": 3,
         "gain_db": -26, "priority": 20,
         "cooldown_s": 0, "max_voices": 1},
        {"id": "step", "label": "footstep",
         "variations": 4, "duration_s": 0.25,
         "gain_db": -20, "priority": 40,
         "cooldown_s": 0.18, "max_voices": 4},
        {"id": "door", "label": "door creak",
         "variations": 3, "duration_s": 0.6,
         "gain_db": -14, "priority": 60,
         "cooldown_s": 0.5, "max_voices": 2},
        {"id": "bell", "label": "bell toll",
         "variations": 2, "duration_s": 1.2,
         "gain_db": -12, "priority": 80,
         "cooldown_s": 1, "max_voices": 1}]


def events():
    return [
        {"id": "gust", "label": "wind rises",
         "kind": "ambience", "time_s": 0,
         "sound": "wind", "intensity": 0.8,
         "distance_m": 5, "pan": -0.4},
        {"id": "step1", "label": "first step",
         "kind": "foley", "time_s": 1,
         "sound": "step", "intensity": 0.7,
         "distance_m": 2, "pan": -0.2},
        {"id": "step2", "label": "second step",
         "kind": "foley", "time_s": 1.5,
         "sound": "step", "intensity": 0.8,
         "distance_m": 2, "pan": 0},
        {"id": "step3", "label": "third step",
         "kind": "foley", "time_s": 2,
         "sound": "step", "intensity": 0.9,
         "distance_m": 2, "pan": 0.2},
        {"id": "door_open", "label": "door opens",
         "kind": "impact", "time_s": 2.5,
         "sound": "door", "intensity": 1,
         "distance_m": 1.5, "pan": 0.3,
         "sync_offset_ms": 20},
        {"id": "bell1", "label": "first toll",
         "kind": "impact", "time_s": 4,
         "sound": "bell", "intensity": 0.9,
         "distance_m": 3, "pan": 0},
        {"id": "bell2", "label": "second toll",
         "kind": "impact", "time_s": 6,
         "sound": "bell", "intensity": 0.9,
         "distance_m": 3, "pan": 0},
        {"id": "door_close", "label": "door closes",
         "kind": "impact", "time_s": 8,
         "sound": "door", "intensity": 0.9,
         "distance_m": 1.5, "pan": 0.3,
         "sync_offset_ms": -30},
        {"id": "step4", "label": "leaving step",
         "kind": "foley", "time_s": 9,
         "sound": "step", "intensity": 0.8,
         "distance_m": 2, "pan": 0.2},
        {"id": "step5", "label": "last step",
         "kind": "foley", "time_s": 9.5,
         "sound": "step", "intensity": 0.7,
         "distance_m": 2, "pan": 0.4},
        {"id": "bell3", "label": "final toll",
         "kind": "impact", "time_s": 10,
         "sound": "bell", "intensity": 1,
         "distance_m": 3, "pan": 0}]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "steps approach the creaking door"},
            {"start_s": 6, "end_s": 12,
             "text": "bell tolls as steps leave"}]


def bundle(**over):
    data = {"board": {"name": "sfx-demo"},
            "licence": "contract-only",
            "title": "sfx-demo", "sounds": sounds(),
            "events": events(),
            "duration_s": 12.0, "fps": 24,
            "captions": captions(),
            "max_voices": 8, "strict_cooldown": False,
            "sync_tolerance_ms": 80.0,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = eventsfx.eventsfx_compile(
            data["title"], data["sounds"],
            data["events"], data["duration_s"],
            fps=data["fps"], captions=data["captions"],
            max_voices=data["max_voices"],
            strict_cooldown=data["strict_cooldown"],
            sync_tolerance_ms=data["sync_tolerance_ms"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("sfx-demo", sounds(), events(), 12.0),
            {"fps": 24, "captions": captions(),
             "max_voices": 8, "strict_cooldown": False,
             "sync_tolerance_ms": 80.0})


def report_of(data):
    return eventsfx.eventsfx_report(
        eventsfx.eventsfx_plan(data))


def codes_of(data):
    return {f["code"] for f in
            eventsfx.eventsfx_check(
                eventsfx.eventsfx_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class EventsfxCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = eventsfx.eventsfx_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["sounds"], 4)
        self.assertEqual(st["events"], 11)
        self.assertEqual(st["voices"], 11)
        self.assertEqual(st["kinds"]["impact"], 5)
        self.assertEqual(st["kinds"]["foley"], 5)
        self.assertEqual(st["kinds"]["ambience"], 1)
        self.assertEqual(st["total_frames"], 288)
        self.assertEqual(st["variations_used"], 9)
        self.assertEqual(st["max_sync_offset_ms"], 30.0)
        self.assertEqual(st["max_polyphony"], 2)
        self.assertEqual(st["peak_linear"], 0.141036)
        self.assertEqual(st["peak_at_s"], 2.52)
        self.assertEqual(st["headroom_db"], 17.01337)
        self.assertEqual(st["caption_coverage"], 1.0)

    def test_track_rows(self):
        args, kwargs = args_kwargs()
        out = eventsfx.eventsfx_compile(*args, **kwargs)
        by_event = {v["event"]: v for v in out["track"]}
        self.assertEqual(
            [by_event[e]["variation"] for e in
             ("step1", "step2", "step3", "step4",
              "step5")], [1, 2, 3, 4, 1])
        self.assertEqual(by_event["door_open"]["start_s"],
                         2.52)
        self.assertEqual(
            by_event["door_open"]["effective_gain_db"],
            -17.521825)
        self.assertEqual(by_event["gust"]["pan_left"],
                         0.891007)
        self.assertEqual(by_event["gust"]["pan_right"],
                         0.45399)

    def test_at_lookup(self):
        args, kwargs = args_kwargs()
        out = eventsfx.eventsfx_at(*args, 2.6, **kwargs)
        self.assertEqual(report_sha(out), AT_SHA)
        self.assertEqual(out["active"],
                         ["gust", "door_open"])
        self.assertEqual(out["next_event"],
                         {"time_s": 4.0, "event": "bell1"})

    def test_at_range(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            eventsfx.eventsfx_at(*args, 12.5, **kwargs)
        with self.assertRaises(ValueError):
            eventsfx.eventsfx_at(*args, -1, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            eventsfx.eventsfx_compile(
                "", sounds(), events(), 12.0)
        with self.assertRaises(ValueError):
            eventsfx.eventsfx_compile(
                "x", sounds(), events(), 0)
        with self.assertRaises(ValueError):
            eventsfx.eventsfx_compile(
                "x", sounds(), events(), 12.0, fps=0)
        with self.assertRaises(ValueError):
            eventsfx.eventsfx_compile(
                "x", "nope", events(), 12.0)
        with self.assertRaises(ValueError):
            eventsfx.eventsfx_compile(
                "x", [{"id": "a"}], events(), 12.0)
        with self.assertRaises(ValueError):
            eventsfx.eventsfx_compile(
                "x", sounds(), events(), 12.0,
                captions=[{"start_s": 2, "end_s": 1,
                           "text": "bad"}])

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            eventsfx.eventsfx_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            eventsfx.eventsfx_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            eventsfx.eventsfx_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_track_contents(self):
        args, kwargs = args_kwargs()
        sheet = eventsfx.eventsfx_track_json_text(
            *args, **kwargs)
        self.assertEqual(text_sha(sheet), TRACK_JSON_SHA)
        payload = json.loads(sheet)
        self.assertEqual(payload["sha256"], COMPILE_SHA)
        self.assertEqual(len(payload["track"]), 11)
        csv_text = eventsfx.eventsfx_track_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv_text), TRACK_CSV_SHA)
        self.assertEqual(len(csv_text.strip().split("\n")),
                         12)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = eventsfx.eventsfx_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class EventsfxGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertTrue(report["eventsfx_ready"])
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], 2)
        self.assertEqual(set(report["by_code"]),
                         {"eventsfx-licence",
                          "eventsfx-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        rows_s, rows_e = sounds(), events()
        for row in rows_s + rows_e:
            row["label"] = ""
        report = report_of(bundle(sounds=rows_s,
                                  events=rows_e))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_bad_sound_blocks(self):
        rows = sounds()
        rows[1]["variations"] = 0
        self.assertIn("eventsfx-bad-sound",
                      codes_of(bundle(sounds=rows)))

    def test_bad_event_blocks(self):
        rows = events()
        rows[1]["kind"] = "noise"
        self.assertIn("eventsfx-bad-event",
                      codes_of(bundle(events=rows)))

    def test_unknown_sound_blocks(self):
        rows = events()
        rows[1]["sound"] = "ghost"
        self.assertIn("eventsfx-unknown-sound",
                      codes_of(bundle(events=rows)))

    def test_sync_off_blocks(self):
        rows = events()
        rows[4]["sync_offset_ms"] = 200
        self.assertIn("eventsfx-sync-off",
                      codes_of(bundle(events=rows)))

    def test_cooldown_suppressed_warns(self):
        rows = events()
        rows[2]["time_s"] = 1.1
        self.assertIn("eventsfx-cooldown-suppressed",
                      codes_of(bundle(events=rows)))

    def test_strict_cooldown_blocks(self):
        rows = events()
        rows[2]["time_s"] = 1.1
        self.assertIn(
            "eventsfx-cooldown",
            codes_of(bundle(events=rows,
                            strict_cooldown=True)))

    def test_voice_stolen_warns(self):
        rows_s = sounds()
        rows_s[3]["cooldown_s"] = 0
        rows = events()
        rows.append({"id": "bellX", "label": "extra toll",
                     "kind": "impact", "time_s": 4.5,
                     "sound": "bell", "intensity": 1,
                     "distance_m": 1, "pan": 0})
        rows.sort(key=lambda r: r["time_s"])
        self.assertIn("eventsfx-voice-stolen",
                      codes_of(bundle(sounds=rows_s,
                                events=rows)))

    def test_voice_dropped_warns(self):
        rows_s = sounds()
        rows_s[0]["priority"] = 90
        rows = events()
        rows.append({"id": "gust2", "label": "more wind",
                     "kind": "ambience", "time_s": 0.5,
                     "sound": "wind", "intensity": 0.5,
                     "distance_m": 5, "pan": 0})
        rows.sort(key=lambda r: r["time_s"])
        # wind cap is 1 and the new voice cannot steal
        # from an equal-priority louder voice only if
        # its priority is lower; lower it via a copy.
        rows_s.append({"id": "breeze", "label": "breeze",
                       "variations": 1, "duration_s": 2,
                       "gain_db": -30, "priority": 10,
                       "cooldown_s": 0, "max_voices": 1})
        rows[1]["sound"] = "breeze"
        codes = codes_of(bundle(sounds=rows_s,
                                events=rows, max_voices=1))
        self.assertIn("eventsfx-voice-dropped", codes)

    def test_clipping_blocks(self):
        rows = sounds()
        rows[3]["gain_db"] = 6
        rows_e = events()
        for row in rows_e:
            if row["sound"] == "bell":
                row["intensity"] = 1
                row["distance_m"] = 1
        self.assertIn("eventsfx-clipping",
                      codes_of(bundle(sounds=rows,
                                      events=rows_e)))

    def test_duplicate_and_empty_blocks(self):
        rows = events()
        rows.append(dict(rows[1]))
        self.assertIn("eventsfx-duplicate-id",
                      codes_of(bundle(events=rows)))
        self.assertIn("eventsfx-empty",
                      codes_of(bundle(events=[])))

    def test_timeline_outside_blocks(self):
        rows = events()
        rows[-1]["time_s"] = 11.5
        self.assertIn("eventsfx-timeline-outside",
                      codes_of(bundle(events=rows)))

    def test_warn_unused_and_long(self):
        rows = sounds() + [
            {"id": "rain", "label": "rain bed",
             "variations": 1, "duration_s": 20,
             "gain_db": -30, "priority": 10,
             "cooldown_s": 0, "max_voices": 1}]
        codes = codes_of(bundle(sounds=rows))
        self.assertIn("eventsfx-unused-sound", codes)
        self.assertIn("eventsfx-long-sound", codes)

    def test_warn_order_and_duplicate_label(self):
        rows = list(reversed(events()))
        self.assertIn("eventsfx-out-of-order",
                      codes_of(bundle(events=rows)))
        rows = events()
        rows[2]["label"] = "first step"
        self.assertIn("eventsfx-duplicate-label",
                      codes_of(bundle(events=rows)))

    def test_fast_caption_warns(self):
        caps = [{"start_s": 0, "end_s": 6,
                 "text": "one two three four five six "
                         "seven eight nine ten eleven "
                         "twelve thirteen fourteen "
                         "fifteen sixteen seventeen "
                         "eighteen nineteen twenty "
                         "twentyone twentytwo "
                         "twentythree twentyfour "
                         "twentyfive"},
                {"start_s": 6, "end_s": 12,
                 "text": "bell tolls as steps leave"}]
        self.assertIn("eventsfx-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_board_and_status_block(self):
        self.assertIn("eventsfx-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("eventsfx-status-unknown",
                      codes_of(bundle(status="shipped")))
        self.assertIn("eventsfx-output-failed",
                      codes_of(bundle(status="failed")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("eventsfx-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        rows_s, rows_e = sounds(), events()
        for row in rows_s + rows_e:
            row["label"] = ""
        data = bundle(sounds=rows_s, events=rows_e,
                      accepted=[{
                          "code": "eventsfx-unlabelled",
                          "reason": "labels in host sheet"}])
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        coverage = eventsfx.eventsfx_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "library", "events", "sync",
             "voices", "cooldown", "captioned"])

    def test_text_and_check(self):
        plan = eventsfx.eventsfx_plan(bundle())
        check = eventsfx.eventsfx_check(plan)
        self.assertTrue(check["ok"])
        self.assertIn("SHIPS",
                      eventsfx.eventsfx_text(plan))

    def test_handler_measure_and_declared(self):
        handler = eventsfx.HANDLERS["film.eventsfx"]
        measured = handler({
            "board": {"name": "sfx-demo"},
            "licence": "contract-only",
            "title": "sfx-demo", "sounds": sounds(),
            "events": events(), "duration_s": 12.0,
            "captions": captions()})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["ok"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertTrue(declared["ok"])

    def test_handler_rejects(self):
        handler = eventsfx.HANDLERS["film.eventsfx"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/eventsfx_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 267)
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
            report_sha(demo["eventsfx_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["eventsfx_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["eventsfx_failure"]), BAD_SHA)


class EventsfxRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.eventsfx", eventsfx.HANDLERS)
        self.assertIn("film.eventsfx", eventsfx.INFO)
        if "film.eventsfx" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 446)
            plan = core.plan(
                "مؤثرات أحداث أصوات بدائل تهدئة "
                "eventsfx event scored sfx sounds "
                "variations sync voices cooldown track")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.eventsfx", ids)


class EventsfxExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, _ = args_kwargs()
        out = eventsfx.eventsfx_compile(
            *args, captions=captions()[:1])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_tight_headroom_warns(self):
        rows = sounds()
        rows[3]["gain_db"] = -1
        rows_e = events()
        for row in rows_e:
            if row["sound"] == "bell":
                row["intensity"] = 1
                row["distance_m"] = 1
        self.assertIn("eventsfx-tight-headroom",
                      codes_of(bundle(sounds=rows,
                                      events=rows_e)))

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)


if __name__ == "__main__":
    unittest.main()
