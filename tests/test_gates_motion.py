"""اختبارات بوابات الحركة والأداء (white_rose.gates_motion)."""
import copy
import json
import unittest

from white_rose import gates_motion as gm


def codes(result):
    return [f["code"] for f in result["findings"]]


def seek_ok():
    return {"film": {"name": "مشهد"},
            "scene": {"seed": 7, "fps": 24, "duration": 2.0,
                      "frame_count": 48, "ready": True,
                      "fonts_loaded": True,
                      "forbidden_sources": [], "loop": True,
                      "cuts": [1.0]},
            "pure": {"a": 0.5, "b": 1.5, "identical": True},
            "pops": [{"t": 0.5, "diff": 0.10, "on_beat": True},
                     {"t": 1.0, "diff": 0.90, "on_beat": False}],
            "flashes": [],
            "loop_seam": {"pos_diff": 0.05, "vel_in": 1.0,
                          "vel_out": 1.05}}


def cartoon_ok():
    return {"film": {"name": "مشهد"},
            "scene": {"grid": "twos", "fps": 24,
                      "duration": 2.0, "frame_count": 48},
            "keys": [{"t": 0.0, "pose": "a"},
                     {"t": 0.5, "pose": "b"},
                     {"t": 1.0, "pose": "c"}],
            "holds": [{"start": 0.0, "duration": 0.5,
                       "moving": True}],
            "smears": [{"t": 0.25, "duration": 1.0 / 12}],
            "spacings": [{"from": 0.0, "to": 0.5,
                          "ease": "ease-out"},
                         {"from": 0.5, "to": 1.0,
                          "ease": "ease-in"}],
            "moves": [{"from": 0.5, "to": 1.0, "distance": 0.5,
                       "anticipation": True,
                       "anticipation_t": 0.4}]}


def lip_ok():
    return {"film": {"name": "مشهد"},
            "character": {"name": "بطلة",
                          "visemes": list(gm.LIP_VISEMES)},
            "scene": {"fps": 24, "duration": 1.99,
                      "frame_count": 48},
            "words": [{"word": "سلام", "start": 0.2, "end": 0.6},
                      {"word": "نور", "start": 1.0, "end": 1.4}],
            "vowels": [{"start": 0.2, "end": 0.4, "vowel": "ا"},
                       {"start": 0.4, "end": 0.6, "vowel": "i"},
                       {"start": 1.0, "end": 1.2, "vowel": "u"}],
            "mouth": [{"start": 0.0, "end": 0.2,
                       "viseme": "closed"},
                      {"start": 0.2, "end": 0.4,
                       "viseme": "open"},
                      {"start": 0.4, "end": 0.6,
                       "viseme": "wide"},
                      {"start": 0.6, "end": 1.0,
                       "viseme": "closed"},
                      {"start": 1.0, "end": 1.2,
                       "viseme": "round"},
                      {"start": 1.2, "end": 1.4,
                       "viseme": "teeth"},
                      {"start": 1.4, "end": 1.99,
                       "viseme": "closed"}],
            "silence": [{"start": 0.6, "end": 1.0}],
            "blinks": [{"start": 0.9, "end": 1.05},
                       {"start": 1.6, "end": 1.75}]}


def expr_ok():
    mouths = {"eyes_closed": (0.05, 0.45),
              "mouth_closed": (0.05, 0.45),
              "mouth_a": (0.85, 0.70), "mouth_i": (0.35, 0.85),
              "mouth_u": (0.20, 0.45), "mouth_e": (0.55, 0.80),
              "mouth_o": (0.60, 0.45)}
    sheets = [{"name": n,
               "eye_open": 0.05 if n == "eyes_closed" else 0.9,
               "mouth_open": mouths[n][0],
               "mouth_width": mouths[n][1],
               "eye_x": 0.5, "eye_y": 0.4,
               "mouth_x": 0.5, "mouth_y": 0.65}
              for n in gm.EXPR_NAMES]
    return {"film": {"name": "مشهد"},
            "character": {"name": "بطلة"}, "sheets": sheets,
            "vowels": [{"vowel": "a"}, {"vowel": "ي"}],
            "used": list(gm.EXPR_NAMES)}


def viseme_ok():
    return {"film": {"name": "مشهد"},
            "character": {"name": "بطلة"}, "duration": 2.0,
            "channels": [
                {"viseme": "aa",
                 "keyframes": [[0, 0], [0.5, 0.8], [1.0, 0.1],
                               [1.5, 0.7], [2.0, 0]]},
                {"viseme": "sil",
                 "keyframes": [[0, 1], [0.5, 0.2], [1.0, 0.9],
                               [1.5, 0.3], [2.0, 1]]}]}


