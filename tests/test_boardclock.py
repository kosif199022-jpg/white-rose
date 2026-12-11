"""اختبارات بوابة film.boardclock (لوحة ساعة، run156).

لقطات ووسوم وتعليق ورندرات إثبات القلم الحي نفسها
(boardclock-demo: 6 لقطات، 6 وسوم، مراجعة معتمدة
b7c1، 12 ثانية)؛ حقائق الإثبات معاد إنتاجها: فصول
3، تصدير جاهز 6، تغطية لوحة 100%، جاهز للشحن،
تعليقات 100%. التجميع bc8e49a0… والجيدة
303c2dbf… والسيئة b86e2492… (رخصة MIT وتعليقات
فارغة، خطآن) والتحذيرية 2f4b2704… (لقطات بلا
عناوين) وat(s-explode) ‏fed26d1a… وSVG ‏8f95f5e9…
والفصول a48e10ea… والبيان 144181b5… وتصدير
JSON ‏1a2e4ff6… وCSV ‏51a18d45… وتقرير القلم
47fdac30… وdemo القلم aab4c4d9… كلها مطابقة
للقلم. PNG الخام 465d405e… وورقة القلم
المنشورة مركّبة 8ef269b7….
"""
import copy
import hashlib
import json
import unittest

from white_rose import boardclock, core

GOOD_SHA = ("303c2dbf7ae3a4e3342b1593c3bd466c048"
            "b7f6f94190740cf0bd52b0871753e")
BAD_SHA = ("b86e249240be62965dfb950a8652960d225"
           "ba5ebf246543e1161e029f4b18e7e")
WARN_SHA = ("2f4b2704bc10d9e69a7d0fefe7b2cc6d85"
            "eff724916ae120312ee4e46f833efa")
COMPILE_SHA = ("bc8e49a0e4d94834ad2500a3d4b0524e72"
               "eef0fd2f7a76bf19ba77c95172e819")
AT_SHA = ("fed26d1a03563daed0d81b7dfc83a96ace34"
          "e2058dd7e2e8f5d2569736bd5df8")
SVG_SHA = ("8f95f5e91d3e25f8507b67ab3a00e92fbcd"
           "5c0bf4459eba3acd46160e4dd5dab")
CHAPTERS_SHA = ("a48e10eaf3c66c043850d1760c9271942"
                "371d58239ea3f1b8d423de5c5c86b37")
MANIFEST_SHA = ("144181b5c14b66160bdbd4657db07bfa3"
                "5199e549b0b2fcb52a2c022fe9d0131")
EXPORT_JSON_SHA = ("1a2e4ff61d3f348156e1641cbd8d240"
                   "8c6cddd53e75c10aa8cb366a8125ea765")
EXPORT_CSV_SHA = ("51a18d456b759e5266da7b8f5b5f3aa5"
                  "fb91bb3696d25833edfb147c3a0302e7")
PNG_SHA = ("465d405e215fdfe4203263ce9cf4f703774a"
           "39a9442fc49a0dada4534f3f35e6")


def shots():
    rows = [
        ("s-open", "open the case", "teardown",
         "open", "teardown"),
        ("s-orbit", "orbit the shell", "orbit",
         "open", "product"),
        ("s-push", "push to the gear", "push_in",
         "inside", "product"),
        ("s-explode", "explode the stack", "explode",
         "inside", "teardown"),
        ("s-assemble", "assemble it back", "assemble",
         "close", "teardown"),
        ("s-recap", "recap the parts", "recap",
         "close", "product")]
    return [{"id": sid, "label": label, "kind": kind,
             "order": index + 1,
             "start_s": index * 2,
             "end_s": index * 2 + 2,
             "chapter": chapter, "template": template}
            for index, (sid, label, kind, chapter,
                        template) in enumerate(rows)]


def labels():
    return [{"id": "l-%s" % row["id"][2:],
             "shot": row["id"],
             "text": row["label"],
             "part": "part-%s" % row["id"][2:],
             "anchor": "pin",
             "start_s": row["start_s"] + 0.25,
             "end_s": row["end_s"] - 0.25}
            for row in shots()]


def narration():
    return [{"id": "n-%s" % row["id"][2:],
             "shot": row["id"], "take": "take-1",
             "text": row["label"],
             "start_s": row["start_s"] + 0.1,
             "end_s": row["end_s"] - 0.1}
            for row in shots()]


def renders():
    return [{"id": "r-%s" % row["id"][2:],
             "shot": row["id"],
             "board_revision": "b7c1",
             "status": "rendered"}
            for row in shots()]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "the board is the film clock"},
            {"start_s": 6, "end_s": 12,
             "text": "nothing renders before "
                     "approval"}]


