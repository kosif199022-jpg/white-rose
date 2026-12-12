"""اختبارات بوابة film.rigbridge (جسر الهيكل
العظمي، run164).

هيكل إثبات القلم الحي نفسه (rigbridge-demo:
13 عظمة، 6 فتحات، غلافان، حركتان، 16
مفتاحًا، أقصى عمق 5، مجسّات 3/3، 360
إطارًا، 12 ثانية، spine_json مشروع bone-2d
أطلس hero.atlas، 30fps ‏1080x1920)؛ حقائق
الإثبات معاد إنتاجها: walk عند 1.0 دوران
leg_l ‏0.0 وhips ‏x5.0 y-2.0، جاهز للشحن،
تعليقات 100%. التجميع 47686375… والجيدة
6d51764b… والسيئة 77476d89… (رخصة MIT
وتعليقات فارغة، خطآن) والتحذيرية
d80fe0d1… (عظمة foot_r بلا وسم) وat walk@1
‏4afc062d… وSVG ‏557d7485… والفصول
3129a9ff… والبيان bfa26e5e… وتصدير JSON
‏11a197e3… وCSV ‏62066702… وتقرير القلم
b6ea8994… وdemo القلم 941669b0… كلها
مطابقة للقلم (demo/report الريموت عند
a35a3a0 مطابقان محليًا blob
76fdc9ca/c6f2696b). PNG الخام 44fec7fb…
وورقة القلم المنشورة مركّبة f9e8ac95….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, rigbridge

GOOD_SHA = ("6d51764b1ab98916f1bba7f2182582d5d17ab"
            "280ca2201cd4201db8cb3249c07")
BAD_SHA = ("77476d899083d5de4ac779fc13e57c6665f8f"
           "8a3c0d59199b543cafd8ff3569e")
WARN_SHA = ("d80fe0d19e0dfca5fb0a02a285870d6287d6f"
            "239bfec6228b9aadf98510d73e1")
COMPILE_SHA = ("47686375f70241a5b440615e19811bb44ab"
               "bf14e0ae26ba5e9b514d6db584eaa")
AT_SHA = ("4afc062d7392f473f71eab7e60a36c0ad14aa9"
          "ba1bf506ae9a9c647fa3323df1")
SVG_SHA = ("557d74857be35af5df05c1a3f7f7a7b006c0b8"
           "b0b0c98105bbc433f432ce836c")
CHAPTERS_SHA = ("3129a9ffa7c87e133cf36da1b410fb2204f"
                "4f94f0540c297d5b95b9e1f09186f")
MANIFEST_SHA = ("bfa26e5e2edbda6201f4d472d3d5170e472"
                "f5b2900c3eb7c4780f106b87877b6")
EXPORT_JSON_SHA = ("11a197e3e25c382b9ae9cdad0afe75057"
                   "530b57739169f843436b31bf38cff04")
EXPORT_CSV_SHA = ("620667023be033a5d4252f68cbf80386dc"
                  "4b4757c9057d485d8283dc8ff680f2")
PNG_SHA = ("44fec7fb5e128bbc660226b5ab500bd278579ec"
           "2f20f537278d5da32588b9f20")


def bone(iid, label, parent, length, rotation=0):
    return {"id": iid, "label": label,
            "parent": parent, "length": length,
            "rotation": rotation}


def bones():
    return [
        bone("root", "root", None, 0),
        bone("hips", "hips", "root", 40),
        bone("spine", "spine", "hips", 60),
        bone("chest", "chest", "spine", 50),
        bone("head", "head", "chest", 30),
        bone("arm_l", "left arm", "chest", 45, -20),
        bone("hand_l", "left hand", "arm_l", 35),
        bone("arm_r", "right arm", "chest", 45, 20),
        bone("hand_r", "right hand", "arm_r", 35),
        bone("leg_l", "left leg", "hips", 70, 5),
        bone("foot_l", "left foot", "leg_l", 40),
        bone("leg_r", "right leg", "hips", 70, -5),
        bone("foot_r", "right foot", "leg_r", 40)]


def slot(iid, label, bone_ref, attachment, order):
    return {"id": iid, "label": label,
            "bone": bone_ref,
            "attachment": attachment,
            "draw_order": order}


def slots():
    return [
        slot("torso", "torso slot", "chest",
             "shirt", 0),
        slot("head_slot", "head slot", "head",
             "face", 1),
        slot("hand_l_slot", "left hand slot",
             "hand_l", "glove_l", 2),
        slot("hand_r_slot", "right hand slot",
             "hand_r", "glove_r", 3),
        slot("foot_l_slot", "left foot slot",
             "foot_l", "boot_l", 4),
        slot("foot_r_slot", "right foot slot",
             "foot_r", "boot_r", 5)]


def skins():
    names = ["torso", "head_slot", "hand_l_slot",
             "hand_r_slot", "foot_l_slot",
             "foot_r_slot"]
    return [
        {"id": "default", "label": "default skin",
         "attachments": {
             "torso": "shirt", "head_slot": "face",
             "hand_l_slot": "glove_l",
             "hand_r_slot": "glove_r",
             "foot_l_slot": "boot_l",
             "foot_r_slot": "boot_r"}},
        {"id": "alt", "label": "alt skin",
         "attachments": {
             name: name + "_alt" for name in names}}]


def key(bone_ref, time_s, rotation=0, x=0, y=0):
    return {"bone": bone_ref, "time_s": time_s,
            "rotation": rotation, "x": x, "y": y}


def animations():
    return [
        {"id": "walk", "label": "walk cycle",
         "duration_s": 4.0, "keys": [
             key("hips", 0), key("hips", 2, x=10, y=-4),
             key("hips", 4, x=20),
             key("leg_l", 0, 25),
             key("leg_l", 2, -25),
             key("leg_l", 4, 25),
             key("leg_r", 0, -25),
             key("leg_r", 2, 25),
             key("leg_r", 4, -25),
             key("arm_l", 0, -10),
             key("arm_l", 4, 10)]},
        {"id": "wave", "label": "wave",
         "duration_s": 3.0, "skin": "alt",
         "keys": [
             key("arm_r", 0, 20),
             key("arm_r", 1.5, -140),
             key("arm_r", 3, 20),
             key("head", 0), key("head", 3, 8)]}]


def probes():
    return [
        {"animation": "walk", "time_s": 1.0,
         "expect_bones": {
             "leg_l": {"rotation": 0.0},
             "hips": {"x": 5.0, "y": -2.0}}},
        {"animation": "wave", "time_s": 1.5,
         "expect_bones": {
             "arm_r": {"rotation": -140.0}}},
        {"animation": "walk", "frame": 60,
         "expect_bones": {
             "leg_l": {"rotation": -25.0}}}]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "the harbour wakes at dawn"},
            {"start_s": 6, "end_s": 12,
             "text": "every line tells a story"}]


def bundle(**over):
    data = {"board": {"name": "rigbridge-demo"},
            "licence": "contract-only",
            "title": "rigbridge-demo",
            "bones": bones(), "slots": slots(),
            "skins": skins(),
            "animations": animations(),
            "duration_s": 12.0,
            "format": "spine_json",
            "project_format": "bone-2d",
            "atlas": "hero.atlas",
            "probes": probes(),
            "captions": captions(), "fps": 30,
            "width": 1080, "height": 1920,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            rigbridge.rigbridge_compile(
                data["title"], data["bones"],
                data["slots"], data["skins"],
                data["animations"],
                data["duration_s"],
                format=data.get("format",
                                "spine_json"),
                project_format=data.get(
                    "project_format", "bone-2d"),
                atlas=data.get("atlas"),
                probes=data.get("probes"),
                captions=data.get("captions"),
                fps=data.get("fps", 30),
                width=data.get("width", 1080),
                height=data.get("height", 1920))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("rigbridge-demo", bones(), slots(),
             skins(), animations(), 12.0),
            {"format": "spine_json",
             "project_format": "bone-2d",
             "atlas": "hero.atlas",
             "probes": probes(),
             "captions": captions(), "fps": 30,
             "width": 1080, "height": 1920})


def report_of(data):
    return rigbridge.rigbridge_report(
        rigbridge.rigbridge_plan(data))


def codes_of(data):
    return {f["code"] for f in
            rigbridge.rigbridge_check(
                rigbridge.rigbridge_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class RigbridgeCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = rigbridge.rigbridge_compile(
            *args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["bones"], 13)
        self.assertEqual(st["slots"], 6)
        self.assertEqual(st["skins"], 2)
        self.assertEqual(st["animations"], 2)
        self.assertEqual(st["keys"], 16)
        self.assertEqual(st["max_depth"], 5)
        self.assertEqual(st["probes_passed"], 3)
        self.assertEqual(st["total_frames"], 360)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_depths_and_rollups(self):
        args, kwargs = args_kwargs()
        out = rigbridge.rigbridge_compile(
            *args, **kwargs)
        depth = {b["id"]: b["depth"]
                 for b in out["bones"]}
        self.assertEqual(depth["root"], 0)
        self.assertEqual(depth["hand_l"], 5)
        self.assertEqual(
            out["stats"]["depth_rollup"]["3"]
            ["bones"], 3)
        self.assertEqual(out["stats"]["root"], "root")
        self.assertEqual(out["stats"]["leaves"], 5)

    def test_at_walk_1_state(self):
        args, kwargs = args_kwargs()
        hit = rigbridge.rigbridge_at(
            *args, "walk", 1.0, **kwargs)
        self.assertEqual(report_sha(hit), AT_SHA)
        pose = {b["id"]: b for b in hit["bones"]}
        self.assertEqual(pose["leg_l"]["rotation"],
                         0.0)
        self.assertEqual(pose["hips"]["x"], 5.0)
        self.assertEqual(pose["hips"]["y"], -2.0)
        self.assertEqual(hit["slots"][0]["id"],
                         "torso")
        self.assertEqual(hit["skin"], "default")

    def test_at_pure_and_skin(self):
        args, kwargs = args_kwargs()
        first = rigbridge.rigbridge_at(
            *args, "walk", 1.0, **kwargs)
        rigbridge.rigbridge_at(
            *args, "wave", 1.5, **kwargs)
        again = rigbridge.rigbridge_at(
            *args, "walk", 1.0, **kwargs)
        self.assertEqual(first, again)
        wave = rigbridge.rigbridge_at(
            *args, "wave", 1.5, **kwargs)
        self.assertEqual(wave["skin"], "alt")
        self.assertEqual(
            wave["slots"][0]["attachment"],
            "torso_alt")

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        for anim, when in (("walk", -1), ("walk", 4.5),
                           ("nope", 1.0),
                           ("walk", "soon")):
            with self.assertRaises(ValueError):
                rigbridge.rigbridge_at(
                    *args, anim, when, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            rigbridge.rigbridge_compile(
                "", bones(), slots(), skins(),
                animations(), 12.0)
        with self.assertRaises(ValueError):
            rigbridge.rigbridge_compile(
                "t", bones(), slots(), skins(),
                animations(), -1)
        with self.assertRaises(ValueError):
            rigbridge.rigbridge_compile(
                "t", "nope", slots(), skins(),
                animations(), 12.0)
        with self.assertRaises(ValueError):
            rigbridge.rigbridge_compile(
                "t", bones(), slots(), skins(),
                animations(), "soon")

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            rigbridge.rigbridge_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            rigbridge.rigbridge_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            rigbridge.rigbridge_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            rigbridge.rigbridge_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            rigbridge.rigbridge_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_sheet_contents(self):
        args, kwargs = args_kwargs()
        payload = json.loads(
            rigbridge.rigbridge_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["bones"], 13)
        self.assertEqual(payload["sha256"],
                         COMPILE_SHA)
        csv_text = rigbridge.rigbridge_export_csv_text(
            *args, **kwargs)
        self.assertIn("hips,hips,root,1,40.0,0.0",
                      csv_text)
        chapters = rigbridge.rigbridge_chapters_text(
            *args, **kwargs)
        self.assertIn("probe walk@1.0", chapters)
        manifest = rigbridge.rigbridge_manifest_text(
            *args, **kwargs)
        self.assertIn("duplicate-draw none", manifest)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = rigbridge.rigbridge_png_bytes(
            *args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class RigbridgeGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["rigbridge_ready"])
        self.assertEqual(report["errors"], 0)

    def test_bad_report(self):
        report = report_of(bundle(
            licence="MIT", captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(set(report["by_code"]), {
            "rigbridge-licence",
            "rigbridge-caption-coverage"})

    def test_warn_report(self):
        rows = bones()
        rows[-1]["label"] = ""
        report = report_of(bundle(bones=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["rigbridge_ready"])

    def test_hierarchy_blocks(self):
        rows = bones()
        rows[1]["parent"] = None
        self.assertIn("rigbridge-hierarchy",
                      codes_of(bundle(bones=rows)))
        rows = bones()
        rows[0]["parent"] = "hips"
        self.assertIn("rigbridge-hierarchy",
                      codes_of(bundle(bones=rows)))

    def test_probe_mismatch_and_unknown_block(self):
        bad = [{"animation": "walk", "time_s": 1.0,
                "expect_bones": {
                    "leg_l": {"rotation": 9.0}}}]
        self.assertIn("rigbridge-probe-mismatch",
                      codes_of(bundle(probes=bad)))
        unknown = [{"animation": "walk",
                    "time_s": 1.0,
                    "expect_bones": {
                        "z9": {"rotation": 0.0}}}]
        self.assertIn("rigbridge-unknown-ref",
                      codes_of(bundle(probes=unknown)))

    def test_duplicate_and_outside_block(self):
        rows = bones()
        rows.append(dict(rows[3]))
        self.assertIn("rigbridge-duplicate-id",
                      codes_of(bundle(bones=rows)))
        rows = slots()
        rows[1]["draw_order"] = 0
        self.assertIn(
            "rigbridge-duplicate-draw-order",
            codes_of(bundle(slots=rows)))
        anims = animations()
        anims[0]["keys"].append(key("hips", 0))
        self.assertIn("rigbridge-duplicate-key",
                      codes_of(bundle(
                          animations=anims)))
        anims = animations()
        anims[0]["keys"].append(key("hips", 9))
        self.assertIn("rigbridge-key-outside",
                      codes_of(bundle(
                          animations=anims)))

    def test_bad_item_and_format_block(self):
        rows = bones()
        rows[3]["length"] = -1
        self.assertIn("rigbridge-bad-input",
                      codes_of(bundle(bones=rows)))
        self.assertIn("rigbridge-format",
                      codes_of(bundle(format="avi")))
        self.assertIn("rigbridge-format",
                      codes_of(bundle(atlas=None)))
        self.assertIn("rigbridge-empty",
                      codes_of(bundle(bones=[])))

    def test_unknown_refs_block(self):
        rows = slots()
        rows[0]["bone"] = "z9"
        self.assertIn("rigbridge-unknown-ref",
                      codes_of(bundle(slots=rows)))
        rows = skins()
        rows[0]["attachments"]["z9"] = "x"
        self.assertIn("rigbridge-unknown-ref",
                      codes_of(bundle(skins=rows)))

    def test_warnings(self):
        rows = bones()
        rows[4]["label"] = "hips"
        codes = codes_of(bundle(bones=rows))
        self.assertIn("rigbridge-duplicate-label",
                      codes)
        rows = slots()[:-1]
        codes = codes_of(bundle(slots=rows))
        self.assertIn("rigbridge-leaf-no-slot",
                      codes)
        anims = animations()
        anims[1]["skin"] = None
        codes = codes_of(bundle(animations=anims))
        self.assertIn("rigbridge-unused-skin", codes)

    def test_timeline_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 13,
                 "text": "one two three four five six "
                         "seven eight nine ten eleven "
                         "twelve thirteen fourteen "
                         "fifteen sixteen " * 4}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("rigbridge-timeline-outside",
                      codes)
        self.assertIn("rigbridge-fast-caption",
                      codes)

    def test_board_and_status_block(self):
        self.assertIn(
            "rigbridge-board-undeclared",
            codes_of(bundle(board={})))
        self.assertIn(
            "rigbridge-output-failed",
            codes_of(bundle(status="failed")))
        self.assertIn(
            "rigbridge-status-unknown",
            codes_of(bundle(status="maybe")))

    def test_invalid_input_blocks(self):
        self.assertIn(
            "rigbridge-invalid-input",
            codes_of(bundle(bones="nope")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn(
            "rigbridge-rendered-mismatch",
            codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT")
        data["accepted"] = [{
            "code": "rigbridge-licence",
            "reason": "owner accepted"}]
        report = report_of(data)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = rigbridge.rigbridge_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(cov["guarantees"], [
            "declared", "bones", "slots", "skins",
            "animations", "interchange", "exports"])

    def test_text_and_check(self):
        plan = rigbridge.rigbridge_plan(bundle())
        text = rigbridge.rigbridge_text(plan)
        self.assertIn("rigbridge_ready=True", text)
        check = rigbridge.rigbridge_check(plan)
        self.assertTrue(check["ok"])


class RigbridgeHandlerTests(unittest.TestCase):
    def test_handler_measure_and_declared(self):
        handler = rigbridge.HANDLERS["film.rigbridge"]
        measured = handler({
            "board": {"name": "rigbridge-demo"},
            "licence": "contract-only",
            "title": "rigbridge-demo",
            "bones": bones(), "slots": slots(),
            "skins": skins(),
            "animations": animations(),
            "duration_s": 12.0,
            "atlas": "hero.atlas",
            "probes": probes(),
            "captions": captions()})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["rigbridge_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertEqual(declared["capability"],
                         "film.rigbridge")

    def test_handler_rejects(self):
        handler = rigbridge.HANDLERS["film.rigbridge"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/rigbridge_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 286)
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
            report_sha(demo["rigbridge_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["rigbridge_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["rigbridge_failure"]),
            BAD_SHA)


class RigbridgeRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.rigbridge",
                      rigbridge.HANDLERS)
        self.assertIn("film.rigbridge",
                      rigbridge.INFO)
        if "film.rigbridge" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 349)
            plan = core.plan(
                "هيكل عظمي عظام فتحات أغلفة حركات "
                "مفاتيح وضعية أطلس ترتيب رسم جذر "
                "عمق rigbridge skeletal rig bone "
                "slot skin animation spine "
                "dragonbones atlas draw order pose "
                "probe interchange")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.rigbridge", ids)


class RigbridgeExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = captions()[:1]
        out = rigbridge.rigbridge_compile(
            *args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_format_aliases(self):
        args, kwargs = args_kwargs()
        kwargs["format"] = "spine-json"
        out = rigbridge.rigbridge_compile(
            *args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)

    def test_no_captions_zero_coverage(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = []
        out = rigbridge.rigbridge_compile(
            *args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)

    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = rigbridge.rigbridge_compile(
            *args, **kwargs)
        self.assertEqual(out["stats"]["probes"], 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = bones()
        snapshot = copy.deepcopy(rows)
        rigbridge.rigbridge_compile(
            "rigbridge-demo", rows, slots(), skins(),
            animations(), 12.0, atlas="hero.atlas",
            probes=probes(), captions=captions())
        self.assertEqual(rows, snapshot)

    def test_frame_keys_and_list_skin(self):
        anims = animations()
        anims[0]["keys"][1] = {
            "bone": "hips", "frame": 60,
            "x": 10, "y": -4}
        args, kwargs = args_kwargs()
        out = rigbridge.rigbridge_compile(
            args[0], args[1], args[2], args[3],
            anims, args[5], **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)

    def test_world_rotation(self):
        args, kwargs = args_kwargs()
        hit = rigbridge.rigbridge_at(
            *args, "wave", 1.5, **kwargs)
        pose = {b["id"]: b for b in hit["bones"]}
        self.assertEqual(
            pose["arm_r"]["world_rotation"], -140.0)
        self.assertEqual(
            pose["hand_r"]["world_rotation"], -140.0)

    def test_status_unknown_blocks(self):
        self.assertIn(
            "rigbridge-status-unknown",
            codes_of(bundle(status="shipped")))


if __name__ == "__main__":
    unittest.main()
