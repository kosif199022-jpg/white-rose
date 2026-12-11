"""اختبارات بوابة film.revdeck (رزمة مراجعة، run155).

بطاقات وقرارات وتعليقات إثبات القلم الحي نفسها
(revdeck-demo: 6 بطاقات، 6 قرارات، مراجعة
a1b2c3، 12 ثانية)؛ حقائق الإثبات معاد إنتاجها:
معتمدة 6، تصدير جاهز 6، تنظيف 6، جاهز للشحن،
تعليقات 100%. التجميع d9e54403… والجيدة
5cec538a… والسيئة 5c9eed5b… (رخصة MIT وتعليقات
فارغة، خطآن) والتحذيرية 4055d62f… (بطاقات بلا
عناوين) وat(c-cut) ‏e3b8c578… وSVG ‏031aca85…
والفصول d06d1b5f… والبيان c9272176… وتصدير
JSON ‏fe1899a0… وCSV ‏5e1e95e3… وتقرير القلم
34ebb3d5… وdemo القلم 00084573… كلها مطابقة
للقلم. PNG الخام a8a3306e… وورقة القلم
المنشورة مركّبة 5c91f969….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, revdeck

GOOD_SHA = ("5cec538aa5d04bea09575d3f60135224cacc"
            "acb2f9a588a181fc65c7c60187cd")
BAD_SHA = ("5c9eed5b2bcf3b06399bd7d1e6d0f2480b82"
           "b3d9d26fb030660973e569d5ba9f")
WARN_SHA = ("4055d62fce7d0ee561dad81da5f3b5ee808"
            "3d4d4b2d80388d324e972112b1ac7")
COMPILE_SHA = ("d9e5440336d7982a87a08acc4cfd10c235"
               "e09e81dbda1a707561522386f7d130")
AT_SHA = ("e3b8c578b5c7274791e5485d6bad24e17dcdf"
          "0d92abeb5664714e04af59e2514")
SVG_SHA = ("031aca85f195d80be532579b02ae2a4245c4c"
           "5e1310e979144815d7069b52b1b")
CHAPTERS_SHA = ("d06d1b5fe2fdc5fec96a052c3565c117a"
                "8bc4b1e68516773241315b07ad04cb2")
MANIFEST_SHA = ("c9272176c436502489e5d289fae0f93dc"
                "3b8ab02e623b1959dd4c840fcadcb8a")
EXPORT_JSON_SHA = ("fe1899a0a19c33152f85598eef5df38"
                   "553a171507d96925578abc7241727e9f0")
EXPORT_CSV_SHA = ("5e1e95e36ba36df81c4c0201dec33931"
                  "dafd8bb6e5f8bc8aaee7d5f9f77ad607")
PNG_SHA = ("a8a3306e27f2039507b67ca142e074ae4c4a"
           "27cd5d5daf657dcfab6dd7c49f26")


def cards():
    rows = [
        ("c-home", "home screenshot", "screenshot",
         "media/home.png", "ana"),
        ("c-cut", "cut video", "video",
         "media/cut.mp4", "omar"),
        ("c-grade", "grade before after",
         "before_after", "media/grade.png", "ana"),
        ("c-live", "live preview link", "live_link",
         "https://example.invalid/preview", "omar"),
        ("c-title", "title screenshot", "screenshot",
         "media/title.png", "ana"),
        ("c-end", "end card video", "video",
         "media/end.mp4", "omar")]
    return [{"id": cid, "label": label, "kind": kind,
             "revision": "a1b2c3", "media_ref": media,
             "assignee": assignee,
             "project": "pen-film"}
            for cid, label, kind, media, assignee
            in rows]


def decisions():
    return [{"card": row["id"], "verdict": "approve",
             "revision": "a1b2c3", "note": "ship it",
             "reviewer": "owner"}
            for row in cards()]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "every approval names its "
                     "revision"},
            {"start_s": 6, "end_s": 12,
             "text": "old approvals never carry "
                     "over"}]


def bundle(**over):
    data = {"deck": {"name": "revdeck-demo"},
            "licence": "contract-only",
            "title": "revdeck-demo",
            "cards": cards(),
            "decisions": decisions(),
            "duration_s": 12.0,
            "current_revision": "a1b2c3",
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = revdeck.revdeck_compile(
            data["title"], data["cards"],
            data["decisions"], data["duration_s"],
            captions=data["captions"],
            current_revision=data["current_revision"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("revdeck-demo", cards(), decisions(),
             12.0),
            {"captions": captions(),
             "current_revision": "a1b2c3"})


def report_of(data):
    return revdeck.revdeck_report(
        revdeck.revdeck_plan(data))


def codes_of(data):
    return {f["code"] for f in
            revdeck.revdeck_check(
                revdeck.revdeck_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class RevdeckCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = revdeck.revdeck_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["cards"], 6)
        self.assertEqual(st["decisions"], 6)
        self.assertEqual(len(st["approved"]), 6)
        self.assertEqual(st["export_ready"], 6)
        self.assertEqual(st["cleanup_count"], 6)
        self.assertTrue(st["ship_ready"])
        self.assertEqual(st["approval_rate"], 1.0)
        self.assertEqual(st["caption_coverage"], 1.0)

    def test_kind_and_verdict_mixes(self):
        args, kwargs = args_kwargs()
        st = revdeck.revdeck_compile(
            *args, **kwargs)["stats"]
        self.assertEqual(
            st["kind_mix"],
            {"before_after": 1, "live_link": 1,
             "screenshot": 2, "video": 2})
        self.assertEqual(st["verdict_mix"],
                         {"approve": 6})
        self.assertEqual(
            st["assignees"]["ana"]["cards"], 3)
        self.assertEqual(
            st["projects"]["pen-film"]["approve"], 6)

    def test_cleanup_and_export_rows(self):
        args, kwargs = args_kwargs()
        st = revdeck.revdeck_compile(
            *args, **kwargs)["stats"]
        self.assertEqual(
            {r["reason"] for r in st["cleanup_media"]},
            {"decided"})
        self.assertEqual(
            [r["card"] for r in st["export_batch"]],
            ["c-home", "c-cut", "c-grade", "c-live",
             "c-title", "c-end"])
        self.assertTrue(all(
            r["revision"] == "a1b2c3"
            for r in st["export_batch"]))

    def test_at_lookup_and_export_summary(self):
        args, kwargs = args_kwargs()
        at = revdeck.revdeck_at(
            *args, "c-cut", **kwargs)
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["card"]["verdict"],
                         "approve")
        self.assertTrue(at["card"]["bound"])
        summary = revdeck.revdeck_at(
            *args, "export", **kwargs)
        self.assertEqual(
            summary["export"]["ready"], 6)

    def test_at_unknown(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            revdeck.revdeck_at(*args, "nope", **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            revdeck.revdeck_compile(
                "", cards(), decisions(), 12.0)
        with self.assertRaises(ValueError):
            revdeck.revdeck_compile(
                "t", cards(), decisions(), 0)
        with self.assertRaises(ValueError):
            revdeck.revdeck_compile(
                "t", "nope", decisions(), 12.0)
        with self.assertRaises(ValueError):
            revdeck.revdeck_compile(
                "t", ["nope"], decisions(), 12.0)
        with self.assertRaises(ValueError):
            revdeck.revdeck_compile(
                "t", cards(), decisions(), 12.0,
                captions=[{"start_s": 6, "end_s": 6,
                           "text": "x"}])

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            revdeck.revdeck_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            revdeck.revdeck_chapters_text(
                *args, **kwargs)),
            CHAPTERS_SHA)
        self.assertEqual(text_sha(
            revdeck.revdeck_manifest_text(
                *args, **kwargs)),
            MANIFEST_SHA)

    def test_export_sheet_contents(self):
        args, kwargs = args_kwargs()
        text = revdeck.revdeck_export_json_text(
            *args, **kwargs)
        self.assertEqual(text_sha(text),
                         EXPORT_JSON_SHA)
        payload = json.loads(text)
        self.assertEqual(len(payload["export_batch"]), 6)
        csv_text = revdeck.revdeck_export_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv_text),
                         EXPORT_CSV_SHA)
        self.assertIn("c-cut", csv_text)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = revdeck.revdeck_png_bytes(*args,
                                        **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class RevdeckGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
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
            {"revdeck-licence",
             "revdeck-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        rows = cards()
        for row in rows:
            row["label"] = ""
        report = report_of(bundle(cards=rows))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_stale_approval_blocks(self):
        rows = decisions()
        rows[0]["revision"] = "old999"
        self.assertIn("revdeck-stale-approval",
                      codes_of(bundle(decisions=rows)))
        self.assertFalse(report_of(
            bundle(decisions=rows))["ok"])

    def test_changes_requested_blocks(self):
        rows = decisions()
        rows[1]["verdict"] = "changes"
        rows[1]["note"] = "tighten the cut"
        self.assertIn("revdeck-changes-requested",
                      codes_of(bundle(decisions=rows)))

    def test_undecided_blocks(self):
        self.assertIn(
            "revdeck-undecided",
            codes_of(bundle(decisions=decisions()[:5])))

    def test_later_warns_only(self):
        rows = decisions()
        rows[2]["verdict"] = "later"
        report = report_of(bundle(decisions=rows))
        self.assertTrue(report["ok"])
        self.assertIn("revdeck-later-pending",
                      codes_of(bundle(decisions=rows)))

    def test_unknown_and_double_block(self):
        rows = decisions() + [
            {"card": "ghost", "verdict": "approve",
             "revision": "a1b2c3", "note": "",
             "reviewer": "owner"},
            dict(decisions()[0])]
        codes = codes_of(bundle(decisions=rows))
        self.assertIn("revdeck-unknown-card", codes)
        self.assertIn("revdeck-double-decision", codes)

    def test_duplicate_and_empty_block(self):
        rows = cards() + [dict(cards()[0])]
        self.assertIn("revdeck-duplicate-id",
                      codes_of(bundle(cards=rows)))
        self.assertIn(
            "revdeck-empty",
            codes_of(bundle(cards=[], decisions=[])))

    def test_bad_input_blocks(self):
        rows = cards()
        rows[0]["kind"] = "hologram"
        rows[1]["revision"] = ""
        rows[2]["media_ref"] = ""
        self.assertIn("revdeck-bad-input",
                      codes_of(bundle(cards=rows)))

    def test_timeline_outside_blocks(self):
        caps = captions() + [
            {"start_s": 11, "end_s": 13,
             "text": "outside"}]
        self.assertIn("revdeck-timeline-outside",
                      codes_of(bundle(captions=caps)))

    def test_deck_warnings(self):
        rows = cards()
        rows[0]["assignee"] = ""
        rows[1]["label"] = rows[0]["label"]
        rows[2]["superseded_by"] = "c-new"
        codes = codes_of(bundle(cards=rows))
        self.assertIn("revdeck-unassigned", codes)
        self.assertIn("revdeck-duplicate-label", codes)
        self.assertIn("revdeck-superseded", codes)

    def test_changes_no_note_warns(self):
        rows = decisions()
        rows[0]["verdict"] = "changes"
        rows[0]["note"] = ""
        self.assertIn("revdeck-changes-no-note",
                      codes_of(bundle(decisions=rows)))

    def test_fast_caption_warns(self):
        caps = [{"start_s": 0, "end_s": 1,
                 "text": "one two three four five"},
                {"start_s": 1, "end_s": 12,
                 "text": "slow enough now"}]
        self.assertIn("revdeck-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_deck_and_status_block(self):
        self.assertIn("revdeck-deck-undeclared",
                      codes_of(bundle(deck={})))
        self.assertIn("revdeck-status-unknown",
                      codes_of(bundle(status="weird")))
        self.assertIn("revdeck-output-failed",
                      codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        self.assertIn("revdeck-invalid-input",
                      codes_of(bundle(title="")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("revdeck-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT", captions=[])
        data["accepted"] = [
            {"code": "revdeck-licence",
             "reason": "owner accepted"}]
        report = report_of(data)
        self.assertEqual(report["errors"], 1)
        self.assertIn("revdeck-caption-coverage",
                      report["by_code"])

    def test_coverage_seven(self):
        cov = revdeck.revdeck_coverage()
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "cards", "binding",
             "verdicts", "cleanup", "export",
             "captioned"])

    def test_text_and_check(self):
        plan = revdeck.revdeck_plan(bundle())
        checked = revdeck.revdeck_check(plan)
        self.assertTrue(checked["ok"])
        text = revdeck.revdeck_text(plan)
        self.assertIn("revdeck", text)
        self.assertIn("SHIPS", text)

    def test_handler_measure_and_declared(self):
        handler = revdeck.HANDLERS["film.revdeck"]
        measured = handler({
            "deck": {"name": "revdeck-demo"},
            "licence": "contract-only",
            "title": "revdeck-demo",
            "cards": cards(),
            "decisions": decisions(),
            "duration_s": 12.0,
            "current_revision": "a1b2c3",
            "captions": captions()})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["ok"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertTrue(declared["ok"])

    def test_handler_rejects(self):
        handler = revdeck.HANDLERS["film.revdeck"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/revdeck_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 277)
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
            report_sha(demo["revdeck_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["revdeck_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["revdeck_failure"]),
            BAD_SHA)


class RevdeckRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.revdeck",
                      revdeck.HANDLERS)
        self.assertIn("film.revdeck", revdeck.INFO)
        if "film.revdeck" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 282)
            plan = core.plan(
                "رزمة مراجعة تمرير بطاقات قرارات "
                "موافقة تغييرات لاحقًا مراجعة ثابتة "
                "موافقة بائتة تنظيف وسائط دفعة تصدير "
                "revdeck review deck swipe card "
                "verdict approve changes later "
                "revision binding stale approval "
                "cleanup export batch")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.revdeck", ids)


class RevdeckExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, _ = args_kwargs()
        out = revdeck.revdeck_compile(
            *args, captions=captions()[:1],
            current_revision="a1b2c3")
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_media_and_card_id_aliases(self):
        crows, drows = cards(), decisions()
        for row in crows:
            row["media"] = row.pop("media_ref")
        for row in drows:
            row["card_id"] = row.pop("card")
        out = revdeck.revdeck_compile(
            "revdeck-demo", crows, drows, 12.0,
            captions=captions(),
            current_revision="a1b2c3")
        self.assertEqual(out["sha256"], COMPILE_SHA)

    def test_verdict_aliases(self):
        rows = decisions()
        rows[0]["verdict"] = "like"
        rows[1]["verdict"] = "approved"
        out = revdeck.revdeck_compile(
            "revdeck-demo", cards(), rows, 12.0,
            captions=captions(),
            current_revision="a1b2c3")
        self.assertEqual(out["stats"]["verdict_mix"],
                         {"approve": 6})

    def test_superseded_by_current_revision(self):
        rows = cards()
        rows[0]["revision"] = "old999"
        out = revdeck.revdeck_compile(
            "revdeck-demo", rows, decisions(), 12.0,
            captions=captions(),
            current_revision="a1b2c3")
        self.assertIn("c-home",
                      out["stats"]["superseded_cards"])
        self.assertIn("revdeck-stale-approval",
                      codes_of(bundle(cards=rows)))

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)

    def test_changes_in_export_batch(self):
        rows = decisions()
        rows[0]["verdict"] = "changes"
        rows[0]["note"] = "redo"
        out = revdeck.revdeck_compile(
            "revdeck-demo", cards(), rows, 12.0,
            captions=captions(),
            current_revision="a1b2c3")
        self.assertEqual(out["stats"]["export_ready"], 6)
        self.assertFalse(out["stats"]["ship_ready"])

    def test_later_not_in_export_or_cleanup(self):
        rows = decisions()
        rows[0]["verdict"] = "later"
        out = revdeck.revdeck_compile(
            "revdeck-demo", cards(), rows, 12.0,
            captions=captions(),
            current_revision="a1b2c3")
        self.assertEqual(out["stats"]["export_ready"], 5)
        self.assertEqual(out["stats"]["cleanup_count"], 5)


if __name__ == "__main__":
    unittest.main()
