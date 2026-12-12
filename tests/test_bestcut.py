"""اختبارات بوابة film.bestcut (اختيار أفضل
اللحظات).

مقطع إثبات القلم الحي نفسه (bestcut-demo: تسجيل
لعب 600 ثانية بلا مساس، 4 مرشحين، قمة 3
مجمّعة c1/c2/c4 ‏45 ثانية، متوسط درجة 0.833،
ضغط 0.075، مجسّات 3/3، تعليقات تغطية 100%)؛
حقائق الإثبات معاد إنتاجها: عند 20 مقطع c2
ترتيب 1 وزمن مصدر 108 وكلمة harbour، جاهز
للشحن. التجميع b72761d3… والجيدة fcfca827…
والسيئة 3cb45011… (رخصة MIT وتعليقات فارغة،
خطآن) والتحذيرية 6bc06fb2… (مرشح بلا وسم)
وat 20 ‏2f79f14d… وSVG ‏4949c3c2… والفصول
5bd04877… والبيان b9e34d07… وتصدير JSON
‏4f78de69… وCSV ‏f31454cd… وتقرير القلم
94991419… وdemo القلم 9157aa18… كلها مطابقة
للقلم. ورقة القلم المنشورة 75098e5a….
"""
import copy
import hashlib
import json
import unittest

from white_rose import bestcut, core

GOOD_SHA = ("fcfca827f8d075e13198b9362fc57dc3203e8c"
            "cb62de83d39910c1c390224f3d")
BAD_SHA = ("3cb45011683765813de4c7162c1d7a0b8856da2"
           "eed5a24b63a3a0584804a6e82")
WARN_SHA = ("6bc06fb272dd63a535754e324b4890c7615296a"
            "883e9ecf361d8a371fa1fce93")
COMPILE_SHA = ("b72761d36752e603353661f21b8b19805b82"
               "c4d658f880decdf9ec2201d18661")
AT_SHA = ("2f79f14dce654ec0e8056c015c917fde1bd7f1e15"
          "5ef732580659b554dc66b4f")
SVG_SHA = ("4949c3c257564e41581b6195340b55b9cbed5ab3"
           "4a7fd0d8486f2eaa96a783aa")
CHAPTERS_SHA = ("5bd0487706fdfc15b941cdad2d66432df177"
                "91d205c5a8b87b380b1754559c52")
MANIFEST_SHA = ("b9e34d071754baad6ee1f42e3dd8dbffd83d"
                "f5bd1599477a740af9f36cfa2150")
EXPORT_JSON_SHA = ("4f78de69df5cde023ec4b763a2b652396c"
                   "5d03fa173b09deccd813670d885291")
EXPORT_CSV_SHA = ("f31454cd4a7580230febf8fb78fbd4d5860"
                  "3299d4b0c408fc1895a677dafde29")
PNG_SHA = ("9ffcde2505513105b48de34beb15dcd474056427"
           "3bb48b953adcc1808aa46263")


def recording():
    return {"id": "rec1", "label": "Harbour match",
            "kind": "gameplay", "duration_s": 600.0,
            "hash": "a1b2c3", "untouched": True}


def _reframe():
    return {"mode": "crop", "aspect": "9:16",
            "yaw": None, "pitch": None, "fov": None}


def candidates():
    return [
        {"id": "c1", "label": "Opening goal",
         "in_s": 10.0, "out_s": 22.0,
         "signals": {"audio": 0.9, "visual": 0.8,
                     "speech": 0.5},
         "score": 0.78, "override_reason": "",
         "reframe": _reframe()},
        {"id": "c2", "label": "Photo finish",
         "in_s": 100.0, "out_s": 115.0,
         "signals": {"audio": 0.95, "visual": 0.9,
                     "speech": 0.6},
         "score": 0.86, "override_reason": "",
         "reframe": _reframe()},
        {"id": "c3", "label": "Quiet lap",
         "in_s": 200.0, "out_s": 210.0,
         "signals": {"audio": 0.5, "visual": 0.4,
                     "speech": 0.5},
         "score": 0.46, "override_reason": "",
         "reframe": _reframe()},
        {"id": "c4", "label": "Final save",
         "in_s": 300.0, "out_s": 318.0,
         "signals": {"audio": 0.85, "visual": 0.95,
                     "speech": 0.7},
         "score": 0.86, "override_reason": "",
         "reframe": _reframe()}]


