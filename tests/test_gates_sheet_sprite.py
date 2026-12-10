"""اختبارات جدول اللقطات ومانيفست السبرايت (gates_sheet_sprite)."""
import copy
import unittest

from white_rose import gates_sheet_sprite as gs


def sheet():
    return {
        "logline": "وردة تتفتح عند الفجر",
        "total_seconds": 12,
        "palette": ["#1b2a4a", "#f4e3c1", "#c0392b"],
        "dialogue": "صباح النور",
        "shots": [
            {"name": "افتتاح", "start": 0, "seconds": 4, "drawings": 3},
            {"name": "تفتّح", "start": 4, "seconds": 5, "drawings": 40,
             "sakuga": True, "exposure": "ones",
             "fast_on_ones": ["بتلات"]},
            {"name": "خاتمة", "start": 9, "seconds": 3, "drawings": 2},
        ],
    }


def measured(sh=None):
    sh = sh or sheet()
    return {
        "status": "completed",
        "dialogue_spoken": sh["dialogue"],
        "shots": [
            {"name": "افتتاح", "seconds": 4, "drawings": 3,
             "hexes_used": ["#1b2a4a", "#f4e3c1"]},
            {"name": "تفتّح", "seconds": 5, "drawings": 40,
             "hexes_used": ["#c0392b"]},
            {"name": "خاتمة", "seconds": 3, "drawings": 2,
             "hexes_used": ["#1b2a4a"]},
        ],
    }


def shot_plan(sh=None, meas=None, accepted=None):
    return gs.shot_sheet_plan({
        "film": {"name": "فجر الوردة"}, "sheet": sh or sheet(),
        "measured": meas if meas is not None else measured(sh),
        "accepted": accepted or []})


def codes(plan):
    return [f["code"] for f in plan["findings"]]


class ScheduleTests(unittest.TestCase):
    def test_schedule_expands_frames_and_seconds(self):
        sched = gs.shot_sheet_schedule(sheet(), fps=12)
        self.assertEqual(sched["frame_count"], 144)
        self.assertEqual(sched["total_seconds"], 12)
        self.assertEqual(len(sched["per_second"]), 12)
        self.assertTrue(all(s["frames"] == 12
                            for s in sched["per_second"]))
        hero = [f for f in sched["frames"] if f["hero"]]
        self.assertEqual(len(hero), 60)
        self.assertTrue(all(f["exposure"] == 1 for f in hero))
        self.assertEqual(hero[0]["fast_on_ones"], ["بتلات"])
        opening = [f for f in sched["frames"] if f["shot"] == "افتتاح"]
        self.assertTrue(all(f["exposure"] == 2 for f in opening))
        self.assertEqual({f["drawing"] for f in opening}, {0, 1, 2})
        self.assertEqual(sched["frames"][0]["t"], 0.0)
        self.assertAlmostEqual(sched["frames"][-1]["t"], 11 + 11 / 12,
                               places=5)

    def test_schedule_derives_missing_starts(self):
        sh = sheet()
        for s in sh["shots"]:
            del s["start"]
        sched = gs.shot_sheet_schedule(sh, fps=10)
        starts = {}
        for f in sched["frames"]:
            starts.setdefault(f["shot"], f["t"])
        self.assertEqual(starts,
                         {"افتتاح": 0.0, "تفتّح": 4.0, "خاتمة": 9.0})

    def test_schedule_rejects_bad_input(self):
        for bad in ({"shots": []}, {"shots": [{"name": "x"}]},
                    sheet()):
            with self.assertRaises(ValueError):
                gs.shot_sheet_schedule(bad, fps=0 if bad is not sheet()
                                       else 61)
        sh = sheet()
        sh["shots"][0]["exposure"] = "threes"
        with self.assertRaises(ValueError):
            gs.shot_sheet_schedule(sh)
        sh = sheet()
        sh["shots"][0]["drawings"] = True
        with self.assertRaises(ValueError):
            gs.shot_sheet_schedule(sh)


