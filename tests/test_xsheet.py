"""اختبارات بوابة film.xsheet (ورقة تعريض، run148).

طبقات ومقاطع وتعليقات إثبات القلم الحي نفسها
(sheet-demo: 3 طبقات، 9 مقاطع، 12 ثانية عند
24fps)؛ حقائق الإثبات معاد إنتاجها: 288 إطارًا،
رسوم معلنة/مستعملة 12/12، ثباتات 169 وأطول
ثبات 48 وتكرارات غليان 5، تغطية تعليقات
100%، at(5) إطار 120 وhero=h3 وbg=b3 وfx=f1.
التجميع 82132316… والجيدة 96840d95… والسيئة
486b4c6d… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية 362479a1… (طبقات بلا عناوين) وat(5)
742b3e69… وSVG ‏57788813… والفصول 0eaef93c…
والبيان 2b5f7170… وإطارات JSON ‏9791b568…
وCSV ‏819367bd… كلها مطابقة للقلم. PNG الخام
2c4821d6… وورقة القلم المنشورة مركّبة
ec280f57….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, xsheet

GOOD_SHA = ("96840d95faf6494a54098fbb0e0578ae0696d91063"
            "af67f5bf97116fe55e999c")
BAD_SHA = ("486b4c6d62092472775a01ad9e5b2237c08ea739478"
           "d2eb4eba963072ed59af5")
WARN_SHA = ("362479a1cb7a816ff16b75f4043e67bb2fe48c8f05"
            "1084dd83acf45abb6d25a8")
COMPILE_SHA = ("8213231641bc4b889aada812ab94268ad6233c20"
               "0d3944537a5e21c3c2f7abff")
AT_SHA = ("742b3e698ec3f05834b02ea865285fb144df62e9ce4d"
          "5f5bfb75f0f38c8dc8e8")
SVG_SHA = ("57788813f99ecf1ef9f67c3c86ad7782d5b500e0416"
           "8565df918c205ec92b7b2")
CHAPTERS_SHA = ("0eaef93c845ee09588e49ec045e5f50392002d4"
                "c93fe6064cdc6c716166a5811")
MANIFEST_SHA = ("2b5f71705cac8e943d996a2a0b70f9f42d118666"
                "7e998f358f90c1fb1bc70028")
FRAMES_JSON_SHA = ("9791b56849650f079314bcf9bb8a277254028"
                   "69ed871057addb6c1055d5c25a9")
FRAMES_CSV_SHA = ("819367bde378b11adbb43b016035ef84df36ac"
                  "83dd5193befda1fac6447ccd1e")
PNG_SHA = ("2c4821d63f1aad61f9ac26b5ada4d3ea25acbd260500"
           "a0c21f725a91cbfda99e")


def layers():
    return [
        {"id": "hero", "label": "hero layer",
         "drawings": ["h1", "h2", "h3", "h4", "h5", "h6"]},
        {"id": "bg", "label": "background layer",
         "drawings": ["b1", "b2", "b3"]},
        {"id": "fx", "label": "effects layer",
         "drawings": ["f1", "f2", "f3"]}]


def segments():
    return [
        {"id": "s1", "label": "hero walk in",
         "layer": "hero", "kind": "sequence",
         "spacing": "thirds", "start_s": 0, "end_s": 4,
         "step": 2, "drawings": ["h1", "h2", "h3", "h4"]},
        {"id": "s2", "label": "hero swing cycle",
         "layer": "hero", "kind": "cycle",
         "mode": "swing", "start_s": 4, "end_s": 8,
         "step": 2, "drawings": ["h3", "h4", "h5", "h6"]},
        {"id": "s3", "label": "hero boil settle",
         "layer": "hero", "kind": "boil", "seed": 7,
         "start_s": 8, "end_s": 12, "step": 3,
         "drawings": ["h1", "h2", "h3"]},
        {"id": "s4", "label": "bg pan in", "layer": "bg",
         "kind": "sequence", "start_s": 0, "end_s": 6,
         "step": 3, "drawings": ["b1", "b2", "b3"],
         "modifiers": {"pegbar": [12, 0]}},
        {"id": "s5", "label": "bg swing drift",
         "layer": "bg", "kind": "cycle", "mode": "swing",
         "start_s": 6, "end_s": 12, "step": 3,
         "drawings": ["b1", "b2", "b3"],
         "modifiers": {"pegbar": [-6, 2]}},
        {"id": "s6", "label": "fx tween in", "layer": "fx",
         "kind": "tween", "spacing": "halves",
         "start_s": 0, "end_s": 4, "step": 1,
         "drawings": ["f1", "f2"]},
        {"id": "s7", "label": "fx loop stretched",
         "layer": "fx", "kind": "cycle", "mode": "loop",
         "start_s": 4, "end_s": 8, "step": 2,
         "drawings": ["f1", "f2", "f3"],
         "modifiers": {"repeat": 2, "reverse": True,
                       "time_stretch": 1.5}},
        {"id": "s8", "label": "fx hold out", "layer": "fx",
         "kind": "hold", "start_s": 8, "end_s": 10,
         "step": 1, "drawings": ["f3"]},
        {"id": "s9", "label": "fx mirror tail",
         "layer": "fx", "kind": "sequence",
         "start_s": 10, "end_s": 12, "step": 2,
         "drawings": ["f1", "f2", "f3"],
         "modifiers": {"mirror": True}}]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "hero crosses the quiet square"},
            {"start_s": 6, "end_s": 12,
             "text": "lantern light follows them home"}]


def bundle(**over):
    data = {"sheet": {"name": "sheet-demo"},
            "licence": "contract-only",
            "title": "sheet-demo",
            "layers": layers(), "segments": segments(),
            "duration_s": 12.0, "fps": 24,
            "captions": captions(),
            "max_hold_frames": 48,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = xsheet.xsheet_compile(
            data["title"], data["layers"],
            data["segments"], data["duration_s"],
            fps=data["fps"], captions=data["captions"],
            max_hold_frames=data["max_hold_frames"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("sheet-demo", layers(), segments(), 12.0),
            {"fps": 24, "captions": captions(),
             "max_hold_frames": 48})


def report_of(data):
    return xsheet.xsheet_report(xsheet.xsheet_plan(data))


def codes_of(data):
    return {f["code"] for f in
            xsheet.xsheet_check(
                xsheet.xsheet_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class XsheetCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = xsheet.xsheet_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["layers"], 3)
        self.assertEqual(st["segments"], 9)
        self.assertEqual(st["total_frames"], 288)
        self.assertEqual(st["drawings_declared"], 12)
        self.assertEqual(len(st["drawings_used"]), 12)
        self.assertEqual(st["unused_drawings"], [])
        self.assertEqual(st["holds"], 169)
        self.assertEqual(st["longest_hold"], 48)
        self.assertEqual(st["boil_repeats"], 5)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(len(out["frames"]), 288)

    def test_expansion_kinds(self):
        args, kwargs = args_kwargs()
        frames = xsheet.xsheet_compile(
            *args, **kwargs)["frames"]
        self.assertEqual(frames[0]["layers"], {
            "hero": "h1", "bg": "b1", "fx": "f1"})
        self.assertTrue(all(
            frames[i]["layers"]["fx"] == "f3"
            for i in range(192, 240)))
        hero_cycle = [frames[i]["layers"]["hero"]
                      for i in range(96, 192)]
        self.assertIn("h6", hero_cycle)
        self.assertIn("h3", hero_cycle)
        self.assertEqual(frames[0]["blend"]["fx"], 0.0)
        self.assertEqual(frames[95]["blend"]["fx"], 1.0)
        self.assertEqual(frames[0]["pegbar"]["bg"],
                         [0.0, 0.0])
        self.assertGreater(frames[143]["pegbar"]["bg"][0],
                           11.0)

    def test_modifiers_applied(self):
        args, kwargs = args_kwargs()
        out = xsheet.xsheet_compile(*args, **kwargs)
        by_id = {s["id"]: s for s in out["segments"]}
        self.assertEqual(by_id["s7"]["sequence"],
                         ["f3", "f2", "f1",
                          "f3", "f2", "f1"])
        self.assertEqual(by_id["s7"]["effective_step"], 3)
        self.assertEqual(by_id["s9"]["sequence"],
                         ["f1", "f2", "f3", "f2"])

    def test_boil_deterministic(self):
        args, kwargs = args_kwargs()
        one = xsheet.xsheet_compile(*args, **kwargs)
        two = xsheet.xsheet_compile(*args, **kwargs)
        self.assertEqual(one["sha256"], two["sha256"])
        boil = [one["frames"][i]["layers"]["hero"]
                for i in range(192, 288)]
        self.assertLessEqual(set(boil), {"h1", "h2", "h3"})
        self.assertEqual(one["stats"]["boil_repeats"], 5)

    def test_at_lookup(self):
        args, kwargs = args_kwargs()
        out = xsheet.xsheet_at(*args, 5.0, **kwargs)
        self.assertEqual(report_sha(out), AT_SHA)
        self.assertEqual(out["frame"], 120)
        self.assertEqual(out["layers"]["hero"], "h3")
        self.assertEqual(out["layers"]["bg"], "b3")
        self.assertEqual(out["layers"]["fx"], "f1")

    def test_at_range(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            xsheet.xsheet_at(*args, 12.5, **kwargs)
        with self.assertRaises(ValueError):
            xsheet.xsheet_at(*args, -1, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            xsheet.xsheet_compile(
                "", layers(), segments(), 12.0)
        with self.assertRaises(ValueError):
            xsheet.xsheet_compile(
                "x", layers(), segments(), 0)
        with self.assertRaises(ValueError):
            xsheet.xsheet_compile(
                "x", layers(), segments(), 12.0, fps=0)
        with self.assertRaises(ValueError):
            xsheet.xsheet_compile(
                "x", "nope", segments(), 12.0)
        with self.assertRaises(ValueError):
            xsheet.xsheet_compile(
                "x", layers(), segments(), 12.0,
                max_hold_frames=0)
        with self.assertRaises(ValueError):
            xsheet.xsheet_compile(
                "x", layers(),
                [{"id": "a", "start_s": "soon"}], 12.0)
        with self.assertRaises(ValueError):
            xsheet.xsheet_compile(
                "x", layers(), segments(), 12.0,
                captions=[{"start_s": 2, "end_s": 1,
                           "text": "bad"}])

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            xsheet.xsheet_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            xsheet.xsheet_chapters_text(*args, **kwargs)),
            CHAPTERS_SHA)
        self.assertEqual(text_sha(
            xsheet.xsheet_manifest_text(*args, **kwargs)),
            MANIFEST_SHA)

    def test_frames_contents(self):
        args, kwargs = args_kwargs()
        sheet = xsheet.xsheet_frames_json_text(
            *args, **kwargs)
        self.assertEqual(text_sha(sheet), FRAMES_JSON_SHA)
        payload = json.loads(sheet)
        self.assertEqual(payload["total_frames"], 288)
        self.assertEqual(len(payload["frames"]), 288)
        csv_text = xsheet.xsheet_frames_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv_text),
                         FRAMES_CSV_SHA)
        lines = csv_text.splitlines()
        self.assertEqual(lines[0], "frame,t,hero,bg,fx")
        self.assertTrue(lines[1].startswith(
            "0,0.0,h1,b1,f1"))
        self.assertEqual(len(lines), 289)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = xsheet.xsheet_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class XsheetGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertTrue(report["xsheet_ready"])
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"xsheet-licence",
             "xsheet-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        rows = layers()
        for row in rows:
            row["label"] = ""
        report = report_of(bundle(layers=rows))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_unknown_drawing_blocks(self):
        rows = segments()
        rows[0]["drawings"] = ["h1", "h9"]
        self.assertIn("xsheet-unknown-drawing",
                      codes_of(bundle(segments=rows)))

    def test_unknown_layer_blocks(self):
        rows = segments()
        rows[0]["layer"] = "ghost"
        self.assertIn("xsheet-unknown-layer",
                      codes_of(bundle(segments=rows)))

    def test_bad_segment_blocks(self):
        rows = segments()
        rows[0]["step"] = 4
        rows[2]["seed"] = None
        self.assertIn("xsheet-bad-segment",
                      codes_of(bundle(segments=rows)))

    def test_bad_layer_blocks(self):
        rows = layers()
        rows[0]["drawings"] = []
        self.assertIn("xsheet-bad-layer",
                      codes_of(bundle(layers=rows)))

    def test_duplicate_and_empty_blocks(self):
        rows = segments()
        rows[1]["id"] = "s1"
        self.assertIn("xsheet-duplicate-id",
                      codes_of(bundle(segments=rows)))
        self.assertIn("xsheet-empty",
                      codes_of(bundle(segments=[])))

    def test_timeline_outside_blocks(self):
        rows = segments()
        rows[8]["end_s"] = 13
        self.assertIn("xsheet-timeline-outside",
                      codes_of(bundle(segments=rows)))

    def test_unused_and_long_hold_warn(self):
        rows = layers()
        rows[0]["drawings"].append("h7")
        data = bundle(layers=rows, max_hold_frames=24)
        codes = codes_of(data)
        self.assertIn("xsheet-unused-drawing", codes)
        self.assertIn("xsheet-long-hold", codes)
        self.assertTrue(report_of(data)["ok"])

    def test_gap_warns(self):
        self.assertIn(
            "xsheet-gap",
            codes_of(bundle(segments=segments()[:8])))

    def test_overlap_warns(self):
        rows = segments()
        rows.append(dict(rows[7], id="s10",
                         label="fx hold again"))
        self.assertIn("xsheet-overlap",
                      codes_of(bundle(segments=rows)))

    def test_duplicate_label_warns(self):
        rows = layers()
        rows[1]["label"] = "hero layer"
        self.assertIn("xsheet-duplicate-label",
                      codes_of(bundle(layers=rows)))

    def test_fast_caption_warns(self):
        caps = [{"start_s": 0, "end_s": 6,
                 "text": " ".join(["word"] * 25)},
                {"start_s": 6, "end_s": 12,
                 "text": "lantern light follows them home"}]
        self.assertIn("xsheet-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_sheet_and_status_block(self):
        self.assertIn("xsheet-sheet-undeclared",
                      codes_of(bundle(sheet={})))
        self.assertIn("xsheet-status-unknown",
                      codes_of(bundle(status="shipped")))
        self.assertIn("xsheet-output-failed",
                      codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        self.assertIn("xsheet-invalid-input",
                      codes_of(bundle(duration_s=-1)))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("xsheet-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        rows = layers()
        for row in rows:
            row["label"] = ""
        data = bundle(layers=rows, accepted=[{
            "code": "xsheet-unlabelled",
            "reason": "labels in host sheet"}])
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        coverage = xsheet.xsheet_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "layers", "segments",
             "expansion", "modifiers", "frames",
             "captioned"])

    def test_text_and_check(self):
        plan = xsheet.xsheet_plan(bundle())
        check = xsheet.xsheet_check(plan)
        self.assertTrue(check["ok"])
        self.assertIn("SHIPS", xsheet.xsheet_text(plan))

    def test_handler_measure_and_declared(self):
        handler = xsheet.HANDLERS["film.xsheet"]
        measured = handler({
            "sheet": {"name": "sheet-demo"},
            "licence": "contract-only",
            "title": "sheet-demo",
            "layers": layers(), "segments": segments(),
            "duration_s": 12.0, "captions": captions()})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["ok"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertTrue(declared["ok"])

    def test_handler_rejects(self):
        handler = xsheet.HANDLERS["film.xsheet"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/xsheet_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 270)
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
            report_sha(demo["xsheet_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["xsheet_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["xsheet_failure"]), BAD_SHA)


class XsheetRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.xsheet", xsheet.HANDLERS)
        self.assertIn("film.xsheet", xsheet.INFO)
        if "film.xsheet" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 289)
            plan = core.plan(
                "ورقة تعريض طبقات مقاطع رسوم ثبات "
                "xsheet exposure sheet layers segments "
                "drawings hold cycle boil tween pegbar")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.xsheet", ids)


class XsheetExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, _ = args_kwargs()
        out = xsheet.xsheet_compile(
            *args, captions=captions()[:1])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_at_end_and_gap(self):
        args, kwargs = args_kwargs()
        out = xsheet.xsheet_at(*args, 12.0, **kwargs)
        self.assertEqual(out["frame"], 287)

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)


if __name__ == "__main__":
    unittest.main()