def avatar_ok():
    return {"film": {"name": "مشهد"},
            "package": {"name": "بطلة", "version": "1",
                        "format": "purupuru"},
            "character": {"name": "بطلة"},
            "canvas": {"width": 512, "height": 512},
            "expressions": [{"name": n, "file": n + ".png",
                             "width": 512, "height": 512}
                            for n in gm.AVATAR_EXPRESSIONS],
            "hair": {"front": {"file": "front.png",
                               "width": 512, "height": 512},
                     "back": {"file": "back.png",
                              "width": 512, "height": 512}},
            "items": [{"name": "شريط", "file": "ribbon.png"}],
            "settings": {"face_centre": [0.5, 0.45],
                         "eye_left": [0.4, 0.4],
                         "eye_right": [0.6, 0.4],
                         "nose": [0.5, 0.55],
                         "mouth": [0.5, 0.65],
                         "chin": [0.5, 0.78],
                         "neck_pivot": [0.5, 0.85]},
            "used": list(gm.AVATAR_EXPRESSIONS), "external": []}


def two_view_ok():
    return {"motion": {"name": "تلويح", "views": {
                "front": {"frames": 3,
                          "bones": {"arm": [0, 10, 20],
                                    "leg": [5, 5, 5]}},
                "side": {"frames": 3,
                         "bones": {"arm": [1, 11, 19],
                                   "leg": [6, 4, 6]}}}},
            "review": {"film": "review.mp4",
                       "status": "approved", "reviewer": "المالك"},
            "previous": {"decision": "pass",
                         "regenerated": False}}


def style_ok():
    return {"film": {"name": "مشهد"},
            "kit": {"style": "حبر دافئ", "line_weight": 3,
                    "line_weight_range": [1, 5],
                    "palette": [[250, 245, 230], [30, 30, 40],
                                [200, 40, 50]],
                    "typography": {"title": "Amiri",
                                   "body": "Amiri"},
                    "motion": {"easing": "ease-out",
                               "max_speed": 1.0}},
            "measured": {"colours": [{"rgb": [248, 243, 228],
                                      "share": 0.7},
                                     {"rgb": [205, 45, 52],
                                      "share": 0.3}],
                         "fonts": {"title": "Amiri",
                                   "body": "Amiri"},
                         "motion": {"easing": "ease-out",
                                    "max_speed": 0.5},
                         "line_weight": 3},
            "critique": {"notes": [{"rule": "palette",
                                    "change": "تفتيح",
                                    "fixed": True}],
                         "status": "approved",
                         "reviewer": "المالك"},
            "learning": {"changed": ["palette"],
                         "retried": [], "first": False},
            "previous": {"decision": "pass",
                         "regenerated": False}}


class RegistryTests(unittest.TestCase):
    def test_eight_capabilities_jsonable(self):
        self.assertEqual(len(gm.HANDLERS), 8)
        self.assertEqual(set(gm.HANDLERS), set(gm.INFO))
        for payload in (seek_ok(), cartoon_ok(), lip_ok(),
                        expr_ok(), viseme_ok(), avatar_ok(),
                        two_view_ok(), style_ok()):
            json.dumps(payload, ensure_ascii=False)

    def test_non_dict_raises(self):
        with self.assertRaises(ValueError):
            gm.HANDLERS["motion.seek_t"]([])


