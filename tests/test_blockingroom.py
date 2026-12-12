"""اختبارات بوابة film.blockingroom (غرفة الحجب
والبريفيز، run140).

ممثلون وكاميرات ولقطات وتعليقات إثبات القلم الحي
نفسها (room-demo: ممثلان، كاميرتان 24/50mm،
لقطتان، 6 ثوانٍ عند 24fps)؛ حقائق الإثبات معاد
إنتاجها: 5 إطارات مفتاحية، 144 إطارًا مرجعيًا،
أدنى مسافة 1.118034، تعليقات 100%، at(4.0) لقطة
s2 إطار 96 وhero عند [-0.5, 0, 0]. التجميع
3c5f3ed4… والجيدة 10857c52… والسيئة 3a81dedf…
(رخصة MIT وتعليقات فارغة، خطآن) والتحذيرية
60ae715e… (ممثلون بلا عناوين) وat b0821f19…
وSVG 32e97995… والفصول c15288e8… والبيان
a282a4cd… وقائمة JSON 5193ed3c… وCSV
3cb9148e… كلها مطابقة للقلم. PNG الخام
c451e9ef… وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import blockingroom, core

GOOD_SHA = ("10857c5223535049d2549262d903fa5f85a07"
            "d7e2efdc24630c60666bb40d008")
BAD_SHA = ("3a81dedff2b951bdba11c41d17164502c4a6bd"
           "f571d3bd277556529ec394669b")
WARN_SHA = ("60ae715ea203b582cc9c5ac7d8e22d22e1173"
            "c7edd79ea74822acb074e4a1254")
COMPILE_SHA = ("3c5f3ed48269c21692a890750e4ef9fd845"
               "f1e3301cb62f52b0e476dedbdd635")
AT_SHA = ("b0821f19b1a637287440c9ed009d43a521afb81"
          "35ea236478dc5655000dcd3b4")
SVG_SHA = ("32e979956ca47646bf0ff5e7fb46030ec2db77e"
           "c866bc537bd96f0b36731e2a0")
CHAPTERS_SHA = ("c15288e885b37604f85bc33967b23056e76"
                "9bbd4bc5b72c3b456466e82c83f90")
MANIFEST_SHA = ("a282a4cd913aab60a8859dd2b5601d3f419"
                "d453a27aacac5d87fbb375be63f58")
SHOTLIST_JSON_SHA = ("5193ed3c4866ff2543f8294c0fc7587"
                     "ae30fadbfdcf1844ae321f9da469b5311")
SHOTLIST_CSV_SHA = ("3cb9148eddf67585138d7c85b7d5e7b08"
                    "fe179a9032f3908c45ad3b840147ff9")
PNG_SHA = ("c451e9ef218093a88f60ea3ff4193db823beceb"
           "201bb1dfe845be33d0293922f")


def actors():
    return [
        {"id": "hero", "label": "hero actor",
         "height": 1.7, "radius": 0.35, "keyframes": [
             {"t": 0, "position": [-1.5, 0, 0]},
             {"t": 3, "position": [-0.75, 0, 0]},
             {"t": 6, "position": [0, 0, 0]}]},
        {"id": "partner", "label": "partner actor",
         "height": 1.65, "radius": 0.35, "keyframes": [
             {"t": 0, "position": [1.5, 0, -0.5]},
             {"t": 6, "position": [1.0, 0, -0.5]}]}]


def cameras():
    return [
        {"id": "wide", "label": "wide camera",
         "position": [0, 1.6, 8], "look_at": [0, 0.9, 0],
         "focal_mm": 24},
        {"id": "close", "label": "close camera",
         "position": [1.8, 1.6, 4.5],
         "look_at": [-0.4, 0.9, 0], "focal_mm": 50}]


def shots():
    return [
        {"id": "s1", "label": "wide two shot",
         "camera": "wide",
         "subjects": ["hero", "partner"],
         "duration_s": 3},
        {"id": "s2", "label": "hero close shot",
         "camera": "close", "subjects": ["hero"],
         "duration_s": 3}]


def captions():
    return [{"start_s": 0, "end_s": 3,
             "text": "they meet in room"},
            {"start_s": 3, "end_s": 6,
             "text": "hero steps closer now"}]


def bundle(**over):
    data = {"board": {"name": "room-demo"},
            "licence": "contract-only",
            "title": "room-demo",
            "actors": actors(), "cameras": cameras(),
            "shots": shots(), "duration_s": 6.0,
            "fps": 24, "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            blockingroom.blockingroom_compile(
                data["title"], data["actors"],
                data["cameras"], data["shots"],
                data["duration_s"], fps=data["fps"],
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
    return blockingroom.blockingroom_report(
        blockingroom.blockingroom_plan(data))


class BlockingroomCompileTests(unittest.TestCase):
    def compile(self, **kw):
        return blockingroom.blockingroom_compile(
            "room-demo", actors(), cameras(), shots(),
            6.0, fps=24, captions=captions(), **kw)

    def test_compile_sha_and_stats(self):
        out = self.compile()
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["actors"], 2)
        self.assertEqual(st["cameras"], 2)
        self.assertEqual(st["shots"], 2)
        self.assertEqual(st["keyframes"], 5)
        self.assertEqual(st["total_frames"], 144)
        self.assertEqual(st["shot_frames"], 144)
        self.assertEqual(st["sampled_frames"], 145)
        self.assertEqual(st["queue_s"], 6.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(out["sensor_mm"], [36.0, 24.0])

    def test_focal_fov_and_paths(self):
        out = self.compile()
        wide, close = out["cameras"]
        self.assertEqual(wide["hfov_deg"], 73.739795)
        self.assertEqual(wide["vfov_deg"], 53.130102)
        self.assertEqual(close["hfov_deg"], 39.597753)
        self.assertEqual(close["vfov_deg"], 26.991467)
        hero = out["actors"][0]
        self.assertEqual(hero["path_length"], 1.5)
        self.assertEqual(hero["max_speed"], 0.25)
        self.assertEqual(hero["mean_speed"], 0.25)
        self.assertEqual(out["stats"]["min_distance"],
                         1.118034)
        self.assertFalse(out["pairs"][0]["collision"])

    def test_framing_samples(self):
        out = self.compile()
        framing = out["shots"][0]["framing"]
        self.assertEqual([f["actor"] for f in framing],
                         ["hero", "partner"])
        for entry in framing:
            self.assertTrue(entry["in_frame"])
            self.assertEqual(len(entry["samples"]), 3)
        self.assertEqual(out["shots"][1]["start_frame"],
                         72)
        self.assertEqual(out["shots"][1]["frames"], 72)

    def test_at_lookup(self):
        hit = blockingroom.blockingroom_at(
            "room-demo", actors(), cameras(), shots(),
            6.0, 4.0, fps=24, captions=captions())
        self.assertEqual(hit["shot"], "s2")
        self.assertEqual(hit["camera"], "close")
        self.assertEqual(hit["focal_mm"], 50.0)
        self.assertEqual(hit["frame"], 96)
        self.assertEqual(hit["progress"], 0.333333)
        self.assertEqual(hit["positions"]["hero"],
                         [-0.5, 0.0, 0.0])
        digest = hashlib.sha256(json.dumps(
            hit, sort_keys=True,
            ensure_ascii=False).encode()).hexdigest()
        self.assertEqual(digest, AT_SHA)

    def test_at_end_and_range(self):
        last = blockingroom.blockingroom_at(
            "room-demo", actors(), cameras(), shots(),
            6.0, 6.0, fps=24, captions=captions())
        self.assertEqual(last["shot"], "s2")
        for bad_t in (-1, 6.5):
            with self.assertRaises(ValueError):
                blockingroom.blockingroom_at(
                    "room-demo", actors(), cameras(),
                    shots(), 6.0, bad_t, fps=24,
                    captions=captions())

    def test_at_queue_gap(self):
        rows = shots()
        rows[1]["duration_s"] = 2
        with self.assertRaises(ValueError):
            blockingroom.blockingroom_at(
                "room-demo", actors(), cameras(), rows,
                6.0, 5.5, fps=24, captions=captions())

    def test_defaults_and_forms(self):
        rows = actors()
        del rows[0]["height"]
        del rows[0]["radius"]
        rows[0]["keyframes"][0] = {
            "time_s": 0,
            "position": {"x": -1.5, "y": 0, "z": 0}}
        cams = cameras()
        cams[0]["focal_length_mm"] = cams[0].pop(
            "focal_mm")
        out = blockingroom.blockingroom_compile(
            "t", rows, cams, shots(), 6.0,
            captions=captions())
        self.assertEqual(out["actors"][0]["height"], 1.7)
        self.assertEqual(out["actors"][0]["radius"], 0.35)
        self.assertEqual(out["cameras"][0]["focal_mm"],
                         24.0)
        self.assertEqual(out["fps"], 24)

    def test_keyframe_sorting(self):
        rows = actors()
        rows[0]["keyframes"] = list(
            reversed(rows[0]["keyframes"]))
        out = blockingroom.blockingroom_compile(
            "t", rows, cameras(), shots(), 6.0,
            captions=captions())
        self.assertEqual(
            [k["t"] for k in
             out["actors"][0]["keyframes"]],
            [0.0, 3.0, 6.0])

    def test_structural_refusals(self):
        base = ("room-demo", actors(), cameras(),
                shots(), 6.0)
        for bad in (("",) + base[1:],
                    base[:4] + (0,),
                    base[:4] + ("6",)):
            with self.assertRaises(ValueError):
                blockingroom.blockingroom_compile(
                    *bad, captions=captions())
        for bad_fps in (0, 121, 23.5, "24", True):
            with self.assertRaises(ValueError):
                blockingroom.blockingroom_compile(
                    *base, fps=bad_fps,
                    captions=captions())
        with self.assertRaises(ValueError):
            blockingroom.blockingroom_compile(
                "t", "actors", cameras(), shots(), 6.0)
        with self.assertRaises(ValueError):
            blockingroom.blockingroom_compile(
                "t", [{"id": "x", "keyframes": "no"}],
                cameras(), shots(), 6.0)
        with self.assertRaises(ValueError):
            blockingroom.blockingroom_compile(
                "t", actors(),
                [dict(cameras()[0], position=[0, 0])],
                shots(), 6.0)
        with self.assertRaises(ValueError):
            blockingroom.blockingroom_compile(
                "t", actors(), cameras(), shots(), 6.0,
                captions=[{"start_s": 3, "end_s": 3,
                           "text": "x"}])

    def test_render_text_hashes(self):
        args = ("room-demo", actors(), cameras(),
                shots(), 6.0)
        kw = dict(fps=24, captions=captions())
        self.assertEqual(text_sha(
            blockingroom.blockingroom_svg_text(
                *args, **kw)), SVG_SHA)
        self.assertEqual(text_sha(
            blockingroom.blockingroom_chapters_text(
                *args, **kw)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            blockingroom.blockingroom_manifest_text(
                *args, **kw)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            blockingroom.blockingroom_shotlist_json_text(
                *args, **kw)), SHOTLIST_JSON_SHA)
        self.assertEqual(text_sha(
            blockingroom.blockingroom_shotlist_csv_text(
                *args, **kw)), SHOTLIST_CSV_SHA)

    def test_shotlist_contents(self):
        args = ("room-demo", actors(), cameras(),
                shots(), 6.0)
        kw = dict(fps=24, captions=captions())
        payload = json.loads(
            blockingroom.blockingroom_shotlist_json_text(
                *args, **kw))
        self.assertEqual(payload["total_frames"], 144)
        self.assertEqual(payload["sha256"], COMPILE_SHA)
        self.assertEqual(payload["shots"][1]
                         ["start_frame"], 72)
        csv_text = \
            blockingroom.blockingroom_shotlist_csv_text(
                *args, **kw)
        self.assertTrue(
            csv_text.splitlines()[0].startswith("shot,"))
        self.assertIn("s2,hero close shot,close,50.0,hero",
                      csv_text)

    def test_png_bytes(self):
        png = blockingroom.blockingroom_png_bytes(
            "room-demo", actors(), cameras(), shots(),
            6.0, fps=24, captions=captions())
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class BlockingroomGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertIn("SHIPS", report["text"])
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], 2)
        self.assertIn("blockingroom-licence",
                      codes(report))
        self.assertIn("blockingroom-caption-coverage",
                      codes(report))
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        rows = actors()
        for row in rows:
            row["label"] = ""
        report = report_of(bundle(actors=rows))
        self.assertTrue(report["ok"])
        self.assertEqual(codes(report),
                         ["blockingroom-unlabelled"])
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_board_and_empty_room(self):
        report = report_of(bundle(
            board={}, actors=[], cameras=[], shots=[]))
        self.assertIn("blockingroom-board-undeclared",
                      codes(report))
        self.assertIn("blockingroom-empty-room",
                      codes(report))

    def test_duplicate_id(self):
        rows = actors()
        rows[1] = dict(rows[1], id="hero")
        report = report_of(bundle(actors=rows,
                                  captions=[]))
        self.assertIn("blockingroom-duplicate-id",
                      codes(report))
        self.assertIn("blockingroom-caption-coverage",
                      codes(report))

    def test_bad_keyframe_and_focal(self):
        cams = cameras()
        cams[0] = dict(cams[0], focal_mm=4)
        rows = actors()
        rows[0]["keyframes"] = [
            {"t": 3, "position": [0, 0, 0]},
            {"t": 3, "position": [1, 0, 0]}]
        report = report_of(bundle(cameras=cams,
                                  actors=rows))
        self.assertIn("blockingroom-bad-focal",
                      codes(report))
        self.assertIn("blockingroom-bad-keyframe",
                      codes(report))

    def test_unknown_refs(self):
        rows = shots()
        rows[0] = dict(rows[0], camera="crane",
                       subjects=["hero", "ghost"])
        report = report_of(bundle(shots=rows))
        self.assertIn("blockingroom-unknown-camera",
                      codes(report))
        self.assertIn("blockingroom-unknown-actor",
                      codes(report))

    def test_collision(self):
        rows = actors()
        rows[1]["keyframes"] = [
            {"t": 0, "position": [-1.5, 0, 0]},
            {"t": 6, "position": [0, 0, 0]}]
        report = report_of(bundle(actors=rows))
        self.assertIn("blockingroom-collision",
                      codes(report))

    def test_out_of_frame(self):
        cams = cameras()
        cams[1] = dict(cams[1], look_at=[8, 0.9, 0])
        report = report_of(bundle(cameras=cams))
        self.assertIn("blockingroom-out-of-frame",
                      codes(report))

    def test_queue_gap_and_overlap(self):
        rows = shots()
        rows[1] = dict(rows[1], start_s=3.5)
        self.assertIn("blockingroom-shot-queue",
                      codes(report_of(bundle(shots=rows))))
        rows = shots()
        rows[1] = dict(rows[1], duration_s=2)
        self.assertIn("blockingroom-shot-queue",
                      codes(report_of(bundle(shots=rows))))
        rows = shots()
        rows[1] = dict(rows[1], subjects=[])
        self.assertIn("blockingroom-shot-queue",
                      codes(report_of(bundle(shots=rows))))

    def test_timeline_outside(self):
        rows = actors()
        rows[0]["keyframes"].append(
            {"t": 7, "position": [0.5, 0, 0]})
        report = report_of(bundle(actors=rows))
        self.assertIn("blockingroom-timeline-outside",
                      codes(report))

    def test_fast_and_unused_warn(self):
        rows = actors() + [
            {"id": "extra", "label": "extra actor",
             "height": 1.7, "radius": 0.35, "keyframes": [
                 {"t": 0, "position": [-6, 0, -4]},
                 {"t": 1, "position": [-1, 0, -4]}]}]
        report = report_of(bundle(actors=rows))
        self.assertIn("blockingroom-fast-actor",
                      codes(report))
        self.assertIn("blockingroom-unused",
                      codes(report))

    def test_small_and_tight_warn(self):
        cams = cameras()
        cams[0] = dict(cams[0], focal_mm=8)
        report = report_of(bundle(cameras=cams))
        self.assertIn("blockingroom-small-subject",
                      codes(report))
        cams = cameras()
        cams[1] = dict(cams[1], position=[0.2, 1.6, 1.2],
                       focal_mm=85)
        report = report_of(bundle(cameras=cams))
        self.assertIn("blockingroom-tight-framing",
                      codes(report))

    def test_duplicate_label_and_fast_caption(self):
        rows = actors()
        rows[1]["label"] = rows[0]["label"]
        caps = [{"start_s": 0, "end_s": 6,
                 "text": " ".join(
                     "w%d" % i for i in range(25))}]
        report = report_of(bundle(actors=rows,
                                  captions=caps))
        self.assertIn("blockingroom-duplicate-label",
                      codes(report))
        self.assertIn("blockingroom-fast-caption",
                      codes(report))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        self.assertIn("blockingroom-rendered-mismatch",
                      codes(report_of(data)))
        data = bundle()
        del data["rendered"]
        report = report_of(data)
        self.assertFalse(report["complete"])
        self.assertFalse(report["blockingroom_ready"])

    def test_status_and_invalid_input(self):
        self.assertIn("blockingroom-status-unknown",
                      codes(report_of(
                          bundle(status="done"))))
        self.assertIn("blockingroom-output-failed",
                      codes(report_of(
                          bundle(status="failed"))))
        self.assertIn("blockingroom-invalid-input",
                      codes(report_of(bundle(title=""))))

    def test_waiver(self):
        data = bundle(captions=[])
        data["accepted"] = [{
            "code": "blockingroom-caption-coverage",
            "reason": "silent previs approved"}]
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = blockingroom.blockingroom_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(cov["guarantees"], [
            "declared", "actors", "cameras", "shots",
            "framing", "shotlist", "captioned"])

    def test_text_and_check(self):
        plan = blockingroom.blockingroom_plan(bundle())
        check = blockingroom.blockingroom_check(plan)
        self.assertTrue(check["ok"])
        self.assertIn(
            "SHIPS", blockingroom.blockingroom_text(plan))

    def test_handler_measure_and_declared(self):
        out = blockingroom.HANDLERS["film.blockingroom"](
            {"board": {"name": "room-demo"},
             "licence": "contract-only",
             "title": "room-demo",
             "actors": actors(), "cameras": cameras(),
             "shots": shots(), "duration_s": 6.0,
             "fps": 24, "captions": captions()})
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rendered"]["sha256"],
                         COMPILE_SHA)
        out = blockingroom.HANDLERS["film.blockingroom"](
            bundle())
        self.assertEqual(out["mode"], "declared")

    def test_handler_rejects(self):
        with self.assertRaises(ValueError):
            blockingroom.HANDLERS["film.blockingroom"]("x")
        with self.assertRaises(ValueError):
            blockingroom.HANDLERS["film.blockingroom"](
                {"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/blockingroom_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 262)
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
            report_sha(demo["blockingroom_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["blockingroom_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["blockingroom_failure"]),
            BAD_SHA)


class BlockingroomRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.blockingroom",
                      blockingroom.HANDLERS)
        self.assertIn("film.blockingroom",
                      blockingroom.INFO)
        if "film.blockingroom" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 375)
            plan = core.plan(
                "غرفة حجب بريفيز بعد بؤري عدسة حساس "
                "طابور لقطات قائمة لقطات blockingroom "
                "previs focal lens shotlist")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.blockingroom", ids)


class BlockingroomExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        out = blockingroom.blockingroom_compile(
            "t", actors(), cameras(), shots(), 6.0,
            captions=captions()[:1])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_focal_boundaries(self):
        for focal, bad in ((8, []), (300, []),
                           (7.9, ["wide"]),
                           (301, ["wide"])):
            cams = cameras()
            cams[0]["focal_mm"] = focal
            out = blockingroom.blockingroom_compile(
                "t", actors(), cams, shots(), 6.0,
                captions=captions())
            self.assertEqual(
                out["stats"]["bad_focal"], bad)

    def test_bad_actor_and_no_keyframes(self):
        rows = actors() + [{"id": "ghost",
                            "label": "ghost actor",
                            "height": 0, "keyframes": []}]
        out = blockingroom.blockingroom_compile(
            "t", rows, cameras(), shots(), 6.0,
            captions=captions())
        self.assertEqual(out["stats"]["bad_actors"],
                         ["ghost"])
        self.assertIn("ghost:none",
                      out["stats"]["bad_keyframes"])
        self.assertIn("ghost", out["stats"]["unused"])

    def test_declared_start_tiling(self):
        rows = shots()
        rows[0]["start_s"] = 0
        rows[1]["start_s"] = 3
        out = blockingroom.blockingroom_compile(
            "t", actors(), cameras(), rows, 6.0,
            captions=captions())
        self.assertEqual(out["stats"]["queue_issues"], [])

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)


if __name__ == "__main__":
    unittest.main()
