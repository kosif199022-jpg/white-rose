"""اختبارات بوابة film.vecavatar (الأفاتار
المتجهي، run 125).

هيكل وإشارات وتعليقات إثبات القلم الحي نفسها
(عرض فجر: خمسة أجزاء وأربعة فيزيمات وإيماءتان
وثماني إشارات كلام وإيماءتان على 8 ثوانٍ)؛
قاموس التجميع وهاشه والتقارير الجيدة والسيئة
والتحذيرية وSVG والفصول والبيان معاد إنتاجها
حرفيًا: التجميع bd48efb2… والجيدة 317fb2aa…
والسيئة 97822ff2… (رخصة Other وإشارة أخيرة
حتى 9.5، خطآن بلا تحذير، حقائق aea8d73f…)
والتحذيرية fa2d24a2… (عناصر بلا عناوين،
حقائق 5fa7a39d…). PNG الخام 010a7de7…
وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, vecavatar

PEN_GOOD_SHA = ("317fb2aa73a948f6d79010556433a84b"
                "a1bd85c1f9cb382c58593acc98e2e2af")
PEN_BAD_SHA = ("97822ff27e9936e65cf1ec031d0733c4b"
               "418a12428729deecb1981ec861a96bc")
PEN_WARN_SHA = ("fa2d24a2ad816ce7212a994f61ae77bb"
                "c24ab261684f77cd5d463c08883312d6")
PEN_COMPILE_SHA = ("bd48efb2c815f0586669731b56148744"
                   "c80c9eae035605dfb7cc3d1a790e54a3")
PEN_BAD_FACTS_SHA = ("aea8d73ff6bccf5e435f6b56906fd629"
                     "75b8506ee77e8def9b73d2cd1093ba78")
PEN_WARN_FACTS_SHA = ("5fa7a39d65aee820d5c3b5fb29a9b9c72"
                      "270830b1c8cb1f8a9a1007c262931f1")
PEN_SVG_SHA = ("66315d7ffe5fe485321de09862037bbf8b"
               "37518139abf8f25d6ffe81047979bc")
PEN_CHAPTERS_SHA = ("475e781787b2028c76725b89bd4d4d42"
                    "9e4ac9f678f7b684981cd64ebe801092")
PEN_MANIFEST_SHA = ("53cc22ecc04ca7267f3aa39497ee12b5"
                    "ae54e5f8f94ac3f9cb306db48d624f76")
PNG_SHA = ("010a7de757b1fde55ddc0d85c1772b2f407b"
           "f4e4dda35c076789b18731773a92")


def rig():
    return {"parts": [
        {"id": "torso", "label": "torso",
         "parent": None, "pivot": [540, 900],
         "layer": 1, "rest_angle": 0},
        {"id": "head", "label": "head",
         "parent": "torso", "pivot": [0, -320],
         "layer": 3, "rest_angle": 0},
        {"id": "mouth", "label": "mouth",
         "parent": "head", "pivot": [0, 60],
         "layer": 4, "rest_angle": 0},
        {"id": "arm_l", "label": "left arm",
         "parent": "torso", "pivot": [-180, -220],
         "layer": 2, "rest_angle": 10},
        {"id": "arm_r", "label": "right arm",
         "parent": "torso", "pivot": [180, -220],
         "layer": 2, "rest_angle": -10}],
        "visemes": [
            {"id": "rest", "label": "rest",
             "mouth_open": 0.0, "mouth_width": 0.3},
            {"id": "open", "label": "open",
             "mouth_open": 0.9, "mouth_width": 0.5},
            {"id": "wide", "label": "wide",
             "mouth_open": 0.3, "mouth_width": 1.0},
            {"id": "round", "label": "round",
             "mouth_open": 0.5, "mouth_width": 0.2}],
        "gestures": [
            {"id": "wave", "label": "wave",
             "keyframes": [
                 {"at": 0.0, "ease": "smooth",
                  "angles": {"arm_r": -10}},
                 {"at": 0.5, "ease": "smooth",
                  "angles": {"arm_r": -140}},
                 {"at": 1.0, "ease": "smooth",
                  "angles": {"arm_r": -10}}]},
            {"id": "point", "label": "point",
             "keyframes": [
                 {"at": 0.0, "ease": "out",
                  "angles": {"arm_l": 10}},
                 {"at": 0.5, "ease": "smooth",
                  "angles": {"arm_l": 80}},
                 {"at": 1.0, "ease": "smooth",
                  "angles": {"arm_l": 10}}]}]}


def cues():
    visemes = ["open", "wide", "round", "rest",
               "open", "wide", "round", "open"]
    out = [{"id": "s%d" % (i + 1),
            "label": "syllable %d" % (i + 1),
            "kind": "speech", "start_s": i,
            "end_s": i + 1, "viseme": viseme,
            "phoneme": viseme,
            "stressed": i in (1, 5)}
           for i, viseme in enumerate(visemes)]
    out.append({"id": "g1", "label": "wave hello",
                "kind": "gesture", "start_s": 0,
                "end_s": 2, "gesture": "wave"})
    out.append({"id": "g2", "label": "point here",
                "kind": "gesture", "start_s": 4,
                "end_s": 6, "gesture": "point"})
    return out


def captions():
    return [{"start_s": 0, "end_s": 4,
             "text": "good morning friend learn"},
            {"start_s": 4, "end_s": 8,
             "text": "three steps today now"}]


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "contract-only",
            "title": "dawn-demo",
            "rig": rig(), "cues": cues(),
            "duration_s": 8.0,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = vecavatar.vecavatar_compile(
            data["title"], data["rig"],
            data["cues"], data["duration_s"],
            captions=data["captions"],
            fps=data.get("fps", 30),
            blink_period_s=data.get(
                "blink_period_s", 2.8),
            max_blink_gap_s=data.get(
                "max_blink_gap_s", 5.0),
            apex_tolerance_ms=data.get(
                "apex_tolerance_ms", 250.0),
            coarticulation_s=data.get(
                "coarticulation_s", 0.08))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class VecavatarCompileTests(unittest.TestCase):
    def compile(self, rg=None, cu=None, **kw):
        kw.setdefault("captions", captions())
        return vecavatar.vecavatar_compile(
            "dawn-demo",
            rig() if rg is None else rg,
            cues() if cu is None else cu,
            8.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        st = self.compile()["stats"]
        self.assertEqual(
            (st["parts"], st["visemes"],
             st["gestures"], st["cues"]),
            (5, 4, 2, 10))
        self.assertEqual(st["total_frames"], 240)
        self.assertEqual(st["blink_count"], 3)
        self.assertEqual(st["max_apex_offset_ms"], 0.0)
        self.assertEqual(st["caption_coverage"], 1.0)

    def test_blinks_and_apex(self):
        out = self.compile()
        self.assertEqual(out["blinks"], [1.4, 4.2, 7.0])
        self.assertEqual(
            [(a["cue_id"], a["apex_s"], a["offset_ms"])
             for a in out["apex"]],
            [("g1", 1.0, 0.0), ("g2", 5.0, 0.0)])

    def test_at_state(self):
        state = vecavatar.vecavatar_at(
            "dawn-demo", rig(), cues(), 8.0, 1.0,
            captions=captions())
        self.assertEqual(state["frame"], 30)
        self.assertEqual(state["viseme"], "wide")
        self.assertEqual(state["blend"],
                         {"open": 0.5, "wide": 0.5})
        self.assertEqual(state["mouth_open"], 0.6)
        self.assertEqual(state["gesture"], "wave")
        self.assertEqual(state["angles"]["arm_r"],
                         -140.0)

    def test_at_out_of_range(self):
        with self.assertRaises(ValueError):
            vecavatar.vecavatar_at(
                "dawn-demo", rig(), cues(), 8.0, 8.0)

    def test_transforms_parent_chain(self):
        state = vecavatar.vecavatar_at(
            "dawn-demo", rig(), cues(), 8.0, 1.0,
            captions=captions())
        self.assertEqual(state["transforms"]["head"],
                         [540.0, 580.0, 1.5])
        self.assertEqual(state["transforms"]["torso"],
                         [540.0, 900.0, 0.0])

    def test_unknown_and_cycle_named(self):
        rg = rig()
        rg["parts"][3]["parent"] = "ghost"
        rg["parts"][0]["parent"] = "mouth"
        cu = cues()
        cu[0] = dict(cu[0], viseme="nope")
        cu[8] = dict(cu[8], gesture="nope")
        st = self.compile(rg, cu)["stats"]
        self.assertEqual(st["unknown_parents"],
                         ["ghost"])
        self.assertIn("torso", st["cyclic_parts"])
        self.assertEqual(st["unknown_visemes"],
                         ["nope"])
        self.assertEqual(st["unknown_gestures"],
                         ["nope"])

    def test_empty_stats(self):
        st = self.compile({}, [])["stats"]
        self.assertTrue(st["no_parts"])
        self.assertTrue(st["no_visemes"])
        self.assertTrue(st["no_gestures"])
        self.assertTrue(st["no_cues"])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            vecavatar.vecavatar_compile(
                "", rig(), cues(), 8.0)
        with self.assertRaises(ValueError):
            vecavatar.vecavatar_compile(
                "x", rig(), cues(), 0)
        with self.assertRaises(ValueError):
            vecavatar.vecavatar_compile(
                "x", rig(), cues(), 8.0, fps=0)
        rg = rig()
        rg["visemes"][0]["mouth_open"] = 2
        with self.assertRaises(ValueError):
            self.compile(rg)
        cu = cues()
        cu[0] = dict(cu[0], kind="dance")
        with self.assertRaises(ValueError):
            self.compile(cu=cu)
        with self.assertRaises(ValueError):
            self.compile(captions=[{"start_s": 2,
                                    "end_s": 1,
                                    "text": "x"}])

    def test_svg_chapters_manifest_png(self):
        args = ("dawn-demo", rig(), cues(), 8.0)
        kw = {"captions": captions()}
        self.assertEqual(
            hashlib.sha256(vecavatar.vecavatar_svg_text(
                *args, **kw).encode()).hexdigest(),
            PEN_SVG_SHA)
        self.assertEqual(
            hashlib.sha256(
                vecavatar.vecavatar_chapters_text(
                    *args, **kw).encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        self.assertEqual(
            hashlib.sha256(
                vecavatar.vecavatar_manifest_text(
                    *args, **kw).encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        self.assertEqual(
            hashlib.sha256(vecavatar.vecavatar_png_bytes(
                *args, **kw)).hexdigest(),
            PNG_SHA)

    def test_coarticulation_blend(self):
        frame = self.compile()["frames"][30]
        self.assertEqual(frame["blend"],
                         {"open": 0.5, "wide": 0.5})
        plain = self.compile(
            coarticulation_s=0.0)["frames"][30]
        self.assertEqual(plain["blend"],
                         {"wide": 1.0})

    def test_gesture_easing_midpoint(self):
        state = vecavatar.vecavatar_at(
            "dawn-demo", rig(), cues(), 8.0, 0.5,
            captions=captions())
        self.assertEqual(state["gesture"], "wave")
        self.assertTrue(
            -140.0 < state["angles"]["arm_r"] < -10.0)


class VecavatarGateTests(unittest.TestCase):
    def report(self, **over):
        return vecavatar.vecavatar_report(
            vecavatar.vecavatar_plan(bundle(**over)))

    def test_good_pen_sha(self):
        report = self.report()
        self.assertEqual(report_sha(report),
                         PEN_GOOD_SHA)
        self.assertTrue(report["vecavatar_ready"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)

    def test_bad_pen_sha(self):
        cu = cues()
        cu[7] = dict(cu[7], end_s=9.5)
        report = self.report(licence="Other", cues=cu)
        self.assertEqual(report_sha(report),
                         PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            report["facts"]["sha256"],
            PEN_BAD_FACTS_SHA)
        self.assertFalse(report["vecavatar_ready"])

    def test_warn_pen_sha(self):
        rg, cu = rig(), cues()
        for item in (rg["parts"] + rg["visemes"]
                     + rg["gestures"] + cu):
            item["label"] = ""
        report = self.report(rig=rg, cues=cu)
        self.assertEqual(report_sha(report),
                         PEN_WARN_SHA)
        self.assertEqual(
            report["facts"]["sha256"],
            PEN_WARN_FACTS_SHA)
        self.assertTrue(report["vecavatar_ready"])

    def test_board_status_and_failed(self):
        report = self.report(board={},
                             status="failed")
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("vecavatar-board-undeclared",
                      codes)
        self.assertIn("vecavatar-output-failed", codes)
        report = self.report(status="weird")
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("vecavatar-status-unknown",
                      codes)

    def test_empty_duplicate_block(self):
        report = self.report(rig={}, cues=[])
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("vecavatar-no-rig", codes)
        self.assertIn("vecavatar-no-cues", codes)
        cu = cues() + [dict(cues()[0])]
        report = self.report(cues=cu)
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("vecavatar-duplicate-id", codes)

    def test_unknown_caption_block(self):
        cu = cues()
        cu[0] = dict(cu[0], viseme="nope")
        report = self.report(cues=cu, captions=[])
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("vecavatar-unknown-viseme",
                      codes)
        self.assertIn("vecavatar-caption-coverage",
                      codes)

    def test_unused_apex_blink_warn(self):
        rg = rig()
        rg["visemes"].append(
            {"id": "extra", "label": "extra",
             "mouth_open": 0.1, "mouth_width": 0.1})
        cu = cues()
        cu[8] = dict(cu[8], start_s=0.5, end_s=2.5)
        report = self.report(rig=rg, cues=cu,
                             max_blink_gap_s=2.0)
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("vecavatar-unused-viseme", codes)
        self.assertIn("vecavatar-apex-misaligned",
                      codes)
        self.assertIn("vecavatar-blink-gap", codes)

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = vecavatar.vecavatar_report(
            vecavatar.vecavatar_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("vecavatar-rendered-mismatch",
                      codes)
        self.assertFalse(report["vecavatar_ready"])

    def test_waiver_exact_code_reason(self):
        cu = cues()
        cu[7] = dict(cu[7], end_s=9.5)
        report = self.report(
            cues=cu,
            accepted=[{"code": "vecavatar-outside",
                       "reason": "known tail"}])
        self.assertEqual(report["waived"],
                         ["vecavatar-outside"])
        self.assertTrue(report["vecavatar_ready"])
        report = self.report(
            cues=cu,
            accepted=[{"code": "vecavatar-outside"}])
        self.assertFalse(report["vecavatar_ready"])

    def test_check_foreign_coverage(self):
        plan = vecavatar.vecavatar_plan(bundle())
        check = vecavatar.vecavatar_check(plan)
        self.assertEqual(
            check["coverage"]["guarantees"],
            ["declared", "rigged", "voiced",
             "gestured", "alive", "captioned",
             "rendered"])
        self.assertEqual(
            vecavatar.vecavatar_coverage()["enforced"],
            7)


class VecavatarHandlerTests(unittest.TestCase):
    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = vecavatar.HANDLERS["film.vecavatar"](
            data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["vecavatar_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = vecavatar.HANDLERS["film.vecavatar"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.vecavatar")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            vecavatar.HANDLERS["film.vecavatar"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/vecavatar_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 248)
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
            report_sha(demo["vecavatar_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["vecavatar_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["vecavatar_failure"]),
            PEN_BAD_SHA)


class VecavatarRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 277)
        self.assertIn("film.vecavatar", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "أفاتار متجهي هيكل فيزيم إيماءة رمشة "
            "vecavatar vector avatar rig viseme "
            "gesture blink apex")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.vecavatar", ids)


if __name__ == "__main__":
    unittest.main()
