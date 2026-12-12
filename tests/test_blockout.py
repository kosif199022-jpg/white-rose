"""اختبارات بوابة film.blockout (الحجب المسرحي،
run137).

قطع وممثلون وعلامات وضربات وكاميرات وتعليقات
إثبات القلم الحي نفسها (block-demo: قطعتان،
ممثلان، 6 علامات، 3 ضربات، 3 كاميرات، 6 ثوانٍ،
محور hero>partner جانب right)؛ حقائق الإثبات معاد
إنتاجها: عمق beat1 هو hero>partner>table>door
وbeat3 هو partner>hero>door>table، تعليقات
100%، at(1.0) ضربة beat1 تقدم 0.5 وhero عند
[-1.05, 0, 0.1]. التجميع be742d26… والجيدة
b6e63403… والسيئة 43416dc5… (رخصة Apache-2.0
وتعليقات فارغة، خطآن) والتحذيرية 35a9d954…
(قطع بلا عناوين) وat 39b9828c… وSVG d1b776a0…
والفصول 61e8e75c… والبيان 77f87a98… كلها مطابقة
للقلم. PNG الخام 616170eb… وورقة القلم المنشورة
مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import blockout, core

GOOD_SHA = ("b6e6340300f5df014f464d7a04e1ae31a3f80"
            "ebc0f4a307371847e31cd0f34ce")
BAD_SHA = ("43416dc5ef726ca3cc1ac81601931b75819265"
           "edf0b8b674af2ff5382d7cca58")
WARN_SHA = ("35a9d95432ec568ad9eefdbfde4b638aaebf2"
            "85f387b83e01e71e17ab54a3016")
COMPILE_SHA = ("be742d2632f83d280e3f446416e4b3ca84f"
               "667734e67be39da7d0a2c94c360ba")
AT_SHA = ("39b9828ca0119a90e0f39307adf5c5b578d2fc7"
          "ea673ab136cd850107a9ce926")
SVG_SHA = ("d1b776a07a715a97b15904d50df4bef84b75e6e"
           "63843086e311e1e610feb5e5a")
CHAPTERS_SHA = ("61e8e75c620a0abc9383eec8a8f6253f403"
                "498b90aa1a6c5b3c8e521c0fe6380")
MANIFEST_SHA = ("77f87a9865cc71c2b3f737ad0b39ec9d911"
                "45f0f243e0b0d09d7aa7df49a9093")
PNG_SHA = ("616170eb8b62657a83c48f43d936ff56556aa8a"
           "cf4675f6e542e1b71ed5fdafe")


def pieces():
    return [
        {"id": "table", "label": "table set",
         "kind": "set", "position": [0, 0.5, -1.5],
         "size": 1.6},
        {"id": "door", "label": "door piece",
         "kind": "door", "position": [3, 1, -2],
         "size": 1.2}]


def actors():
    return [
        {"id": "hero", "label": "hero actor",
         "height": 1.7, "radius": 0.35},
        {"id": "partner", "label": "partner actor",
         "height": 1.65, "radius": 0.35}]


def marks():
    return [
        {"id": "hero_start", "label": "hero start mark",
         "position": [-1.5, 0, 0]},
        {"id": "hero_mid", "label": "hero mid mark",
         "position": [-0.6, 0, 0.2]},
        {"id": "hero_end", "label": "hero end mark",
         "position": [-0.2, 0, 0.6]},
        {"id": "partner_start",
         "label": "partner start mark",
         "position": [1.5, 0, 0]},
        {"id": "partner_mid",
         "label": "partner mid mark",
         "position": [0.9, 0, 0.1]},
        {"id": "partner_end",
         "label": "partner end mark",
         "position": [0.7, 0, 0.7]}]


def cameras():
    return [
        {"id": "camA", "label": "wide camera",
         "position": [0, 1.6, 8], "look_at": [0, 1, 0],
         "fov": 50},
        {"id": "camB", "label": "hero camera",
         "position": [-3, 1.7, 6],
         "look_at": [-0.2, 1, 0.2], "fov": 50},
        {"id": "camC", "label": "partner camera",
         "position": [3, 1.8, 6],
         "look_at": [0.25, 1, 0.65], "fov": 50}]


def beats():
    return [
        {"id": "beat1", "label": "meet wide",
         "start_s": 0, "end_s": 2, "camera": "camA",
         "placements": {
             "hero": {"from": "hero_start",
                      "to": "hero_mid"},
             "partner": {"from": "partner_start",
                         "to": "partner_mid"}},
         "eyelines": {"hero": "partner",
                      "partner": "hero"}},
        {"id": "beat2", "label": "hero crosses",
         "start_s": 2, "end_s": 4, "camera": "camB",
         "placements": {
             "hero": {"from": "hero_mid",
                      "to": "hero_end"},
             "partner": {"from": "partner_mid",
                         "to": "partner_end"}},
         "eyelines": {"hero": "partner",
                      "partner": "hero"}},
        {"id": "beat3", "label": "partner answers",
         "start_s": 4, "end_s": 6, "camera": "camC",
         "placements": {
             "hero": {"from": "hero_end",
                      "to": "hero_mid"},
             "partner": {"from": "partner_end",
                         "to": "partner_mid"}},
         "eyelines": {"hero": "partner",
                      "partner": "hero"}}]


def captions():
    return [{"start_s": 0, "end_s": 3,
             "text": "hero crosses to partner"},
            {"start_s": 3, "end_s": 6,
             "text": "partner answers softly now"}]


def bundle(**over):
    data = {"board": {"name": "block-demo"},
            "licence": "contract-only",
            "title": "block-demo",
            "pieces": pieces(), "actors": actors(),
            "marks": marks(), "beats": beats(),
            "cameras": cameras(), "duration_s": 6.0,
            "captions": captions(),
            "axis": ["hero", "partner"],
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = blockout.blockout_compile(
            data["title"], data["pieces"],
            data["actors"], data["marks"],
            data["beats"], data["cameras"],
            data["duration_s"],
            captions=data["captions"],
            axis=data["axis"])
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
    return blockout.blockout_report(
        blockout.blockout_plan(data))


class BlockoutCompileTests(unittest.TestCase):
    def compile(self, **kw):
        return blockout.blockout_compile(
            "block-demo", pieces(), actors(), marks(),
            beats(), cameras(), 6.0,
            captions=captions(),
            axis=["hero", "partner"], **kw)

    def test_compile_sha_and_stats(self):
        out = self.compile()
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["pieces"], 2)
        self.assertEqual(st["actors"], 2)
        self.assertEqual(st["marks"], 6)
        self.assertEqual(st["beats"], 3)
        self.assertEqual(st["cameras"], 3)
        self.assertEqual(st["placements"], 6)
        self.assertEqual(st["axis_side"], "right")
        self.assertEqual(st["beat_coverage"], 1.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["total_move"],
                         {"hero": 2.053325,
                          "partner": 1.873187})

    def test_depth_and_axis_sides(self):
        out = self.compile()
        self.assertEqual(
            out["timeline"][0]["depth_order"],
            ["hero", "partner", "table", "door"])
        self.assertEqual(
            out["timeline"][2]["depth_order"],
            ["partner", "hero", "door", "table"])
        self.assertEqual(
            [r["side"] for r in out["axis_sides"]],
            ["right", "right", "right"])
        self.assertEqual(out["axis_sides"][0]["sine"],
                         -0.993965)
        self.assertEqual(
            out["depth"][0]["order"][0]["distance"],
            8.128499)

    def test_moves_and_eyelines(self):
        out = self.compile()
        move = out["timeline"][0]["moves"][0]
        self.assertEqual(move["actor"], "hero")
        self.assertEqual(move["distance"], 0.921954)
        self.assertEqual(move["speed_mps"], 0.460977)
        self.assertEqual(
            [(r["actor"], r["screen_direction"])
             for r in out["eyelines"][:2]],
            [("hero", "right"), ("partner", "left")])
        samples = out["timeline"][0]["samples"]
        self.assertEqual(len(samples), 6)
        self.assertTrue(all(s["in_frustum"]
                            for s in samples))

    def test_at_one_second(self):
        at = blockout.blockout_at(
            "block-demo", pieces(), actors(), marks(),
            beats(), cameras(), 6.0, 1.0,
            captions=captions(),
            axis=["hero", "partner"])
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["beat"], "beat1")
        self.assertEqual(at["camera"], "camA")
        self.assertEqual(at["progress"], 0.5)
        self.assertEqual(at["positions"]["hero"],
                         [-1.05, 0.0, 0.1])
        self.assertEqual(at["positions"]["partner"],
                         [1.2, 0.0, 0.05])

    def test_at_end_and_gap(self):
        at = blockout.blockout_at(
            "block-demo", pieces(), actors(), marks(),
            beats(), cameras(), 6.0, 6.0,
            captions=captions(),
            axis=["hero", "partner"])
        self.assertEqual(at["beat"], "beat3")
        self.assertEqual(at["progress"], 1.0)
        rows = beats()
        rows[2]["start_s"] = 5
        at = blockout.blockout_at(
            "t", pieces(), actors(), marks(), rows,
            cameras(), 6.0, 4.5, captions=captions(),
            axis=["hero", "partner"])
        self.assertIsNone(at["beat"])
        self.assertEqual(at["positions"], {})

    def test_at_out_of_range(self):
        with self.assertRaises(ValueError):
            blockout.blockout_at(
                "block-demo", pieces(), actors(),
                marks(), beats(), cameras(), 6.0, 6.5,
                captions=captions(),
                axis=["hero", "partner"])

    def test_defaults_and_forms(self):
        rows = pieces()
        rows[0]["size"] = [3.2, 1, 1]
        rows[0]["position"] = {"x": 0, "y": 0.5,
                               "z": -1.5}
        del rows[1]["size"]
        rows[1]["kind"] = ""
        out = blockout.blockout_compile(
            "t", rows, actors(), marks(), beats(),
            cameras(), 6.0, captions=captions(),
            axis={"a": "hero", "b": "partner"})
        self.assertEqual(out["pieces"][0]["radius"], 1.6)
        self.assertEqual(out["pieces"][1]["radius"], 0.5)
        self.assertEqual(out["pieces"][1]["kind"], "set")
        self.assertEqual(out["axis"],
                         ["hero", "partner"])
        bare = [{"id": "hero", "label": "h"},
                {"id": "partner", "label": "p"}]
        out = blockout.blockout_compile(
            "t", pieces(), bare, marks(), beats(),
            cameras(), 6.0, captions=captions(),
            axis=["hero", "partner"])
        self.assertEqual(out["actors"][0]["height"], 1.7)
        self.assertEqual(out["actors"][0]["radius"],
                         0.35)

    def test_placement_string_form(self):
        rows = beats()
        rows[0]["placements"] = {"hero": "hero_start",
                                 "partner":
                                 "partner_start"}
        out = blockout.blockout_compile(
            "t", pieces(), actors(), marks(), rows,
            cameras(), 6.0, captions=captions(),
            axis=["hero", "partner"])
        self.assertEqual(
            out["beats"][0]["placements"]["hero"],
            {"from": "hero_start", "to": "hero_start"})

    def test_structural_refusals(self):
        for args in [
                ("", pieces(), actors(), marks(),
                 beats(), cameras(), 6.0),
                ("t", pieces(), actors(), marks(),
                 beats(), cameras(), 0),
                ("t", [{"label": "x"}], actors(),
                 marks(), beats(), cameras(), 6.0),
                ("t", pieces(), [{"label": "x"}],
                 marks(), beats(), cameras(), 6.0),
                ("t", pieces(), actors(),
                 [{"label": "x"}], beats(),
                 cameras(), 6.0),
                ("t", pieces(), actors(), marks(),
                 [{"label": "x"}], cameras(), 6.0),
                ("t", pieces(), actors(), marks(),
                 beats(), [{"label": "x"}], 6.0),
                ("t", [{"id": "a", "position": [0, 0]}],
                 actors(), marks(), beats(),
                 cameras(), 6.0)]:
            with self.assertRaises(ValueError):
                blockout.blockout_compile(
                    *args, captions=captions(),
                    axis=["hero", "partner"])
        with self.assertRaises(ValueError):
            blockout.blockout_compile(
                "t", pieces(), actors(), marks(),
                beats(), cameras(), 6.0,
                captions=captions(), axis="hero")

    def test_render_text_hashes(self):
        args = ("block-demo", pieces(), actors(),
                marks(), beats(), cameras(), 6.0)
        kw = {"captions": captions(),
              "axis": ["hero", "partner"]}
        self.assertEqual(text_sha(
            blockout.blockout_svg_text(*args, **kw)),
            SVG_SHA)
        self.assertEqual(text_sha(
            blockout.blockout_chapters_text(
                *args, **kw)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            blockout.blockout_manifest_text(
                *args, **kw)), MANIFEST_SHA)

    def test_png_bytes(self):
        png = blockout.blockout_png_bytes(
            "block-demo", pieces(), actors(), marks(),
            beats(), cameras(), 6.0,
            captions=captions(),
            axis=["hero", "partner"])
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class BlockoutGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["blockout_ready"])
        self.assertEqual(report["facts"]["axis_side"],
                         "right")

    def test_bad_report(self):
        report = report_of(bundle(licence="Apache-2.0",
                                  captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(
            codes(report),
            ["blockout-licence",
             "blockout-caption-coverage"])

    def test_warn_report(self):
        report = report_of(bundle(
            pieces=[dict(p, label="")
                    for p in pieces()]))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(codes(report),
                         ["blockout-unlabelled"])

    def test_board_and_empty_stage(self):
        self.assertIn(
            "blockout-board-undeclared",
            codes(report_of(bundle(board={}))))
        self.assertIn(
            "blockout-empty-stage",
            codes(report_of(bundle(
                pieces=[], actors=[], marks=[],
                beats=[], cameras=[]))))

    def test_duplicate_id(self):
        dup = marks() + [dict(marks()[0])]
        self.assertIn(
            "blockout-duplicate-id",
            codes(report_of(bundle(marks=dup))))

    def test_bad_stage_item(self):
        rows = pieces()
        rows[0]["kind"] = "light"
        rows[0]["size"] = 0
        self.assertIn(
            "blockout-bad-stage-item",
            codes(report_of(bundle(pieces=rows))))
        rows = actors()
        rows[0]["height"] = 0
        self.assertIn(
            "blockout-bad-stage-item",
            codes(report_of(bundle(actors=rows))))

    def test_bad_camera(self):
        for mutate in (
                lambda c: c[0].update(fov=5),
                lambda c: c[0].update(fov=179),
                lambda c: c[0].update(
                    look_at=[0, 1.6, 8])):
            cams = cameras()
            mutate(cams)
            self.assertIn(
                "blockout-bad-camera",
                codes(report_of(bundle(cameras=cams))))

    def test_unknown_ref_and_axis(self):
        rows = beats()
        rows[0]["camera"] = "nope"
        rows[0]["placements"]["ghost"] = "nowhere"
        self.assertIn(
            "blockout-unknown-ref",
            codes(report_of(bundle(beats=rows))))
        self.assertIn(
            "blockout-unknown-ref",
            codes(report_of(
                bundle(axis=["hero", "ghost"]))))

    def test_invalid_and_overlapping_beat(self):
        rows = beats()
        rows[1]["start_s"] = 1.0
        self.assertIn(
            "blockout-invalid-beat",
            codes(report_of(bundle(beats=rows))))
        rows = beats()
        rows[0]["placements"] = {}
        self.assertIn(
            "blockout-invalid-beat",
            codes(report_of(bundle(beats=rows))))

    def test_collision(self):
        rows = marks()
        rows[3]["position"] = [-1.5, 0, 0]
        self.assertIn(
            "blockout-collision",
            codes(report_of(bundle(marks=rows))))

    def test_axis_crossed_and_near(self):
        cams = cameras()
        cams[2]["position"] = [3, 1.8, -6]
        self.assertIn(
            "blockout-axis-crossed",
            codes(report_of(bundle(cameras=cams))))
        cams = cameras()
        cams[0]["position"] = [0, 1.6, 0.1]
        self.assertIn(
            "blockout-axis-near",
            codes(report_of(bundle(cameras=cams))))

    def test_eyeline_mismatch_centre_flip(self):
        rows = beats()
        for row in rows:
            row["eyelines"] = {"hero": "table",
                               "partner": "hero"}
        found = codes(report_of(bundle(beats=rows)))
        self.assertIn("blockout-eyeline-mismatch",
                      found)
        self.assertIn("blockout-screen-flip", found)
        rows = beats()
        rows[0]["eyelines"] = {"hero": "partner",
                               "partner": "partner"}
        self.assertIn(
            "blockout-eyeline-centre",
            codes(report_of(bundle(beats=rows))))

    def test_occluded_and_overlap(self):
        rows = pieces()
        rows[0]["position"] = [-1.0, 0.85, 4]
        rows[0]["size"] = 3.0
        self.assertIn(
            "blockout-occluded",
            codes(report_of(bundle(pieces=rows))))
        rows = pieces()
        rows[0]["position"] = [-1.1, 0, 4]
        rows[0]["size"] = 0.8
        found = codes(report_of(bundle(pieces=rows)))
        self.assertIn("blockout-overlap", found)
        self.assertNotIn("blockout-occluded", found)

    def test_out_of_frame_tight_small(self):
        cams = cameras()
        for cam in cams:
            cam["fov"] = 10
        found = codes(report_of(bundle(cameras=cams)))
        self.assertIn("blockout-out-of-frame", found)
        self.assertIn("blockout-tight-framing", found)
        cams = cameras()
        for cam in cams:
            cam["position"] = [cam["position"][0],
                               cam["position"][1], 80]
        self.assertIn(
            "blockout-small-actor",
            codes(report_of(bundle(cameras=cams))))

    def test_timeline_outside_and_gap(self):
        rows = beats()
        rows[2]["end_s"] = 7
        self.assertIn(
            "blockout-timeline-outside",
            codes(report_of(bundle(beats=rows))))
        rows = beats()
        rows[2]["end_s"] = 5
        self.assertIn(
            "blockout-beat-gap",
            codes(report_of(bundle(beats=rows))))

    def test_fast_static_unused(self):
        rows = beats()
        rows[0]["end_s"] = 0.2
        rows[1]["start_s"] = 0.2
        self.assertIn(
            "blockout-fast-move",
            codes(report_of(bundle(beats=rows))))
        rows = beats()
        for row in rows:
            row["placements"] = {
                "hero": {"from": "hero_start",
                         "to": "hero_start"},
                "partner": {"from": "partner_start",
                            "to": "partner_start"}}
        found = codes(report_of(bundle(beats=rows)))
        self.assertIn("blockout-static-actor", found)
        self.assertIn("blockout-unused", found)

    def test_duplicate_label_and_fast_caption(self):
        rows = actors()
        rows[1]["label"] = "hero actor"
        self.assertIn(
            "blockout-duplicate-label",
            codes(report_of(bundle(actors=rows))))
        caps = [{"start_s": 0, "end_s": 3,
                 "text": "one two three four five six "
                         "seven eight nine ten eleven "
                         "twelve thirteen"}]
        self.assertIn(
            "blockout-fast-caption",
            codes(report_of(bundle(captions=caps))))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(
            data["rendered"])
        data["rendered"]["title"] = "tampered"
        self.assertIn(
            "blockout-rendered-mismatch",
            codes(report_of(data)))
        data = bundle()
        del data["rendered"]
        self.assertFalse(
            report_of(data)["blockout_ready"])

    def test_status_and_invalid_input(self):
        self.assertIn(
            "blockout-output-failed",
            codes(report_of(bundle(status="failed"))))
        self.assertIn(
            "blockout-status-unknown",
            codes(report_of(bundle(status="done"))))
        data = bundle()
        data["duration_s"] = -1
        data["rendered"] = {"stale": True}
        self.assertIn("blockout-invalid-input",
                      codes(report_of(data)))

    def test_waiver(self):
        data = bundle(
            pieces=[dict(p, label="")
                    for p in pieces()],
            accepted=[{"code": "blockout-unlabelled",
                       "reason": "ids are labels"}])
        report = report_of(data)
        self.assertEqual(report["waived"],
                         ["blockout-unlabelled"])
        bad = bundle(accepted=[
            {"code": "blockout-nope", "reason": "x"}])
        self.assertIn("blockout-accept-unknown-code",
                      codes(report_of(bad)))

    def test_coverage_seven(self):
        cov = blockout.blockout_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "stage", "blocking",
             "cameras", "continuity", "depth",
             "captioned"])

    def test_text_and_check(self):
        plan = blockout.blockout_plan(bundle())
        self.assertIn("SHIPS",
                      blockout.blockout_text(plan))
        self.assertTrue(
            blockout.blockout_check(plan)["ok"])


class BlockoutHandlerTests(unittest.TestCase):
    def test_handler_measure_and_declared(self):
        out = blockout.HANDLERS["film.blockout"](
            {"board": {"name": "block-demo"},
             "licence": "contract-only",
             "title": "block-demo",
             "pieces": pieces(), "actors": actors(),
             "marks": marks(), "beats": beats(),
             "cameras": cameras(), "duration_s": 6.0,
             "captions": captions(),
             "axis": ["hero", "partner"]})
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rendered"]["sha256"],
                         COMPILE_SHA)
        out = blockout.HANDLERS["film.blockout"](
            bundle())
        self.assertEqual(out["mode"], "declared")

    def test_handler_rejects(self):
        with self.assertRaises(ValueError):
            blockout.HANDLERS["film.blockout"]("x")
        with self.assertRaises(ValueError):
            blockout.HANDLERS["film.blockout"](
                {"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/blockout_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 259)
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
            report_sha(demo["blockout_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["blockout_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["blockout_failure"]),
            BAD_SHA)


class BlockoutRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.blockout",
                      blockout.HANDLERS)
        self.assertIn("film.blockout", blockout.INFO)
        if "film.blockout" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 347)
            plan = core.plan(
                "حجب مسرحي محور حركة خط نظر عمق "
                "علامات ضربات blockout blocking axis "
                "eyeline depth")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.blockout", ids)


class BlockoutExtraTests(unittest.TestCase):
    def test_beat_sorting(self):
        rows = list(reversed(beats()))
        out = blockout.blockout_compile(
            "t", pieces(), actors(), marks(), rows,
            cameras(), 6.0, captions=captions(),
            axis=["hero", "partner"])
        self.assertEqual(
            [b["id"] for b in out["beats"]],
            ["beat1", "beat2", "beat3"])
        self.assertEqual(
            [e["beat"] for e in out["timeline"]],
            ["beat1", "beat2", "beat3"])

    def test_no_axis_no_sides(self):
        out = blockout.blockout_compile(
            "t", pieces(), actors(), marks(), beats(),
            cameras(), 6.0, captions=captions())
        self.assertEqual(out["axis"], [])
        self.assertEqual(out["axis_sides"], [])
        self.assertIsNone(out["stats"]["axis_side"])

    def test_unknown_refs_stats(self):
        rows = beats()
        rows[0]["camera"] = "nope"
        out = blockout.blockout_compile(
            "t", pieces(), actors(), marks(), rows,
            cameras(), 6.0, captions=captions(),
            axis=["hero", "partner"])
        self.assertEqual(out["stats"]["unknown_refs"],
                         ["beat1:camera:nope"])
        self.assertEqual(
            out["timeline"][0]["depth_order"], [])

    def test_caption_coverage_partial(self):
        out = blockout.blockout_compile(
            "t", pieces(), actors(), marks(), beats(),
            cameras(), 6.0, captions=captions()[:1],
            axis=["hero", "partner"])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_fov_boundaries(self):
        for fov, bad in ((10, []), (170, []),
                         (9.9, ["camA"])):
            cams = cameras()
            cams[0]["fov"] = fov
            out = blockout.blockout_compile(
                "t", pieces(), actors(), marks(),
                beats(), cams, 6.0,
                captions=captions(),
                axis=["hero", "partner"])
            self.assertEqual(
                out["stats"]["bad_cameras"], bad)

    def test_unplaced_and_unused_stats(self):
        rows = actors() + [{"id": "extra",
                            "label": "extra actor"}]
        out = blockout.blockout_compile(
            "t", pieces(), rows, marks(), beats(),
            cameras(), 6.0, captions=captions(),
            axis=["hero", "partner"])
        self.assertEqual(
            out["stats"]["unplaced_actors"], ["extra"])
        self.assertEqual(out["stats"]["unused_marks"],
                         [])
        self.assertEqual(
            out["stats"]["unused_cameras"], [])


if __name__ == "__main__":
    unittest.main()
