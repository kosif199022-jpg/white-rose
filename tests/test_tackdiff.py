"""اختبارات بوابة film.tackdiff (فرق تعديلات
الوكيل).

مقطع إثبات القلم الحي نفسه (tackdiff-demo:
نقطة cp1 قبل الجلسة قابلة للاسترجاع، 4
تعديلات +1/-1/~2 على 12 ثانية، تغطية فرق
92% ومديان [0,3]+[4,12]، 3 دبابيس،
موتيفان، قرار اعتماد الكل، مجسّات 3/3،
تعليقات تغطية 100%)؛ حقائق الإثبات معاد
إنتاجها: عند 5 تعديل e2 ودبوس t2 وكلمة
tide، جاهز للشحن. التجميع f594a192…
والجيدة 0a0160a6… والسيئة 400c4bf9…
(رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية 5734618b… (تعديل بلا وسم) وat 5
‏5c730783… وSVG ‏c76eb292… والفصول
3e5065c7… والبيان 96b61f5b… وتصدير JSON
‏ac8ab2e2… وCSV ‏e62af6df… وتقرير القلم
0f858b72… وdemo القلم 41e44ff4… كلها
مطابقة للقلم. PNG الخام 8321ca4c… وورقة
القلم المنشورة مركّبة 33876f1a….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, tackdiff

GOOD_SHA = ("0a0160a6409bd513875cc5370def78a9fd028deb6"
            "e15bd8cb6d72056a0242dfa")
BAD_SHA = ("400c4bf950c8d2bb72cad5c6ef9207de88ea074ed"
           "22e6e327c91e5729b54f249")
WARN_SHA = ("5734618b9c83c1e15af4c9d158dd6b4c0008071b"
            "5570cb9e78ead3ed86d35741")
COMPILE_SHA = ("f594a192e438bdaf3d6c38d4312b89a9f16f0a"
               "f3a2e8565613bafd347dc56935")
AT_SHA = ("5c7307835ae0c40ee964ed413a1b4ea1f3c107e970"
          "c219f8b146921ad0903f84")
SVG_SHA = ("c76eb292269b843dffa7447ecc929663b583915cf"
           "9edcce35e4b1122676afba9")
CHAPTERS_SHA = ("3e5065c7f777ee93e1b44b9b563c4cc3b6a0e"
                "7123d40bf89d8f614568b3dc9cb")
MANIFEST_SHA = ("96b61f5b6d597dff4a03f332dbf5b312a87b8"
                "3e90a92f2c622cd1610e7bf5089")
EXPORT_JSON_SHA = ("ac8ab2e2430b0b5155d06fc5f1f789a66d1"
                   "17a91bb96b207c5b75cd3e1cfdcf5")
EXPORT_CSV_SHA = ("e62af6dfd05d18403d4392ede3bac3a2542"
                  "a6c026feee864820177f591c93db4")
PNG_SHA = ("8321ca4c5d5235e96a08d12a9aa0862d9af69824a"
           "a8f2fb0a6b0de0b70436382")


def checkpoint():
    return {"id": "cp1",
            "label": "before agent session",
            "created_before_session": True,
            "restorable": True}


def edits():
    return [
        {"id": "e1", "label": "Title card in",
         "kind": "added", "clip_id": "title",
         "start_s": 0, "end_s": 3, "before": "",
         "after": "title card fades in",
         "undoable": True},
        {"id": "e2", "label": "Tide close-up",
         "kind": "modified", "clip_id": "tide",
         "start_s": 4, "end_s": 8,
         "before": "wide tide shot",
         "after": "close tide shot",
         "undoable": True},
        {"id": "e3", "label": "Old outro out",
         "kind": "removed", "clip_id": "outro",
         "start_s": 7, "end_s": 10,
         "before": "old outro card", "after": "",
         "undoable": True},
        {"id": "e4", "label": "Home grade",
         "kind": "modified", "clip_id": "home",
         "start_s": 10, "end_s": 12,
         "before": "flat home shot",
         "after": "warm home shot",
         "undoable": True}]


def tacks():
    return [
        {"id": "t1", "label": "Title timing note",
         "kind": "note", "start_s": 1, "end_s": 2,
         "resolved": True},
        {"id": "t2", "label": "Close enough?",
         "kind": "question", "start_s": 5,
         "end_s": 6, "resolved": True},
        {"id": "t3", "label": "Outro gap checked",
         "kind": "issue", "start_s": 8, "end_s": 9,
         "resolved": True}]


def motifs():
    return [{"id": "m1", "label": "Lower third",
             "deterministic": True},
            {"id": "m2", "label": "Harbour stamp",
             "deterministic": True}]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "a paper boat outruns the tide"},
            {"start_s": 6, "end_s": 12,
             "text": "the harbour gate opens home"}]


def probes():
    return [{"t_s": 5, "expect_edit": "e2"},
            {"t_s": 8.5, "expect_tack": "t3"},
            {"t_s": 11, "expect_edit": "e4"}]


def bundle(**over):
    data = {"board": {"name": "tackdiff-demo"},
            "licence": "contract-only",
            "title": "tackdiff-demo",
            "checkpoint": checkpoint(),
            "edits": edits(),
            "duration_s": 12.0, "fps": 30,
            "tacks": tacks(), "motifs": motifs(),
            "decision": "approve_all",
            "export_claimed": False,
            "probes": probes(),
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = tackdiff.tackdiff_compile(
            data["title"], data["checkpoint"],
            data["edits"], data["duration_s"],
            **tackdiff._tackdiff_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    data = bundle()
    return ((data["title"], data["checkpoint"],
             data["edits"], data["duration_s"]),
            tackdiff._tackdiff_kwargs(data))


def report_of(data):
    return tackdiff.tackdiff_report(
        tackdiff.tackdiff_plan(data))


def codes_of(data):
    return {f["code"] for f in tackdiff.tackdiff_check(
        tackdiff.tackdiff_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class TackdiffCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = tackdiff.tackdiff_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["edits"], 4)
        self.assertEqual(
            (st["added"], st["removed"],
             st["modified"]), (1, 1, 2))
        self.assertEqual(out["frames"], 360)
        self.assertEqual(st["diff_coverage"], 0.916667)
        self.assertEqual(out["affected_ranges"],
                         [[0.0, 3.0], [4.0, 12.0]])
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_ranges_merged_and_overlaps(self):
        args, kwargs = args_kwargs()
        out = tackdiff.tackdiff_compile(*args, **kwargs)
        self.assertEqual(out["stats"]["overlaps"],
                         ["e2/e3"])
        self.assertEqual(
            out["stats"]["affected_ranges"], 2)

    def test_noop_modified_measured(self):
        rows = edits()
        rows[1]["after"] = rows[1]["before"]
        out = tackdiff.tackdiff_compile(
            "t", checkpoint(), rows, 12.0,
            **tackdiff._tackdiff_kwargs(bundle()))
        self.assertIn("e2", out["stats"]["bad_edits"])
        self.assertFalse(out["stats"]["ship_ready"])

    def test_at_5_state(self):
        args, kwargs = args_kwargs()
        hit = tackdiff.tackdiff_at(*args, 5.0, **kwargs)
        self.assertEqual(hit["sha256"], AT_SHA)
        self.assertEqual(hit["edits"], ["e2"])
        self.assertEqual(hit["tacks"], ["t2"])
        self.assertEqual(hit["decision"], "approve_all")
        self.assertEqual(hit["checkpoint_id"], "cp1")
        self.assertEqual(hit["caption"]["word"], "tide")

    def test_at_end_state(self):
        args, kwargs = args_kwargs()
        hit = tackdiff.tackdiff_at(*args, 12.0, **kwargs)
        self.assertEqual(hit["edits"], ["e4"])

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        first = tackdiff.tackdiff_at(*args, 5.0,
                                     **kwargs)
        tackdiff.tackdiff_at(*args, 1.0, **kwargs)
        again = tackdiff.tackdiff_at(*args, 5.0,
                                     **kwargs)
        self.assertEqual(first, again)

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            tackdiff.tackdiff_at(*args, 13.0, **kwargs)
        with self.assertRaises(ValueError):
            tackdiff.tackdiff_at(*args, -1.0, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            tackdiff.tackdiff_compile(
                "", checkpoint(), edits(), 12.0)
        with self.assertRaises(ValueError):
            tackdiff.tackdiff_compile(
                "t", checkpoint(), edits(), 0)
        with self.assertRaises(ValueError):
            tackdiff.tackdiff_compile(
                "t", "nope", edits(), 12.0)
        with self.assertRaises(ValueError):
            tackdiff.tackdiff_compile(
                "t", checkpoint(), ["nope"], 12.0)
        with self.assertRaises(ValueError):
            tackdiff.tackdiff_compile(
                "t", checkpoint(), edits(), 12.0,
                tacks=["nope"])

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            tackdiff.tackdiff_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            tackdiff.tackdiff_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            tackdiff.tackdiff_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            tackdiff.tackdiff_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            tackdiff.tackdiff_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        payload = json.loads(
            tackdiff.tackdiff_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["stats"]["edits"], 4)
        self.assertTrue(payload["stats"]["ship_ready"])
        csv_text = tackdiff.tackdiff_export_csv_text(
            *args, **kwargs)
        self.assertIn("e2,modified,tide", csv_text)
        svg = tackdiff.tackdiff_svg_text(*args, **kwargs)
        self.assertIn("tackdiff", svg)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = tackdiff.tackdiff_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class TackdiffGateTests(unittest.TestCase):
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
            {"tackdiff-licence",
             "tackdiff-caption-coverage"})

    def test_warn_report(self):
        rows = edits()
        rows[-1]["label"] = ""
        report = report_of(bundle(edits=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)

    def test_duplicate_block(self):
        rows = edits()
        rows.append(dict(rows[0]))
        self.assertIn("tackdiff-duplicate-id",
                      codes_of(bundle(edits=rows)))

    def test_checkpoint_block(self):
        cp = checkpoint()
        cp["restorable"] = False
        self.assertIn(
            "tackdiff-checkpoint",
            codes_of(bundle(checkpoint=cp)))
        cp = checkpoint()
        cp["created_before_session"] = False
        self.assertIn(
            "tackdiff-checkpoint",
            codes_of(bundle(checkpoint=cp)))
        self.assertIn(
            "tackdiff-checkpoint",
            codes_of(bundle(checkpoint={})))

    def test_bad_edit_detail_block(self):
        rows = edits()
        rows[0]["before"] = "was already there"
        self.assertIn("tackdiff-bad-input",
                      codes_of(bundle(edits=rows)))
        rows = edits()
        rows[2]["after"] = "still there"
        self.assertIn("tackdiff-bad-input",
                      codes_of(bundle(edits=rows)))
        rows = edits()
        rows[1]["kind"] = "moved"
        self.assertIn("tackdiff-bad-input",
                      codes_of(bundle(edits=rows)))

    def test_outside_block(self):
        rows = edits()
        rows[3]["end_s"] = 20
        self.assertIn("tackdiff-outside",
                      codes_of(bundle(edits=rows)))
        rows = tacks()
        rows[0]["start_s"] = -1
        self.assertIn("tackdiff-outside",
                      codes_of(bundle(tacks=rows)))

    def test_undo_block(self):
        rows = edits()
        rows[1]["undoable"] = False
        self.assertIn("tackdiff-undo",
                      codes_of(bundle(edits=rows)))

    def test_decision_blocks_and_warns(self):
        self.assertIn(
            "tackdiff-decision",
            codes_of(bundle(decision="maybe")))
        self.assertIn(
            "tackdiff-decision",
            codes_of(bundle(decision="pending",
                            export_claimed=True)))
        self.assertIn(
            "tackdiff-decision-pending",
            codes_of(bundle(decision="pending")))
        cp = checkpoint()
        cp["restorable"] = False
        self.assertIn(
            "tackdiff-decision",
            codes_of(bundle(decision="revert_all",
                            checkpoint=cp)))
        self.assertNotIn(
            "tackdiff-decision",
            codes_of(bundle(decision="revert_all")))

    def test_tack_issue_question_orphan(self):
        rows = tacks()
        rows[2]["resolved"] = False
        self.assertIn("tackdiff-tack-issue",
                      codes_of(bundle(tacks=rows)))
        rows = tacks()
        rows[1]["resolved"] = False
        self.assertIn("tackdiff-tack-question",
                      codes_of(bundle(tacks=rows)))
        rows = tacks() + [
            {"id": "t9", "label": "Gap note",
             "kind": "note", "start_s": 3.2,
             "end_s": 3.8, "resolved": True}]
        self.assertIn("tackdiff-tack-orphan",
                      codes_of(bundle(tacks=rows)))

    def test_motif_nondet_block(self):
        rows = motifs()
        rows[0]["deterministic"] = False
        self.assertIn("tackdiff-motif",
                      codes_of(bundle(motifs=rows)))

    def test_probe_mismatch_and_unknown_block(self):
        bad = [{"t_s": 5, "expect_edit": "e4"},
               {"t_s": 5, "expect_edit": "nope"}]
        codes = codes_of(bundle(probes=bad))
        self.assertIn("tackdiff-probe-mismatch", codes)
        self.assertIn("tackdiff-unknown-probe", codes)

    def test_format_and_empty_block(self):
        self.assertIn("tackdiff-format",
                      codes_of(bundle(fps=12)))
        self.assertIn("tackdiff-empty",
                      codes_of(bundle(edits=[])))

    def test_timeline_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 20,
                 "text": " ".join(["word"] * 90)}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("tackdiff-timeline-outside",
                      codes)
        caps = [{"start_s": 0, "end_s": 12,
                 "text": " ".join(["word"] * 60)}]
        self.assertIn("tackdiff-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_board_and_status_block(self):
        self.assertIn("tackdiff-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("tackdiff-output-failed",
                      codes_of(bundle(status="failed")))
        self.assertIn("tackdiff-status-unknown",
                      codes_of(bundle(status="maybe")))

    def test_invalid_input_blocks(self):
        self.assertIn("tackdiff-invalid-input",
                      codes_of(bundle(duration_s="soon")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("tackdiff-rendered-mismatch",
                      codes_of(data))

    def test_bad_tack_and_motif_block(self):
        rows = tacks()
        rows[0]["kind"] = "pin"
        self.assertIn("tackdiff-bad-input",
                      codes_of(bundle(tacks=rows)))
        rows = motifs()
        rows[0]["id"] = ""
        self.assertIn("tackdiff-bad-input",
                      codes_of(bundle(motifs=rows)))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT", captions=[])
        data["accepted"] = [
            {"code": "tackdiff-licence",
             "reason": "owner accepted the licence note"},
            {"code": "tackdiff-caption-coverage",
             "reason": "silent film by design"}]
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(len(report["waived"]), 2)

    def test_coverage_seven(self):
        coverage = tackdiff.tackdiff_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "checkpoint", "diff",
             "decision", "tacks", "motifs", "totals"])

    def test_text_and_check(self):
        plan = tackdiff.tackdiff_plan(bundle())
        check = tackdiff.tackdiff_check(plan)
        self.assertTrue(check["ok"])
        text = tackdiff.tackdiff_text(plan)
        self.assertIn("tackdiff: 0 error(s)", text)
        self.assertIn("SHIPS", text)

    def test_handler_measure_and_declared(self):
        handler = tackdiff.HANDLERS["film.tackdiff"]
        data = bundle()
        del data["rendered"]
        measured = handler(data)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["tackdiff_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertEqual(declared["capability"],
                         "film.tackdiff")

    def test_handler_rejects(self):
        handler = tackdiff.HANDLERS["film.tackdiff"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/tackdiff_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 296)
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
            report_sha(demo["tackdiff_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["tackdiff_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["tackdiff_failure"]),
            BAD_SHA)


class TackdiffRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.tackdiff", tackdiff.HANDLERS)
        self.assertIn("film.tackdiff", tackdiff.INFO)
        if "film.tackdiff" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 389)
            plan = core.plan(
                "فرق تعديلات وكيل نقطة استعادة "
                "دبابيس موتيفات tackdiff weftcut")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.tackdiff", ids)


class TackdiffExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = captions()[:1]
        out = tackdiff.tackdiff_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_no_captions_zero_coverage(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = []
        out = tackdiff.tackdiff_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)

    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = tackdiff.tackdiff_compile(*args, **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = edits()
        snapshot = copy.deepcopy(rows)
        tackdiff.tackdiff_compile(
            "tackdiff-demo", checkpoint(), rows, 12.0,
            **tackdiff._tackdiff_kwargs(bundle()))
        self.assertEqual(rows, snapshot)

    def test_revert_all_ready(self):
        data = bundle(decision="revert_all")
        self.assertTrue(report_of(data)["ok"])

    def test_pending_warns_not_blocks(self):
        report = report_of(bundle(decision="pending"))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)

    def test_diff_coverage_measured(self):
        rows = edits()[:1]
        out = tackdiff.tackdiff_compile(
            "t", checkpoint(), rows, 12.0,
            captions=captions())
        self.assertEqual(out["stats"]["diff_coverage"],
                         0.25)
        self.assertEqual(out["affected_ranges"],
                         [[0.0, 3.0]])

    def test_probe_tack_at_time(self):
        args, kwargs = args_kwargs()
        out = tackdiff.tackdiff_compile(*args, **kwargs)
        self.assertTrue(all(r["passed"]
                            for r in out["probes"]))
        self.assertEqual(out["probes"][1]["tacks"],
                         ["t3"])

    def test_unlabelled_checkpoint_warns(self):
        cp = checkpoint()
        cp["label"] = ""
        self.assertIn("tackdiff-unlabelled",
                      codes_of(bundle(checkpoint=cp)))


if __name__ == "__main__":
    unittest.main()