def protected():
    return [
        {"id": "p1", "kind": "dialogue",
         "label": "Commentary line",
         "in_s": 98.0, "out_s": 100.0},
        {"id": "p2", "kind": "event",
         "label": "Save reaction",
         "in_s": 318.0, "out_s": 325.0}]


def captions():
    return [{"start_s": 0, "end_s": 22.5,
             "text": "the opening goal stuns the "
                     "harbour"},
            {"start_s": 22.5, "end_s": 45,
             "text": "a final save seals the match"}]


def probes():
    return [{"t_s": 1.0, "expect_clip": "c1"},
            {"t_s": 20.0, "expect_clip": "c2"},
            {"t_s": 40.0, "expect_clip": "c4"}]


def bundle(**over):
    data = {"board": {"name": "bestcut-demo"},
            "licence": "contract-only",
            "title": "bestcut-demo",
            "recording": recording(),
            "candidates": candidates(),
            "selected": ["c2", "c4", "c1"],
            "protected": protected(),
            "exports": ["final_mp4", "clips",
                        "transcript", "vertical"],
            "local": {"hosted_models": False,
                      "originals_unchanged": True},
            "target_s": 45.0, "max_clips": 3,
            "min_score": 0.5,
            "fps": 30, "declared_duration_s": 45.0,
            "probes": probes(),
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = bestcut.bestcut_compile(
            data["title"], data["recording"],
            data["candidates"], data["selected"],
            **bestcut._bestcut_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    data = bundle()
    return ((data["title"], data["recording"],
             data["candidates"], data["selected"]),
            bestcut._bestcut_kwargs(data))


def report_of(data):
    return bestcut.bestcut_report(
        bestcut.bestcut_plan(data))


def codes_of(data):
    return {f["code"] for f in bestcut.bestcut_check(
        bestcut.bestcut_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class BestcutCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = bestcut.bestcut_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["candidates"], 4)
        self.assertEqual(st["selected"], 3)
        self.assertEqual(out["frames"], 1350)
        self.assertEqual(st["mean_selected_score"],
                         0.833333)
        self.assertEqual(st["compression_ratio"],
                         0.075)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_ranking_computed(self):
        args, kwargs = args_kwargs()
        out = bestcut.bestcut_compile(*args, **kwargs)
        self.assertEqual(
            {r["id"]: r["rank"]
             for r in out["candidates"]},
            {"c1": 3, "c2": 1, "c3": 4, "c4": 2})
        self.assertEqual(out["selected"],
                         ["c2", "c4", "c1"])
        self.assertEqual([r["id"] for r in out["clips"]],
                         ["c1", "c2", "c4"])

    def test_weighted_score(self):
        args, kwargs = args_kwargs()
        out = bestcut.bestcut_compile(*args, **kwargs)
        self.assertEqual(out["stats"]["best_score"],
                         0.86)

    def test_at_20_state(self):
        args, kwargs = args_kwargs()
        hit = bestcut.bestcut_at(*args, 20.0, **kwargs)
        self.assertEqual(hit["sha256"], AT_SHA)
        self.assertEqual(hit["clip"], "c2")
        self.assertEqual(hit["rank"], 1)
        self.assertEqual(hit["source_t"], 108.0)
        self.assertEqual(hit["caption"]["word"],
                         "harbour")

    def test_at_end_state(self):
        args, kwargs = args_kwargs()
        hit = bestcut.bestcut_at(*args, 45.0, **kwargs)
        self.assertEqual(hit["clip"], "c4")

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        first = bestcut.bestcut_at(*args, 20.0,
                                   **kwargs)
        bestcut.bestcut_at(*args, 1.0, **kwargs)
        again = bestcut.bestcut_at(*args, 20.0,
                                   **kwargs)
        self.assertEqual(first, again)

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            bestcut.bestcut_at(*args, 46.0, **kwargs)
        with self.assertRaises(ValueError):
            bestcut.bestcut_at(*args, -1.0, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            bestcut.bestcut_compile(
                "", recording(), candidates(), ["c1"])
        with self.assertRaises(ValueError):
            bestcut.bestcut_compile(
                "t", "nope", candidates(), ["c1"])
        with self.assertRaises(ValueError):
            bestcut.bestcut_compile(
                "t", recording(), ["nope"], ["c1"])
        with self.assertRaises(ValueError):
            bestcut.bestcut_compile(
                "t", recording(), candidates(), ["c1"],
                protected=["nope"])

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            bestcut.bestcut_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            bestcut.bestcut_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            bestcut.bestcut_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            bestcut.bestcut_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            bestcut.bestcut_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        payload = json.loads(
            bestcut.bestcut_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["stats"]["selected"],
                         3)
        self.assertTrue(payload["stats"]["ship_ready"])
        csv_text = bestcut.bestcut_export_csv_text(
            *args, **kwargs)
        self.assertIn("c2,1,0.860", csv_text)
        svg = bestcut.bestcut_svg_text(*args, **kwargs)
        self.assertIn("bestcut", svg)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = bestcut.bestcut_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class BestcutGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)

    def test_bad_report(self):
        report = report_of(
            bundle(licence="MIT", captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"bestcut-licence",
             "bestcut-caption-coverage"})

    def test_warn_report(self):
        rows = candidates()
        rows[-1]["label"] = ""
        report = report_of(bundle(candidates=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)

    def test_duplicate_block(self):
        rows = candidates()
        rows.append(dict(rows[0]))
        self.assertIn("bestcut-duplicate-id",
                      codes_of(bundle(candidates=rows)))

    def test_recording_block(self):
        rec = recording()
        rec["untouched"] = False
        self.assertIn("bestcut-recording",
                      codes_of(bundle(recording=rec)))
        self.assertIn(
            "bestcut-recording",
            codes_of(bundle(local={
                "hosted_models": True,
                "originals_unchanged": True})))
        rec = recording()
        rec["kind"] = "vlog"
        self.assertIn("bestcut-recording",
                      codes_of(bundle(recording=rec)))

    def test_bad_candidate_block(self):
        rows = candidates()
        rows[0]["score"] = 0.99
        self.assertIn("bestcut-bad-candidate",
                      codes_of(bundle(candidates=rows)))
        rows = candidates()
        del rows[0]["signals"]["speech"]
        self.assertIn("bestcut-bad-candidate",
                      codes_of(bundle(candidates=rows)))

    def test_selection_block(self):
        self.assertIn(
            "bestcut-selection",
            codes_of(bundle(selected=["c3", "c1"])))
        self.assertIn(
            "bestcut-selection",
            codes_of(bundle(selected=["nope"])))
        self.assertIn(
            "bestcut-selection",
            codes_of(bundle(max_clips=2)))

    def test_override_allows_skip(self):
        rows = candidates()
        rows[1]["override_reason"] = "rights hold"
        codes = codes_of(bundle(
            candidates=rows, selected=["c4", "c1"],
            target_s=30.0, declared_duration_s=30.0,
            captions=[{"start_s": 0, "end_s": 30,
                       "text": "a final save seals "
                               "the match"}],
            probes=[{"t_s": 1.0, "expect_clip": "c1"}]))
        self.assertNotIn("bestcut-selection", codes)

    def test_protected_cut_block(self):
        rows = protected()
        rows[0]["out_s"] = 105.0
        self.assertIn("bestcut-protected",
                      codes_of(bundle(protected=rows)))

    def test_exports_and_reframe(self):
        self.assertIn(
            "bestcut-exports",
            codes_of(bundle(exports=["clips"])))
        rows = candidates()
        rows[0]["reframe"] = {"mode": "",
                              "aspect": ""}
        self.assertIn("bestcut-reframe",
                      codes_of(bundle(candidates=rows)))
        rec = recording()
        rec["kind"] = "360"
        self.assertIn("bestcut-reframe",
                      codes_of(bundle(recording=rec)))

    def test_probe_mismatch_and_unknown_block(self):
        bad = [{"t_s": 20, "expect_clip": "c4"},
               {"t_s": 20, "expect_clip": "nope"}]
        codes = codes_of(bundle(probes=bad))
        self.assertIn("bestcut-probe-mismatch", codes)
        self.assertIn("bestcut-unknown-probe", codes)

    def test_format_and_empty_block(self):
        self.assertIn("bestcut-format",
                      codes_of(bundle(fps=12)))
        self.assertIn("bestcut-empty",
                      codes_of(bundle(candidates=[],
                                      selected=[])))

    def test_timeline_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 90,
                 "text": " ".join(["word"] * 90)}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("bestcut-timeline-outside",
                      codes)
        caps = [{"start_s": 0, "end_s": 45,
                 "text": " ".join(["word"] * 200)}]
        self.assertIn("bestcut-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_board_and_status_block(self):
        self.assertIn("bestcut-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("bestcut-output-failed",
                      codes_of(bundle(status="failed")))
        self.assertIn("bestcut-status-unknown",
                      codes_of(bundle(status="maybe")))

    def test_invalid_input_blocks(self):
        self.assertIn("bestcut-invalid-input",
                      codes_of(bundle(fps="soon")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("bestcut-rendered-mismatch",
                      codes_of(data))

    def test_duration_drift_block(self):
        self.assertIn(
            "bestcut-duration",
            codes_of(bundle(target_s=60.0)))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT", captions=[])
        data["accepted"] = [
            {"code": "bestcut-licence",
             "reason": "owner accepted the licence note"},
            {"code": "bestcut-caption-coverage",
             "reason": "silent film by design"}]
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(len(report["waived"]), 2)

    def test_coverage_seven(self):
        coverage = bestcut.bestcut_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "recording", "ranking",
             "selection", "protected", "reframe",
             "totals"])

    def test_text_and_check(self):
        plan = bestcut.bestcut_plan(bundle())
        check = bestcut.bestcut_check(plan)
        self.assertTrue(check["ok"])
        text = bestcut.bestcut_text(plan)
        self.assertIn("bestcut: 0 error(s)", text)
        self.assertIn("SHIPS", text)

    def test_handler_measure_and_declared(self):
        handler = bestcut.HANDLERS["film.bestcut"]
        data = bundle()
        del data["rendered"]
        measured = handler(data)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["bestcut_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = bestcut.HANDLERS["film.bestcut"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/bestcut_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 298)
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
            report_sha(demo["bestcut_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["bestcut_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["bestcut_failure"]),
            BAD_SHA)


class BestcutRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.bestcut", bestcut.HANDLERS)
        self.assertIn("film.bestcut", bestcut.INFO)
        if "film.bestcut" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 345)
            plan = core.plan(
                "أفضل لحظات اختيار مرشحون درجة ترتيب "
                "محمي bestcut cutpoint")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.bestcut", ids)


class BestcutExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = captions()[:1]
        out = bestcut.bestcut_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_no_captions_zero_coverage(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = []
        out = bestcut.bestcut_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)

    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = bestcut.bestcut_compile(*args, **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = candidates()
        snapshot = copy.deepcopy(rows)
        bestcut.bestcut_compile(
            "bestcut-demo", recording(), rows,
            ["c2", "c4", "c1"],
            **bestcut._bestcut_kwargs(bundle()))
        self.assertEqual(rows, snapshot)

    def test_chronological_assembly(self):
        args, kwargs = args_kwargs()
        out = bestcut.bestcut_compile(*args, **kwargs)
        self.assertEqual(
            [(r["start_s"], r["end_s"])
             for r in out["clips"]],
            [(0.0, 12.0), (12.0, 27.0),
             (27.0, 45.0)])

    def test_target_drift_measured(self):
        args, kwargs = args_kwargs()
        kwargs["target_s"] = 44.0
        out = bestcut.bestcut_compile(*args, **kwargs)
        self.assertEqual(out["stats"]["target_drift"],
                         1.0)

    def test_probe_source_t(self):
        args, kwargs = args_kwargs()
        out = bestcut.bestcut_compile(*args, **kwargs)
        self.assertTrue(all(r["passed"]
                            for r in out["probes"]))
        self.assertEqual(out["probes"][1]["source_t"],
                         108.0)

    def test_unlabelled_candidate_warns(self):
        rows = candidates()
        rows[0]["label"] = ""
        self.assertIn("bestcut-unlabelled",
                      codes_of(bundle(candidates=rows)))


if __name__ == "__main__":
    unittest.main()
