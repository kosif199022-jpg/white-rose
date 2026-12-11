"""اختبارات بوابة film.boardtable (جدول ستوري
بورد، run158).

صفوف وأغطية وتصدير إثبات القلم الحي نفسها
(boardtable-demo: 6 صفوف، غطاءان، 4 صيغ تصدير،
12 ثانية)؛ حقائق الإثبات معاد إنتاجها: أصول
معتمدة 5، كلمات حوار 25، تغطية خط زمني 100%،
جاهز للشحن، تعليقات 100%. التجميع d2e9337e…
والجيدة 4644769e… والسيئة 796575b2… (رخصة MIT
وتعليقات فارغة، خطآن) والتحذيرية bfdd8f6c…
(صفوف بلا عناوين) وat(s-open) ‏72d7037c…
وSVG ‏291a23e3… والفصول f5b5949d… والبيان
8a8a6434… وتصدير JSON ‏f0d38624… وCSV
‏14fb8446… وتقرير القلم ab829a3a… وdemo القلم
ecd8436e… كلها مطابقة للقلم. PNG الخام
12e038c2… وورقة القلم المنشورة مركّبة
a9478be0….
"""
import copy
import hashlib
import json
import unittest

from white_rose import boardtable, core

GOOD_SHA = ("4644769ea894ebdbf1acff501daed32dfcabd"
            "301f129f6bdccb0d8e62e060b9a")
BAD_SHA = ("796575b2e71d8117e3b2d33a570dbe5a657e4"
           "bfbbf673764ac2187c558f2c981")
WARN_SHA = ("bfdd8f6c9e16b5f3dc480b59c39cb748aea2e"
            "fbeafd2803433e690b741cf7c23")
COMPILE_SHA = ("d2e9337ed146dbd41acbbc30a27855b6a4a"
               "99d82569dec13efaca67f58defdb1")
AT_SHA = ("72d7037c0db49f28baae85fd69acb9ec0aee621"
          "e701dda29fda15ab68834e1c7")
SVG_SHA = ("291a23e3b4ad3366e16d8a62a677a2211ec140"
           "d97026b99efeea37d72be1a401")
CHAPTERS_SHA = ("f5b5949dc495f5c9eca9495a691f2a084e"
                "8464ad247029177fdd6884a0d4775b")
MANIFEST_SHA = ("8a8a6434ed398693d1b4d419125bbdb036"
                "3ac645a4813ea8226b49762be68ac7")
EXPORT_JSON_SHA = ("f0d38624e29b1ac2c9fd922e1d347e67"
                   "1b00c032107d869db19bcf5879ad4195")
EXPORT_CSV_SHA = ("14fb8446291d3f17fdb0f5d253d93013a"
                  "c0feb1a3dbf465adfac0317d1f1620c")
PNG_SHA = ("12e038c2a948ada60c07623e67faf2bf0300f5e"
           "13fb64c3b9479b16648f46cbd")


def rows():
    spec = [
        ("s-open", "opening wide", "generate",
         "wide shot of the harbour at dawn",
         "the harbour wakes at dawn"),
        ("s-walk", "walk to market", "upload",
         "tracking shot along the quay",
         "we walk to the market"),
        ("s-hands", "hands sketching", "draw",
         "close on hands sketching the boat",
         "every line tells a story"),
        ("s-sea", "sea stock shot", "stock",
         "waves rolling under grey light",
         "the sea keeps its rhythm"),
        ("s-face", "face in window light",
         "generate",
         "portrait by the workshop window",
         "she smiles at the plan"),
        ("s-end", "closing card", "none",
         "title card over the harbour", "")]
    out = []
    for index, (sid, label, method, desc,
                dialogue) in enumerate(spec):
        row = {"id": sid, "label": label,
               "order": index + 1,
               "description": desc,
               "dialogue": dialogue,
               "duration_s": 2,
               "method": method,
               "asset_status": "approved"
               if method != "none" else "none",
               "notes": "pacing beat %d" % (index + 1)}
        if dialogue:
            row["voiceover"] = {"offset_s": 0.2,
                                "duration_s": 1.6}
        out.append(row)
    return out


def covers():
    return [
        {"id": "cover-v", "label": "vertical cover",
         "orientation": "vertical", "width": 1080,
         "height": 1920, "shot": "s-open"},
        {"id": "cover-h",
         "label": "horizontal cover",
         "orientation": "horizontal", "width": 1920,
         "height": 1080, "shot": "s-face"}]


def exports():
    return ["md", "html", "docx", "txt"]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "the harbour wakes at dawn"},
            {"start_s": 6, "end_s": 12,
             "text": "every line tells a story"}]


