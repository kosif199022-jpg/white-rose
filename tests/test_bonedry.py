"""اختبارات بوابة film.bonedry (الهيكل العظمي
والتحريك الإجرائي، run138).

عظام وسلاسل ومقاطع وتعليقات إثبات القلم الحي
نفسها (bone-demo: 9 عظام، سلسلتان، مقطع step،
4 ثوانٍ عند 6fps)؛ حقائق الإثبات معاد إنتاجها:
25 إطارًا، 27 مفتاحًا، محركان، بلا انتهاك حدود
ولا هدف خارج الوصول ولا انزلاق قدم، تعليقات
100%، انزلاق تماس 0.0، at(1.0) إطار 6 وزاوية
upper_arm ‏-57.5 وطرف foot ‏[0.099123, 0.00058].
التجميع 5820a1cc… والجيدة cb141f9c… والسيئة
9b30996f… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية a4388612… (عظام بلا عناوين) وat
057b39f7… وSVG ‏7f9c1c8c… والفصول 8f0aa058…
والبيان f5f2242e… كلها مطابقة للقلم. يتحقق اختبار PNG
من هندسة اللوحة بعد فك الترميز.
"""
import copy
import hashlib
import io
import json
import unittest

from white_rose import bonedry, core

GOOD_SHA = ("cb141f9cac892e079397cc1a59894bf02dfb76"
            "8114bc4d08e7fe88e03c58ed03")
BAD_SHA = ("9b30996f21a3177aac8c5f018511f606dbe96d0"
           "9365895601d5c08daddd41423")
WARN_SHA = ("a43886124cd95276275197450173c03729d7931"
            "1a23196233fadccac0330997b")
COMPILE_SHA = ("5820a1cc0389d9e2a380180059b04b6078958"
               "591bf4623789bdf0c3ff5916c12")
AT_SHA = ("057b39f7185397635f1494db44b653dd2f4ddd23"
          "4a7032ed1c4f5c3a9eb3f18e")
SVG_SHA = ("7f9c1c8c392255cf14d095ae3901ad1a57a175d0"
           "4831a96b56838260a02a39df")
CHAPTERS_SHA = ("8f0aa058b9e25dda6d93bac5a263e2160280"
                "90d1f00d6a91ed05ce903f718ba1")
MANIFEST_SHA = ("f5f2242ecd9ae51648fe3694f1fbc59e9a54"
                "b91b5b62691a02acd6386d6ac575")


def bones():
    return [
        {"id": "pelvis", "label": "pelvis bone",
         "parent": None, "length": 0.3,
         "rest_angle": 90, "limits": [60, 120]},
        {"id": "spine", "label": "spine bone",
         "parent": "pelvis", "length": 0.4,
         "rest_angle": 0, "limits": [-30, 30]},
        {"id": "chest", "label": "chest bone",
         "parent": "spine", "length": 0.35,
         "rest_angle": 0, "limits": [-30, 30]},
        {"id": "head", "label": "head bone",
         "parent": "chest", "length": 0.3,
         "rest_angle": 0, "limits": [-40, 40]},
        {"id": "upper_arm", "label": "upper arm bone",
         "parent": "chest", "length": 0.3,
         "rest_angle": -70, "limits": [-120, -20]},
        {"id": "forearm", "label": "forearm bone",
         "parent": "upper_arm", "length": 0.28,
         "rest_angle": -20, "limits": [-90, 10]},
        {"id": "thigh", "label": "thigh bone",
         "parent": "pelvis", "length": 0.45,
         "rest_angle": 170, "limits": [120, 210]},
        {"id": "shin", "label": "shin bone",
         "parent": "thigh", "length": 0.45,
         "rest_angle": 10, "limits": [-10, 60]},
        {"id": "foot", "label": "foot bone",
         "parent": "shin", "length": 0.18,
         "rest_angle": 80, "limits": [40, 120]}]


def keys(*pairs):
    return [{"t": t, "angle": a, "ease": "smooth"}
            for t, a in pairs]


def chains():
    return [
        {"id": "arm", "label": "arm chain",
         "bones": ["upper_arm", "forearm"],
         "target": [0.45, 1.83], "tolerance": 0.15},
        {"id": "leg", "label": "leg chain",
         "bones": ["thigh", "shin", "foot"],
         "target": [0.1, 0.0], "tolerance": 0.15}]