class SeekTests(unittest.TestCase):
    def test_ships(self):
        r = gm.seek_t(seek_ok())
        self.assertTrue(r["ok"] and r["ready"], r["findings"])
        self.assertEqual(r["warnings"], 0)

    def test_pop_and_flash_block(self):
        d = seek_ok()
        d["pops"] = [{"t": 0.5, "diff": 0.31}]
        d["flashes"] = [{"t": 1.5}]
        r = gm.seek_t(d)
        self.assertFalse(r["ready"])
        self.assertIn("seek-t-pop", codes(r))
        self.assertIn("seek-t-flash", codes(r))

    def test_pop_warn_threshold(self):
        d = seek_ok()
        d["pops"] = [{"t": 0.5, "diff": 0.20}]
        r = gm.seek_t(d)
        self.assertTrue(r["ready"])
        self.assertIn("seek-t-pop-warn", codes(r))

    def test_forbidden_and_unproven(self):
        d = seek_ok()
        d["scene"]["forbidden_sources"] = ["Date"]
        d["pure"] = {}
        r = gm.seek_t(d)
        self.assertIn("seek-t-forbidden-source", codes(r))
        self.assertIn("seek-t-pure-unproven", codes(r))
        self.assertFalse(r["ready"])

    def test_seam_velocity_and_waiver(self):
        d = seek_ok()
        d["loop_seam"]["vel_out"] = 1.5
        self.assertIn("seek-t-loop-vel", codes(gm.seek_t(d)))
        d["accepted"] = [{"code": "seek-t-loop-vel",
                          "reason": "لفة مقصودة"}]
        r = gm.seek_t(d)
        self.assertTrue(r["ready"], r["findings"])
        self.assertEqual(r["waived"], ["seek-t-loop-vel"])

    def test_invalid_waiver(self):
        d = seek_ok()
        d["accepted"] = [{"code": "seek-t-pop", "reason": "x"}]
        r = gm.seek_t(d)
        self.assertIn("seek-t-accept-unknown-code", codes(r))
        self.assertFalse(r["ok"])


class CartoonTests(unittest.TestCase):
    def test_ships(self):
        r = gm.cartoon_timing(cartoon_ok())
        self.assertTrue(r["ready"], r["findings"])
        self.assertEqual(r["warnings"], 0)

    def test_key_off_grid_blocks(self):
        d = cartoon_ok()
        d["keys"][1]["t"] = 0.54
        d["spacings"] = [{"from": 0.0, "to": 0.54,
                          "ease": "linear"},
                         {"from": 0.54, "to": 1.0,
                          "ease": "linear"}]
        r = gm.cartoon_timing(d)
        self.assertIn("cartoon-timing-key-off-grid", codes(r))
        self.assertFalse(r["ready"])

    def test_mixed_needs_step_frames(self):
        d = cartoon_ok()
        d["scene"]["grid"] = "mixed"
        r = gm.cartoon_timing(d)
        self.assertIn("cartoon-timing-no-key-step", codes(r))

    def test_smear_and_anticipation(self):
        d = cartoon_ok()
        d["smears"] = [{"t": 0.25, "duration": 0.25}]
        d["moves"][0]["anticipation"] = False
        r = gm.cartoon_timing(d)
        self.assertIn("cartoon-timing-smear-length", codes(r))
        self.assertIn("cartoon-timing-no-anticipation", codes(r))

    def test_still_hold_warns_and_bad_ease(self):
        d = cartoon_ok()
        d["scene"]["duration"] = 4.0
        d["scene"]["frame_count"] = 96
        d["holds"] = [{"start": 1.0, "duration": 2.5,
                       "moving": False}]
        d["spacings"][0]["ease"] = "bounce"
        r = gm.cartoon_timing(d)
        self.assertIn("cartoon-timing-still-hold", codes(r))
        self.assertIn("cartoon-timing-bad-ease", codes(r))
        self.assertFalse(r["ok"])


class LipTests(unittest.TestCase):
    def test_ships(self):
        r = gm.lip_sync(lip_ok())
        self.assertTrue(r["ready"], r["findings"])
        self.assertEqual(r["warnings"], 0)

    def test_vowel_mismatch_blocks(self):
        d = lip_ok()
        d["mouth"][1]["viseme"] = "wide"
        r = gm.lip_sync(d)
        self.assertIn("lip-sync-vowel-mismatch", codes(r))
        self.assertFalse(r["ready"])

    def test_gap_and_open_in_silence(self):
        d = lip_ok()
        d["mouth"][3]["viseme"] = "open"
        d["mouth"][-1]["end"] = 1.8
        r = gm.lip_sync(d)
        self.assertIn("lip-sync-open-in-silence", codes(r))
        self.assertIn("lip-sync-mouth-gap", codes(r))

    def test_frozen_mouth_and_blink(self):
        d = lip_ok()
        d["mouth"] = [{"start": 0.0, "end": 0.9,
                       "viseme": "closed"},
                      {"start": 0.9, "end": 2.0,
                       "viseme": "closed"}]
        d["blinks"] = [{"start": 0.5, "end": 1.1}]
        r = gm.lip_sync(d)
        self.assertIn("lip-sync-frozen-mouth", codes(r))
        self.assertIn("lip-sync-blink-duration", codes(r))

    def test_change_off_boundary(self):
        d = lip_ok()
        d["words"] = []
        d["vowels"] = [{"start": 0.2, "end": 0.4, "vowel": "a"}]
        d["mouth"][4]["start"] = 1.13
        d["mouth"][3]["end"] = 1.13
        r = gm.lip_sync(d)
        self.assertIn("lip-sync-change-off-boundary", codes(r))