class ShotSheetGateTests(unittest.TestCase):
    def test_clean_sheet_ready(self):
        plan = shot_plan()
        self.assertTrue(plan["ok"], plan["findings"])
        self.assertTrue(plan["shot_sheet_ready"])
        self.assertTrue(plan["shot_sheet_verified"])
        self.assertEqual(plan["facts"]["total_seconds"], 12.0)
        self.assertEqual(plan["facts"]["hero_shots"], 1)
        self.assertAlmostEqual(plan["facts"]["hero_share"], 5 / 12,
                               places=5)
        self.assertEqual(plan["facts"]["max_nonhero_drawings"], 3)
        report = gs.shot_sheet_report(plan)
        self.assertEqual(report["by_code"], {})
        self.assertIn("shot_sheet_ready=True", report["text"])
        cov = gs.shot_sheet_coverage()
        self.assertEqual((cov["total"], cov["enforced"]), (6, 6))

    def test_unknown_total_and_sum_mismatch(self):
        sh = sheet()
        sh["total_seconds"] = 10
        plan = shot_plan(sh)
        self.assertIn("shot-sheet-runtime-total", codes(plan))
        self.assertFalse(plan["shot_sheet_ready"])
        sh = sheet()
        sh["shots"][2]["seconds"] = 2  # المجموع 11 لا 12
        sh["shots"][2]["start"] = 9
        meas = measured()
        meas["shots"][2]["seconds"] = 2
        self.assertIn("shot-sheet-runtime-total",
                      codes(shot_plan(sh, meas)))

    def test_time_tolerance_boundary(self):
        sh = sheet()
        sh["shots"][2]["seconds"] = 3.04  # داخل تسامح 0.05
        meas = measured()
        meas["shots"][2]["seconds"] = 3.04
        self.assertNotIn("shot-sheet-runtime-total",
                         codes(shot_plan(sh, meas)))
        sh["shots"][2]["seconds"] = 3.06  # خارجه
        meas["shots"][2]["seconds"] = 3.06
        self.assertIn("shot-sheet-runtime-total",
                      codes(shot_plan(sh, meas)))

    def test_gap_and_hero_count(self):
        sh = sheet()
        sh["shots"][1]["start"] = 4.5
        self.assertIn("shot-sheet-runtime-gap", codes(shot_plan(sh)))
        sh = sheet()
        sh["shots"][0]["sakuga"] = True
        self.assertIn("shot-sheet-hero-count", codes(shot_plan(sh)))
        sh = sheet()
        del sh["shots"][1]["sakuga"]
        sh["shots"][1]["drawings"] = 3
        meas = measured()
        meas["shots"][1]["drawings"] = 3
        self.assertIn("shot-sheet-hero-count",
                      codes(shot_plan(sh, meas)))

    def test_hero_dominant_warns_and_blocks_ready(self):
        sh = sheet()
        sh["shots"] = [
            {"name": "افتتاح", "start": 0, "seconds": 2, "drawings": 2},
            {"name": "تفتّح", "start": 2, "seconds": 8, "drawings": 60,
             "sakuga": True},
            {"name": "خاتمة", "start": 10, "seconds": 2, "drawings": 2},
        ]
        meas = {"status": "completed", "dialogue_spoken": "صباح النور",
                "shots": [
                    {"name": "افتتاح", "seconds": 2, "drawings": 2,
                     "hexes_used": ["#1b2a4a"]},
                    {"name": "تفتّح", "seconds": 8, "drawings": 60,
                     "hexes_used": ["#f4e3c1", "#c0392b"]},
                    {"name": "خاتمة", "seconds": 2, "drawings": 2,
                     "hexes_used": []}]}
        plan = shot_plan(sh, meas)
        self.assertTrue(plan["ok"])  # تحذير فقط
        self.assertIn("shot-sheet-hero-dominant", codes(plan))
        self.assertFalse(plan["shot_sheet_ready"])
        waived = shot_plan(sh, meas, accepted=[
            {"code": "shot-sheet-hero-dominant",
             "reason": "الفيلم كله لحظة التفتّح"}])
        self.assertEqual(waived["waived"], ["shot-sheet-hero-dominant"])
        self.assertEqual(waived["findings"], [])
        self.assertFalse(waived["shot_sheet_ready"])  # القياس لا يُعفى

    def test_drawings_budget_and_palette(self):
        meas = measured()
        meas["shots"][0]["drawings"] = 4  # فوق حد 3 لغير البطل
        self.assertIn("shot-sheet-drawings-budget",
                      codes(shot_plan(meas=meas)))
        meas = measured()
        meas["shots"][0]["hexes_used"] = ["#00ff00"]
        plan = shot_plan(meas=meas)
        self.assertIn("shot-sheet-palette-outside", codes(plan))
        self.assertEqual(plan["facts"]["outside_hexes"], ["#00ff00"])

    def test_dialogue_status_and_measured_mismatch(self):
        meas = measured()
        meas["dialogue_spoken"] = "صباح الخير"
        self.assertIn("shot-sheet-dialogue-verbatim",
                      codes(shot_plan(meas=meas)))
        meas = measured()
        meas["status"] = "failed"
        self.assertIn("shot-sheet-output-failed",
                      codes(shot_plan(meas=meas)))
        meas = measured()
        meas["shots"] = meas["shots"][:2]
        plan = shot_plan(meas=meas)
        self.assertIn("shot-sheet-measured-mismatch", codes(plan))
        self.assertFalse(plan["complete"])

    def test_accepted_needs_code_and_reason(self):
        plan = shot_plan(accepted=[{"code": "shot-sheet-hero-dominant"}])
        self.assertIn("shot-sheet-accept-no-reason", codes(plan))
        plan = shot_plan(accepted=[
            {"code": "shot-sheet-nope", "reason": "سبب"}])
        self.assertIn("shot-sheet-accept-unknown-code", codes(plan))

    def test_handler_sheet_and_bundle_modes(self):
        out = gs.HANDLERS["film.shot_sheet"]({"sheet": sheet(),
                                              "fps": 12})
        self.assertEqual(out["capability"], "film.shot_sheet")
        self.assertEqual(out["mode"], "planning")
        self.assertEqual(out["schedule"]["frame_count"], 144)
        self.assertTrue(out["shot_sheet_ready"], out["findings"])
        bare = gs.HANDLERS["film.shot_sheet"](sheet())
        self.assertTrue(bare["ok"], bare["findings"])
        full = gs.HANDLERS["film.shot_sheet"](
            {"sheet": sheet(), "measured": measured(),
             "film": {"name": "فجر الوردة"}})
        self.assertEqual(full["mode"], "measured")
        self.assertTrue(full["shot_sheet_ready"])
        broken = gs.HANDLERS["film.shot_sheet"]({"sheet": {"shots": []}})
        self.assertIsNone(broken["schedule"])
        self.assertFalse(broken["ok"])


