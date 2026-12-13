"""اختبارات بوابة film.undostack (مكدّس التراجع
في قصّ التخطي، run 113).

عمليات وسجلّ وتعليقات إثبات القلم الحي نفسها
(عرض فجر: قصّ حشو وتخطي صمت وتراجع وإعادة
وتقسيم فصل وقصّ خطأ)؛ قاموس التقرير وهاشاته
وSVG والفصول والبيان معاد إنتاجها حرفيًا:
حقائق الجيدة 4c0309cc… والسيئة 1f132185…
(خطآ ترخيص وخارج) والتحذيرية b4bbb73a…
(عمليات بلا عناوين). PNG الخام c72ebcf8…
وورقة القلم المنشورة مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import core, undostack

PEN_GOOD_SHA = ("1721d5f2c6b48f5fcf7e8aa369008df4"
                "5225ab150a561297bbcba5dd21a853a9")
PEN_BAD_SHA = ("d793409fd796108aba9b36c2569a0498a"
               "ad9b39fc9a18ca041a9158d7703fdc4")
PEN_WARN_SHA = ("4cb41c9f5e2feba8ccd49b47b07630eaf"
                "ccb638abe36bcafef6bd291f0d18db5")
PEN_COMPILE_SHA = ("4c0309ccb24409aae3507ad44135127"
                   "d5b80c30594ec714ff2bb8cc4130a16be")
PEN_BAD_FACTS_SHA = ("1f132185dd72b23e67c247fa7bdfa9"
                     "b7ee5047c6ae2f2cdb1bfd5eeec4c45daf")
PEN_WARN_FACTS_SHA = ("b4bbb73a526494983806b309f8bd8b"
                      "f34b8d0d5ddc889d62ec8e625a16b67815")
PEN_SVG_SHA = ("307ab36c35ae4b7d89e8e16c76afd5fd9"
               "354a27cc9d3bac766e061e1baac1954")
PEN_CHAPTERS_SHA = ("ca57ce9657c51ee408d0b74177a654f"
                    "a8680990eb09766e81e3cac655015b954")
PEN_MANIFEST_SHA = ("ca2fb6fd01d4b96671f3e5b058df15d0"
                    "8cea9e48745a615c23a83fe3c95dc93f")
PNG_SHA = ("c72ebcf8f99859998c37ab4b22174e25586884"
           "31e6196f799eb8042ff5ee5990")


def ops():
    return [
        {"id": "o1", "kind": "cut", "label": "filler",
         "start_s": 4, "end_s": 6},
        {"id": "o2", "kind": "skip", "label": "pause",
         "start_s": 10, "end_s": 12},
        {"id": "o3", "kind": "split", "label": "chapter",
         "start_s": 16},
        {"id": "o4", "kind": "cut", "label": "flub",
         "start_s": 18, "end_s": 19}]


def history():
    return [{"action": "apply", "op": "o1"},
            {"action": "apply", "op": "o2"},
            {"action": "undo"},
            {"action": "redo"},
            {"action": "apply", "op": "o3"},
            {"action": "apply", "op": "o4"}]


def captions():
    return [
        {"start_s": 0, "end_s": 4,
         "text": "welcome to the build"},
        {"start_s": 6, "end_s": 10,
         "text": "we open the editor"},
        {"start_s": 12, "end_s": 18,
         "text": "the tests go green"},
        {"start_s": 19, "end_s": 24,
         "text": "ship the film tonight"}]


KWARGS = ("fps", "history", "captions")


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "contract-only",
            "title": "dawn-demo",
            "ops": ops(),
            "duration_s": 24.0, "fps": 30,
            "history": history(),
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            undostack.undostack_compile(
                data["title"], data["ops"],
                data["duration_s"],
                **{k: data[k] for k in KWARGS})
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_ops():
    rows = ops()
    rows[2] = dict(rows[2], end_s=25)
    return rows


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class UndostackCompileTests(unittest.TestCase):
    def compile(self, rows=None, **kw):
        kw.setdefault("history", history())
        kw.setdefault("captions", captions())
        return undostack.undostack_compile(
            "dawn-demo",
            ops() if rows is None else rows,
            24.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        st = self.compile()["stats"]
        self.assertEqual(
            (st["ops"], st["kept_segments"],
             st["dropped_segments"]),
            (4, 5, 3))
        self.assertEqual(st["kinds"],
                         {"cut": 2, "skip": 1,
                          "split": 1})
        self.assertEqual(st["output_duration_s"], 19.0)
        self.assertEqual(st["kept_s"], 19.0)
        self.assertEqual(st["dropped_s"], 5.0)
        self.assertEqual(st["drop_fraction"], 0.208333)
        self.assertEqual(st["applied_final"],
                         ["o1", "o2", "o3", "o4"])
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["undo_exact"])

    def test_kept_drops_and_log(self):
        req = self.compile()
        self.assertEqual(
            [(k["source_start_s"], k["source_end_s"],
              k["output_start_s"], k["output_end_s"])
             for k in req["kept"]],
            [(0.0, 4.0, 0.0, 4.0),
             (6.0, 10.0, 4.0, 8.0),
             (12.0, 16.0, 8.0, 12.0),
             (16.0, 18.0, 12.0, 14.0),
             (19.0, 24.0, 14.0, 19.0)])
        self.assertEqual(
            [(d["id"], d["op_id"], d["reason"])
             for d in req["drops"]],
            [("drop-1", "o1", "cut"),
             ("drop-2", "o2", "skip"),
             ("drop-3", "o4", "cut")])
        self.assertEqual(
            [(e["action"], e["result"], e["kept_s"])
             for e in req["log"]],
            [("apply", "applied", 22.0),
             ("apply", "applied", 20.0),
             ("undo", "undone", 22.0),
             ("redo", "redone", 20.0),
             ("apply", "applied", 20.0),
             ("apply", "applied", 19.0)])

    def test_at_both_directions_and_drop(self):
        hit = undostack.undostack_at(
            "dawn-demo", ops(), 24.0, 7.0,
            history=history(), captions=captions())
        self.assertEqual(hit["output_s"], 5.0)
        self.assertTrue(hit["kept"])
        self.assertEqual(hit["keep_id"], "keep-2")
        self.assertIsNone(hit["drop_id"])
        drop = undostack.undostack_at(
            "dawn-demo", ops(), 24.0, 5.0,
            history=history(), captions=captions())
        self.assertFalse(drop["kept"])
        self.assertEqual(drop["output_s"], 4.0)
        self.assertEqual(drop["drop_id"], "drop-1")
        self.assertEqual(drop["op_id"], "o1")
        self.assertEqual(drop["reason"], "cut")
        skip = undostack.undostack_at(
            "dawn-demo", ops(), 24.0, 11.0,
            history=history())
        self.assertEqual(skip["reason"], "skip")
        self.assertEqual(skip["output_s"], 8.0)

        back = undostack.undostack_at(
            "dawn-demo", ops(), 24.0, 5.0,
            direction="output",
            history=history(), captions=captions())
        self.assertEqual(back["source_s"], 7.0)
        self.assertEqual(back["keep_id"], "keep-2")
        tail = undostack.undostack_at(
            "dawn-demo", ops(), 24.0, 14.0,
            direction="output", history=history())
        self.assertEqual(tail["source_s"], 19.0)

    def test_at_out_of_range(self):
        for bad_t in (-1.0, 24.0, 99.0):
            with self.assertRaises(ValueError):
                undostack.undostack_at(
                    "dawn-demo", ops(), 24.0, bad_t,
                    history=history())
        with self.assertRaises(ValueError):
            undostack.undostack_at(
                "dawn-demo", ops(), 24.0, 19.0,
                direction="output", history=history())
        with self.assertRaises(ValueError):
            undostack.undostack_at(
                "dawn-demo", ops(), 24.0, 1.0,
                direction="sideways", history=history())

    def test_trim_keeps_only_span(self):
        req = self.compile(
            [{"id": "t1", "kind": "trim", "label": "keep",
              "start_s": 2, "end_s": 20}],
            history=None, captions=[])
        self.assertEqual(
            [(k["source_start_s"], k["source_end_s"])
             for k in req["kept"]], [(2.0, 20.0)])
        self.assertEqual(req["stats"]["output_duration_s"],
                         18.0)
        self.assertEqual(
            [(d["reason"], d["op_id"])
             for d in req["drops"]],
            [("removed", None), ("removed", None)])

    def test_split_and_merge(self):
        req = self.compile(
            [{"id": "c1", "kind": "cut", "label": "x",
              "start_s": 4, "end_s": 6},
             {"id": "m1", "kind": "merge",
              "label": "joined",
              "start_s": 0, "end_s": 10}],
            history=None, captions=[])
        self.assertEqual(len(req["kept"]), 1)
        self.assertEqual(req["kept"][0]["label"], "joined")
        self.assertEqual(
            (req["kept"][0]["source_start_s"],
             req["kept"][0]["source_end_s"]), (0.0, 24.0))
        self.assertEqual(req["stats"]["dropped_s"], 0.0)
        split = self.compile(
            [{"id": "s1", "kind": "split", "label": "ch",
              "start_s": 16}],
            history=None, captions=[])
        self.assertEqual(
            [(k["source_start_s"], k["source_end_s"])
             for k in split["kept"]],
            [(0.0, 16.0), (16.0, 24.0)])
        noop = self.compile(
            [{"id": "m1", "kind": "merge", "label": "j",
              "start_s": 0, "end_s": 10}],
            history=None, captions=[])
        self.assertEqual(noop["stats"]["noop_ops"], ["m1"])

    def test_move_reinserts_at_output_position(self):
        rows = [{"id": "v1", "kind": "move",
                 "label": "hook", "start_s": 19,
                 "end_s": 24, "to_s": 0}]
        req = self.compile(rows, history=None,
                           captions=[])
        self.assertEqual(
            [(k["source_start_s"], k["source_end_s"],
              k["output_start_s"])
             for k in req["kept"]],
            [(19.0, 24.0, 0.0), (0.0, 19.0, 5.0)])
        hit = undostack.undostack_at(
            "t", rows, 24.0, 1.0, direction="output")
        self.assertEqual(hit["source_s"], 20.0)
        self.assertEqual(req["stats"]["dropped_s"], 0.0)

    def test_undo_redo_replay_exact(self):
        req = self.compile(
            ops()[:1],
            history=[{"action": "apply", "op": "o1"},
                     {"action": "undo"}],
            captions=[])
        self.assertEqual(
            [(k["source_start_s"], k["source_end_s"])
             for k in req["kept"]], [(0.0, 24.0)])
        self.assertTrue(req["stats"]["undo_exact"])
        self.assertEqual(req["stats"]["applied_final"], [])
        self.assertEqual(req["stats"]["redo_depth"], 1)
        redone = self.compile(
            ops()[:1],
            history=[{"action": "apply", "op": "o1"},
                     {"action": "undo"},
                     {"action": "redo"}],
            captions=[])
        self.assertEqual(redone["stats"]["applied_final"],
                         ["o1"])
        self.assertEqual(
            redone["stats"]["output_duration_s"], 22.0)
        self.assertEqual(
            (redone["stats"]["undos"],
             redone["stats"]["redos"]), (1, 1))

    def test_redo_clear_on_new_apply(self):
        hist = [{"action": "apply", "op": "o1"},
                {"action": "apply", "op": "o2"},
                {"action": "undo"},
                {"action": "apply", "op": "o4"},
                {"action": "redo"}]
        req = self.compile(history=hist)
        st = req["stats"]
        self.assertEqual(st["redo_cleared"], ["o2"])
        self.assertEqual(st["redo_cleared_count"], 1)
        self.assertEqual(st["applied_final"], ["o1", "o4"])
        self.assertEqual(st["empty_redo"], 1)
        self.assertEqual(req["log"][-1]["result"],
                         "empty-redo-refused")

    def test_empty_stack_refusal_and_duplicate(self):
        hist = ["undo", "redo",
                {"action": "apply", "op": "o1"},
                {"action": "apply", "op": "o1"}]
        req = self.compile(history=hist)
        st = req["stats"]
        self.assertEqual(
            (st["empty_undo"], st["empty_redo"]), (1, 1))
        self.assertEqual(st["duplicate_apply"], ["o1"])
        self.assertEqual(
            [e["result"] for e in req["log"]],
            ["empty-undo-refused", "empty-redo-refused",
             "applied", "duplicate-apply"])
        self.assertNotIn("undo_depth", req["log"][0])

    def test_caption_drop_and_clamp(self):
        caps = captions() + [
            {"start_s": 4.0, "end_s": 6.0,
             "text": "inside the cut"},
            {"start_s": 3.0, "end_s": 7.0,
             "text": "straddling the drop"}]
        req = self.compile(captions=caps)
        st = req["stats"]
        self.assertEqual(st["captions_dropped"],
                         ["inside the cut"])
        self.assertEqual(st["captions_clamped"],
                         ["straddling the drop"])
        clamped = [c for c in req["remapped_captions"]
                   if c["clamped"]]
        self.assertEqual(len(clamped), 1)
        self.assertEqual(
            (clamped[0]["output_start_s"],
             clamped[0]["output_end_s"]), (3.0, 5.0))
        tests = [c for c in self.compile()
                 ["remapped_captions"]
                 if c["text"] == "the tests go green"][0]
        self.assertEqual(
            (tests["output_start_s"],
             tests["output_end_s"]), (8.0, 14.0))
        self.assertFalse(tests["clamped"])

    def test_empty_and_no_kept(self):
        empty = self.compile([], history=[], captions=[])
        self.assertTrue(empty["stats"]["no_ops"])
        self.assertFalse(empty["stats"]["no_kept"])
        self.assertEqual(
            empty["stats"]["output_duration_s"], 24.0)
        gone = self.compile(
            [{"id": "c", "kind": "cut", "label": "all",
              "start_s": 0, "end_s": 24}],
            history=None, captions=[])
        self.assertTrue(gone["stats"]["no_kept"])
        self.assertEqual(gone["kept"], [])
        self.assertEqual(gone["drops"][0]["reason"],
                         "cut")

    def test_duplicate_order_stats(self):
        rows = ops()
        rows[1] = dict(rows[1], id="o1")
        rows[2], rows[3] = rows[3], rows[2]
        rows.append(dict(rows[0], id="extra"))
        st = self.compile(
            rows,
            history=[{"action": "apply", "op": "o1"}],
            captions=[])["stats"]
        self.assertEqual(st["duplicate_ids"], ["o1"])
        self.assertGreaterEqual(st["out_of_order"], 1)
        self.assertGreaterEqual(
            st["duplicate_starts"], 1)

    def test_invalid_inputs(self):
        for args, kw in [
                (("", ops(), 24.0), {}),
                (("t", ops(), 0), {}),
                (("t", "nope", 24.0), {}),
                (("t", [{"start_s": 2, "end_s": 1}],
                  24.0), {}),
                (("t", [{"start_s": 0, "end_s": 1,
                         "kind": "fade"}], 24.0), {}),
                (("t", [{"start_s": 19, "end_s": 24,
                         "kind": "move"}], 24.0), {}),
                (("t", ops(), 24.0),
                 {"history": [{"action": "apply",
                               "op": "nope"}]}),
                (("t", ops(), 24.0),
                 {"history": [{"action": "rewind"}]}),
                (("t", ops(), 24.0),
                 {"history": "undo"}),
                (("t", ops(), 24.0),
                 {"captions": [{"start_s": 0,
                                "end_s": 99}]})]:
            with self.assertRaises(ValueError):
                undostack.undostack_compile(
                    *args, **kw)

    def test_svg_chapters_manifest_png(self):
        kw = {"history": history(),
              "captions": captions()}
        svg = undostack.undostack_svg_text(
            "dawn-demo", ops(), 24.0, **kw)
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        chapters = undostack.undostack_chapters_text(
            "dawn-demo", ops(), 24.0, **kw)
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        manifest = undostack.undostack_manifest_text(
            "dawn-demo", ops(), 24.0, **kw)
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        png = undostack.undostack_png_bytes(
            "dawn-demo", ops(), 24.0, **kw)
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class UndostackGateTests(unittest.TestCase):
    def report(self, **over):
        return undostack.undostack_report(
            undostack.undostack_plan(bundle(**over)))

    def codes(self, **over):
        return {f["code"] for f in
                self.report(**over)["findings"]}

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["undostack_ready"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)

    def test_bad_pen_sha(self):
        report = self.report(licence="MIT",
                             ops=bad_ops())
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("undostack-licence", codes)
        self.assertIn("undostack-op-outside", codes)

    def test_warn_pen_sha(self):
        rows = [dict(o, label="") for o in ops()]
        report = self.report(ops=rows)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertEqual(report_sha(report), PEN_WARN_SHA)

    def test_board_status_and_failed(self):
        codes = self.codes(board={}, status="weird")
        self.assertIn("undostack-board-undeclared",
                      codes)
        self.assertIn("undostack-status-unknown", codes)
        self.assertIn("undostack-output-failed",
                      self.codes(status="failed"))

    def test_no_ops_and_no_kept(self):
        self.assertIn(
            "undostack-no-ops",
            self.codes(ops=[], history=[]))
        self.assertIn(
            "undostack-no-kept",
            self.codes(
                ops=[{"id": "c", "kind": "cut",
                      "label": "all", "start_s": 0,
                      "end_s": 24}],
                history=None, captions=[]))

    def test_duplicate_coverage_and_invalid(self):
        rows = ops()
        rows[1] = dict(rows[1], id="o1")
        self.assertIn(
            "undostack-duplicate-id",
            self.codes(
                ops=rows,
                history=[{"action": "apply",
                          "op": "o1"}]))
        self.assertIn("undostack-caption-coverage",
                      self.codes(captions=[]))
        self.assertIn(
            "undostack-invalid-input",
            self.codes(ops=[{"start_s": 0}]))

    def test_warnings_stack(self):
        hist = ["undo", "redo",
                {"action": "apply", "op": "o1"},
                {"action": "apply", "op": "o2"},
                {"action": "undo"},
                {"action": "apply", "op": "o4"},
                {"action": "apply", "op": "o4"}]
        codes = self.codes(history=hist)
        self.assertIn("undostack-empty-undo", codes)
        self.assertIn("undostack-empty-redo", codes)
        self.assertIn("undostack-redo-cleared", codes)
        self.assertIn("undostack-duplicate-apply",
                      codes)
        noop_hist = [{"action": "apply", "op": "s1"}]
        codes = self.codes(
            ops=ops() + [{"id": "s1", "kind": "split",
                          "label": "edge",
                          "start_s": 0}],
            history=history() + noop_hist)
        self.assertIn("undostack-noop-op", codes)
        churn = []
        for _ in range(7):
            churn += [{"action": "apply", "op": "o1"},
                      {"action": "undo"}]
        self.assertIn(
            "undostack-many-undos",
            self.codes(history=churn + history()))

    def test_warnings_caption_drop_clamp_fast(self):
        caps = captions() + [
            {"start_s": 4.0, "end_s": 6.0,
             "text": "inside the cut"},
            {"start_s": 3.0, "end_s": 7.0,
             "text": "straddling the drop"},
            {"start_s": 0, "end_s": 1,
             "text": "one two three four five six"}]
        codes = self.codes(captions=caps)
        self.assertIn("undostack-caption-dropped",
                      codes)
        self.assertIn("undostack-caption-clamped",
                      codes)
        self.assertIn("undostack-fast-caption", codes)

    def test_warnings_order_and_duplicate_start(self):
        rows = ops()
        rows[1], rows[2] = rows[2], rows[1]
        rows.append(dict(rows[0], id="extra"))
        codes = self.codes(ops=rows)
        self.assertIn("undostack-out-of-order", codes)
        self.assertIn("undostack-duplicate-start",
                      codes)

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = undostack.undostack_report(
            undostack.undostack_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("undostack-rendered-mismatch",
                      codes)

    def test_waiver_exact_code_reason(self):
        rows = [dict(o, label="") for o in ops()]
        report = self.report(
            ops=rows,
            accepted=[{"code": "undostack-unlabelled",
                       "reason": "chapters not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["undostack-unlabelled"])
        codes = self.codes(
            ops=rows,
            accepted=[{"code": "undostack-unlabelled"}])
        self.assertIn("undostack-accept-no-reason",
                      codes)

    def test_check_foreign_coverage_and_text(self):
        with self.assertRaises(ValueError):
            undostack.undostack_check({"kind": "camkey"})
        cov = undostack.undostack_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (7, 7))
        self.assertEqual(cov["guarantees"][2], "edited")
        self.assertEqual(cov["guarantees"][3], "stacked")
        text = undostack.undostack_text(
            undostack.undostack_plan(bundle()))
        self.assertIn("SHIPS", text)


class UndostackRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 407)
        self.assertIn("film.undostack", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "مكدس التراجع قص التخطي عمليات تحرير "
            "تراجع إعادة تطبيق تقسيم دمج نقل تشذيب "
            "undostack undo redo stack skip cut edit "
            "operations history apply split merge "
            "move trim screenglow")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.undostack", ids)

    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = undostack.HANDLERS["film.undostack"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["undostack_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = undostack.HANDLERS["film.undostack"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.undostack")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            undostack.HANDLERS["film.undostack"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/undostack_demo.json",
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
            report_sha(demo["undostack_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["undostack_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["undostack_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["undostack_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