class ExpressionTests(unittest.TestCase):
    def test_ships(self):
        r = gm.expression_sheet(expr_ok())
        self.assertTrue(r["ready"], r["findings"])
        self.assertEqual(r["warnings"], 0)

    def test_missing_sheet_not_waivable_ready(self):
        d = expr_ok()
        d["sheets"] = [s for s in d["sheets"]
                       if s["name"] != "mouth_o"]
        d["accepted"] = [{"code": "expression-sheet-missing",
                          "reason": "لاحقًا"}]
        r = gm.expression_sheet(d)
        self.assertTrue(r["ok"], r["findings"])
        self.assertFalse(r["ready"])

    def test_anchor_drift_and_distinct(self):
        d = expr_ok()
        for s in d["sheets"]:
            if s["name"] == "mouth_a":
                s["eye_x"] = 0.53
                s["mouth_open"], s["mouth_width"] = 0.55, 0.80
        r = gm.expression_sheet(d)
        self.assertIn("expression-sheet-anchor-drift", codes(r))
        self.assertIn("expression-sheet-not-distinct", codes(r))

    def test_vowel_box_and_eyes(self):
        d = expr_ok()
        for s in d["sheets"]:
            if s["name"] == "mouth_u":
                s["mouth_open"] = 0.60
            if s["name"] == "eyes_closed":
                s["eye_open"] = 0.5
        r = gm.expression_sheet(d)
        self.assertIn("expression-sheet-vowel-shape", codes(r))
        self.assertIn("expression-sheet-eyes-not-closed",
                      codes(r))

    def test_unused_warns(self):
        d = expr_ok()
        d["used"] = ["mouth_a"]
        r = gm.expression_sheet(d)
        self.assertTrue(r["ready"])
        self.assertIn("expression-sheet-unused", codes(r))


class VisemeTests(unittest.TestCase):
    def test_ships(self):
        r = gm.viseme_track(viseme_ok())
        self.assertTrue(r["ready"], r["findings"])
        self.assertEqual(r["warnings"], 0)

    def test_hard_cut_blocks(self):
        d = viseme_ok()
        d["channels"][0]["keyframes"] = [[0, 0], [0.05, 1],
                                         [2.0, 0]]
        r = gm.viseme_track(d)
        self.assertIn("viseme-track-hard-cut", codes(r))
        self.assertFalse(r["ready"])

    def test_redundant_keyframe(self):
        d = viseme_ok()
        d["channels"][0]["keyframes"] = [[0, 0], [1.0, 0.5],
                                         [2.0, 1.0]]
        r = gm.viseme_track(d)
        self.assertIn("viseme-track-redundant", codes(r))

    def test_not_spanning_and_unknown(self):
        d = viseme_ok()
        d["channels"][0]["keyframes"][0][0] = 0.4
        d["channels"].append({"viseme": "XX",
                              "keyframes": [[0, 0], [2, 0]]})
        r = gm.viseme_track(d)
        self.assertIn("viseme-track-not-spanning", codes(r))
        self.assertIn("viseme-track-unknown-viseme", codes(r))

    def test_flat_track_not_ready(self):
        d = viseme_ok()
        for c in d["channels"]:
            c["keyframes"] = [[0, 0.01], [2.0, 0.02]]
        r = gm.viseme_track(d)
        self.assertFalse(r["ready"])
        self.assertIn("viseme-track-unused", codes(r))


class AvatarTests(unittest.TestCase):
    def test_ships(self):
        r = gm.avatar_package(avatar_ok())
        self.assertTrue(r["ready"], r["findings"])
        self.assertEqual(r["warnings"], 0)

    def test_missing_expression_and_hair(self):
        d = avatar_ok()
        d["expressions"] = d["expressions"][:-1]
        del d["hair"]["back"]
        r = gm.avatar_package(d)
        self.assertIn("avatar-package-missing", codes(r))
        self.assertIn("avatar-package-no-back-hair", codes(r))
        self.assertFalse(r["ready"])

    def test_canvas_mismatch_and_external(self):
        d = avatar_ok()
        d["expressions"][0]["width"] = 256
        d["external"] = ["../shared.png"]
        r = gm.avatar_package(d)
        self.assertIn("avatar-package-canvas-mismatch",
                      codes(r))
        self.assertIn("avatar-package-external", codes(r))

    def test_landmark_order(self):
        d = avatar_ok()
        d["settings"]["eye_left"] = [0.7, 0.4]
        d["settings"]["mouth"] = [0.5, 0.5]
        r = gm.avatar_package(d)
        self.assertIn("avatar-package-eye-order", codes(r))
        self.assertIn("avatar-package-mouth-order", codes(r))

    def test_bad_format_version(self):
        d = avatar_ok()
        d["package"] = {"name": "x", "version": "9",
                        "format": "zip"}
        r = gm.avatar_package(d)
        self.assertIn("avatar-package-bad-format", codes(r))
        self.assertIn("avatar-package-bad-version", codes(r))