# ------------------------------------------------------------- السبرايت

def compile_input():
    return {
        "image": "rose.png", "width": 256, "height": 128,
        "frames": [
            {"name": "برعم", "x": 0, "y": 0, "width": 64, "height": 64,
             "pivot": [0.5, 0.9]},
            {"name": "نصف", "x": 64, "y": 0, "width": 64, "height": 64,
             "pivot": [0.5, 0.88]},
            {"name": "تفتّح", "x": 128, "y": 0, "width": 64,
             "height": 64, "pivot": [0.5, 0.86]},
            {"name": "سكون", "x": 192, "y": 0, "width": 64,
             "height": 64, "pivot": [0.5, 0.9]},
        ],
        "animations": [
            {"name": "bloom", "fps": 8, "loop": False,
             "frames": [{"frame": "برعم", "hold": 4}, "نصف",
                        {"frame": "تفتّح", "hold": 6}]},
            {"name": "idle", "fps": 4, "loop": True,
             "frames": ["سكون", "برعم"]},
        ],
    }


def manifest():
    data = compile_input()
    return gs.sprite_manifest_compile(data["image"], data["width"],
                                      data["height"], data["frames"],
                                      data["animations"])


def sprite_plan(man=None, meas=None, accepted=None):
    man = man if man is not None else manifest()
    if meas is None:
        meas = {"status": "completed",
                "image_size": man["meta"]["size"],
                "frames_present": sorted(man["frames"])}
    return gs.sprite_manifest_plan({
        "film": {"name": "فجر الوردة"}, "manifest": man,
        "measured": meas, "accepted": accepted or []})


