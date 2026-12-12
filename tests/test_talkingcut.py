"""اختبارات بوابة film.talkingcut (قاعدة الكلام
في قصّ الشاشة، run 112).

مقاطع وتعليقات ورأس إثبات القلم الحي نفسها (عرض
فجر: ترحيب وحشو وأخذتان وصمت وكتابة واختبارات
وشحن)؛ قاموس التقرير وهاشاته وSVG والفصول
والبيان معاد إنتاجها حرفيًا: الجيدة 276cd31d…
والسيئة 5647cb9b… (خطآ ترخيص وخارج) والتحذيرية
382e229c… (مقاطع بلا عناوين). PNG الخام
2ba20f55… وورقة القلم المنشورة مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import core, talkingcut

PEN_GOOD_SHA = ("276cd31da44b6ab8fe777417664ffe5b"
                "155248f0eadf55eb37c3c59ec1dc65b8")
PEN_BAD_SHA = ("5647cb9b829dbf4f4a6db8919ad4c168b"
               "ac39a76617b865b102de45034e0fe8d")
PEN_WARN_SHA = ("382e229c54a5f923eb1b08d9bc3284270"
                "0f834a17339f74d0d379511fe9badd3")
PEN_COMPILE_SHA = ("63b2dfe6199ceec6c5ac0fb80bacfbf"
                   "8a0ae45b49e3f2a9b593aaa044b0385bf")
PEN_BAD_FACTS_SHA = ("6e12a923c40f9b017767ba5a367155d"
                     "ccc0d282f5bd24f358bc84ca0686828f7")
PEN_WARN_FACTS_SHA = ("d02d7395f7e7ac85f7e91245e60e815"
                      "1c68bd5692bfdd78fe447e05201d4c180")
PEN_SVG_SHA = ("a581a35bc19263c04114b20bce8c2ded587"
               "f00aa9bfd2b61e7f3406c3c16f48d")
PEN_CHAPTERS_SHA = ("a6d0e2999f6ec563314a2c44a292072b"
                    "09868907da5397ad13dbacdb9a334c22")
PEN_MANIFEST_SHA = ("88ce6737dcdd84b5169e60e005eefb72"
                    "60b394cfbf7cc9cc91a315e94eab6247")
PNG_SHA = ("2ba20f55500d8a8f77ceb2d62d25c120f1c3733"
           "5a74217a5c4812874a75239c6")


def segments():
    return [
        {"id": "s1", "label": "intro", "start_s": 0,
         "end_s": 4, "confidence": 0.95,
         "text": "welcome to the harbour build"},
        {"id": "s2", "label": "filler", "start_s": 4,
         "end_s": 4.6, "text": "um uh"},
        {"id": "s3", "label": "take one", "start_s": 4.6,
         "end_s": 7.6, "text": "we open the editor"},
        {"id": "s4", "label": "pause", "start_s": 7.6,
         "end_s": 8.6, "text": ""},
        {"id": "s5", "label": "take two", "start_s": 8.6,
         "end_s": 11.6, "text": "we open the editor"},
        {"id": "s6", "label": "typing", "kind": "typing",
         "start_s": 11.6, "end_s": 17.6,
         "text": "typing the fix"},
        {"id": "s7", "label": "tests", "start_s": 17.6,
         "end_s": 21,
         "text": "the tests go green today"},
        {"id": "s8", "label": "ship", "start_s": 21,
         "end_s": 24, "text": "ship the film tonight"}]


def captions():
    return [
        {"start_s": 0, "end_s": 4,
         "text": "welcome to the harbour build"},
        {"start_s": 8.6, "end_s": 11.6,
         "text": "we open the editor"},
        {"start_s": 11.6, "end_s": 17.6,
         "text": "typing the fix"},
        {"start_s": 17.6, "end_s": 21,
         "text": "the tests go green today"},
        {"start_s": 21, "end_s": 24,
         "text": "ship the film tonight"}]


def head():
    return [{"start_s": 0, "end_s": 4},
            {"start_s": 8.6, "end_s": 11.6},
            {"start_s": 17.6, "end_s": 24}]


KWARGS = ("fps", "typing_speed", "max_drop_fraction",
          "drop_filler", "drop_retakes", "captions",
          "head")


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "contract-only",
            "title": "dawn-demo",
            "segments": segments(),
            "duration_s": 24.0, "fps": 30,
            "typing_speed": 3.0,
            "max_drop_fraction": 0.6,
            "drop_filler": True, "drop_retakes": True,
            "captions": captions(), "head": head(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            talkingcut.talkingcut_compile(
                data["title"], data["segments"],
                data["duration_s"],
                **{k: data[k] for k in KWARGS})
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_segments():
    rows = segments()
    rows[7] = dict(rows[7], end_s=25)
    return rows


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class TalkingcutCompileTests(unittest.TestCase):
    def compile(self, rows=None, **kw):
        kw.setdefault("captions", captions())
        kw.setdefault("head", head())
        return talkingcut.talkingcut_compile(
            "dawn-demo",
            segments() if rows is None else rows,
            24.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        st = self.compile()["stats"]
        self.assertEqual(
            (st["segments"], st["kept_segments"],
             st["dropped_segments"]),
            (8, 5, 3))
        self.assertEqual(st["kinds"],
                         {"talking": 5, "filler": 1,
                          "silence": 1, "typing": 1})
        self.assertEqual(st["output_duration_s"], 15.4)
        self.assertEqual(st["dropped_s"], 4.6)
        self.assertEqual(st["compressed_s"], 4.0)
        self.assertEqual(st["drop_fraction"], 0.191667)
        self.assertEqual(st["speedup"], 1.558442)
        self.assertEqual(st["retakes_dropped"], ["s3"])
        self.assertEqual(st["fillers_dropped"], ["s2"])
        self.assertEqual(st["caption_coverage"], 1.0)

    def test_head_coverage(self):
        st = self.compile()["stats"]
        self.assertEqual(st["head_coverage"], 0.87013)
        self.assertEqual(
            st["talking_head_coverage"], 1.0)
        self.assertEqual(st["talking_output_s"], 13.4)
        self.assertEqual(st["typing_source_s"], 6.0)
        rows = segments()
        rows[0] = dict(rows[0], head=True)
        bare = self.compile(rows, head=[])["stats"]
        self.assertGreater(bare["head_coverage"], 0.25)
        self.assertLess(
            bare["talking_head_coverage"], 0.31)

    def test_at_source_talking(self):
        hit = talkingcut.talkingcut_at(
            "dawn-demo", segments(), 24.0, 10.0,
            captions=captions(), head=head())
        self.assertEqual(hit["output_s"], 5.4)
        self.assertTrue(hit["kept"])
        self.assertEqual(hit["segment_id"], "s5")
        self.assertEqual(hit["keep_id"], "keep-2")
        self.assertIsNone(hit["drop_id"])
        self.assertEqual(hit["kind"], "talking")

    def test_at_source_drop(self):
        hit = talkingcut.talkingcut_at(
            "dawn-demo", segments(), 24.0, 6.0,
            captions=captions(), head=head())
        self.assertFalse(hit["kept"])
        self.assertEqual(hit["output_s"], 4.0)
        self.assertEqual(hit["segment_id"], "s3")
        self.assertEqual(hit["drop_id"], "drop-2")
        self.assertEqual(hit["reason"],
                         "retake-superseded")
        filler = talkingcut.talkingcut_at(
            "dawn-demo", segments(), 24.0, 4.3)
        self.assertEqual(filler["reason"], "filler")
        self.assertEqual(filler["kind"], "filler")

    def test_at_typing_speed_both_directions(self):
        hit = talkingcut.talkingcut_at(
            "dawn-demo", segments(), 24.0, 14.6,
            captions=captions(), head=head())
        self.assertEqual(hit["output_s"], 8.0)
        self.assertEqual(hit["kind"], "typing")
        self.assertEqual(hit["speed"], 3.0)
        back = talkingcut.talkingcut_at(
            "dawn-demo", segments(), 24.0, 8.0,
            direction="output",
            captions=captions(), head=head())
        self.assertEqual(back["source_s"], 14.6)
        self.assertEqual(back["segment_id"], "s6")
        talk = talkingcut.talkingcut_at(
            "dawn-demo", segments(), 24.0, 5.4,
            direction="output")
        self.assertEqual(talk["source_s"], 10.0)

    def test_at_out_of_range_and_unmapped(self):
        for bad_t in (-1.0, 24.0, 99.0):
            with self.assertRaises(ValueError):
                talkingcut.talkingcut_at(
                    "dawn-demo", segments(), 24.0, bad_t)
        with self.assertRaises(ValueError):
            talkingcut.talkingcut_at(
                "dawn-demo", segments(), 24.0, 15.4,
                direction="output")
        with self.assertRaises(ValueError):
            talkingcut.talkingcut_at(
                "dawn-demo", segments(), 24.0, 1.0,
                direction="sideways")
        with self.assertRaises(ValueError):
            talkingcut.talkingcut_at(
                "dawn-demo", segments()[:1], 24.0, 10.0)

    def test_classification_declared_wins(self):
        rows = segments()
        rows[1] = dict(rows[1], kind="action")
        req = self.compile(rows)
        self.assertEqual(req["segments"][1]["kind"],
                         "action")
        self.assertEqual(
            req["segments"][1]["decision"], "keep")
        self.assertEqual(req["stats"]["fillers_dropped"],
                         [])
        rows = segments()
        rows[5] = dict(rows[5], kind="retake")
        req = self.compile(rows)
        self.assertIn("s6",
                      req["stats"]["retakes_dropped"])

    def test_filler_and_retake_kept_when_not_dropping(
            self):
        req = self.compile(drop_filler=False,
                           drop_retakes=False)
        st = req["stats"]
        self.assertEqual(st["filler_kept"], ["s2"])
        self.assertEqual(st["retake_kept"], ["s3"])
        self.assertEqual(st["kept_segments"], 7)
        self.assertEqual(st["dropped_segments"], 1)

    def test_caption_drop_and_clamp(self):
        caps = captions() + [
            {"start_s": 4.0, "end_s": 4.6,
             "text": "inside the filler"},
            {"start_s": 3.0, "end_s": 5.0,
             "text": "straddling the drop"}]
        req = self.compile(captions=caps)
        st = req["stats"]
        self.assertEqual(st["captions_dropped"],
                         ["inside the filler"])
        self.assertEqual(st["captions_clamped"],
                         ["straddling the drop"])
        clamped = [c for c in req["remapped_captions"]
                   if c["clamped"]]
        self.assertEqual(len(clamped), 1)
        self.assertEqual(
            (clamped[0]["output_start_s"],
             clamped[0]["output_end_s"]), (3.0, 4.0))

        typing = [c for c in self.compile()
                  ["remapped_captions"]
                  if c["text"] == "typing the fix"][0]
        self.assertEqual(
            (typing["output_start_s"],
             typing["output_end_s"]), (7.0, 9.0))
        self.assertFalse(typing["clamped"])

    def test_empty_and_no_kept(self):
        empty = self.compile([])
        self.assertTrue(empty["stats"]["no_segments"])
        self.assertTrue(empty["stats"]["no_kept"])
        self.assertEqual(
            empty["stats"]["output_duration_s"], 0.0)
        silent = self.compile(segments()[3:4])
        self.assertTrue(silent["stats"]["no_kept"])
        self.assertEqual(silent["stats"]["kinds"],
                         {"silence": 1})

    def test_duplicate_order_overlap_stats(self):
        rows = segments()
        rows[1] = dict(rows[1], id="s1")
        rows[2], rows[3] = rows[3], rows[2]
        rows.append(dict(rows[0], id="extra"))
        st = self.compile(rows)["stats"]
        self.assertEqual(st["duplicate_ids"], ["s1"])
        self.assertGreaterEqual(st["out_of_order"], 1)
        self.assertGreaterEqual(
            st["duplicate_starts"], 1)
        self.assertGreaterEqual(st["overlaps"], 1)

        rows = segments()
        rows[0] = dict(rows[0], confidence=0.3)
        st = self.compile(rows[:1])["stats"]
        self.assertEqual(st["low_confidence"], ["s1"])
        self.assertEqual(st["idle_gaps"], [20.0])

    def test_invalid_inputs(self):
        for args, kw in [
                (("", segments(), 24.0), {}),
                (("t", segments(), 0), {}),
                (("t", "nope", 24.0), {}),
                (("t", [{"start_s": 2, "end_s": 1}],
                  24.0), {}),
                (("t", [{"start_s": 0, "end_s": 1,
                         "kind": "singing"}], 24.0), {}),
                (("t", [{"start_s": 0, "end_s": 1,
                         "confidence": 2}], 24.0), {}),
                (("t", segments(), 24.0),
                 {"typing_speed": 0.5}),
                (("t", segments(), 24.0),
                 {"typing_speed": 9}),
                (("t", segments(), 24.0),
                 {"max_drop_fraction": 0}),
                (("t", segments(), 24.0),
                 {"captions": [{"start_s": 0,
                                "end_s": 99}]}),
                (("t", segments(), 24.0),
                 {"head": [{"start_s": 3,
                            "end_s": 2}]})]:
            with self.assertRaises(ValueError):
                talkingcut.talkingcut_compile(
                    *args, **kw)

    def test_svg_chapters_manifest_png(self):
        kw = {"captions": captions(), "head": head()}
        svg = talkingcut.talkingcut_svg_text(
            "dawn-demo", segments(), 24.0, **kw)
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        chapters = talkingcut.talkingcut_chapters_text(
            "dawn-demo", segments(), 24.0, **kw)
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        manifest = talkingcut.talkingcut_manifest_text(
            "dawn-demo", segments(), 24.0, **kw)
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        png = talkingcut.talkingcut_png_bytes(
            "dawn-demo", segments(), 24.0, **kw)
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class TalkingcutGateTests(unittest.TestCase):
    def report(self, **over):
        return talkingcut.talkingcut_report(
            talkingcut.talkingcut_plan(bundle(**over)))

    def codes(self, **over):
        return {f["code"] for f in
                self.report(**over)["findings"]}

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["talkingcut_ready"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)

    def test_bad_pen_sha(self):
        report = self.report(licence="MIT",
                             segments=bad_segments())
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("talkingcut-licence", codes)
        self.assertIn("talkingcut-segment-outside",
                      codes)

    def test_warn_pen_sha(self):
        rows = [dict(s, label="") for s in segments()]
        report = self.report(segments=rows)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertEqual(report_sha(report), PEN_WARN_SHA)

    def test_board_status_and_failed(self):
        codes = self.codes(board={}, status="weird")
        self.assertIn("talkingcut-board-undeclared",
                      codes)
        self.assertIn("talkingcut-status-unknown", codes)
        self.assertIn("talkingcut-output-failed",
                      self.codes(status="failed"))

    def test_no_segments_and_no_kept(self):
        self.assertIn("talkingcut-no-segments",
                      self.codes(segments=[]))
        self.assertIn(
            "talkingcut-no-kept",
            self.codes(segments=segments()[3:4]))

    def test_duplicate_id_blocks(self):
        rows = segments()
        rows[1] = dict(rows[1], id="s1")
        self.assertIn("talkingcut-duplicate-id",
                      self.codes(segments=rows))

    def test_drop_fraction_and_caption_coverage(self):
        self.assertIn(
            "talkingcut-drop-fraction",
            self.codes(max_drop_fraction=0.1))
        self.assertIn("talkingcut-caption-coverage",
                      self.codes(captions=[]))

        self.assertIn(
            "talkingcut-invalid-input",
            self.codes(segments=[{"start_s": 0}]))

    def test_warnings_kept_filler_retake(self):
        codes = self.codes(drop_filler=False,
                           drop_retakes=False)
        self.assertIn("talkingcut-filler-kept", codes)
        self.assertIn("talkingcut-retake-kept", codes)

    def test_warnings_caption_drop_clamp_fast(self):
        caps = captions() + [
            {"start_s": 4.0, "end_s": 4.6,
             "text": "inside the filler"},
            {"start_s": 3.0, "end_s": 5.0,
             "text": "straddling the drop"},
            {"start_s": 0, "end_s": 1,
             "text": "one two three four five six"}]
        codes = self.codes(captions=caps)
        self.assertIn("talkingcut-caption-dropped",
                      codes)
        self.assertIn("talkingcut-caption-clamped",
                      codes)
        self.assertIn("talkingcut-fast-caption", codes)

    def test_warnings_head_typing_confidence(self):
        rows = segments()
        rows[0] = dict(rows[0], confidence=0.3)
        codes = self.codes(segments=rows, head=[],
                           typing_speed=5.0)
        self.assertIn("talkingcut-head-absent", codes)
        self.assertIn("talkingcut-typing-fast", codes)
        self.assertIn("talkingcut-low-confidence",
                      codes)

    def test_warnings_gap_overlap_order(self):
        rows = segments()
        rows[1], rows[2] = rows[2], rows[1]
        rows.append(dict(rows[0], id="extra"))
        codes = self.codes(segments=rows)
        self.assertIn("talkingcut-out-of-order", codes)
        self.assertIn("talkingcut-duplicate-start",
                      codes)
        self.assertIn("talkingcut-overlap", codes)
        gap_codes = self.codes(segments=segments()[:1])
        self.assertIn("talkingcut-idle-gap", gap_codes)

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = talkingcut.talkingcut_report(
            talkingcut.talkingcut_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("talkingcut-rendered-mismatch",
                      codes)

    def test_waiver_exact_code_reason(self):
        rows = [dict(s, label="") for s in segments()]
        report = self.report(
            segments=rows,
            accepted=[{"code": "talkingcut-unlabelled",
                       "reason": "chapters not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["talkingcut-unlabelled"])

        codes = self.codes(
            segments=rows,
            accepted=[{"code": "talkingcut-unlabelled"}])
        self.assertIn("talkingcut-accept-no-reason",
                      codes)

    def test_check_foreign_coverage_and_text(self):
        with self.assertRaises(ValueError):
            talkingcut.talkingcut_check({"kind": "camkey"})
        cov = talkingcut.talkingcut_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (7, 7))
        self.assertEqual(cov["guarantees"][2],
                         "classified")
        self.assertEqual(cov["guarantees"][3], "cut")
        text = talkingcut.talkingcut_text(
            talkingcut.talkingcut_plan(bundle()))
        self.assertIn("SHIPS", text)


class TalkingcutRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 294)
        self.assertIn("film.talkingcut", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "قاعدة الكلام قص الشاشة حشو إعادة كتابة "
            "مسرعة صمت رأس متكلم talkingcut talking "
            "rule screencast filler retake typing "
            "speed silence drop transcript edit")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.talkingcut", ids)

    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = talkingcut.HANDLERS["film.talkingcut"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["talkingcut_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = talkingcut.HANDLERS["film.talkingcut"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.talkingcut")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            talkingcut.HANDLERS["film.talkingcut"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/talkingcut_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 238)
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
            report_sha(demo["talkingcut_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["talkingcut_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["talkingcut_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["talkingcut_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