class TwoViewTests(unittest.TestCase):
    def test_ships(self):
        r = gm.two_view(two_view_ok())
        self.assertTrue(r["ready"], r["findings"])
        self.assertEqual(r["worst_bone"], "arm")
        self.assertAlmostEqual(r["rms_deg"], 1.0)

    def test_disagreement_and_rms(self):
        d = two_view_ok()
        d["motion"]["views"]["side"]["bones"]["arm"] = \
            [0, 25, 20]
        r = gm.two_view(d)
        self.assertIn("two-view-bone-disagreement", codes(r))
        self.assertIn("two-view-rms-high", codes(r))
        self.assertFalse(r["ready"])

    def test_warn_band(self):
        d = two_view_ok()
        d["motion"]["views"]["side"]["bones"] = \
            {"arm": [0, 17, 20], "leg": [5, 5, 5]}
        d["motion"]["views"]["front"]["bones"]["leg"] = \
            [5, 5, 5]
        r = gm.two_view(d)
        # worst 7 deg warns; RMS sqrt(49/6)=2.86 <= 3 ships
        self.assertIn("two-view-bone-warning", codes(r))
        self.assertTrue(r["ready"], r["findings"])

    def test_review_approval_not_waivable(self):
        d = two_view_ok()
        d["review"]["status"] = "pending"
        d["accepted"] = [{"code": "two-view-review-not-approved",
                          "reason": "مستعجل"}]
        r = gm.two_view(d)
        self.assertTrue(r["ok"], r["findings"])
        self.assertFalse(r["ready"])

    def test_fail_not_regenerated_and_mismatch(self):
        d = two_view_ok()
        d["previous"] = {"decision": "fail",
                         "regenerated": False}
        d["motion"]["views"]["side"]["frames"] = 4
        r = gm.two_view(d)
        self.assertIn("two-view-fail-not-regenerated", codes(r))
        self.assertIn("two-view-frame-mismatch", codes(r))


class StyleKitTests(unittest.TestCase):
    def test_ships(self):
        r = gm.style_kit_review(style_ok())
        self.assertTrue(r["ready"], r["findings"])
        self.assertEqual(r["warnings"], 0)
        self.assertEqual(r["unknown_colours"], 0)

    def test_unknown_colour_beyond_tol(self):
        d = style_ok()
        d["measured"]["colours"].append(
            {"rgb": [0, 200, 0], "share": 0.1})
        r = gm.style_kit_review(d)
        self.assertIn("style-kit-unknown-colour", codes(r))
        self.assertEqual(r["unknown_colours"], 1)
        self.assertFalse(r["ready"])

    def test_wrong_font_and_too_fast(self):
        d = style_ok()
        d["measured"]["fonts"]["title"] = "Arial"
        d["measured"]["motion"]["max_speed"] = 2.0
        r = gm.style_kit_review(d)
        self.assertIn("style-kit-wrong-font", codes(r))
        self.assertIn("style-kit-too-fast", codes(r))

    def test_critique_approval_not_waivable(self):
        d = style_ok()
        d["critique"]["status"] = "not_checked"
        d["accepted"] = [
            {"code": "style-kit-critique-not-approved",
             "reason": "مستعجل"}]
        r = gm.style_kit_review(d)
        self.assertTrue(r["ok"], r["findings"])
        self.assertFalse(r["ready"])

    def test_unfixed_note_and_invalid_kit(self):
        d = style_ok()
        d["critique"]["notes"][0]["fixed"] = False
        r = gm.style_kit_review(d)
        self.assertIn("style-kit-critique-unfixed", codes(r))
        d2 = style_ok()
        d2["kit"]["palette"] = [[999, 0, 0]]
        r2 = gm.style_kit_review(d2)
        self.assertIn("style-kit-invalid", codes(r2))


if __name__ == "__main__":
    unittest.main()
