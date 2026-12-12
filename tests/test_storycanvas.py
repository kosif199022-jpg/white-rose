"""اختبارات بوابة film.storycanvas (كانفس الستوري
بورد العقدي، run 133).

عقد وحواف وتعليقات إثبات القلم الحي نفسها (عرض
لوحة: 6 عقد، 6 حواف، 7 ثوانٍ، كانفس 1200×700)؛
حقائق الإثبات معاد إنتاجها: ترتيب start,opening,
choice,left,right,finale، أطول مسار 5.0ث، خط زمني
7.0ث، تغطية كانفس 0.165714، تعليقات 1.0،
at(4.0) عقدة left خطوة 3 تقدم 0.5. التجميع
99e7c1bf… والجيدة ceb8fd4c… والسيئة dd818244…
(رخصة MIT وتعليقات فارغة، خطآن) والتحذيرية
c3d9235a… (عقد بلا عناوين). PNG الخام
e61abcb9… وورقة القلم المنشورة مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import core, storycanvas

GOOD_SHA = ("ceb8fd4c55e011d218419cf4dcb3979b140087"
            "0ac47d0e1cb2c92879eaf42fe8")
BAD_SHA = ("dd8182447427dc68a718a4fa7688f3c515e6962"
           "44ed95fc519f48b1dd030de10")
WARN_SHA = ("c3d9235a362278a93d63b684cb0a0cb104a48a4"
            "f146d92b7734e27c69382e165")
COMPILE_SHA = ("99e7c1bf9faa487db3bf261749d45829c5c9"
               "5e721dcef115d74f95c07fed5346")
AT_SHA = ("0beab45568876d5a103ded4a9d4a32b8ddcc6677"
          "c05e2cdb3d9a8320f2c731ee")
SVG_SHA = ("cb6d0dae247ac4a04ada1c5daa83d4ec9da8cb2"
           "2926136178b724e8a241ed051")
CHAPTERS_SHA = ("5cbebd2de48b2ad447ba58f33bee65e712e"
                "e3cd75f49f0ba9a0fdaf38ab22361")
MANIFEST_SHA = ("666dd5f695c823eb632ed83871d400fdc3b"
                "64c8c4aadeb67f40a862cd6a37211")
PNG_SHA = ("e61abcb9048f86a55f8c47945d4a49292e5d8831"
           "25412ec496f67a21bf327562")


def nodes():
    return [
        {"id": "start", "label": "begin",
         "kind": "start", "x": 20, "y": 300,
         "width": 140, "height": 90,
         "duration_s": 0},
        {"id": "opening", "label": "opening shot",
         "kind": "shot", "x": 220, "y": 290,
         "width": 220, "height": 140,
         "duration_s": 2},
        {"id": "choice", "label": "choose path",
         "kind": "decision", "x": 500, "y": 300,
         "width": 180, "height": 120,
         "duration_s": 1},
        {"id": "left", "label": "left path",
         "kind": "shot", "x": 740, "y": 140,
         "width": 220, "height": 140,
         "duration_s": 2},
        {"id": "right", "label": "right path",
         "kind": "shot", "x": 740, "y": 460,
         "width": 220, "height": 140,
         "duration_s": 2},
        {"id": "finale", "label": "finale",
         "kind": "end", "x": 1020, "y": 300,
         "width": 140, "height": 90,
         "duration_s": 0}]


def edges():
    return [
        {"id": "e1", "from": "start", "to": "opening",
         "kind": "flow", "label": "open"},
        {"id": "e2", "from": "opening",
         "to": "choice", "kind": "flow",
         "label": "decide"},
        {"id": "e3", "from": "choice", "to": "left",
         "kind": "branch", "label": "go left"},
        {"id": "e4", "from": "choice", "to": "right",
         "kind": "branch", "label": "go right"},
        {"id": "e5", "from": "left", "to": "finale",
         "kind": "merge", "label": "join left"},
        {"id": "e6", "from": "right", "to": "finale",
         "kind": "merge", "label": "join right"}]


def captions():
    return [{"start_s": 0, "end_s": 3.5,
             "text": "opening choice paths"},
            {"start_s": 3.5, "end_s": 7,
             "text": "left right finale"}]


def bundle(**over):
    data = {"board": {"name": "board-demo"},
            "licence": "contract-only",
            "title": "board-demo",
            "nodes": nodes(), "edges": edges(),
            "duration_s": 7.0, "captions": captions(),
            "canvas": {"width": 1200, "height": 700},
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            storycanvas.storycanvas_compile(
                data["title"], data["nodes"],
                data["edges"], data["duration_s"],
                captions=data["captions"],
                canvas=data["canvas"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def codes(report):
    return [f["code"] for f in report["findings"]]


class StorycanvasCompileTests(unittest.TestCase):
    def compile(self, **kw):
        return storycanvas.storycanvas_compile(
            "board-demo", nodes(), edges(), 7.0,
            captions=captions(),
            canvas={"width": 1200, "height": 700},
            **kw)

    def test_compile_sha_and_stats(self):
        out = self.compile()
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["nodes"], 6)
        self.assertEqual(st["edges"], 6)
        self.assertEqual(st["known_edges"], 6)
        self.assertEqual(
            st["order"],
            ["start", "opening", "choice", "left",
             "right", "finale"])
        self.assertEqual(st["max_depth"], 4)
        self.assertEqual(
            st["longest_path"],
            ["start", "opening", "choice", "left",
             "finale"])
        self.assertEqual(st["longest_path_s"], 5.0)
        self.assertEqual(st["timeline_s"], 7.0)
        self.assertEqual(st["timeline_coverage"], 1.0)
        self.assertEqual(st["canvas_coverage"],
                         0.165714)
        self.assertEqual(st["node_area"], 139200.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["branches"], ["choice"])
        self.assertEqual(st["merges"], ["finale"])

    def test_at_node_and_range(self):
        args = ("board-demo", nodes(), edges(), 7.0)
        kw = {"captions": captions(),
              "canvas": {"width": 1200, "height": 700}}
        at = storycanvas.storycanvas_at(
            *args, 4.0, **kw)
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["node"], "left")
        self.assertEqual(at["step"], 3)
        self.assertEqual(at["depth"], 3)
        self.assertEqual(at["progress"], 0.5)
        self.assertEqual(
            storycanvas.storycanvas_at(
                *args, 7.0, **kw)["node"], "right")
        self.assertEqual(
            storycanvas.storycanvas_at(
                *args, 0.0, **kw)["node"], "opening")
        for bad_t in (-0.1, 7.1, 99.0):
            with self.assertRaises(ValueError):
                storycanvas.storycanvas_at(
                    *args, bad_t, **kw)

    def test_svg_chapters_manifest_hashes(self):
        args = ("board-demo", nodes(), edges(), 7.0)
        kw = {"captions": captions(),
              "canvas": {"width": 1200, "height": 700}}
        self.assertEqual(
            text_sha(storycanvas.storycanvas_svg_text(
                *args, **kw)), SVG_SHA)
        self.assertEqual(
            text_sha(
                storycanvas.storycanvas_chapters_text(
                    *args, **kw)), CHAPTERS_SHA)
        self.assertEqual(
            text_sha(
                storycanvas.storycanvas_manifest_text(
                    *args, **kw)), MANIFEST_SHA)

    def test_png_bytes_hash(self):
        data = storycanvas.storycanvas_png_bytes(
            "board-demo", nodes(), edges(), 7.0,
            captions=captions(),
            canvas={"width": 1200, "height": 700})
        self.assertEqual(
            hashlib.sha256(data).hexdigest(), PNG_SHA)

    def test_cycle_measured(self):
        loop = edges() + [
            {"id": "e7", "from": "finale",
             "to": "opening", "kind": "flow",
             "label": "again"}]
        out = storycanvas.storycanvas_compile(
            "board-demo", nodes(), loop, 7.0,
            captions=captions(),
            canvas={"width": 1200, "height": 700})
        self.assertIn("opening",
                      out["stats"]["in_cycle"])
        self.assertIn("finale",
                      out["stats"]["in_cycle"])

    def test_overlap_and_crossing_measured(self):
        moved = nodes()
        moved[3]["x"], moved[3]["y"] = 740, 460
        out = storycanvas.storycanvas_compile(
            "board-demo", moved, edges(), 7.0,
            captions=captions(),
            canvas={"width": 1200, "height": 700})
        self.assertEqual(out["stats"]["overlap_count"],
                         1)
        self.assertGreater(
            out["stats"]["overlap_area"], 0)

    def test_defaults_applied(self):
        bare = [{"id": "a", "label": "a",
                 "kind": "start"},
                {"id": "b", "label": "b",
                 "kind": "end", "x": 300}]
        out = storycanvas.storycanvas_compile(
            "bare", bare,
            [{"from": "a", "to": "b"}], 1.0)
        self.assertEqual(out["canvas"],
                         {"width": 1600.0,
                          "height": 900.0})
        self.assertEqual(out["edges"][0]["id"], "e0")
        self.assertEqual(out["edges"][0]["kind"],
                         "flow")
        self.assertEqual(out["nodes"][0]["width"],
                         220.0)

    def test_title_required(self):
        with self.assertRaises(ValueError):
            storycanvas.storycanvas_compile(
                "", nodes(), edges(), 7.0)
        with self.assertRaises(ValueError):
            storycanvas.storycanvas_compile(
                "x", nodes(), edges(), 0)

    def test_bad_shapes_raise(self):
        with self.assertRaises(ValueError):
            storycanvas.storycanvas_compile(
                "x", "nope", edges(), 7.0)
        with self.assertRaises(ValueError):
            storycanvas.storycanvas_compile(
                "x", [{"label": "no id"}], [], 7.0)
        with self.assertRaises(ValueError):
            storycanvas.storycanvas_compile(
                "x", nodes(), [{"from": "a"}], 7.0,
                canvas="nope")

    def test_bad_numbers_raise(self):
        bad = nodes()
        bad[1]["duration_s"] = 9999
        with self.assertRaises(ValueError):
            storycanvas.storycanvas_compile(
                "x", bad, edges(), 7.0)
        bad = nodes()
        bad[1]["width"] = 0
        with self.assertRaises(ValueError):
            storycanvas.storycanvas_compile(
                "x", bad, edges(), 7.0)
        bad = nodes()
        bad[1]["x"] = True
        with self.assertRaises(ValueError):
            storycanvas.storycanvas_compile(
                "x", bad, edges(), 7.0)


class StorycanvasGateTests(unittest.TestCase):
    def report(self, **over):
        return storycanvas.storycanvas_report(
            storycanvas.storycanvas_plan(
                bundle(**over)))

    def test_good_report(self):
        report = self.report()
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["ok"])
        self.assertTrue(report["storycanvas_ready"])
        self.assertTrue(report["storycanvas_verified"])

    def test_bad_report_two_errors(self):
        report = self.report(licence="MIT",
                             captions=[])
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertIn("storycanvas-licence",
                      codes(report))
        self.assertIn("storycanvas-caption-coverage",
                      codes(report))

    def test_warn_report_unlabelled(self):
        bare = [dict(n, label="") for n in nodes()]
        report = self.report(nodes=bare)
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["ok"])

    def test_board_undeclared_blocks(self):
        report = self.report(board={})
        self.assertIn("storycanvas-board-undeclared",
                      codes(report))
        self.assertFalse(report["ok"])

    def test_no_nodes_or_edges_block(self):
        report = self.report(nodes=[], edges=[])
        self.assertIn("storycanvas-no-nodes",
                      codes(report))
        self.assertIn("storycanvas-no-edges",
                      codes(report))
        self.assertFalse(report["ok"])

    def test_duplicate_and_unknown_block(self):
        dup = nodes() + [dict(nodes()[1])]
        report = self.report(nodes=dup)
        self.assertIn("storycanvas-duplicate-id",
                      codes(report))
        weird = nodes()
        weird[1]["kind"] = "portal"
        report = self.report(nodes=weird)
        self.assertIn("storycanvas-unknown-kind",
                      codes(report))

    def test_unknown_endpoint_and_self_loop_block(self):
        bad = edges() + [
            {"id": "e7", "from": "left",
             "to": "ghost", "kind": "flow",
             "label": "boo"}]
        report = self.report(edges=bad)
        self.assertIn("storycanvas-unknown-endpoint",
                      codes(report))
        loop = edges() + [
            {"id": "e7", "from": "left", "to": "left",
             "kind": "flow", "label": "spin"}]
        report = self.report(edges=loop)
        self.assertIn("storycanvas-self-loop",
                      codes(report))

    def test_cycle_and_no_start_block(self):
        loop = edges() + [
            {"id": "e7", "from": "finale",
             "to": "opening", "kind": "flow",
             "label": "again"}]
        report = self.report(edges=loop)
        self.assertIn("storycanvas-cycle",
                      codes(report))
        nostart = nodes()
        nostart[0]["kind"] = "shot"
        nostart[0]["duration_s"] = 0
        report = self.report(nodes=nostart)
        self.assertIn("storycanvas-no-start",
                      codes(report))

    def test_unreachable_and_bounds_block(self):
        extra = nodes() + [
            {"id": "lost", "label": "lost",
             "kind": "shot", "x": 20, "y": 20,
             "width": 100, "height": 80,
             "duration_s": 0}]
        report = self.report(nodes=extra)
        self.assertIn("storycanvas-unreachable",
                      codes(report))
        wide = nodes()
        wide[5]["x"] = 1150
        report = self.report(nodes=wide)
        self.assertIn("storycanvas-out-of-bounds",
                      codes(report))

    def test_timeline_outside_blocks(self):
        report = self.report(duration_s=5.0)
        self.assertIn("storycanvas-timeline-outside",
                      codes(report))
        self.assertFalse(report["ok"])

    def test_orphan_dead_end_no_end_warn(self):
        cut = [e for e in edges()
               if e["id"] not in ("e5", "e6")]
        report = self.report(edges=cut)
        self.assertIn("storycanvas-dead-end",
                      codes(report))
        noend = nodes()
        noend[5]["kind"] = "note"
        report = self.report(nodes=noend)
        self.assertIn("storycanvas-no-end",
                      codes(report))

    def test_branch_unlabelled_and_overlap_warn(self):
        bare = edges()
        bare[2]["label"] = ""
        report = self.report(edges=bare)
        self.assertIn(
            "storycanvas-branch-unlabelled",
            codes(report))
        moved = nodes()
        moved[3]["x"], moved[3]["y"] = 740, 460
        report = self.report(nodes=moved)
        self.assertIn("storycanvas-overlap",
                      codes(report))

    def test_zero_long_duplicate_label_warn(self):
        tweaked = nodes()
        tweaked[1]["duration_s"] = 0
        tweaked[3]["duration_s"] = 11
        tweaked[4]["label"] = "left path"
        report = self.report(nodes=tweaked,
                             duration_s=14.0)
        self.assertIn("storycanvas-zero-duration",
                      codes(report))
        self.assertIn("storycanvas-long-node",
                      codes(report))
        self.assertIn("storycanvas-duplicate-label",
                      codes(report))

    def test_gap_and_fast_caption_warn(self):
        report = self.report(duration_s=14.0)
        self.assertIn("storycanvas-timeline-gap",
                      codes(report))
        fast = [{"start_s": 0, "end_s": 7,
                 "text": " ".join(["word"] * 40)}]
        report = self.report(captions=fast)
        self.assertIn("storycanvas-fast-caption",
                      codes(report))

    def test_invalid_input_blocks(self):
        report = self.report(title="")
        self.assertIn("storycanvas-invalid-input",
                      codes(report))
        self.assertFalse(report["ok"])

    def test_tampered_rendered_blocks(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = storycanvas.storycanvas_report(
            storycanvas.storycanvas_plan(data))
        self.assertIn(
            "storycanvas-rendered-mismatch",
            codes(report))
        self.assertFalse(report["ok"])

    def test_failed_status_blocks(self):
        report = self.report(status="failed")
        self.assertIn("storycanvas-output-failed",
                      codes(report))
        report = self.report(status="mystery")
        self.assertIn("storycanvas-status-unknown",
                      codes(report))

    def test_accepted_waiver_needs_reason(self):
        data = bundle(licence="MIT", captions=[])
        data["accepted"] = [
            {"code": "storycanvas-licence",
             "reason": "owner accepted"},
            {"code": "storycanvas-caption-coverage",
             "reason": "owner accepted"}]
        report = storycanvas.storycanvas_report(
            storycanvas.storycanvas_plan(data))
        self.assertTrue(report["ok"])
        self.assertEqual(len(report["waived"]), 2)
        data["accepted"] = [
            {"code": "storycanvas-licence"}]
        report = storycanvas.storycanvas_report(
            storycanvas.storycanvas_plan(data))
        self.assertFalse(report["ok"])

    def test_coverage_seven_guarantees(self):
        coverage = storycanvas.storycanvas_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "placed", "wired", "ordered",
             "timed", "captioned", "rendered"])

    def test_text_first_line(self):
        text = storycanvas.storycanvas_text(
            storycanvas.storycanvas_plan(bundle()))
        self.assertTrue(text.startswith(
            "storycanvas: 0 error(s), 0 warning(s), "
            "storycanvas_ready=True"))

    def test_handler_measure_mode(self):
        out = storycanvas.HANDLERS[
            "film.storycanvas"]({
                "board": {"name": "board-demo"},
                "licence": "contract-only",
                "title": "board-demo",
                "nodes": nodes(), "edges": edges(),
                "duration_s": 7.0,
                "captions": captions(),
                "canvas": {"width": 1200,
                           "height": 700}})
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rendered"]["sha256"],
                         COMPILE_SHA)

    def test_handler_declared_mode(self):
        out = storycanvas.HANDLERS[
            "film.storycanvas"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertTrue(out["ok"])

    def test_handler_rejects_non_dict(self):
        with self.assertRaises(ValueError):
            storycanvas.HANDLERS["film.storycanvas"](
                "not-a-dict")
        with self.assertRaises(ValueError):
            storycanvas.HANDLERS["film.storycanvas"](
                {"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/storycanvas_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 255)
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
            report_sha(demo["storycanvas_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["storycanvas_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["storycanvas_failure"]),
            BAD_SHA)


class StorycanvasRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.storycanvas",
                      storycanvas.HANDLERS)
        self.assertIn("film.storycanvas",
                      storycanvas.INFO)
        if "film.storycanvas" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 295)
            plan = core.plan(
                "كانفس ستوري بورد عقد طوبولوجي "
                "storycanvas canvas node topological")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.storycanvas", ids)


if __name__ == "__main__":
    unittest.main()