def clips():
    k = keys
    return [{"id": "step", "label": "step clip",
             "start_s": 0, "end_s": 4,
             "keys": {
                 "pelvis": k((0, 0), (2, 0), (4, 5)),
                 "spine": k((0, 0), (2, 6), (4, 0)),
                 "chest": k((0, 0), (2, -4), (4, 0)),
                 "head": k((0, 0), (2, 8), (4, 0)),
                 "upper_arm": k((0, 0), (2, 25), (4, 0)),
                 "forearm": k((0, 0), (2, -30), (4, 0)),
                 "thigh": k((0, 0), (2, 0), (4, 15)),
                 "shin": k((0, 0), (2, 0), (4, -20)),
                 "foot": k((0, 0), (2, 0), (4, 10))},
             "drivers": [
                 {"bone": "chest", "kind": "sway",
                  "amplitude": 3, "period_s": 2,
                  "phase": 0},
                 {"bone": "head", "kind": "bob",
                  "amplitude": 2, "period_s": 1,
                  "phase": 0}]}]


def captions():
    return [{"start_s": 0, "end_s": 2,
             "text": "hero plants one foot"},
            {"start_s": 2, "end_s": 4,
             "text": "then steps forward softly"}]


def kwargs():
    return {"captions": captions(), "fps": 6,
            "root": [0, 0.625],
            "contacts": [
                {"bone": "foot",
                 "label": "foot contact",
                 "start_s": 0, "end_s": 2}],
            "ground_y": 0.0}


def bundle(**over):
    data = {"board": {"name": "bone-demo"},
            "licence": "contract-only",
            "title": "bone-demo",
            "bones": bones(), "chains": chains(),
            "clips": clips(), "duration_s": 4.0,
            "status": "completed", "accepted": []}
    data.update(kwargs())
    data.update(over)
    try:
        data["rendered"] = bonedry.bonedry_compile(
            data["title"], data["bones"],
            data["chains"], data["clips"],
            data["duration_s"],
            captions=data["captions"], fps=data["fps"],
            root=data["root"],
            contacts=data["contacts"],
            ground_y=data["ground_y"])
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
    return bonedry.bonedry_report(
        bonedry.bonedry_plan(data))


