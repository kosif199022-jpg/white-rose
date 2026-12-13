"""اختبارات بوابة film.slatelog (سجل كلاكيت، run152).

سطور وإعدادات ولقطات وكاميرات وتعليقات إثبات القلم
الحي نفسها (slatelog-demo: 8 سطور، 4 إعدادات،
9 لقطات، 12 ثانية)؛ حقائق الإثبات معاد إنتاجها:
أثمان 16.0، تقييمات circle 4 وkeep 2 وhold 2 و
ng 1، صالحة 6، صور استمرارية 11، تعليقات 100%.
التجميع c083c7e7… والجيدة 5bd952c4… والسيئة
4d90a0da… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية 5c93eb23… (سطور بلا عناوين) وat(a2)
‏76df0787… وat(wrap) ‏dd9b49d6… وSVG
‏23471f1b… والفصول c0d87701… والبيان
732c20e9… ولقطات JSON ‏ee95294b… وCSV
‏46516f5f… وتقرير القلم 7d0713fa… وdemo القلم
4e970756… كلها مطابقة للقلم. PNG الخام
9b025451… وورقة القلم المنشورة مركّبة
bc9ecd11….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, slatelog

GOOD_SHA = ("5bd952c455008c0bf8deeea529eca886c1c33c"
            "91cdda110c4362cdca40ed5974")
BAD_SHA = ("4d90a0dabb56f4571c92675c511d40cca3d992"
           "324fa61597359b12caa927c76e")
WARN_SHA = ("5c93eb23309a225ec0d44c0674423249471886"
            "609c8e5a7fa4456294b3425fd1")
COMPILE_SHA = ("c083c7e73f8112294b30b5c3f99cc3574a19"
               "ea1250056970b92e535bacd4dfac")
AT_SHA = ("76df07870f4d00fc5cee042d65ed775187d596e"
          "a30dddf26ed9cda6f54745956")
WRAP_SHA = ("dd9b49d6e375fb65b77de96256ca5bf48dc7d0"
            "7aa3abf3aa4d6c95859d2395b1")
SVG_SHA = ("23471f1b1968a0855d9bc0cc0b8defab84d947f"
           "45daaaeef7332ee7381b76cd2")
CHAPTERS_SHA = ("c0d87701aaafd4cb4c703d6e3ac44c47e12"
                "f6e6d557e75f2191de8e1d91723fc")
MANIFEST_SHA = ("732c20e9636792964d12020b291e38158c4"
                "7b63db91d346bec671c6f31767205")
TAKES_JSON_SHA = ("ee95294b1acfdf2a95802827281401397"
                  "645f2b7e18c1246f023874194d3a5ba")
TAKES_CSV_SHA = ("46516f5f0ebac7cf80bb114a6eace6ad2f"
                 "e4b48996b0c51f272ef072f3a2d231")
PNG_SHA = ("9b025451e5644c63a9163b56519bad9a2c37bc5"
           "4b65b98043f1b34f8d17dbafa")


def lines():
    rows = [
        ("l1", "dawn river bank", "s1", "action", ""),
        ("l2", "ana greets omar", "s1", "dialogue",
         "ana"),
        ("l3", "omar answers", "s1", "dialogue",
         "omar"),
        ("l4", "ana lifts key", "s1", "dialogue",
         "ana"),
        ("l5", "market opens", "s2", "action", ""),
        ("l6", "layla calls out", "s2", "dialogue",
         "layla"),
        ("l7", "ana bargains", "s2", "dialogue",
         "ana"),
        ("l8", "layla agrees", "s2", "dialogue",
         "layla")]
    return [{"id": lid, "label": label,
             "scene": scene, "kind": kind,
             "speaker": speaker, "eighths": 2}
            for lid, label, scene, kind, speaker
            in rows]


def setups():
    rows = [
        ("a1", "s1 master wide", "s1", "master",
         "wide", "l1", "l4", []),
        ("a2", "s1 ana close", "s1", "coverage",
         "close-up", "l2", "l4", ["l3"]),
        ("b1", "s2 master wide", "s2", "master",
         "wide", "l5", "l8", []),
        ("b2", "s2 layla close", "s2", "coverage",
         "close-up", "l6", "l8", ["l7"])]
    return [{"id": sid, "label": label,
             "scene": scene, "track": track,
             "shot": shot, "line_start": start,
             "line_end": end, "off_camera": list(off)}
            for sid, label, scene, track, shot,
            start, end, off in rows]


def takes():
    rows = [
        ("t1", "a1 take one", "a1", 1, "hold", 1),
        ("t2", "a1 take two", "a1", 2, "circle", 2),
        ("t3", "a2 take one", "a2", 1, "ng", 1),
        ("t4", "a2 take two", "a2", 2, "keep", 1),
        ("t5", "a2 take three", "a2", 3, "circle", 1),
        ("t6", "b1 take one", "b1", 1, "keep", 1),
        ("t7", "b1 take two", "b1", 2, "circle", 2),
        ("t8", "b2 take one", "b2", 1, "hold", 1),
        ("t9", "b2 take two", "b2", 2, "circle", 1)]
    return [{"id": tid, "label": label,
             "setup": setup, "take_no": no,
             "rating": rating,
             "timecode": "01:00:%02d:00" % (no * 10),
             "duration_s": 8.0, "stills": stills}
            for tid, label, setup, no, rating,
            stills in rows]


def cameras():
    return [{
        "id": "c%d" % index,
        "label": "camera report %d" % index,
        "take": "t%d" % index, "camera": "A",
        "roll": "R1" if index <= 5 else "R2",
        "focal_mm": 35 if index % 2 else 50,
        "aperture": 2.8, "iso": 800,
        "color_temp_k": 5600, "lut": "show-lut",
        "filtration": "nd3",
        "movement": "static" if index % 2 else "pan"}
        for index in range(1, 10)]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "eight lines lined for coverage"},
            {"start_s": 6, "end_s": 12,
             "text": "circled takes ready for "
                     "editorial"}]


def bundle(**over):
    data = {"log": {"name": "slatelog-demo"},
            "licence": "contract-only",
            "title": "slatelog-demo",
            "lines": lines(), "setups": setups(),
            "takes": takes(), "cameras": cameras(),
            "duration_s": 12.0,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = slatelog.slatelog_compile(
            data["title"], data["lines"],
            data["setups"], data["takes"],
            data["cameras"], data["duration_s"],
            captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("slatelog-demo", lines(), setups(),
             takes(), cameras(), 12.0),
            {"captions": captions()})


def report_of(data):
    return slatelog.slatelog_report(
        slatelog.slatelog_plan(data))


def codes_of(data):
    return {f["code"] for f in
            slatelog.slatelog_check(
                slatelog.slatelog_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class SlatelogCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = slatelog.slatelog_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["lines"], 8)
        self.assertEqual(st["setups"], 4)
        self.assertEqual(st["takes"], 9)
        self.assertEqual(st["cameras"], 9)
        self.assertEqual(st["total_eighths"], 16.0)
        self.assertEqual(st["usable_takes"], 6)
        self.assertEqual(st["circled_takes"], 4)
        self.assertEqual(st["stills"], 11)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["uncovered_dialogue"], [])

    def test_coverage_lanes_and_mixes(self):
        args, kwargs = args_kwargs()
        out = slatelog.slatelog_compile(*args, **kwargs)
        st = out["stats"]
        self.assertEqual(st["kind_mix"],
                         {"action": 2, "dialogue": 6})
        self.assertEqual(st["track_mix"],
                         {"coverage": 2, "master": 2})
        self.assertEqual(
            st["rating_mix"],
            {"circle": 4, "hold": 2, "keep": 2,
             "ng": 1})
        self.assertEqual(st["line_coverage"]["l3"],
                         ["a1", "a2"])
        self.assertEqual(
            out["lines"][2]["off_camera_in"], ["a2"])
        self.assertEqual(out["scenes"][0]["eighths"],
                         8.0)
        self.assertEqual(out["setups"][1]["circled"],
                         ["t5"])

    def test_rating_aliases(self):
        rows = takes()
        rows[1]["rating"] = "circled"
        rows[2]["rating"] = "n/g"
        out = slatelog.slatelog_compile(
            "slatelog-demo", lines(), setups(), rows,
            cameras(), 12.0, captions=captions())
        self.assertEqual(out["stats"]["rating_mix"]
                         ["circle"], 4)
        self.assertEqual(out["stats"]["rating_mix"]
                         ["ng"], 1)

    def test_at_lookup_and_wrap(self):
        args, kwargs = args_kwargs()
        row = slatelog.slatelog_at(*args, "a2", **kwargs)
        self.assertEqual(report_sha(row), AT_SHA)
        self.assertEqual(row["setup"]["label"],
                         "s1 ana close")
        self.assertEqual(len(row["takes"]), 3)
        wrap = slatelog.slatelog_at(
            *args, "wrap", **kwargs)
        self.assertEqual(report_sha(wrap), WRAP_SHA)
        self.assertEqual(wrap["setup_count"], 4)

    def test_at_unknown(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            slatelog.slatelog_at(*args, "z9", **kwargs)

    def test_structural_refusals(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            slatelog.slatelog_compile(
                "", *args[1:], **kwargs)
        with self.assertRaises(ValueError):
            slatelog.slatelog_compile(
                "x", lines(), setups(), takes(),
                cameras(), 0)
        with self.assertRaises(ValueError):
            slatelog.slatelog_compile(
                "x", "nope", setups(), takes(),
                cameras(), 12.0)
        bad = lines()
        bad[0]["eighths"] = "many"
        with self.assertRaises(ValueError):
            slatelog.slatelog_compile(
                "x", bad, setups(), takes(), cameras(),
                12.0, captions=captions())
        with self.assertRaises(ValueError):
            slatelog.slatelog_compile(
                *args, captions=[{"start_s": 2,
                                  "end_s": 1,
                                  "text": "bad"}])

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            slatelog.slatelog_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            slatelog.slatelog_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            slatelog.slatelog_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_takes_sheet_contents(self):
        args, kwargs = args_kwargs()
        sheet = slatelog.slatelog_takes_json_text(
            *args, **kwargs)
        self.assertEqual(text_sha(sheet),
                         TAKES_JSON_SHA)
        payload = json.loads(sheet)
        self.assertEqual(payload["lines"], 8)
        self.assertEqual(len(payload["ale_rows"]), 9)
        self.assertEqual(payload["ale_rows"][1]
                         ["rating"], "circle")
        csv_text = slatelog.slatelog_takes_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv_text),
                         TAKES_CSV_SHA)
        rows = csv_text.splitlines()
        self.assertTrue(rows[0].startswith(
            "scene,setup,take"))
        self.assertTrue(rows[1].startswith(
            "s1,a1,t1,1,hold"))
        self.assertTrue(rows[-1].startswith("total"))
        self.assertEqual(len(rows), 11)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = slatelog.slatelog_png_bytes(
            *args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class SlatelogGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertTrue(report["slatelog_ready"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"slatelog-licence",
             "slatelog-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        rows = lines()
        for row in rows:
            row["label"] = ""
        report = report_of(bundle(lines=rows))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_uncovered_dialogue_blocks(self):
        data = bundle(
            setups=[s for s in setups()
                    if s["id"] != "b2"],
            takes=[t for t in takes()
                   if t["setup"] != "b2"],
            cameras=[c for c in cameras()
                     if c["take"] not in ("t8", "t9")])
        # b1 master still covers l6-l8; drop it too
        data = bundle(
            setups=[s for s in setups()
                    if s["scene"] == "s1"],
            takes=[t for t in takes()
                   if t["setup"] in ("a1", "a2")],
            cameras=[c for c in cameras()
                     if c["take"] in
                     ("t1", "t2", "t3", "t4", "t5")])
        self.assertIn("slatelog-uncovered-dialogue",
                      codes_of(data))
        self.assertFalse(report_of(data)["ok"])

    def test_unknown_refs_block(self):
        srows, trows, crows = setups(), takes(), \
            cameras()
        srows[0]["line_end"] = "l99"
        trows[0]["setup"] = "z9"
        crows[0]["take"] = "t99"
        codes = codes_of(bundle(setups=srows,
                                takes=trows,
                                cameras=crows))
        self.assertIn("slatelog-unknown-line", codes)
        self.assertIn("slatelog-unknown-setup", codes)
        self.assertIn("slatelog-unknown-take", codes)

    def test_duplicate_and_empty_block(self):
        rows = lines()
        rows.append(dict(rows[0]))
        self.assertIn("slatelog-duplicate-id",
                      codes_of(bundle(lines=rows)))
        self.assertIn("slatelog-empty",
                      codes_of(bundle(lines=[])))

    def test_bad_kind_track_rating_block(self):
        lrows, srows, trows = lines(), setups(), takes()
        lrows[0]["kind"] = "song"
        srows[0]["track"] = "insert"
        trows[0]["rating"] = "maybe"
        self.assertIn(
            "slatelog-bad-input",
            codes_of(bundle(lines=lrows, setups=srows,
                            takes=trows)))

    def test_no_usable_blocks(self):
        rows = takes()
        for row in rows:
            if row["setup"] == "b2":
                row["rating"] = "ng"
        self.assertIn("slatelog-no-usable-take",
                      codes_of(bundle(takes=rows)))

    def test_circled_no_camera_blocks(self):
        rows = [c for c in cameras()
                if c["take"] != "t2"]
        self.assertIn("slatelog-circled-no-camera",
                      codes_of(bundle(cameras=rows)))

    def test_duplicate_numbers_reports_block(self):
        trows, crows = takes(), cameras()
        trows[1]["take_no"] = 1
        crows[1]["take"] = "t1"
        codes = codes_of(bundle(takes=trows,
                                cameras=crows))
        self.assertIn("slatelog-duplicate-take-number",
                      codes)
        self.assertIn(
            "slatelog-duplicate-camera-report", codes)

    def test_off_camera_and_scene_block(self):
        rows = setups()
        rows[1]["off_camera"] = ["l8"]
        rows[2]["line_start"] = "l4"
        codes = codes_of(bundle(setups=rows))
        self.assertIn("slatelog-off-camera-outside",
                      codes)
        self.assertIn("slatelog-scene-mismatch", codes)

    def test_timeline_outside_blocks(self):
        caps = captions() + [{
            "start_s": 11, "end_s": 13,
            "text": "outside the piece"}]
        self.assertIn("slatelog-timeline-outside",
                      codes_of(bundle(captions=caps)))

    def test_wrap_warnings(self):
        trows = [t for t in takes()
                 if t["setup"] != "b2"]
        trows[1]["stills"] = 0
        trows[0]["timecode"] = ""
        crows = [c for c in cameras()
                 if c["take"] not in ("t8", "t9")]
        crows[0]["focal_mm"] = None
        crows[0]["roll"] = ""
        data = bundle(takes=trows, cameras=crows)
        codes = codes_of(data)
        self.assertIn("slatelog-unshot-setup", codes)
        self.assertIn("slatelog-circled-no-still",
                      codes)
        self.assertIn("slatelog-missing-take-fields",
                      codes)
        self.assertIn("slatelog-missing-camera-fields",
                      codes)
        self.assertTrue(report_of(data)["ok"])

    def test_uncovered_action_no_master_warn(self):
        rows = [s for s in setups() if s["id"] != "a1"]
        trows = [t for t in takes()
                 if t["setup"] != "a1"]
        crows = [c for c in cameras()
                 if c["take"] not in ("t1", "t2")]
        codes = codes_of(bundle(setups=rows,
                                takes=trows,
                                cameras=crows))
        self.assertIn("slatelog-uncovered-action",
                      codes)
        self.assertIn("slatelog-no-master", codes)

    def test_duplicate_label_fast_caption_warn(self):
        lrows = lines()
        lrows[1]["label"] = lrows[0]["label"]
        caps = [{"start_s": 0, "end_s": 1,
                 "text": "one two three four five six"},
                {"start_s": 1, "end_s": 12,
                 "text": "slow enough caption here"}]
        codes = codes_of(bundle(lines=lrows,
                                captions=caps))
        self.assertIn("slatelog-duplicate-label", codes)
        self.assertIn("slatelog-fast-caption", codes)

    def test_log_and_status_block(self):
        self.assertIn("slatelog-log-undeclared",
                      codes_of(bundle(log={})))
        self.assertIn(
            "slatelog-output-failed",
            codes_of(bundle(status="failed")))
        self.assertIn(
            "slatelog-status-unknown",
            codes_of(bundle(status="shipped")))

    def test_invalid_input_blocks(self):
        self.assertIn(
            "slatelog-invalid-input",
            codes_of(bundle(duration_s=-1)))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("slatelog-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT", accepted=[{
            "code": "slatelog-licence",
            "reason": "owner accepted contract lead"}])
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(report["waived"],
                         ["slatelog-licence"])

    def test_coverage_seven(self):
        cov = slatelog.slatelog_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "lines", "coverage", "takes",
             "cameras", "wrap", "captioned"])

    def test_text_and_check(self):
        plan = slatelog.slatelog_plan(bundle())
        checked = slatelog.slatelog_check(plan)
        self.assertTrue(checked["ok"])
        text = slatelog.slatelog_text(plan)
        self.assertIn("slatelog", text)
        self.assertIn("SHIPS", text)

    def test_handler_measure_and_declared(self):
        handler = slatelog.HANDLERS["film.slatelog"]
        measured = handler({
            "log": {"name": "slatelog-demo"},
            "licence": "contract-only",
            "title": "slatelog-demo",
            "lines": lines(), "setups": setups(),
            "takes": takes(), "cameras": cameras(),
            "duration_s": 12.0,
            "captions": captions()})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["ok"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertTrue(declared["ok"])

    def test_handler_rejects(self):
        handler = slatelog.HANDLERS["film.slatelog"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/slatelog_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 274)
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
            report_sha(demo["slatelog_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["slatelog_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["slatelog_failure"]),
            BAD_SHA)


class SlatelogRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.slatelog",
                      slatelog.HANDLERS)
        self.assertIn("film.slatelog", slatelog.INFO)
        if "film.slatelog" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 407)
            plan = core.plan(
                "كلاكيت سجل لقطات سيناريو مخطط سطور "
                "حوار خارج كادر تقييم دائرة تقرير "
                "كاميرا مصالحة slatelog lined script "
                "take log slate coverage off-camera "
                "circle camera report ale wrap")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.slatelog", ids)


class SlatelogExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, _ = args_kwargs()
        out = slatelog.slatelog_compile(
            *args, captions=captions()[:1])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_page_eighths_alias(self):
        rows = lines()
        rows[0]["page_eighths"] = rows[0].pop("eighths")
        out = slatelog.slatelog_compile(
            "slatelog-demo", rows, setups(), takes(),
            cameras(), 12.0, captions=captions())
        self.assertEqual(out["stats"]["total_eighths"],
                         16.0)
        self.assertEqual(out["sha256"], COMPILE_SHA)

    def test_stills_list_and_scene_alias(self):
        trows = takes()
        trows[0]["continuity_stills"] = ["a", "b"]
        del trows[0]["stills"]
        out = slatelog.slatelog_compile(
            "slatelog-demo", lines(), setups(), trows,
            cameras(), 12.0, captions=captions())
        self.assertEqual(out["takes"][0]["stills"], 2)
        self.assertEqual(out["stats"]["stills"], 12)

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)


if __name__ == "__main__":
    unittest.main()