class SpriteCompileTests(unittest.TestCase):
    def test_compile_builds_player_manifest(self):
        man = manifest()
        self.assertEqual(man["meta"], {"image": "rose.png",
                                       "size": [256, 128]})
        self.assertEqual(man["frames"]["نصف"]["rect"], [64, 0, 64, 64])
        bloom = man["animations"]["bloom"]
        self.assertEqual([e["frame"] for e in bloom["timeline"]],
                         ["برعم", "نصف", "تفتّح"])
        self.assertEqual([e["start"] for e in bloom["timeline"]],
                         [0.0, 0.5, 0.625])
        self.assertEqual(bloom["total_seconds"], 1.375)
        self.assertTrue(man["animations"]["idle"]["loop"])

    def test_compile_accepts_rect_field(self):
        man = gs.sprite_manifest_compile(
            "a.png", 64, 64,
            [{"name": "f1", "rect": [0, 0, 32, 32]},
             {"name": "f2", "rect": [32, 0, 32, 32]}],
            [{"name": "go", "fps": 12, "frames": ["f1", "f2"]}])
        self.assertEqual(man["frames"]["f1"]["pivot"], [0.5, 0.5])

    def test_compile_rejects_bad_input(self):
        data = compile_input()
        bad_calls = [
            ("", 256, 128, data["frames"], data["animations"]),
            ("rose.png", 0, 128, data["frames"], data["animations"]),
            ("rose.png", 256, 128, [], data["animations"]),
            ("rose.png", 256, 128, data["frames"], []),
        ]
        for args in bad_calls:
            with self.assertRaises(ValueError):
                gs.sprite_manifest_compile(*args)
        dup = copy.deepcopy(data)
        dup["frames"][1]["name"] = "برعم"
        with self.assertRaises(ValueError):
            gs.sprite_manifest_compile(dup["image"], dup["width"],
                                       dup["height"], dup["frames"],
                                       dup["animations"])
        ghost = copy.deepcopy(data)
        ghost["animations"][0]["frames"] = ["شبح"]
        with self.assertRaises(ValueError):
            gs.sprite_manifest_compile(ghost["image"], ghost["width"],
                                       ghost["height"], ghost["frames"],
                                       ghost["animations"])


