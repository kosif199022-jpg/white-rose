"""اختبارات بوابة film.lensblock (تحرير رسم
البريفيز، run 136).

مشهد وكاميرات وعقد وحواف وتعليقات إثبات القلم
الحي نفسها (lens-demo: 3 أجسام، كاميرتان، 7 عقد،
6 ثوانٍ)؛ حقائق الإثبات معاد إنتاجها: 3 لقطات
مؤطَّرة 3/3، ترتيب start>shot1>move1>shot2>
cut1>shot3>end، تعليقات 100%، at(1.0) عقدة
shot1 تقدم 0.5 وكاميرا [-5.333333, 2, 7.666667]
fov 48.666667. التجميع 9d0281c3… والجيدة
352f2516… والسيئة f591239a… (رخصة MIT وتعليقات
فارغة، خطآن) والتحذيرية ae035968… (أجسام بلا
عناوين) وSVG 9625d12e… والفصول ecd84dd2…
والبيان 4122cdb0… كلها مطابقة للقلم. PNG الخام
2b6ad03e… وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, lensblock

GOOD_SHA = ("352f25168964de325f3fb0cea49b086d11248"
            "7953d11e051819d72f3fa559773")
BAD_SHA = ("f591239a3e73b442f88a887fc39a8302eace3f"
           "3676c33e4e385ae2725a718361")
WARN_SHA = ("ae035968913636f1d8f3b3904e22edbcec772a"
            "e7b6ab8351c9bb6e992e2bc7f7")
COMPILE_SHA = ("9d0281c35699920ff58c245785785ebf576"
               "4df9284f8ceadd7ece7eb9a4b9478")
AT_SHA = ("360cf3b5573b3d73347848d2ebbb33d4a49b1d6"
          "3f5b1658cc3b7e9442f703c52")
SVG_SHA = ("9625d12e635c1189713340d989a9addbdfd5d00"
           "d697af81fdeac47b5367ba0b3")
CHAPTERS_SHA = ("ecd84dd2fff0fb6067ef93e826efd86906"
                "4fba56ba2db692dc1c15544d646d3c")
MANIFEST_SHA = ("4122cdb05f12703936fed87b760934a3a0b"
                "d89c336e29fe051123f6ab8b46a78")
PNG_SHA = ("2b6ad03e770db5c35219ef98c823a5501285194"
           "7cbbb0123124c7b7de1454121")


def objects():
    return [
        {"id": "hero", "label": "hero actor",
         "kind": "actor", "position": [0, 1, 0],
         "size": 1.8},
        {"id": "partner", "label": "partner actor",
         "kind": "actor", "position": [2, 1, 0],
         "size": 1.8},
        {"id": "lantern", "label": "lantern prop",
         "kind": "prop", "position": [1, 0.5, 1],
         "size": 0.8}]


def cameras():
    return [
        {"id": "camA", "label": "wide camera",
         "keys": [
             {"t": 0, "position": [-6, 2, 8],
              "look_at": [0, 1, 0], "fov": 50},
             {"t": 3, "position": [-4, 2, 7],
              "look_at": [0, 1, 0], "fov": 46}]},
        {"id": "camB", "label": "close camera",
         "keys": [
             {"t": 3, "position": [6, 2, 8],
              "look_at": [2, 1, 0], "fov": 44},
             {"t": 6, "position": [5, 1.8, 7],
              "look_at": [1.5, 0.8, 0.5],
              "fov": 42}]}]


def nodes():
    return [
        {"id": "start", "label": "start node",
         "kind": "start", "duration_s": 0},
        {"id": "shot1", "label": "hero wide",
         "kind": "shot", "duration_s": 2,
         "camera": "camA", "subject": "hero"},
        {"id": "move1", "label": "push in",
         "kind": "camera-move", "duration_s": 1,
         "camera": "camA"},
        {"id": "shot2", "label": "partner close",
         "kind": "shot", "duration_s": 2,
         "camera": "camB", "subject": "partner"},
        {"id": "cut1", "label": "hard cut",
         "kind": "cut", "duration_s": 0},
        {"id": "shot3", "label": "lantern insert",
         "kind": "shot", "duration_s": 1,
         "camera": "camB", "subject": "lantern"},
        {"id": "end", "label": "end node",
         "kind": "end", "duration_s": 0}]


def edges():
    return [{"from": a, "to": b} for a, b in (
        ("start", "shot1"), ("shot1", "move1"),
        ("move1", "shot2"), ("shot2", "cut1"),
        ("cut1", "shot3"), ("shot3", "end"))]


def captions():
    return [{"start_s": 0, "end_s": 3,
             "text": "hero waits by lantern"},
            {"start_s": 3, "end_s": 6,
             "text": "partner answers softly now"}]


def bundle(**over):
    data = {"board": {"name": "lens-demo"},
            "licence": "contract-only",
            "title": "lens-demo",
            "objects": objects(), "cameras": cameras(),
            "nodes": nodes(), "edges": edges(),
            "duration_s": 6.0, "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = lensblock.lensblock_compile(
            data["title"], data["objects"],
            data["cameras"], data["nodes"],
            data["edges"], data["duration_s"],
            captions=data["captions"])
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


def report_of(data):
    return lensblock.lensblock_report(
        lensblock.lensblock_plan(data))


class LensblockCompileTests(unittest.TestCase):
    def compile(self, **kw):
        return lensblock.lensblock_compile(
            "lens-demo", objects(), cameras(), nodes(),
            edges(), 6.0, captions=captions(), **kw)

    def test_compile_sha_and_stats(self):
        out = self.compile()
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["objects"], 3)
        self.assertEqual(st["cameras"], 2)
        self.assertEqual(st["nodes"], 7)
        self.assertEqual(st["edges"], 6)
        self.assertEqual(st["shots"], 3)
        self.assertEqual(st["camera_moves"], 1)
        self.assertEqual(st["cuts"], 1)
        self.assertEqual(st["framed_shots"], 3)
        self.assertEqual(st["timeline_s"], 6.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(
            out["order"],
            ["start", "shot1", "move1", "shot2",
             "cut1", "shot3", "end"])

    def test_framing_samples(self):
        out = self.compile()
        shot1 = out["framing"][0]
        self.assertTrue(shot1["in_frustum"])
        self.assertFalse(shot1["occluded"])
        self.assertEqual(shot1["max_angle_deg"], 0.0)
        self.assertEqual(shot1["min_distance"],
                         8.749603)
        self.assertEqual(
            [s["t"] for s in shot1["samples"]],
            [0.0, 1.0, 2.0])
        shot3 = out["framing"][2]
        self.assertEqual(shot3["max_angle_deg"],
                         7.255435)
        self.assertEqual(shot3["min_distance"],
                         7.327346)

    def test_at_one_second(self):
        at = lensblock.lensblock_at(
            "lens-demo", objects(), cameras(), nodes(),
            edges(), 6.0, 1.0, captions=captions())
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["node"], "shot1")
        self.assertEqual(at["progress"], 0.5)
        self.assertEqual(
            at["camera_state"]["position"],
            [-5.333333, 2.0, 7.666667])
        self.assertEqual(at["camera_state"]["fov"],
                         48.666667)

    def test_at_move_and_end(self):
        at = lensblock.lensblock_at(
            "lens-demo", objects(), cameras(), nodes(),
            edges(), 6.0, 2.5, captions=captions())
        self.assertEqual(at["node"], "move1")
        self.assertIsNone(at["subject"])
        at = lensblock.lensblock_at(
            "lens-demo", objects(), cameras(), nodes(),
            edges(), 6.0, 6.0, captions=captions())
        self.assertEqual(at["node"], "shot3")
        self.assertEqual(at["progress"], 1.0)

    def test_at_out_of_range(self):
        with self.assertRaises(ValueError):
            lensblock.lensblock_at(
                "lens-demo", objects(), cameras(),
                nodes(), edges(), 6.0, 6.5,
                captions=captions())

    def test_branch_order_fifo(self):
        rows = [n for n in nodes()
                if n["id"] in ("start", "shot1",
                               "shot2", "end")]
        wires = [{"from": a, "to": b} for a, b in (
            ("start", "shot2"), ("start", "shot1"),
            ("shot1", "end"), ("shot2", "end"))]
        out = lensblock.lensblock_compile(
            "t", objects(), cameras(), rows, wires,
            6.0, captions=captions())
        self.assertEqual(
            out["order"],
            ["start", "shot2", "shot1", "end"])

    def test_defaults(self):
        objs = objects()
        objs[0]["kind"] = ""
        del objs[0]["size"]
        rows = nodes()
        rows[1]["kind"] = ""
        out = lensblock.lensblock_compile(
            "t", objs, cameras(), rows, edges(), 6.0,
            captions=captions())
        self.assertEqual(out["objects"][0]["kind"],
                         "prop")
        self.assertEqual(out["objects"][0]["radius"],
                         0.5)
        self.assertEqual(out["nodes"][1]["kind"],
                         "shot")

    def test_structural_refusals(self):
        for args in [
                ("", objects(), cameras(), nodes(),
                 edges(), 6.0),
                ("t", objects(), cameras(), nodes(),
                 edges(), 0),
                ("t", [{"label": "x"}], cameras(),
                 nodes(), edges(), 6.0),
                ("t", objects(), [{"label": "x"}],
                 nodes(), edges(), 6.0),
                ("t", objects(), cameras(),
                 [{"label": "x"}], edges(), 6.0),
                ("t", [{"id": "a", "position": [0, 0]}],
                 cameras(), nodes(), edges(), 6.0)]:
            with self.assertRaises(ValueError):
                lensblock.lensblock_compile(
                    *args, captions=captions())

    def test_render_text_hashes(self):
        args = ("lens-demo", objects(), cameras(),
                nodes(), edges(), 6.0)
        kw = {"captions": captions()}
        self.assertEqual(text_sha(
            lensblock.lensblock_svg_text(*args, **kw)),
            SVG_SHA)
        self.assertEqual(text_sha(
            lensblock.lensblock_chapters_text(
                *args, **kw)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            lensblock.lensblock_manifest_text(
                *args, **kw)), MANIFEST_SHA)

    def test_png_bytes(self):
        png = lensblock.lensblock_png_bytes(
            "lens-demo", objects(), cameras(), nodes(),
            edges(), 6.0, captions=captions())
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class LensblockGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["lensblock_ready"])
        self.assertEqual(report["facts"]["framed_shots"],
                         3)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(
            codes(report),
            ["lensblock-licence",
             "lensblock-caption-coverage"])

    def test_warn_report(self):
        report = report_of(bundle(
            objects=[dict(o, label="")
                     for o in objects()]))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(codes(report),
                         ["lensblock-unlabelled"])

    def test_board_and_empty_scene(self):
        self.assertIn(
            "lensblock-board-undeclared",
            codes(report_of(bundle(board={}))))
        self.assertIn(
            "lensblock-empty-scene",
            codes(report_of(bundle(
                objects=[], cameras=[], nodes=[],
                edges=[]))))

    def test_duplicate_id(self):
        dup = objects() + [dict(objects()[0])]
        self.assertIn(
            "lensblock-duplicate-id",
            codes(report_of(bundle(objects=dup))))

    def test_bad_scene_item(self):
        objs = objects()
        objs[0]["kind"] = "light"
        objs[0]["size"] = 0
        self.assertIn(
            "lensblock-bad-scene-item",
            codes(report_of(bundle(objects=objs))))
        rows = nodes()
        rows[1]["kind"] = "scene"
        self.assertIn(
            "lensblock-bad-scene-item",
            codes(report_of(bundle(nodes=rows))))

    def test_bad_camera(self):
        for mutate in (
                lambda c: c[0]["keys"][0].update(fov=0),
                lambda c: c[0]["keys"][0].update(fov=179),
                lambda c: c[0].update(keys=[]),
                lambda c: c[0]["keys"][1].update(t=99),
                lambda c: c[0]["keys"][1].update(t=0),
                lambda c: c[0]["keys"][0].update(
                    look_at=[-6, 2, 8])):
            cams = cameras()
            mutate(cams)
            self.assertIn(
                "lensblock-bad-camera",
                codes(report_of(bundle(cameras=cams))))

    def test_bad_edge_and_cycle(self):
        wires = edges() + [{"from": "shot1",
                            "to": "shot1"},
                           {"from": "shot1",
                            "to": "nope"}]
        self.assertIn(
            "lensblock-bad-edge",
            codes(report_of(bundle(edges=wires))))
        wires = edges() + [{"from": "end",
                            "to": "start"}]
        report = report_of(bundle(edges=wires))
        self.assertIn("lensblock-cycle", codes(report))
        self.assertIn("lensblock-unused",
                      codes(report))

    def test_unreachable_dead_end_orphan(self):
        rows = nodes() + [
            {"id": "extra", "label": "x",
             "kind": "shot", "duration_s": 1,
             "camera": "camA", "subject": "hero"}]
        found = codes(report_of(bundle(nodes=rows)))
        self.assertIn("lensblock-unreachable", found)
        self.assertIn("lensblock-dead-end", found)
        self.assertIn("lensblock-orphan", found)
        self.assertIn("lensblock-timeline-outside",
                      found)

    def test_unknown_ref(self):
        rows = nodes()
        rows[1]["camera"] = "nope"
        rows[1]["subject"] = "ghost"
        self.assertIn(
            "lensblock-unknown-ref",
            codes(report_of(bundle(nodes=rows))))

    def test_invalid_duration_and_gap(self):
        rows = nodes()
        rows[1]["duration_s"] = 0
        found = codes(report_of(bundle(nodes=rows)))
        self.assertIn("lensblock-invalid-duration",
                      found)
        self.assertIn("lensblock-timeline-gap", found)

    def test_out_of_frame_and_occluded(self):
        objs = objects()
        objs[0]["position"] = [0, 20, 0]
        self.assertIn(
            "lensblock-out-of-frame",
            codes(report_of(bundle(objects=objs))))
        objs = objects()
        objs[2]["position"] = [-3, 1.5, 4]
        objs[2]["size"] = 1.0
        self.assertIn(
            "lensblock-occluded",
            codes(report_of(bundle(objects=objs))))

    def test_tight_and_small_warnings(self):
        objs = objects()
        objs[0]["position"] = [0, 4, 0]
        self.assertIn(
            "lensblock-tight-framing",
            codes(report_of(bundle(objects=objs))))
        objs = objects()
        objs[0]["size"] = 0.05
        self.assertIn(
            "lensblock-small-subject",
            codes(report_of(bundle(objects=objs))))

    def test_unused_and_duplicate_label(self):
        cams = cameras() + [
            {"id": "camC", "label": "spare",
             "keys": [{"t": 0, "position": [0, 0, 9],
                       "look_at": [0, 1, 0],
                       "fov": 40}]}]
        self.assertIn(
            "lensblock-unused",
            codes(report_of(bundle(cameras=cams))))
        objs = objects()
        objs[1]["label"] = "hero actor"
        self.assertIn(
            "lensblock-duplicate-label",
            codes(report_of(bundle(objects=objs))))

    def test_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 3,
                 "text": "one two three four five six "
                         "seven eight nine ten eleven "
                         "twelve thirteen"}]
        self.assertIn(
            "lensblock-fast-caption",
            codes(report_of(bundle(captions=caps))))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(
            data["rendered"])
        data["rendered"]["title"] = "tampered"
        self.assertIn(
            "lensblock-rendered-mismatch",
            codes(report_of(data)))
        data = bundle()
        del data["rendered"]
        self.assertFalse(
            report_of(data)["lensblock_ready"])

    def test_status_and_invalid_input(self):
        self.assertIn(
            "lensblock-output-failed",
            codes(report_of(bundle(status="failed"))))
        self.assertIn(
            "lensblock-status-unknown",
            codes(report_of(bundle(status="done"))))
        data = bundle()
        data["duration_s"] = -1
        data["rendered"] = {"stale": True}
        self.assertIn("lensblock-invalid-input",
                      codes(report_of(data)))

    def test_waiver(self):
        data = bundle(
            objects=[dict(o, label="")
                     for o in objects()],
            accepted=[{"code": "lensblock-unlabelled",
                       "reason": "ids are labels"}])
        report = report_of(data)
        self.assertEqual(report["waived"],
                         ["lensblock-unlabelled"])
        bad = bundle(accepted=[
            {"code": "lensblock-nope", "reason": "x"}])
        self.assertIn("lensblock-accept-unknown-code",
                      codes(report_of(bad)))

    def test_coverage_seven(self):
        cov = lensblock.lensblock_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "scene", "cameras", "graph",
             "framing", "captioned", "rendered"])

    def test_text_and_check(self):
        plan = lensblock.lensblock_plan(bundle())
        self.assertIn("SHIPS",
                      lensblock.lensblock_text(plan))
        self.assertTrue(
            lensblock.lensblock_check(plan)["ok"])


class LensblockHandlerTests(unittest.TestCase):
    def test_handler_measure_and_declared(self):
        out = lensblock.HANDLERS["film.lensblock"](
            {"board": {"name": "lens-demo"},
             "licence": "contract-only",
             "title": "lens-demo",
             "objects": objects(),
             "cameras": cameras(), "nodes": nodes(),
             "edges": edges(), "duration_s": 6.0,
             "captions": captions()})
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rendered"]["sha256"],
                         COMPILE_SHA)
        out = lensblock.HANDLERS["film.lensblock"](
            bundle())
        self.assertEqual(out["mode"], "declared")

    def test_handler_rejects(self):
        with self.assertRaises(ValueError):
            lensblock.HANDLERS["film.lensblock"]("x")
        with self.assertRaises(ValueError):
            lensblock.HANDLERS["film.lensblock"](
                {"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/lensblock_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 258)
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
            report_sha(demo["lensblock_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["lensblock_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["lensblock_failure"]),
            BAD_SHA)


class LensblockRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.lensblock",
                      lensblock.HANDLERS)
        self.assertIn("film.lensblock", lensblock.INFO)
        if "film.lensblock" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 352)
            plan = core.plan(
                "بريفيز رسم عقد كاميرا إطالة إطار "
                "lensblock previs frustum")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.lensblock", ids)


class LensblockExtraTests(unittest.TestCase):
    def test_cycle_order_empty(self):
        out = lensblock.lensblock_compile(
            "t", objects(), cameras(), nodes(),
            edges() + [{"from": "end", "to": "start"}],
            6.0, captions=captions())
        self.assertEqual(out["order"], [])
        self.assertEqual(len(out["stats"]["cycle"]), 7)
        self.assertEqual(out["stats"]["unused_cameras"],
                         ["camA", "camB"])

    def test_occlusion_stats(self):
        objs = objects()
        objs[2]["position"] = [-3, 1.5, 4]
        objs[2]["size"] = 1.0
        out = lensblock.lensblock_compile(
            "t", objs, cameras(), nodes(), edges(), 6.0,
            captions=captions())
        self.assertEqual(out["stats"]["occluded_shots"],
                         ["shot1"])
        self.assertEqual(
            out["framing"][0]["samples"][0]
            ["occluded_by"], ["lantern"])

    def test_camera_clamp_before_first_key(self):
        at = lensblock.lensblock_at(
            "lens-demo", objects(), cameras(), nodes(),
            edges(), 6.0, 3.0, captions=captions())
        self.assertEqual(at["node"], "shot2")
        self.assertEqual(
            at["camera_state"]["position"],
            [6.0, 2.0, 8.0])

    def test_unknown_kinds_and_refs_stats(self):
        objs = objects()
        objs[0]["kind"] = "vehicle"
        rows = nodes()
        rows[1]["camera"] = "nope"
        out = lensblock.lensblock_compile(
            "t", objs, cameras(), rows, edges(), 6.0,
            captions=captions())
        self.assertEqual(
            out["stats"]["unknown_object_kinds"],
            ["hero"])
        self.assertEqual(out["stats"]["unknown_refs"],
                         ["shot1:camera:nope"])

    def test_caption_coverage_partial(self):
        out = lensblock.lensblock_compile(
            "t", objects(), cameras(), nodes(), edges(),
            6.0, captions=captions()[:1])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_at_gap_returns_none(self):
        rows = nodes()
        rows[3]["duration_s"] = 1
        at = lensblock.lensblock_at(
            "t", objects(), cameras(), rows, edges(),
            6.0, 5.5, captions=captions())
        self.assertIsNone(at["node"])

    def test_bad_fov_boundary(self):
        cams = cameras()
        cams[0]["keys"][0]["fov"] = 170
        out = lensblock.lensblock_compile(
            "t", objects(), cams, nodes(), edges(), 6.0,
            captions=captions())
        self.assertEqual(out["stats"]["bad_cameras"],
                         [])


if __name__ == "__main__":
    unittest.main()