def bundle(**over):
    data = {"board": {"name": "boardtable-demo"},
            "licence": "contract-only",
            "title": "boardtable-demo",
            "rows": rows(),
            "covers": covers(),
            "exports": exports(),
            "duration_s": 12.0,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            boardtable.boardtable_compile(
                data["title"], data["rows"],
                data["covers"], data["exports"],
                data["duration_s"],
                captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("boardtable-demo", rows(), covers(),
             exports(), 12.0),
            {"captions": captions()})


def report_of(data):
    return boardtable.boardtable_report(
        boardtable.boardtable_plan(data))


def codes_of(data):
    return {f["code"] for f in
            boardtable.boardtable_check(
                boardtable.boardtable_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class BoardtableCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = boardtable.boardtable_compile(
            *args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["rows"], 6)
        self.assertEqual(st["covers"], 2)
        self.assertEqual(st["exports"], 4)
        self.assertEqual(st["approved_assets"], 5)
        self.assertEqual(st["dialogue_words"], 25)
        self.assertEqual(st["overlaps"], [])
        self.assertEqual(st["gaps"], [])
        self.assertEqual(st["timeline_coverage"], 1.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_tiling_and_windows(self):
        args, kwargs = args_kwargs()
        out = boardtable.boardtable_compile(
            *args, **kwargs)
        windows = [(r["start_s"], r["end_s"])
                   for r in out["rows"]]
        self.assertEqual(windows, [
            (0.0, 2.0), (2.0, 4.0), (4.0, 6.0),
            (6.0, 8.0), (8.0, 10.0), (10.0, 12.0)])
        self.assertEqual(
            out["exports"],
            ["markdown", "html", "word",
             "plain-text"])

    def test_method_and_asset_mix(self):
        args, kwargs = args_kwargs()
        st = boardtable.boardtable_compile(
            *args, **kwargs)["stats"]
        self.assertEqual(st["method_mix"], {
            "draw": 1, "generate": 2, "none": 1,
            "stock": 1, "upload": 1})
        self.assertEqual(st["asset_mix"], {
            "approved": 5, "none": 1})
        self.assertEqual(st["orientations_present"],
                         ["horizontal", "vertical"])

    def test_dialogue_rates_and_covers(self):
        args, kwargs = args_kwargs()
        out = boardtable.boardtable_compile(
            *args, **kwargs)
        self.assertEqual(
            out["rows"][0]["speaking_wps"], 2.5)
        self.assertEqual(
            out["rows"][5]["speaking_wps"], 0.0)
        self.assertEqual(out["covers"][0]["aspect"],
                         0.5625)
        self.assertTrue(
            all(c["aspect_ok"] for c in out["covers"]))

    def test_at_lookup_and_summary(self):
        args, kwargs = args_kwargs()
        hit = boardtable.boardtable_at(
            *args, "s-open", **kwargs)
        self.assertEqual(hit["row"]["id"], "s-open")
        self.assertEqual(
            [c["id"] for c in hit["covers"]],
            ["cover-v"])
        self.assertEqual(report_sha(hit), AT_SHA)
        summary = boardtable.boardtable_at(
            *args, "summary", **kwargs)
        self.assertTrue(
            summary["summary"]["ship_ready"])
        self.assertEqual(summary["row_count"], 6)
        self.assertEqual(summary["cover_count"], 2)

    def test_at_unknown(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            boardtable.boardtable_at(
                *args, "z9", **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            boardtable.boardtable_compile(
                "", rows(), covers(), exports(), 12.0)
        with self.assertRaises(ValueError):
            boardtable.boardtable_compile(
                "t", rows(), covers(), exports(), -1)
        with self.assertRaises(ValueError):
            boardtable.boardtable_compile(
                "t", "nope", covers(), exports(), 12.0)
        bad = rows()
        bad[0]["order"] = "first"
        with self.assertRaises(ValueError):
            boardtable.boardtable_compile(
                "t", bad, covers(), exports(), 12.0)

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            boardtable.boardtable_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            boardtable.boardtable_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            boardtable.boardtable_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            boardtable.boardtable_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            boardtable.boardtable_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_sheet_contents(self):
        args, kwargs = args_kwargs()
        self.assertIn('id="shot-s-open"',
                      boardtable.boardtable_svg_text(
                          *args, **kwargs))
        self.assertIn(
            "shot 0.000 s-open",
            boardtable.boardtable_chapters_text(
                *args, **kwargs))
        self.assertIn(
            "# boardtable boardtable-demo",
            boardtable.boardtable_manifest_text(
                *args, **kwargs))
        payload = json.loads(
            boardtable.boardtable_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["rows"], 6)
        self.assertEqual(payload["approved_assets"], 5)
        csv_text = \
            boardtable.boardtable_export_csv_text(
                *args, **kwargs)
        self.assertTrue(csv_text.splitlines()[0]
                        .startswith("shot,order,"))
        self.assertTrue(csv_text.splitlines()[-1]
                        .startswith("total,6,2,4,5"))

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = boardtable.boardtable_png_bytes(
            *args, **kwargs)
        self.assertEqual(png[:8],
                         b"\x89PNG\r\n\x1a\n")
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class BoardtableGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(
            licence="MIT", captions=[]))
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            {f["code"] for f in report["findings"]},
            {"boardtable-licence",
             "boardtable-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        data_rows = rows()
        for row in data_rows:
            row["label"] = ""
        report = report_of(bundle(rows=data_rows))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_overlap_blocks(self):
        data_rows = rows()
        data_rows[1]["start_s"] = 1
        data_rows[1]["end_s"] = 4
        data_rows[1]["duration_s"] = 3
        self.assertIn("boardtable-overlap",
                      codes_of(bundle(rows=data_rows)))

    def test_dialogue_too_fast_blocks(self):
        data_rows = rows()
        data_rows[0]["dialogue"] = \
            "one two three four five six seven " \
            "eight nine ten"
        self.assertIn(
            "boardtable-dialogue-too-fast",
            codes_of(bundle(rows=data_rows)))

    def test_dialogue_fast_warns(self):
        data_rows = rows()
        data_rows[0]["dialogue"] = \
            "one two three four five six seven"
        codes = codes_of(bundle(rows=data_rows))
        self.assertIn("boardtable-dialogue-fast",
                      codes)
        self.assertNotIn(
            "boardtable-dialogue-too-fast", codes)

    def test_asset_missing_and_draft_block(self):
        data_rows = rows()
        data_rows[0]["asset_status"] = "missing"
        data_rows[1]["asset_status"] = "draft"
        codes = codes_of(bundle(rows=data_rows))
        self.assertIn("boardtable-asset-missing",
                      codes)
        self.assertIn("boardtable-asset-draft", codes)

    def test_asset_unused_warns(self):
        data_rows = rows()
        data_rows[5]["asset_status"] = "approved"
        self.assertIn(
            "boardtable-asset-unused",
            codes_of(bundle(rows=data_rows)))

    def test_voiceover_spill_blocks(self):
        data_rows = rows()
        data_rows[0]["voiceover"] = {
            "offset_s": 1.0, "duration_s": 1.6}
        self.assertIn(
            "boardtable-voiceover-spill",
            codes_of(bundle(rows=data_rows)))

    def test_voiceover_warnings(self):
        data_rows = rows()
        del data_rows[0]["voiceover"]
        data_rows[5]["voiceover"] = {
            "offset_s": 0.2, "duration_s": 1.0}
        codes = codes_of(bundle(rows=data_rows))
        self.assertIn("boardtable-no-voiceover",
                      codes)
        self.assertIn(
            "boardtable-voiceover-no-dialogue", codes)

    def test_cover_aspect_and_missing_block(self):
        bad_covers = covers()
        bad_covers[0]["width"] = 1080
        bad_covers[0]["height"] = 1080
        self.assertIn(
            "boardtable-cover-aspect",
            codes_of(bundle(covers=bad_covers)))
        self.assertIn(
            "boardtable-cover-missing",
            codes_of(bundle(covers=covers()[:1])))

    def test_unknown_and_duplicate_block(self):
        bad_covers = covers()
        bad_covers[0]["shot"] = "s-nope"
        self.assertIn(
            "boardtable-unknown-ref",
            codes_of(bundle(covers=bad_covers)))
        data_rows = rows()
        data_rows[1]["id"] = "s-open"
        self.assertIn(
            "boardtable-duplicate-id",
            codes_of(bundle(rows=data_rows)))

    def test_bad_input_and_empty_block(self):
        data_rows = rows()
        data_rows[0]["method"] = "paint"
        self.assertIn(
            "boardtable-bad-input",
            codes_of(bundle(rows=data_rows)))
        self.assertIn(
            "boardtable-empty",
            codes_of(bundle(rows=[], covers=[],
                            exports=[])))

    def test_export_missing_and_unknown(self):
        codes = codes_of(bundle(
            exports=["md", "html", "pdf"]))
        self.assertIn("boardtable-export-missing",
                      codes)
        self.assertIn("boardtable-export-unknown",
                      codes)

    def test_gap_and_description_warn(self):
        data_rows = rows()
        data_rows[1]["start_s"] = 3
        data_rows[1]["end_s"] = 4
        data_rows[1]["duration_s"] = 1
        data_rows[1]["dialogue"] = "we walk"
        data_rows[1]["description"] = ""
        codes = codes_of(bundle(rows=data_rows))
        self.assertIn("boardtable-timeline-gap",
                      codes)
        self.assertIn("boardtable-no-description",
                      codes)

    def test_timeline_outside_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 1,
                 "text": "one two three four five"},
                {"start_s": 6, "end_s": 13,
                 "text": "every line tells a story"}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("boardtable-timeline-outside",
                      codes)
        self.assertIn("boardtable-fast-caption",
                      codes)

    def test_board_and_status_block(self):
        self.assertIn(
            "boardtable-board-undeclared",
            codes_of(bundle(board={})))
        self.assertIn(
            "boardtable-output-failed",
            codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        data = bundle()
        data["rows"] = "nope"
        data["rendered"] = {"stale": True}
        self.assertIn("boardtable-invalid-input",
                      codes_of(data))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn(
            "boardtable-rendered-mismatch",
            codes_of(data))

    def test_waiver_exact_code(self):
        data_rows = rows()
        for row in data_rows:
            row["label"] = ""
        data = bundle(rows=data_rows, accepted=[{
            "code": "boardtable-unlabelled",
            "reason": "labels live in the host"}])
        report = report_of(data)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        coverage = boardtable.boardtable_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(coverage["guarantees"], [
            "declared", "table", "dialogue",
            "assets", "voiceover", "covers",
            "exports"])

    def test_text_and_check(self):
        plan = boardtable.boardtable_plan(bundle())
        text = boardtable.boardtable_text(plan)
        self.assertIn("boardtable: 0 error(s)", text)
        check = boardtable.boardtable_check(plan)
        self.assertTrue(check["ok"])
        self.assertTrue(check["boardtable_ready"])

    def test_handler_measure_and_declared(self):
        handler = boardtable.HANDLERS[
            "film.boardtable"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["ok"])
        self.assertEqual(
            measured["rendered"]["sha256"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertTrue(declared["ok"])

    def test_handler_rejects(self):
        handler = boardtable.HANDLERS[
            "film.boardtable"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/boardtable_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 280)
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
            report_sha(demo["boardtable_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["boardtable_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["boardtable_failure"]),
            BAD_SHA)


class BoardtableRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.boardtable",
                      boardtable.HANDLERS)
        self.assertIn("film.boardtable",
                      boardtable.INFO)
        if "film.boardtable" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 292)
            plan = core.plan(
                "جدول ستوري بورد صفوف لقطات وصف "
                "حوار معدل نطق طريقة توليد حالة "
                "أصل تعليق صوتي غطاء عمودي أفقي "
                "مجموعة تصدير boardtable storyboard "
                "shot table rows dialogue speaking "
                "rate asset readiness voiceover "
                "alignment covers export set")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.boardtable", ids)


class BoardtableExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, _ = args_kwargs()
        out = boardtable.boardtable_compile(
            *args, captions=captions()[:1])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_export_aliases_and_dicts(self):
        out = boardtable.boardtable_compile(
            "t", rows(), covers(),
            [{"format": "markdown"}, "htm", "doc",
             "plain"], 12.0, captions=captions())
        self.assertEqual(
            out["exports"],
            ["markdown", "html", "word",
             "plain-text"])
        self.assertTrue(out["stats"]["ship_ready"])

    def test_no_captions_zero_coverage(self):
        args, _ = args_kwargs()
        out = boardtable.boardtable_compile(*args)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)

    def test_duplicate_order_blocks(self):
        data_rows = rows()
        data_rows[1]["order"] = data_rows[0]["order"]
        self.assertIn(
            "boardtable-duplicate-id",
            codes_of(bundle(rows=data_rows)))

    def test_flat_voiceover_and_cover_wh(self):
        data_rows = rows()
        del data_rows[0]["voiceover"]
        data_rows[0]["voiceover_offset_s"] = 0.2
        data_rows[0]["voiceover_duration_s"] = 1.6
        alt_covers = [
            {"id": "cover-v", "label": "vertical",
             "orientation": "vertical", "w": 1080,
             "h": 1920, "shot": "s-open"},
            covers()[1]]
        out = boardtable.boardtable_compile(
            "t", data_rows, alt_covers, exports(),
            12.0, captions=captions())
        self.assertTrue(out["stats"]["ship_ready"])
        self.assertEqual(
            out["rows"][0]["voiceover_offset_s"], 0.2)

    def test_duplicate_label_warns(self):
        data_rows = rows()
        data_rows[1]["label"] = data_rows[0]["label"]
        self.assertIn(
            "boardtable-duplicate-label",
            codes_of(bundle(rows=data_rows)))

    def test_status_unknown_blocks(self):
        self.assertIn(
            "boardtable-status-unknown",
            codes_of(bundle(status="shipped")))


if __name__ == "__main__":
    unittest.main()