class SpriteGateTests(unittest.TestCase):
    def test_clean_manifest_ready(self):
        plan = sprite_plan()
        self.assertTrue(plan["ok"], plan["findings"])
        self.assertTrue(plan["sprite_manifest_ready"])
        self.assertEqual(plan["facts"]["frames"], 4)
        self.assertEqual(plan["facts"]["totals"]["bloom"], 1.375)
        self.assertLess(plan["facts"]["max_pivot_drift"], 0.15)
        report = gs.sprite_manifest_report(plan)
        self.assertIn("sprite_manifest_ready=True", report["text"])
        cov = gs.sprite_manifest_coverage()
        self.assertEqual((cov["total"], cov["enforced"]), (6, 6))

    def test_overlap_and_outside_rects(self):
        man = manifest()
        man["frames"]["نصف"]["rect"] = [32, 0, 64, 64]  # يتداخل برعم
        plan = sprite_plan(man)
        self.assertIn("sprite-manifest-rect-overlap", codes(plan))
        self.assertEqual(plan["facts"]["overlap_pairs"],
                         [["برعم", "نصف"]])
        man = manifest()
        man["frames"]["سكون"]["rect"] = [220, 0, 64, 64]  # 284 > 256
        self.assertIn("sprite-manifest-rect-outside",
                      codes(sprite_plan(man)))
        # حافة ملاصقة بلا تداخل ليست تداخلًا
        self.assertNotIn("sprite-manifest-rect-overlap",
                         codes(sprite_plan()))

    def test_fps_and_total_honesty(self):
        man = manifest()
        man["animations"]["bloom"]["fps"] = 61
        self.assertIn("sprite-manifest-fps-invalid",
                      codes(sprite_plan(man)))
        man = manifest()
        man["animations"]["bloom"]["fps"] = 60  # الحد نفسه صادق
        self.assertNotIn("sprite-manifest-fps-invalid",
                         codes(sprite_plan(man)))
        man = manifest()
        man["animations"]["bloom"]["total_seconds"] = 2.0
        self.assertIn("sprite-manifest-total-mismatch",
                      codes(sprite_plan(man)))
        man = manifest()
        man["animations"]["bloom"]["timeline"][1]["start"] = 0.9
        self.assertIn("sprite-manifest-timeline-broken",
                      codes(sprite_plan(man)))

    def test_pivot_drift_thresholds(self):
        def with_pivot(y):
            man = manifest()
            man["frames"]["تفتّح"]["pivot"] = [0.5, y]
            return sprite_plan(man)
        # انحراف عن أول مرتكز (0.9): 0.20 تحذير، 0.40 خطأ
        warn = with_pivot(0.70)
        drift = [f for f in warn["findings"]
                 if f["code"] == "sprite-manifest-pivot-drift"]
        self.assertEqual([f["severity"] for f in drift], ["warning"])
        self.assertFalse(warn["sprite_manifest_ready"])
        err = with_pivot(0.50)
        drift = [f for f in err["findings"]
                 if f["code"] == "sprite-manifest-pivot-drift"]
        self.assertEqual([f["severity"] for f in drift], ["error"])
        # حدود دقيقة على محور x (قيم float نظيفة): 0.15 بالضبط
        # لا تحذير، 0.35 بالضبط تحذير لا خطأ
        def with_x(x):
            man = manifest()
            for frame in man["frames"].values():
                frame["pivot"] = [0.0, 0.5]
            man["frames"]["تفتّح"]["pivot"] = [x, 0.5]
            return sprite_plan(man)
        self.assertNotIn("sprite-manifest-pivot-drift",
                         codes(with_x(0.15)))
        edge = [f for f in with_x(0.35)["findings"]
                if f["code"] == "sprite-manifest-pivot-drift"]
        self.assertEqual([f["severity"] for f in edge], ["warning"])
        man = manifest()
        man["frames"]["برعم"]["pivot"] = [1.2, 0.5]
        self.assertIn("sprite-manifest-pivot-outside",
                      codes(sprite_plan(man)))

    def test_refs_unused_and_measured_match(self):
        man = manifest()
        man["animations"]["idle"]["timeline"][0]["frame"] = "شبح"
        self.assertIn("sprite-manifest-frame-ref-missing",
                      codes(sprite_plan(man)))
        man = manifest()
        man["frames"]["زائد"] = {"rect": [0, 64, 64, 64],
                                 "pivot": [0.5, 0.5]}
        plan = sprite_plan(man)
        self.assertIn("sprite-manifest-frames-unused", codes(plan))
        self.assertEqual(plan["facts"]["unused_frames"], ["زائد"])
        meas = {"status": "completed", "image_size": [128, 128],
                "frames_present": sorted(manifest()["frames"])}
        self.assertIn("sprite-manifest-measured-size",
                      codes(sprite_plan(meas=meas)))
        meas = {"status": "completed", "image_size": [256, 128],
                "frames_present": ["برعم"]}
        plan = sprite_plan(meas=meas)
        self.assertIn("sprite-manifest-measured-frames", codes(plan))
        self.assertFalse(plan["complete"])

    def test_accepted_and_handler_modes(self):
        man = manifest()
        man["meta"]["size"] = [250, 128]  # NPOT تحذير + rect خارج؟ لا
        man["frames"]["سكون"]["rect"] = [186, 0, 64, 64]
        plan = sprite_plan(man, accepted=[
            {"code": "sprite-manifest-npot",
             "reason": "المشغّل المستهدف يقبل NPOT"}])
        self.assertEqual(plan["waived"], ["sprite-manifest-npot"])
        bad = sprite_plan(accepted=[{"code": "sprite-manifest-npot"}])
        self.assertIn("sprite-manifest-accept-no-reason", codes(bad))

        out = gs.HANDLERS["film.sprite_manifest"](compile_input())
        self.assertEqual(out["capability"], "film.sprite_manifest")
        self.assertEqual(out["mode"], "compile")
        self.assertTrue(out["sprite_manifest_ready"], out["findings"])
        self.assertEqual(out["manifest"]["meta"]["image"], "rose.png")
        full = gs.HANDLERS["film.sprite_manifest"]({
            "manifest": manifest(),
            "measured": {"status": "completed",
                         "image_size": [256, 128],
                         "frames_present": sorted(manifest()["frames"])},
            "film": {"name": "فجر الوردة"}})
        self.assertEqual(full["mode"], "measured")
        self.assertTrue(full["sprite_manifest_ready"])
        with self.assertRaises(ValueError):
            gs.HANDLERS["film.sprite_manifest"]({"nope": 1})

    def test_registry_shape(self):
        self.assertEqual(set(gs.HANDLERS),
                         {"film.shot_sheet", "film.sprite_manifest"})
        self.assertEqual(set(gs.INFO), set(gs.HANDLERS))
        for purpose, inputs in gs.INFO.values():
            self.assertTrue(purpose and inputs)


if __name__ == "__main__":
    unittest.main()