class BonedryCompileTests(unittest.TestCase):
    def compile(self, **kw):
        merged = kwargs()
        merged.update(kw)
        return bonedry.bonedry_compile(
            "bone-demo", bones(), chains(), clips(),
            4.0, **merged)

    def test_compile_sha_and_stats(self):
        out = self.compile()
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["bones"], 9)
        self.assertEqual(st["chains"], 2)
        self.assertEqual(st["clips"], 1)
        self.assertEqual(st["contacts"], 1)
        self.assertEqual(st["frames"], 25)
        self.assertEqual(st["roots"], ["pelvis"])
        self.assertEqual(st["keyframes"], 27)
        self.assertEqual(st["drivers"], 2)
        self.assertEqual(st["limit_violations"], [])
        self.assertEqual(st["unreachable"], [])
        self.assertEqual(st["slides"], [])
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["clip_coverage"], 1.0)

    def test_frames_and_chain_contact_stats(self):
        out = self.compile()
        self.assertEqual(
            out["stats"]["angle_range"]["chest"],
            [-6.375, 2.375])
        self.assertEqual(
            out["stats"]["angle_range"]["head"],
            [0.0, 8.907407])
        arm, leg = out["chain_stats"]
        self.assertEqual(arm["reach"], 0.58)
        self.assertEqual(leg["reach"], 1.08)
        self.assertLessEqual(arm["max_end_error"], 0.15)
        self.assertEqual(
            out["contact_stats"][0]["max_slide_mps"],
            0.0)
        self.assertEqual(len(out["frames"]), 25)
        self.assertEqual(out["frames"][-1]["t"], 4.0)

    def test_at_one_second(self):
        at = bonedry.bonedry_at(
            "bone-demo", bones(), chains(), clips(),
            4.0, 1.0, **kwargs())
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["frame"], 6)
        self.assertEqual(at["angles"]["upper_arm"],
                         -57.5)
        self.assertEqual(at["tips"]["foot"],
                         [0.099123, 0.00058])

    def test_at_interpolated_and_end(self):
        at = bonedry.bonedry_at(
            "bone-demo", bones(), chains(), clips(),
            4.0, 13 / 12, **kwargs())
        self.assertEqual(at["frame"], 6)
        self.assertEqual(at["progress"], 0.499999)
        at = bonedry.bonedry_at(
            "bone-demo", bones(), chains(), clips(),
            4.0, 4.0, **kwargs())
        self.assertEqual(at["frame"], 24)
        self.assertNotIn("progress", at)

    def test_at_out_of_range(self):
        for t in (-0.5, 4.5, "soon"):
            with self.assertRaises(ValueError):
                bonedry.bonedry_at(
                    "bone-demo", bones(), chains(),
                    clips(), 4.0, t, **kwargs())

    def test_defaults_and_list_keys(self):
        out = bonedry.bonedry_compile(
            "t", [{"id": "a", "label": "a bone",
                   "length": 1}],
            [], [{"id": "c", "label": "c clip",
                  "start_s": 0, "end_s": 1,
                  "keys": {"a": [[0, 0], [1, 10]]}}],
            1.0, captions=[{"start_s": 0, "end_s": 1,
                            "text": "one"}])
        self.assertEqual(out["bones"][0]["limits"],
                         [-180.0, 180.0])
        self.assertEqual(out["bones"][0]["rest_angle"],
                         0.0)
        self.assertEqual(
            out["clips"][0]["keys"]["a"][0]["ease"],
            "linear")
        self.assertEqual(out["frames"][-1]["angles"],
                         {"a": 10.0})

    def test_eases(self):
        expected = {"linear": 50.0, "smooth": 50.0,
                    "in": 25.0, "out": 75.0, "step": 0.0}
        for ease, angle in expected.items():
            with self.subTest(ease=ease):
                out = bonedry.bonedry_compile(
                    "t", [{"id": "a", "label": "a",
                           "length": 1}],
                    [], [{"id": "c", "label": "c",
                          "start_s": 0, "end_s": 1,
                          "keys": {"a": [
                              {"t": 0, "angle": 0,
                               "ease": ease},
                              {"t": 1, "angle": 100}]}}],
                    1.0, fps=2)
                self.assertEqual(
                    out["frames"][1]["angles"]["a"],
                    angle)

    def test_drivers_sway_and_bob(self):
        def driven(kind, period):
            return bonedry.bonedry_compile(
                "t", [{"id": "a", "label": "a",
                       "length": 1}],
                [], [{"id": "c", "label": "c",
                      "start_s": 0, "end_s": 1,
                      "drivers": [{
                          "bone": "a", "kind": kind,
                          "amplitude": 10,
                          "period_s": period,
                          "phase": 0}]}],
                1.0, fps=1)
        self.assertEqual(
            driven("sway", 4)["frames"][1]["angles"],
            {"a": 10.0})
        self.assertEqual(
            driven("bob", 2)["frames"][1]["angles"],
            {"a": 10.0})

    def test_structural_refusals(self):
        args = ("bone-demo", bones(), chains(),
                clips(), 4.0)
        bad = [("", bones(), chains(), clips(), 4.0),
               ("t", bones(), chains(), clips(), 0),
               ("t", [{"label": "x", "length": 1}],
                chains(), clips(), 4.0),
               ("t", bones(),
                [{"id": "x", "bones": [],
                  "target": [0]}],
                clips(), 4.0),
               ("t", bones(), chains(),
                [{"id": "x", "start_s": 0, "end_s": 1,
                  "keys": "x"}], 4.0)]
        for call in bad:
            with self.assertRaises(ValueError):
                bonedry.bonedry_compile(*call, **kwargs())
        for kw in ({"fps": 0}, {"fps": 241},
                   {"root": [0]}, {"ground_y": "low"},
                   {"captions": [{"start_s": 2,
                                  "end_s": 1,
                                  "text": "x"}]}):
            merged = kwargs()
            merged.update(kw)
            with self.assertRaises(ValueError):
                bonedry.bonedry_compile(*args, **merged)
        rows = bones()
        rows[0]["length"] = True
        with self.assertRaises(ValueError):
            bonedry.bonedry_compile(
                "t", rows, chains(), clips(), 4.0,
                **kwargs())

    def test_render_text_hashes(self):
        args = ("bone-demo", bones(), chains(), clips(),
                4.0)
        self.assertEqual(text_sha(
            bonedry.bonedry_svg_text(*args, **kwargs())),
            SVG_SHA)
        self.assertEqual(text_sha(
            bonedry.bonedry_chapters_text(
                *args, **kwargs())), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            bonedry.bonedry_manifest_text(
                *args, **kwargs())), MANIFEST_SHA)

    def test_png_decodes_to_three_distinct_pose_panels(self):
        from PIL import Image

        png = bonedry.bonedry_png_bytes(
            "bone-demo", bones(), chains(), clips(),
            4.0, **kwargs())
        with Image.open(io.BytesIO(png)) as sheet:
            self.assertEqual(sheet.format, "PNG")
            self.assertEqual(sheet.mode, "RGB")
            self.assertEqual(sheet.size, (1100, 640))
            sheet.load()

            # Check fixed fixture landmarks rather than PNG compression
            # bytes or font rasterization. Arms differ across poses; the
            # planted foot stays put in the first two panels and then moves.
            background = (24, 24, 32)
            arm = (135, 206, 235)
            foot = (176, 48, 64)
            for panel, arm_xy, foot_xy in (
                (0, (108, 141), (87, 427)),
                (1, (443, 132), (437, 427)),
                (2, (792, 140), (809, 424)),
            ):
                with self.subTest(panel=panel):
                    dx = panel * 350
                    self.assertEqual(sheet.getpixel((50 + dx, 60)),
                                     (200, 200, 215))
                    self.assertEqual(sheet.getpixel((160 + dx, 124)),
                                     (255, 90, 90))
                    self.assertEqual(sheet.getpixel((300 + dx, 430)),
                                     (120, 120, 140))
                    self.assertEqual(sheet.getpixel(arm_xy), arm)
                    self.assertEqual(sheet.getpixel(foot_xy), foot)
            self.assertNotEqual(sheet.getpixel((458, 141)), arm)
            self.assertEqual(sheet.getpixel((787, 427)), background)
            self.assertEqual(sheet.getpixel((100, 500)), foot)
            self.assertEqual(sheet.getpixel((1069, 500)), (40, 40, 52))


class BonedryGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["bonedry_ready"])
        self.assertEqual(report["facts"]["frames"], 25)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(
            codes(report),
            ["bonedry-licence",
             "bonedry-caption-coverage"])

    def test_warn_report(self):
        rows = bones()
        for row in rows:
            row["label"] = ""
        report = report_of(bundle(bones=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(codes(report),
                         ["bonedry-unlabelled"])

    def test_board_and_empty_rig(self):
        self.assertIn(
            "bonedry-board-undeclared",
            codes(report_of(bundle(board={}))))
        self.assertIn(
            "bonedry-empty-rig",
            codes(report_of(bundle(
                bones=[], chains=[], clips=[]))))

    def test_duplicate_id(self):
        dup = bones() + [dict(bones()[0])]
        self.assertIn(
            "bonedry-duplicate-id",
            codes(report_of(bundle(bones=dup))))

    def test_bad_bone_and_unknown_parent(self):
        rows = bones()
        rows[0]["length"] = 0
        rows[1]["parent"] = "ghost"
        found = codes(report_of(bundle(bones=rows)))
        self.assertIn("bonedry-bad-bone", found)
        self.assertIn("bonedry-unknown-parent", found)

    def test_parent_cycle(self):
        rows = bones()
        rows[0]["parent"] = "foot"
        self.assertIn(
            "bonedry-parent-cycle",
            codes(report_of(bundle(bones=rows))))

    def test_unknown_ref_and_bad_chain(self):
        rows = chains()
        rows[0]["bones"] = ["forearm", "upper_arm"]
        rows[1]["bones"] = ["thigh", "ghost"]
        found = codes(report_of(bundle(chains=rows)))
        self.assertIn("bonedry-unknown-ref", found)
        self.assertIn("bonedry-bad-chain", found)

    def test_invalid_clip_and_conflict(self):
        rows = clips() + [
            {"id": "fight", "label": "fight clip",
             "start_s": 1, "end_s": 3,
             "keys": {"head": keys((1, 0), (3, 5))}}]
        self.assertIn(
            "bonedry-invalid-clip",
            codes(report_of(bundle(clips=rows))))
        rows = clips()
        rows[0]["keys"]["head"][0]["ease"] = "bounce"
        self.assertIn(
            "bonedry-invalid-clip",
            codes(report_of(bundle(clips=rows))))

    def test_invalid_contact(self):
        self.assertIn(
            "bonedry-invalid-contact",
            codes(report_of(bundle(contacts=[
                {"bone": "foot", "label": "c",
                 "start_s": 3, "end_s": 9}]))))

    def test_limit_violation(self):
        rows = clips()
        rows[0]["keys"]["pelvis"] = keys(
            (0, 0), (2, 40), (4, 40))
        self.assertIn(
            "bonedry-limit-violation",
            codes(report_of(bundle(clips=rows))))

    def test_unreachable_chain(self):
        rows = chains()
        rows[0]["target"] = [10, 10]
        self.assertIn(
            "bonedry-unreachable",
            codes(report_of(bundle(chains=rows))))

    def test_foot_slide(self):
        self.assertEqual(
            codes(report_of(bundle(contacts=[
                {"bone": "foot", "label": "c",
                 "start_s": 2, "end_s": 4}]))),
            ["bonedry-foot-slide"])

    def test_timeline_outside(self):
        rows = clips()
        rows[0]["end_s"] = 5
        self.assertIn(
            "bonedry-timeline-outside",
            codes(report_of(bundle(clips=rows))))

    def test_static_and_unused_warnings(self):
        rows = bones() + [
            {"id": "toe", "label": "toe bone",
             "parent": "foot", "length": 0.1,
             "rest_angle": 0, "limits": [-30, 30]}]
        found = codes(report_of(bundle(bones=rows)))
        self.assertIn("bonedry-static-bone", found)
        self.assertIn("bonedry-unused", found)

    def test_fast_motion_warning(self):
        rows = clips()
        rows[0]["keys"]["head"] = [
            {"t": 0, "angle": 0, "ease": "linear"},
            {"t": 0.166667, "angle": 100,
             "ease": "linear"},
            {"t": 4, "angle": 0, "ease": "linear"}]
        self.assertIn(
            "bonedry-fast-motion",
            codes(report_of(bundle(clips=rows))))

    def test_ik_error_and_floating_warnings(self):
        rows = chains()
        rows[0]["tolerance"] = 0.01
        self.assertEqual(
            codes(report_of(bundle(chains=rows))),
            ["bonedry-ik-error"])
        self.assertEqual(
            codes(report_of(bundle(ground_y=-1.0))),
            ["bonedry-floating-contact"])

    def test_duplicate_label_gap_fast_caption(self):
        rows = bones()
        rows[1]["label"] = "pelvis bone"
        self.assertIn(
            "bonedry-duplicate-label",
            codes(report_of(bundle(bones=rows))))
        short = clips()
        short[0]["end_s"] = 2
        short[0]["keys"] = {
            bid: [k for k in ks if k["t"] <= 2]
            for bid, ks in short[0]["keys"].items()}
        self.assertEqual(
            codes(report_of(bundle(clips=short))),
            ["bonedry-clip-gap"])
        caps = [{"start_s": 0, "end_s": 4,
                 "text": "one two three four five six "
                         "seven eight nine ten eleven "
                         "twelve thirteen fourteen "
                         "fifteen sixteen seventeen"}]
        self.assertIn(
            "bonedry-fast-caption",
            codes(report_of(bundle(captions=caps))))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["title"] = "tampered"
        self.assertIn(
            "bonedry-rendered-mismatch",
            codes(report_of(data)))
        data = bundle()
        del data["rendered"]
        self.assertFalse(
            report_of(data)["bonedry_ready"])

    def test_status_and_invalid_input(self):
        self.assertIn(
            "bonedry-output-failed",
            codes(report_of(bundle(status="failed"))))
        self.assertIn(
            "bonedry-status-unknown",
            codes(report_of(bundle(status="done"))))
        data = bundle()
        data["duration_s"] = -1
        data["rendered"] = {"stale": True}
        self.assertIn("bonedry-invalid-input",
                      codes(report_of(data)))

    def test_waiver(self):
        rows = bones()
        for row in rows:
            row["label"] = ""
        data = bundle(
            bones=rows,
            accepted=[{"code": "bonedry-unlabelled",
                       "reason": "ids are labels"}])
        report = report_of(data)
        self.assertEqual(report["waived"],
                         ["bonedry-unlabelled"])
        bad = bundle(accepted=[
            {"code": "bonedry-nope", "reason": "x"}])
        self.assertIn("bonedry-accept-unknown-code",
                      codes(report_of(bad)))

    def test_coverage_seven(self):
        cov = bonedry.bonedry_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "skeleton", "clips",
             "kinematics", "chains", "contacts",
             "captioned"])

    def test_text_and_check(self):
        plan = bonedry.bonedry_plan(bundle())
        self.assertIn("SHIPS",
                      bonedry.bonedry_text(plan))
        self.assertTrue(
            bonedry.bonedry_check(plan)["ok"])
        with self.assertRaises(ValueError):
            bonedry.bonedry_check({"kind": "other"})


