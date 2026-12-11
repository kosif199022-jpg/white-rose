"""اختبارات بوابة film.reelcue (إشارات الموسيقى
والمؤثرات، run144).

إشارات وحوار وتعليقات إثبات القلم الحي نفسها
(cue-demo: 5 إشارات، نافذتا حوار، 12 ثانية عند
24fps)؛ حقائق الإثبات معاد إنتاجها: 6 نقاط ضرب،
هامش علوّ 7.105307dB، تغطية موسيقى وتعليقات
100%، at(2) نشط amb1/score1/sfx1 وscore1 مخفَّض.
التجميع b1da90d6… والجيدة 21a3d66f… والسيئة
cacffbb1… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية 0ef314de… (إشارات بلا عناوين) وat(2)
18d940b7… وSVG e51c606e… والفصول 01457823…
والبيان 5d01682b… وجدول JSON 7ded075c… وCSV
a1c8d661… كلها مطابقة للقلم. PNG الخام
ade1e1f2… وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, reelcue

GOOD_SHA = ("21a3d66f89f180d0e9bef52d221c1feecf0566f82c"
            "7f45af5729a216980e7ac7")
BAD_SHA = ("cacffbb1ad18946fde9d22c7457c6103b1c02fe5248"
           "e699bb1c4377ba6171d14")
WARN_SHA = ("0ef314defdd3392b4cc44eaa1fc60e088010c686ec"
            "e5c90d6e978092e4ffbcc8")
COMPILE_SHA = ("b1da90d6bb9fe0dfe9e034eb0470de0d9475db1a"
               "0196fb49a5c8cb85fe205643")
AT2_SHA = ("18d940b71e2c62b619907ff1ee937981db12be20aa2"
           "1938d8f1d1f5ee4629b9c")
SVG_SHA = ("e51c606e44582f38b72bcb5b874943f0a1bef130b50"
           "201b6baf5e99bcf9e3b4a")
CHAPTERS_SHA = ("01457823c1c8f8286f761aea0be86b5a8bdd2ab"
                "6c3c85fa92af88c703e60c966")
MANIFEST_SHA = ("5d01682b8c10d49bf45c058b1c9bf15336569b1d"
                "94b1be7e77e380b2c1f2bcba")
SHEET_JSON_SHA = ("7ded075c1e1f49d60767f2b6d11246d4d7a63"
                  "604d41de759ae8e1ec9d91cc06b")
SHEET_CSV_SHA = ("a1c8d66123af9351c9a6ac413ecbdba25444e2f"
                 "4fb3d27846219dee022fccfff")
PNG_SHA = ("ade1e1f29bc8796b0a061e5c2dd2a324aef14e8ceff"
           "e04f0ea0797519ae35711")


def cues():
    return [
        {"id": "amb1", "label": "room tone",
         "kind": "ambience", "start_s": 0, "end_s": 12,
         "gain_db": -30, "fade_in_s": 0.5,
         "fade_out_s": 0.5},
        {"id": "score1", "label": "opening theme",
         "kind": "score", "start_s": 0, "end_s": 6,
         "tempo_bpm": 120, "beats_per_bar": 4,
         "key": "C", "mode": "major", "gain_db": -14,
         "fade_in_s": 0.25, "fade_out_s": 0.25,
         "duck_under_dialogue": True, "duck_db": -12,
         "hit_points": [
             {"time_s": 0, "label": "downbeat"},
             {"time_s": 2, "label": "door opens"},
             {"time_s": 4, "label": "reveal"}]},
        {"id": "sfx1", "label": "door creak",
         "kind": "sfx", "start_s": 2, "duration_s": 0.5,
         "gain_db": -18},
        {"id": "score2", "label": "closing theme",
         "kind": "score", "start_s": 6, "end_s": 12,
         "tempo_bpm": 120, "beats_per_bar": 4,
         "key": "G", "mode": "major", "gain_db": -16,
         "fade_in_s": 0.25, "fade_out_s": 0.5,
         "duck_under_dialogue": True, "duck_db": -12,
         "hit_points": [
             {"time_s": 8, "label": "turn"},
             {"time_s": 10, "label": "farewell"}]},
        {"id": "sting1", "label": "final sting",
         "kind": "sting", "start_s": 10, "end_s": 11,
         "tempo_bpm": 120, "beats_per_bar": 4,
         "key": "C", "mode": "major", "gain_db": -12,
         "hit_points": [{"time_s": 10, "label": "hit"}]}]


def dialogue():
    return [{"id": "dlg1", "label": "greeting",
             "start_s": 1, "end_s": 3},
            {"id": "dlg2", "label": "farewell line",
             "start_s": 7, "end_s": 9}]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "the theme opens over dialogue"},
            {"start_s": 6, "end_s": 12,
             "text": "then closing sting lands"}]


def bundle(**over):
    data = {"board": {"name": "cue-demo"},
            "licence": "contract-only",
            "title": "cue-demo", "cues": cues(),
            "duration_s": 12.0, "fps": 24,
            "dialogue": dialogue(),
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = reelcue.reelcue_compile(
            data["title"], data["cues"],
            data["duration_s"], fps=data["fps"],
            dialogue=data["dialogue"],
            captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("cue-demo", cues(), 12.0),
            {"fps": 24, "dialogue": dialogue(),
             "captions": captions()})


def report_of(data):
    return reelcue.reelcue_report(
        reelcue.reelcue_plan(data))


def codes_of(data):
    return {f["code"] for f in
            reelcue.reelcue_check(
                reelcue.reelcue_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class ReelcueCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = reelcue.reelcue_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["cues"], 5)
        self.assertEqual(st["kinds"],
                         {"score": 2, "sfx": 1,
                          "sting": 1, "ambience": 1})
        self.assertEqual(st["dialogue_windows"], 2)
        self.assertEqual(st["total_frames"], 288)
        self.assertEqual(st["hit_points"], 6)
        self.assertEqual(st["max_hit_offset_ms"], 0.0)
        self.assertEqual(st["overlaps"], 6)
        self.assertEqual(st["clashes"], [])
        self.assertEqual(st["masking"], [])
        self.assertEqual(st["ducked_windows"], 2)
        self.assertEqual(st["peak_linear"], 0.441301)
        self.assertEqual(st["peak_at_s"], 10.0)
        self.assertEqual(st["headroom_db"], 7.105307)
        self.assertEqual(st["score_coverage"], 1.0)
        self.assertEqual(st["caption_coverage"], 1.0)

    def test_cue_grid_rows(self):
        args, kwargs = args_kwargs()
        out = reelcue.reelcue_compile(*args, **kwargs)
        by_id = {r["id"]: r for r in out["cues"]}
        score = by_id["score1"]
        self.assertEqual(score["beat_s"], 0.5)
        self.assertEqual(score["bar_s"], 2.0)
        self.assertEqual(score["bars"], 3.0)
        self.assertEqual(
            [(h["bar"], h["beat"])
             for h in score["hit_points"]],
            [(1, 1), (2, 1), (3, 1)])
        self.assertIsNone(by_id["amb1"]["tempo_bpm"])
        self.assertEqual(by_id["sfx1"]["end_s"], 2.5)
        ducked = [d for d in out["ducking"] if d["ducked"]]
        self.assertEqual(
            [(d["cue"], d["effective_gain_db"])
             for d in ducked],
            [("score1", -26.0), ("score2", -28.0)])

    def test_at_lookup(self):
        args, kwargs = args_kwargs()
        out = reelcue.reelcue_at(*args, 2.0, **kwargs)
        self.assertEqual(report_sha(out), AT2_SHA)
        self.assertEqual(out["active"],
                         ["amb1", "score1", "sfx1"])
        self.assertEqual(out["ducked"], ["score1"])
        self.assertEqual(out["next_hit"],
                         {"time_s": 2.0, "cue": "score1"})
        end = reelcue.reelcue_at(*args, 12.0, **kwargs)
        self.assertEqual(end["active"],
                         ["amb1", "score2"])

    def test_at_range(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            reelcue.reelcue_at(*args, 12.5, **kwargs)
        with self.assertRaises(ValueError):
            reelcue.reelcue_at(*args, -1, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            reelcue.reelcue_compile("", cues(), 12.0)
        with self.assertRaises(ValueError):
            reelcue.reelcue_compile("x", cues(), 0)
        with self.assertRaises(ValueError):
            reelcue.reelcue_compile("x", cues(), 12.0,
                                    fps=0)
        with self.assertRaises(ValueError):
            reelcue.reelcue_compile("x", "nope", 12.0)
        with self.assertRaises(ValueError):
            reelcue.reelcue_compile(
                "x", [{"id": "a", "kind": "score"}], 12.0)
        with self.assertRaises(ValueError):
            reelcue.reelcue_compile(
                "x", cues(), 12.0,
                captions=[{"start_s": 2, "end_s": 1,
                           "text": "bad"}])

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            reelcue.reelcue_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            reelcue.reelcue_chapters_text(*args, **kwargs)),
            CHAPTERS_SHA)
        self.assertEqual(text_sha(
            reelcue.reelcue_manifest_text(*args, **kwargs)),
            MANIFEST_SHA)

    def test_cuesheet_contents(self):
        args, kwargs = args_kwargs()
        sheet = reelcue.reelcue_cuesheet_json_text(
            *args, **kwargs)
        self.assertEqual(text_sha(sheet), SHEET_JSON_SHA)
        payload = json.loads(sheet)
        self.assertEqual(payload["sha256"], COMPILE_SHA)
        self.assertEqual(len(payload["cues"]), 5)
        csv_text = reelcue.reelcue_cuesheet_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv_text), SHEET_CSV_SHA)
        self.assertEqual(len(csv_text.strip().split("\n")),
                         6)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = reelcue.reelcue_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class ReelcueGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertTrue(report["reelcue_ready"])
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], 2)
        self.assertEqual(set(report["by_code"]),
                         {"reelcue-licence",
                          "reelcue-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        rows = cues()
        for row in rows:
            row["label"] = ""
        report = report_of(bundle(cues=rows))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_bad_cue_blocks(self):
        rows = cues()
        rows[2]["kind"] = "noise"
        self.assertIn("reelcue-bad-cue",
                      codes_of(bundle(cues=rows)))

    def test_bad_tempo_blocks(self):
        rows = cues()
        del rows[1]["tempo_bpm"]
        self.assertIn("reelcue-bad-tempo",
                      codes_of(bundle(cues=rows)))

    def test_hit_off_grid_blocks(self):
        rows = cues()
        rows[1]["hit_points"][1]["time_s"] = 2.2
        self.assertIn("reelcue-hit-off-grid",
                      codes_of(bundle(cues=rows)))

    def test_overlap_clash_blocks(self):
        rows = cues()
        rows.append({"id": "scoreX", "label": "extra",
                     "kind": "score", "start_s": 3,
                     "end_s": 5, "tempo_bpm": 120,
                     "gain_db": -20})
        self.assertIn("reelcue-overlap-clash",
                      codes_of(bundle(cues=rows)))

    def test_dialogue_masking_blocks(self):
        rows = cues()
        rows[1]["duck_under_dialogue"] = False
        self.assertIn("reelcue-dialogue-masking",
                      codes_of(bundle(cues=rows)))

    def test_clipping_blocks(self):
        rows = cues()
        rows[4]["gain_db"] = 6
        rows[3]["gain_db"] = 6
        self.assertIn("reelcue-clipping",
                      codes_of(bundle(cues=rows)))

    def test_duplicate_and_empty_blocks(self):
        rows = cues()
        rows.append(dict(rows[2]))
        self.assertIn("reelcue-duplicate-id",
                      codes_of(bundle(cues=rows)))
        self.assertIn("reelcue-empty-cues",
                      codes_of(bundle(cues=[])))

    def test_timeline_outside_blocks(self):
        rows = cues()
        rows[0]["end_s"] = 13
        self.assertIn("reelcue-timeline-outside",
                      codes_of(bundle(cues=rows)))

    def test_warn_gap_and_unused(self):
        rows = [r for r in cues() if r["id"] != "score2"]
        codes = codes_of(bundle(cues=rows))
        self.assertIn("reelcue-score-gap", codes)
        windows = dialogue() + [
            {"id": "dlg3", "label": "aside",
             "start_s": 11.5, "end_s": 11.9}]
        rows = [r for r in cues()
                if r["id"] not in ("amb1", "score2",
                                   "sting1")]
        self.assertIn("reelcue-unused",
                      codes_of(bundle(cues=rows,
                                      dialogue=windows)))

    def test_warn_long_fast_and_order(self):
        rows = cues()
        rows[1]["tempo_bpm"] = 200
        self.assertIn("reelcue-fast-tempo",
                      codes_of(bundle(cues=rows)))
        rows = list(reversed(cues()))
        self.assertIn("reelcue-out-of-order",
                      codes_of(bundle(cues=rows)))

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
                 "text": "then closing sting lands"}]
        self.assertIn("reelcue-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_board_and_status_block(self):
        self.assertIn("reelcue-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("reelcue-status-unknown",
                      codes_of(bundle(status="shipped")))
        self.assertIn("reelcue-output-failed",
                      codes_of(bundle(status="failed")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("reelcue-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        rows = cues()
        for row in rows:
            row["label"] = ""
        data = bundle(cues=rows, accepted=[
            {"code": "reelcue-unlabelled",
             "reason": "labels in host sheet"}])
        report = report_of(data)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["reelcue-unlabelled"])

    def test_coverage_seven(self):
        coverage = reelcue.reelcue_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(coverage["guarantees"],
                         ["declared", "cues", "grid",
                          "overlap", "ducking",
                          "headroom", "captioned"])

    def test_text_and_check(self):
        plan = reelcue.reelcue_plan(bundle())
        self.assertIn("SHIPS", reelcue.reelcue_text(plan))
        checked = reelcue.reelcue_check(plan)
        self.assertTrue(checked["reelcue_verified"])
        self.assertEqual(checked["facts"]["cues"], 5)

    def test_handler_measure_and_declared(self):
        out = reelcue.HANDLERS["film.reelcue"](
            {"board": {"name": "cue-demo"},
             "licence": "contract-only",
             "title": "cue-demo", "cues": cues(),
             "duration_s": 12.0, "fps": 24,
             "dialogue": dialogue(),
             "captions": captions()})
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rendered"]["sha256"],
                         COMPILE_SHA)
        out = reelcue.HANDLERS["film.reelcue"](bundle())
        self.assertEqual(out["mode"], "declared")

    def test_handler_rejects(self):
        with self.assertRaises(ValueError):
            reelcue.HANDLERS["film.reelcue"]("x")
        with self.assertRaises(ValueError):
            reelcue.HANDLERS["film.reelcue"](
                {"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/reelcue_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 266)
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
            report_sha(demo["reelcue_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["reelcue_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["reelcue_failure"]), BAD_SHA)


class ReelcueRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.reelcue", reelcue.HANDLERS)
        self.assertIn("film.reelcue", reelcue.INFO)
        if "film.reelcue" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 289)
            plan = core.plan(
                "إشارات موسيقى مؤثرات إيقاع مازورة "
                "reelcue score sfx sting tempo bar "
                "beat ducking headroom cue sheet")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.reelcue", ids)


class ReelcueExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, _ = args_kwargs()
        out = reelcue.reelcue_compile(
            *args, dialogue=dialogue(),
            captions=captions()[:1])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_tight_headroom_warns(self):
        rows = cues()
        rows[4]["gain_db"] = -8
        rows[3]["gain_db"] = -10
        self.assertIn("reelcue-tight-headroom",
                      codes_of(bundle(cues=rows)))

    def test_duplicate_label_warns(self):
        rows = cues()
        rows[2]["label"] = "room tone"
        self.assertIn("reelcue-duplicate-label",
                      codes_of(bundle(cues=rows)))

    def test_long_cue_warns(self):
        rows = cues()
        rows[0]["end_s"] = 12
        data = bundle(cues=rows, duration_s=30.0,
                      captions=[
                          {"start_s": 0, "end_s": 15,
                           "text": "the theme opens"},
                          {"start_s": 15, "end_s": 30,
                           "text": "then closing sting"}])
        rows[0]["end_s"] = 25
        data = bundle(cues=rows, duration_s=30.0,
                      captions=data["captions"])
        self.assertIn("reelcue-long-cue", codes_of(data))

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)


if __name__ == "__main__":
    unittest.main()