def bundle(**over):
    data = {"board": {"name": "boardclock-demo"},
            "licence": "contract-only",
            "title": "boardclock-demo",
            "shots": shots(),
            "labels": labels(),
            "narration": narration(),
            "renders": renders(),
            "duration_s": 12.0,
            "approved_revision": "b7c1",
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            boardclock.boardclock_compile(
                data["title"], data["shots"],
                data["labels"], data["narration"],
                data["renders"], data["duration_s"],
                captions=data["captions"],
                approved_revision=data[
                    "approved_revision"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("boardclock-demo", shots(), labels(),
             narration(), renders(), 12.0),
            {"captions": captions(),
             "approved_revision": "b7c1"})


def report_of(data):
    return boardclock.boardclock_report(
        boardclock.boardclock_plan(data))


def codes_of(data):
    return {f["code"] for f in
            boardclock.boardclock_check(
                boardclock.boardclock_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class BoardclockCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = boardclock.boardclock_compile(
            *args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["shots"], 6)
        self.assertEqual(st["labels"], 6)
        self.assertEqual(st["narration"], 6)
        self.assertEqual(st["renders"], 6)
        self.assertEqual(st["chapter_count"], 3)
        self.assertEqual(st["board_coverage"], 1.0)
        self.assertEqual(st["export_ready"], 6)
        self.assertTrue(st["ship_ready"])
        self.assertTrue(st["one_take"])
        self.assertEqual(st["caption_coverage"], 1.0)

    def test_kind_and_render_mixes(self):
        args, kwargs = args_kwargs()
        st = boardclock.boardclock_compile(
            *args, **kwargs)["stats"]
        self.assertEqual(st["kind_mix"], {
            "assemble": 1, "explode": 1, "orbit": 1,
            "push_in": 1, "recap": 1, "teardown": 1})
        self.assertEqual(st["render_mix"],
                         {"rendered": 6})
        self.assertEqual(
            st["chapters"]["open"],
            {"shots": 2, "labels": 2,
             "narration": 2, "rendered": 2})
        self.assertEqual(
            st["templates"]["product"]["shots"], 3)

    def test_chapter_rail_and_export_rows(self):
        args, kwargs = args_kwargs()
        st = boardclock.boardclock_compile(
            *args, **kwargs)["stats"]
        self.assertEqual(
            [r["chapter"] for r in st["chapter_rail"]],
            ["open", "inside", "close"])
        self.assertEqual(
            [r["start_s"] for r in st["chapter_rail"]],
            [0.0, 4.0, 8.0])
        self.assertEqual(
            [r["shot"] for r in st["export_batch"]],
            ["s-open", "s-orbit", "s-push",
             "s-explode", "s-assemble", "s-recap"])

    def test_at_lookup_and_rail_summary(self):
        args, kwargs = args_kwargs()
        at = boardclock.boardclock_at(
            *args, "s-explode", **kwargs)
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["shot"]["chapter"],
                         "inside")
        self.assertEqual(len(at["labels"]), 1)
        rail = boardclock.boardclock_at(
            *args, "rail", **kwargs)
        self.assertEqual(rail["rail"]["ready"], 6)
        self.assertTrue(rail["rail"]["ship_ready"])

    def test_at_unknown(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            boardclock.boardclock_at(
                *args, "s-nope", **kwargs)

    def test_structural_refusals(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            boardclock.boardclock_compile(
                "", shots(), labels(), narration(),
                renders(), 12.0)
        with self.assertRaises(ValueError):
            boardclock.boardclock_compile(
                "t", shots(), labels(), narration(),
                renders(), 0)
        with self.assertRaises(ValueError):
            boardclock.boardclock_compile(
                "t", "nope", labels(), narration(),
                renders(), 12.0)
        bad = shots()
        bad[0]["order"] = "one"
        with self.assertRaises(ValueError):
            boardclock.boardclock_compile(
                "t", bad, labels(), narration(),
                renders(), 12.0, **kwargs)
        with self.assertRaises(ValueError):
            boardclock.boardclock_compile(
                *args, captions=[{
                    "start_s": 5, "end_s": 5,
                    "text": "x"}],
                approved_revision="b7c1")

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            boardclock.boardclock_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            boardclock.boardclock_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            boardclock.boardclock_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            boardclock.boardclock_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            boardclock.boardclock_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_sheet_contents(self):
        args, kwargs = args_kwargs()
        payload = json.loads(
            boardclock.boardclock_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["sha256"],
                         COMPILE_SHA)
        self.assertEqual(payload["chapters"], 3)
        csv_text = boardclock.boardclock_export_csv_text(
            *args, **kwargs)
        self.assertIn("s-explode,explode,inside",
                      csv_text)
        self.assertIn("total,6,6,6,6,6,3,True",
                      csv_text)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = boardclock.boardclock_png_bytes(
            *args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class BoardclockGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertTrue(report["boardclock_ready"])
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(
            licence="MIT", captions=[]))
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"boardclock-licence",
             "boardclock-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        rows = shots()
        for row in rows:
            row["label"] = ""
        report = report_of(bundle(shots=rows))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_stale_render_blocks(self):
        rows = renders()
        rows[0]["board_revision"] = "old9"
        self.assertIn("boardclock-stale-render",
                      codes_of(bundle(renders=rows)))

    def test_gap_and_overlap_block(self):
        rows = shots()
        rows[1]["start_s"] = 2.5
        self.assertIn("boardclock-board-clock",
                      codes_of(bundle(shots=rows)))
        rows = shots()
        rows[1]["start_s"] = 1.5
        self.assertIn("boardclock-board-clock",
                      codes_of(bundle(shots=rows)))

    def test_order_break_blocks(self):
        rows = shots()
        rows[0]["order"], rows[1]["order"] = 2, 1
        self.assertIn("boardclock-board-clock",
                      codes_of(bundle(shots=rows)))

    def test_label_outside_blocks(self):
        rows = labels()
        rows[0]["end_s"] = 2.5
        self.assertIn("boardclock-label-outside",
                      codes_of(bundle(labels=rows)))

    def test_narration_outside_blocks(self):
        rows = narration()
        rows[0]["start_s"] = -0.5
        self.assertIn(
            "boardclock-narration-outside",
            codes_of(bundle(narration=rows)))

    def test_unknown_shot_blocks(self):
        rows = labels()
        rows[0]["shot"] = "s-ghost"
        self.assertIn("boardclock-unknown-shot",
                      codes_of(bundle(labels=rows)))

    def test_unrendered_failed_double_block(self):
        self.assertIn(
            "boardclock-unrendered",
            codes_of(bundle(renders=renders()[:-1])))
        rows = renders()
        rows[0]["status"] = "failed"
        self.assertIn("boardclock-unrendered",
                      codes_of(bundle(renders=rows)))
        rows = renders() + [dict(renders()[0],
                                 id="r-again")]
        self.assertIn("boardclock-unrendered",
                      codes_of(bundle(renders=rows)))

    def test_duplicate_and_empty_block(self):
        rows = shots() + [dict(shots()[0])]
        self.assertIn("boardclock-duplicate-id",
                      codes_of(bundle(shots=rows)))
        self.assertIn(
            "boardclock-empty",
            codes_of(bundle(shots=[], labels=[],
                            narration=[], renders=[])))

    def test_bad_input_blocks(self):
        rows = shots()
        rows[0]["kind"] = "zoom"
        rows[1]["chapter"] = ""
        self.assertIn("boardclock-bad-input",
                      codes_of(bundle(shots=rows)))
        lrows = labels()
        lrows[0]["part"] = ""
        self.assertIn("boardclock-bad-input",
                      codes_of(bundle(labels=lrows)))

    def test_timeline_outside_blocks(self):
        rows = shots()
        rows[-1]["end_s"] = 13
        self.assertIn("boardclock-timeline-outside",
                      codes_of(bundle(shots=rows)))

    def test_board_warnings(self):
        lrows = labels()[:-1]
        self.assertIn(
            "boardclock-no-pinned-labels",
            codes_of(bundle(labels=lrows)))
        nrows = narration()[:-1]
        self.assertIn(
            "boardclock-no-narration",
            codes_of(bundle(narration=nrows)))
        rows = renders()
        rows[0]["status"] = "pending"
        self.assertIn("boardclock-pending-render",
                      codes_of(bundle(renders=rows)))

    def test_multi_take_warns(self):
        rows = narration()
        rows[0]["take"] = "take-2"
        report = report_of(bundle(narration=rows))
        self.assertTrue(report["ok"])
        self.assertIn("boardclock-multi-take",
                      codes_of(bundle(narration=rows)))

    def test_fast_caption_warns(self):
        caps = [{"start_s": 0, "end_s": 12,
                 "text": " ".join(["word"] * 60)}]
        self.assertIn("boardclock-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_board_and_status_block(self):
        self.assertIn(
            "boardclock-board-undeclared",
            codes_of(bundle(board={})))
        self.assertIn(
            "boardclock-status-unknown",
            codes_of(bundle(status="weird")))
        self.assertIn(
            "boardclock-output-failed",
            codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        data = bundle()
        data["shots"] = "nope"
        data["rendered"] = {"stale": True}
        self.assertIn("boardclock-invalid-input",
                      codes_of(data))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn(
            "boardclock-rendered-mismatch",
            codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT", captions=[])
        data["accepted"] = [{
            "code": "boardclock-licence",
            "reason": "owner accepted"}]
        report = report_of(data)
        self.assertEqual(report["errors"], 1)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = boardclock.boardclock_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "boardclock", "labels",
             "narration", "approval", "chapters",
             "captioned"])

    def test_text_and_check(self):
        plan = boardclock.boardclock_plan(bundle())
        checked = boardclock.boardclock_check(plan)
        self.assertTrue(checked["ok"])
        text = boardclock.boardclock_text(plan)
        self.assertIn("boardclock", text)
        self.assertIn("SHIPS", text)

    def test_handler_measure_and_declared(self):
        handler = boardclock.HANDLERS[
            "film.boardclock"]
        measured = handler({
            "board": {"name": "boardclock-demo"},
            "licence": "contract-only",
            "title": "boardclock-demo",
            "shots": shots(),
            "labels": labels(),
            "narration": narration(),
            "renders": renders(),
            "duration_s": 12.0,
            "approved_revision": "b7c1",
            "captions": captions()})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["ok"])
        self.assertEqual(
            measured["rendered"]["sha256"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertTrue(declared["ok"])

    def test_handler_rejects(self):
        handler = boardclock.HANDLERS[
            "film.boardclock"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/boardclock_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 278)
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
            report_sha(demo["boardclock_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["boardclock_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["boardclock_failure"]),
            BAD_SHA)


class BoardclockRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.boardclock",
                      boardclock.HANDLERS)
        self.assertIn("film.boardclock",
                      boardclock.INFO)
        if "film.boardclock" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 278)
            plan = core.plan(
                "ستوري بورد ساعة فيلم لوحة مرسومة "
                "تفكيك دوران دفع انفجار تجميع خلاصة "
                "وسوم مثبّتة جزء مرساة تعليق لقطة "
                "واحدة مراجعة معتمدة رندر بائت سكة "
                "فصول boardclock storyboard clock "
                "teardown orbit push_in explode "
                "assemble recap pinned labels one "
                "take approved revision stale render "
                "chapter rail")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.boardclock", ids)


class BoardclockExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, _ = args_kwargs()
        out = boardclock.boardclock_compile(
            *args, captions=captions()[:1],
            approved_revision="b7c1")
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_kind_aliases(self):
        rows = shots()
        rows[2]["kind"] = "push-in"
        rows[3]["kind"] = "exploded"
        rows[4]["kind"] = "assembly"
        out = boardclock.boardclock_compile(
            "boardclock-demo", rows, labels(),
            narration(), renders(), 12.0,
            captions=captions(),
            approved_revision="b7c1")
        self.assertEqual(out["sha256"], COMPILE_SHA)

    def test_stills_count_as_rendered(self):
        rows = renders()
        rows[0]["status"] = "stills"
        out = boardclock.boardclock_compile(
            "boardclock-demo", shots(), labels(),
            narration(), rows, 12.0,
            captions=captions(),
            approved_revision="b7c1")
        self.assertEqual(out["stats"]["export_ready"],
                         6)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_pending_not_ship_ready(self):
        rows = renders()
        rows[0]["status"] = "pending"
        out = boardclock.boardclock_compile(
            "boardclock-demo", shots(), labels(),
            narration(), rows, 12.0,
            captions=captions(),
            approved_revision="b7c1")
        self.assertEqual(out["stats"]["export_ready"],
                         5)
        self.assertFalse(out["stats"]["ship_ready"])

    def test_no_approved_revision_all_stale(self):
        out = boardclock.boardclock_compile(
            "boardclock-demo", shots(), labels(),
            narration(), renders(), 12.0,
            captions=captions())
        self.assertEqual(
            len(out["stats"]["stale_renders"]), 6)
        self.assertFalse(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)

    def test_duplicate_label_text_warns(self):
        rows = shots()
        rows[1]["label"] = rows[0]["label"]
        self.assertIn(
            "boardclock-duplicate-label",
            codes_of(bundle(shots=rows)))


if __name__ == "__main__":
    unittest.main()