class BonedryHandlerTests(unittest.TestCase):
    def test_handler_measure_and_declared(self):
        payload = {"board": {"name": "bone-demo"},
                   "licence": "contract-only",
                   "title": "bone-demo",
                   "bones": bones(),
                   "chains": chains(),
                   "clips": clips(),
                   "duration_s": 4.0}
        payload.update(kwargs())
        out = bonedry.HANDLERS["film.bonedry"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rendered"]["sha256"],
                         COMPILE_SHA)
        out = bonedry.HANDLERS["film.bonedry"](bundle())
        self.assertEqual(out["mode"], "declared")

    def test_handler_rejects(self):
        with self.assertRaises(ValueError):
            bonedry.HANDLERS["film.bonedry"]("x")
        with self.assertRaises(ValueError):
            bonedry.HANDLERS["film.bonedry"](
                {"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/bonedry_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 260)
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
            report_sha(demo["bonedry_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["bonedry_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["bonedry_failure"]),
            BAD_SHA)


class BonedryRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.bonedry", bonedry.HANDLERS)
        self.assertIn("film.bonedry", bonedry.INFO)
        if "film.bonedry" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 283)
            plan = core.plan(
                "هيكل عظام مفاصل سلسلة حركية إجرائية "
                "تماس قدم bonedry skeleton IK chain")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.bonedry", ids)


class BonedryExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        out = bonedry.bonedry_compile(
            "bone-demo", bones(), chains(), clips(),
            4.0, **dict(kwargs(),
                        captions=captions()[:1]))
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_conflict_and_unknown_ref_stats(self):
        rows = clips() + [
            {"id": "fight", "label": "fight clip",
             "start_s": 1, "end_s": 3,
             "keys": {"head": keys((1, 0), (3, 5)),
                      "ghost": keys((1, 0), (3, 5))}}]
        out = bonedry.bonedry_compile(
            "bone-demo", bones(), chains(), rows, 4.0,
            **kwargs())
        self.assertEqual(out["stats"]["conflicts"],
                         ["head:step+fight"])
        self.assertEqual(out["stats"]["unknown_refs"],
                         ["fight:key-bone:ghost"])

    def test_cycle_stats(self):
        rows = bones()
        rows[0]["parent"] = "foot"
        out = bonedry.bonedry_compile(
            "bone-demo", rows, chains(), clips(), 4.0,
            **kwargs())
        self.assertIn("pelvis", out["stats"]["cyclic"])
        self.assertEqual(out["stats"]["roots"], [])

    def test_chain_reach_boundary(self):
        rows = chains()
        rows[0]["tolerance"] = 10
        out = bonedry.bonedry_compile(
            "bone-demo", bones(), rows, clips(), 4.0,
            **kwargs())
        self.assertEqual(out["stats"]["ik_error"], [])
        self.assertEqual(out["stats"]["unreachable"],
                         [])

    def test_empty_compile_stats(self):
        out = bonedry.bonedry_compile(
            "t", [], [], [], 2.0)
        self.assertTrue(out["stats"]["no_bones"])
        self.assertTrue(out["stats"]["no_chains"])
        self.assertTrue(out["stats"]["no_clips"])
        self.assertEqual(out["stats"]["frames"], 25)


if __name__ == "__main__":
    unittest.main()
