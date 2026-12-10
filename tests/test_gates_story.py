"""اختبارات بوابات القصة والإخراج (white_rose.gates_story).

13 قدرة، ثلاثة اختبارات على الأقل لكلٍّ: نجاح، حظر، وحدّ/
خطأ بنيوي. rtl/tashkeel فحصان فرعيان داخل lyric_align و
live_lyrics ويُختبران من خلالهما ومن دوالهما مباشرة.
"""
import copy
import unittest

from white_rose import gates_story as g


def codes(result):
    return [f["code"] for f in result["findings"]]


# ---------------------------------------------------------- fixtures

def good_bible():
    return {
        "film": {"name": "وردة الصباح"},
        "stages": [{"stage": s, "status": "done" if i < 4
                    else "pending"}
                   for i, s in enumerate(g.BIBLE_STAGES)],
        "approvals": [{"stage": s, "approved": True, "revision": 1}
                      for s in g.BIBLE_APPROVAL_STAGES],
        "bible": {
            "characters": [{"name": "البنت",
                            "anchor": "ضفيرة بنية طويلة ومعطف عنابي"}],
            "locations": [{"name": "الحديقة",
                           "anchor": "بوابة حجرية وورد أحمر"}],
            "shots": [{"id": "S01", "character": "البنت",
                       "location": "الحديقة"}],
            "continuity": [{"shot": "S01",
                            "decision": "الضفيرة على الكتف الأيسر"}],
            "issues": [],
            "next_step": "راجع لقطة S01 مع المالك"},
        "checkpoint": {"text": "استأنف من مراجعة S01",
                       "copies": True},
        "accepted": []}


def good_checkin():
    return dict(
        beats=[{"beat": 1, "title": "الدخول", "facts": ["وردة"]},
               {"beat": 2, "title": "اللقاء", "facts": []}],
        approved_facts=["وردة"],
        look_frames=[{"frame": "f1", "approved": True},
                     {"frame": "f2", "approved": True}],
        keyframes=[{"beat": 1, "sound": "بيانو",
                    "transition": "تلاشٍ"},
                   {"beat": 2, "sound": "وتريات",
                    "transition": "قطع"}],
        decisions={"story": "approved", "look": "approved",
                   "storyboard": "approved"})


def good_studio():
    return dict(
        duration_s=10.0, notes=[],
        checklist={k: "pass" for k, _ in g.STUDIO_CONTACT_SHEET},
        fresh_scores={k: 4 for k, _ in g.STUDIO_FRESH_POINTS},
        palette=["#112233"],
        colour_tags=[{"tag": "bg", "colour": "#112233"}],
        subtitles=[{"text": "سلام", "start_s": 0.0, "end_s": 1.0}],
        loudness_lufs=-14.5, true_peak_db=-2.0)


def good_six():
    return [
        {"id": "come-in", "start_s": 0.0, "end_s": 1.0,
         "action": "تدخل"},
        {"id": "get-ready", "start_s": 1.0, "end_s": 2.0,
         "action": "تستعد"},
        {"id": "main-action", "start_s": 2.0, "end_s": 5.0,
         "action": "تفتح البوابة"},
        {"id": "result-grows", "start_s": 3.0, "end_s": 5.5,
         "action": "الورد ينمو"},
        {"id": "finish-leave", "start_s": 5.0, "end_s": 6.0,
         "action": "تغادر"},
        {"id": "aftermath", "start_s": 5.5, "end_s": 7.0,
         "action": "الأثر يبقى"}]


def good_truth():
    sha = "a" * 64
    return {
        "name": "وردة", "version": 2, "current_sha256": sha,
        "shots": [
            {"id": "S01", "start_s": 0.0, "duration_s": 2.0,
             "source": "a.mp4", "kind": "video"},
            {"id": "S02", "start_s": 2.0, "duration_s": 2.0,
             "source": "gen", "kind": "generated",
             "edited_by": "agent", "edited_version": 2,
             "template": "rose", "layers": ["bg", "text"]}],
        "text_clips": [{"id": "T01", "shot_id": "S01", "words": [
            {"text": "سلام", "start_s": 0.1, "end_s": 0.6},
            {"text": "عليكم", "start_s": 0.7, "end_s": 1.4}]}],
        "snapshots": [
            {"version": 1, "timestamp": "2026-12-10T08:00:00",
             "sha256": "b" * 64},
            {"version": 2, "timestamp": "2026-12-10T09:00:00",
             "sha256": sha}],
        "export": {"format": "mp4", "loudness_lufs": -14.0}}


def good_story():
    return {
        "title": "أغنية الوردة", "duration_s": 10.0,
        "preset": "dracula",
        "chunks": [{"id": "c1", "start_s": 0.0, "end_s": 4.0,
                    "words": [
                        {"id": "w1", "text": "سلام",
                         "start_s": 0.1, "end_s": 0.7},
                        {"id": "w2", "text": "عليكم",
                         "start_s": 0.8, "end_s": 1.6}],
                    "highlights": ["w1"], "squiggles": [],
                    "events": [{"kind": "glitch", "at_s": 1.0}],
                    "zoom_outs": [{"start_s": 2.0, "end_s": 3.0}],
                    "typing": "per-word"}],
        "style": {"font": "Amiri"},
        "look": {"stills": [0.5, 2.0, 4.0, 6.0, 8.0, 9.5],
                 "preview_s": 8.0, "approved": True},
        "final_render": True}


def good_align_lines():
    return [{"text": "سلام عليكم يا وردة", "words": [
        {"word": "سلام", "start_s": 0.0, "end_s": 0.5,
         "source": "aligned"},
        {"word": "عليكم", "start_s": 0.6, "end_s": 1.3,
         "source": "aligned"},
        {"word": "يا", "start_s": 1.4, "end_s": 1.7,
         "source": "placed"},
        {"word": "وردة", "start_s": 1.8, "end_s": 2.6,
         "source": "aligned"}]}]


class RegistryTests(unittest.TestCase):
    def test_thirteen_capabilities(self):
        self.assertEqual(len(g.HANDLERS), 13)
        self.assertEqual(set(g.HANDLERS), set(g.INFO))


class ProjectBibleTests(unittest.TestCase):
    def test_good_bible_ships(self):
        result = g.HANDLERS["direct.project_bible"](
            {"project": good_bible()})
        self.assertTrue(result["ok"])
        self.assertTrue(result["complete"])
        self.assertTrue(result["resumable"])

    def test_bulk_approval_and_generate_early_block(self):
        bible = good_bible()
        bible["approvals"] = [{"stage": list(g.BIBLE_APPROVAL_STAGES),
                               "approved": True, "revision": 1}]
        for stage in bible["stages"]:
            if stage["stage"] == "generate":
                stage["status"] = "done"
        result = g.project_bible_report(g.project_bible_plan(bible))
        self.assertFalse(result["ok"])
        self.assertIn("project-bible-bulk-approval", codes(result))
        self.assertIn("project-bible-generate-before-approval",
                      codes(result))

    def test_anchor_stub_warns_and_acceptance_waives(self):
        bible = good_bible()
        bible["bible"]["locations"][0]["anchor"] = "باب"
        result = g.project_bible_check(g.project_bible_plan(bible))
        self.assertIn("project-bible-anchor-stub", codes(result))
        bible["accepted"] = [{"code": "project-bible-anchor-stub",
                              "reason": "مكان مؤقت"}]
        result = g.project_bible_check(g.project_bible_plan(bible))
        self.assertNotIn("project-bible-anchor-stub", codes(result))
        self.assertEqual(result["waived"],
                         ["project-bible-anchor-stub"])

    def test_unknown_shot_character_blocks(self):
        bible = good_bible()
        bible["bible"]["shots"][0]["character"] = "غريب"
        result = g.project_bible_check(g.project_bible_plan(bible))
        self.assertFalse(result["ok"])
        self.assertIn("project-bible-shot-unknown-character",
                      codes(result))


class CheckinTests(unittest.TestCase):
    def test_good_checkin_ships(self):
        result = g.HANDLERS["direct.checkin"](good_checkin())
        self.assertTrue(result["ok"])
        self.assertEqual(result["approved_gates"], 3)

    def test_order_and_pending_block(self):
        payload = good_checkin()
        payload["decisions"] = {"story": "pending",
                                "look": "approved",
                                "storyboard": "pending"}
        result = g.checkin_report(g.checkin_plan(**payload))
        self.assertFalse(result["ok"])
        self.assertIn("checkin-order", codes(result))
        self.assertIn("checkin-not-approved", codes(result))

    def test_unapproved_fact_and_missing_keyframe(self):
        payload = good_checkin()
        payload["beats"][0]["facts"] = ["حقيقة مخترعة"]
        payload["keyframes"] = payload["keyframes"][:1]
        result = g.checkin_check(g.checkin_plan(**payload))
        self.assertIn("checkin-unapproved-fact", codes(result))
        self.assertIn("checkin-keyframe-missing", codes(result))

    def test_too_few_look_frames(self):
        payload = good_checkin()
        payload["look_frames"] = [{"frame": "f1", "approved": True}]
        result = g.checkin_check(g.checkin_plan(**payload))
        self.assertIn("checkin-too-few-frames", codes(result))


class StudioReviewTests(unittest.TestCase):
    def test_good_review_ships_with_md(self):
        result = g.HANDLERS["direct.studio_review"](good_studio())
        self.assertEqual(result["verdict"], "ship")
        self.assertIn("ورقة الاتصال", result["review_md"])

    def test_frozen_frame_forces_re_render(self):
        payload = good_studio()
        payload["frozen_spans"] = [(2.0, 3.0)]
        result = g.studio_review_report(
            g.studio_review_plan(**payload))
        self.assertEqual(result["verdict"], "re-render")
        self.assertEqual(result["vh_failures"][0]["kind"],
                         "frozen_frame")

    def test_blocker_cannot_be_approved_and_fail_needs_note(self):
        payload = good_studio()
        payload["notes"] = [{"time_s": 1.0, "text": "أصلح",
                             "severity": "blocker",
                             "decision": "approve"}]
        with self.assertRaises(ValueError):
            g.studio_review_plan(**payload)
        payload = good_studio()
        payload["checklist"]["no_flash"] = "fail"
        with self.assertRaises(ValueError):
            g.studio_review_plan(**payload)

    def test_subtitle_too_short_and_mix_out_of_band(self):
        payload = good_studio()
        payload["subtitles"] = [{"text": "كلمة طويلة جدًا للقراءة هنا",
                                 "start_s": 0.0, "end_s": 0.6}]
        payload["loudness_lufs"] = -10.0
        payload["true_peak_db"] = -0.5
        result = g.studio_review_check(g.studio_review_plan(**payload))
        self.assertEqual(result["verdict"], "fix")
        self.assertFalse(result["loudness_ok"])
        self.assertFalse(result["true_peak_ok"])
        self.assertIn("subtitle_too_short",
                      [f["kind"] for f in result["vh_failures"]])


class CriticTests(unittest.TestCase):
    def test_all_eight_ships(self):
        scores = {k: 8 for k, _ in g.CRITIC_CRITERIA}
        result = g.HANDLERS["direct.critic"]({"scores": scores})
        self.assertTrue(result["ship"])
        self.assertEqual(len(result["worst3"]), 3)

    def test_below_ship_blocks_with_worst3(self):
        scores = {k: 9 for k, _ in g.CRITIC_CRITERIA}
        scores["readability"] = 5
        scores["collision"] = 6
        result = g.critic_report(g.critic_plan(
            scores, {"readability": "إطار الهاتف"}))
        self.assertFalse(result["ship"])
        self.assertEqual(result["worst3"][:2],
                         ["readability", "collision"])
        self.assertEqual(result["errors"], 2)

    def test_missing_or_out_of_range_raises(self):
        with self.assertRaises(ValueError):
            g.critic_plan({"readability": 9})
        scores = {k: 9 for k, _ in g.CRITIC_CRITERIA}
        scores["readability"] = 11
        with self.assertRaises(ValueError):
            g.critic_plan(scores)


class ExplainerRubricTests(unittest.TestCase):
    def test_reference_scores_ship(self):
        scores = {k: 3 for k, _, _ in g.RUBRIC_DIMENSIONS}
        result = g.HANDLERS["direct.explainer_rubric"](
            {"scores": scores, "loudness_lufs": -15.0,
             "true_peak_db": -2.0})
        self.assertTrue(result["ships"])
        self.assertEqual(set(result["levels"].values()),
                         {"reference"})

    def test_below_pass_blocks_and_needs_note(self):
        scores = {k: 3 for k, _, _ in g.RUBRIC_DIMENSIONS}
        scores["facts"] = 1
        with self.assertRaises(ValueError):
            g.explainer_rubric_plan(scores)
        result = g.explainer_rubric_check(g.explainer_rubric_plan(
            scores, {"facts": "رقم بلا مصدر"}))
        self.assertFalse(result["ships"])
        self.assertEqual(result["blockers"][0]["dimension"], "facts")

    def test_mix_measurements_block(self):
        scores = {k: 4 for k, _, _ in g.RUBRIC_DIMENSIONS}
        result = g.explainer_rubric_check(g.explainer_rubric_plan(
            scores, loudness_lufs=-20.0, true_peak_db=-1.0))
        self.assertFalse(result["ships"])
        self.assertFalse(result["loudness_ok"])
        self.assertFalse(result["true_peak_ok"])


class RenderOracleTests(unittest.TestCase):
    GOOD = {"hero_in_frame": 1.0, "min_clearance_m": 0.5,
            "clipped_faces": 0, "hero_visible": 0.99,
            "y_p50": 0.45, "black_pct": 1.0, "blown_pct": 0.5,
            "nan_pixels": 0, "inf_pixels": 0,
            "sample_variance": 0.001}

    def test_good_frame_passes(self):
        result = g.HANDLERS["render.oracle"](
            {"measurements": dict(self.GOOD), "frame": "f001"})
        self.assertTrue(result["ship"])
        self.assertIn("PASS", result["telemetry"])

    def test_occlusion_names_occluder_and_exposure_fails(self):
        m = dict(self.GOOD, hero_visible=0.5, occluder="باب",
                 y_p50=0.95, nan_pixels=3)
        result = g.render_oracle_report(g.render_oracle_plan(m))
        self.assertFalse(result["ship"])
        self.assertEqual(set(result["failed"]),
                         {"hero_occlusion", "exposure_p50",
                          "nan_free"})
        self.assertIn("باب", result["text"])

    def test_missing_measure_raises(self):
        m = dict(self.GOOD)
        del m["y_p50"]
        with self.assertRaises(ValueError):
            g.render_oracle_plan(m)


class SixBeatTests(unittest.TestCase):
    def test_good_story_ships(self):
        result = g.HANDLERS["direct.six_beat"](
            {"beats": good_six(), "duration": 7.0})
        self.assertTrue(result["ok"])

    def test_gap_and_no_overlap_block(self):
        beats = good_six()
        beats[1]["start_s"] = 1.5
        beats[3]["start_s"], beats[3]["end_s"] = 5.2, 5.8
        result = g.six_beat_check(g.six_beat_plan(beats, 7.0))
        self.assertIn("six-beat-gap", codes(result))
        self.assertIn("six-beat-no-overlap", codes(result))

    def test_missing_beat_and_short_main_action(self):
        beats = [b for b in good_six() if b["id"] != "aftermath"]
        beats[2]["end_s"] = 2.5
        beats[4]["start_s"] = 2.5
        result = g.six_beat_check(g.six_beat_plan(beats, 7.0))
        self.assertIn("six-beat-missing-beat", codes(result))
        self.assertIn("six-beat-main-action-short", codes(result))

    def test_bad_duration_raises(self):
        with self.assertRaises(ValueError):
            g.six_beat_plan(good_six(), 121.0)


class ProjectTruthTests(unittest.TestCase):
    def test_good_manifest_ships(self):
        result = g.HANDLERS["direct.project_truth"](
            {"project": good_truth()})
        self.assertTrue(result["ok"])
        self.assertEqual(result["coverage"]["enforced"], 6)

    def test_gap_stale_snapshot_and_hash_mismatch(self):
        proj = good_truth()
        proj["shots"][1]["start_s"] = 2.5
        proj["version"] = 3
        proj["current_sha256"] = "c" * 64
        result = g.project_truth_check(g.project_truth_plan(proj))
        self.assertIn("project-truth-shot-gap", codes(result))
        self.assertIn("project-truth-snapshot-stale", codes(result))
        self.assertIn("project-truth-hash-mismatch", codes(result))

    def test_generated_layers_and_agent_snapshot(self):
        proj = good_truth()
        proj["shots"][1]["layers"] = []
        proj["shots"][1]["edited_version"] = 5
        result = g.project_truth_check(g.project_truth_plan(proj))
        self.assertIn("project-truth-generated-no-layers",
                      codes(result))
        self.assertIn("project-truth-agent-edit-no-snapshot",
                      codes(result))

    def test_word_out_of_shot_and_declared_no_times_warns(self):
        proj = good_truth()
        proj["text_clips"][0]["words"][1]["end_s"] = 2.5
        proj["text_clips"].append(
            {"id": "T02", "shot_id": "S02", "words": [],
             "no_word_times": True})
        result = g.project_truth_check(g.project_truth_plan(proj))
        self.assertIn("project-truth-word-out-of-shot", codes(result))
        self.assertIn("project-truth-text-no-word-times",
                      codes(result))


class StyleCrosswalkTests(unittest.TestCase):
    def test_catalogue_counts(self):
        coverage = g.style_crosswalk_coverage()
        self.assertEqual(
            (coverage["total"], coverage["covered"],
             coverage["partial"], coverage["new"]),
            (39, 9, 11, 19))
        self.assertEqual(len(coverage["by_family"]), 10)

    def test_covered_primary_ships(self):
        result = g.HANDLERS["look.style_crosswalk"](
            {"styles": ["watercolour", "ukiyo-e"],
             "primary": "watercolour"})
        self.assertTrue(result["ok"])
        self.assertEqual(result["chosen"]["covered"],
                         ["watercolour", "ukiyo-e"])

    def test_new_style_needs_recipe(self):
        result = g.style_crosswalk_check(g.style_crosswalk_plan(
            ["one-line"], primary="one-line"))
        self.assertFalse(result["ok"])
        self.assertIn("style-crosswalk-new-no-recipe", codes(result))
        self.assertIn("style-crosswalk-primary-new", codes(result))
        ok = g.style_crosswalk_check(g.style_crosswalk_plan(
            ["one-line"], primary="one-line",
            recipes={"one-line": "خط واحد متصل بلا رفع القلم"}))
        self.assertTrue(ok["ok"])

    def test_unknown_duplicate_and_no_primary(self):
        result = g.style_crosswalk_check(g.style_crosswalk_plan(
            ["watercolour", "watercolour", "nope"]))
        self.assertIn("style-crosswalk-duplicate-style",
                      codes(result))
        self.assertIn("style-crosswalk-unknown-style", codes(result))
        self.assertIn("style-crosswalk-no-primary", codes(result))


class CameraMovesTests(unittest.TestCase):
    def test_rendered_moves_ship_recipe_transition_warns(self):
        shots = [
            {"id": "S01", "duration_s": 3.0,
             "moves": [{"kind": "camera-push", "start_s": 0.0,
                        "end_s": 3.0, "params": {"zoom": 0.3}}],
             "transition_out": {"kind": "whip",
                                "duration_s": 0.4}},
            {"id": "S02", "duration_s": 2.0,
             "moves": [{"kind": "handheld"}]}]
        result = g.HANDLERS["direct.camera_moves"]({"shots": shots})
        self.assertTrue(result["ok"])
        self.assertIn("camera-transition-recipe-only",
                      codes(result))
        self.assertEqual(result["coverage"]["total"], 17)
        self.assertEqual(result["coverage"]["transitions"], 10)

    def test_scale_conflict_and_param_range_block(self):
        shots = [{"id": "S01", "duration_s": 3.0, "moves": [
            {"kind": "snap-zoom", "start_s": 0.0, "end_s": 2.0,
             "params": {"factor": 3.0, "snap_s": 0.2}},
            {"kind": "camera-push", "start_s": 1.0, "end_s": 3.0,
             "params": {"zoom": 0.2}}]}]
        result = g.camera_moves_check(g.camera_moves_plan(shots))
        self.assertIn("camera-move-conflict", codes(result))
        self.assertIn("camera-move-param-out-of-range",
                      codes(result))

    def test_rack_focus_needs_layers_and_last_transition(self):
        shots = [{"id": "S01", "duration_s": 2.0,
                  "moves": [{"kind": "rack-focus"}],
                  "transition_out": {"kind": "whip",
                                     "duration_s": 3.0}}]
        result = g.camera_moves_check(g.camera_moves_plan(shots))
        self.assertIn("camera-move-missing-param", codes(result))
        self.assertIn("camera-transition-duration", codes(result))
        self.assertIn("camera-transition-no-next", codes(result))

    def test_recipe_move_warns_but_ships(self):
        shots = [{"id": "S01", "duration_s": 2.0, "moves": [
            {"kind": "dutch-tilt",
             "params": {"angle_deg": 10.0}}]}]
        result = g.camera_moves_check(g.camera_moves_plan(shots))
        self.assertTrue(result["ok"])
        self.assertIn("camera-move-recipe-only", codes(result))


class LyricStoryTests(unittest.TestCase):
    def test_good_story_ships(self):
        result = g.HANDLERS["text.lyric_story"](
            {"story": good_story()})
        self.assertTrue(result["ok"])
        self.assertEqual(result["coverage"]["presets"], 15)

    def test_even_typing_and_unknown_marks_block(self):
        story = good_story()
        story["chunks"][0]["typing"] = "even"
        story["chunks"][0]["highlights"] = ["w9"]
        story["preset"] = "nope"
        result = g.lyric_story_check(g.lyric_story_plan(story))
        self.assertIn("lyric-story-typing-even-spread", codes(result))
        self.assertIn("lyric-story-highlight-unknown-word",
                      codes(result))
        self.assertIn("lyric-story-unknown-preset", codes(result))

    def test_look_gate_blocks_final_render(self):
        story = good_story()
        story["look"] = {"stills": [1.0, 2.0], "preview_s": 4.0,
                         "approved": False}
        result = g.lyric_story_check(g.lyric_story_plan(story))
        self.assertIn("lyric-story-look-few-stills", codes(result))
        self.assertIn("lyric-story-look-short-preview",
                      codes(result))
        self.assertIn("lyric-story-look-not-approved", codes(result))

    def test_word_outside_chunk_and_overlap(self):
        story = good_story()
        story["chunks"][0]["words"][1]["start_s"] = 0.5
        story["chunks"][0]["words"][1]["end_s"] = 4.5
        result = g.lyric_story_check(g.lyric_story_plan(story))
        self.assertIn("lyric-story-word-overlap", codes(result))
        self.assertIn("lyric-story-word-outside-chunk",
                      codes(result))


class LyricAlignTests(unittest.TestCase):
    def test_good_align_ships_and_frame_lifts(self):
        result = g.HANDLERS["text.lyric_align"](
            {"lines": good_align_lines(),
             "frame_line": 0, "frame_t": 2.6})
        self.assertTrue(result["ok"])
        self.assertEqual(result["placed"], 1)
        frame = result["frame"]["words"]
        self.assertEqual(frame[0]["state"], "lifted")
        self.assertEqual(frame[0]["lift_px"], 12.0)
        self.assertEqual(frame[2]["state"], "steady")
        self.assertEqual(frame[2]["lift_px"], 0.0)

    def test_missing_source_and_placed_word_fill_block(self):
        lines = good_align_lines()
        del lines[0]["words"][0]["source"]
        lines[0]["words"][2]["fill"] = "word"
        result = g.lyric_align_check(g.lyric_align_plan(lines))
        self.assertIn("lyric_align-missing-source", codes(result))
        self.assertIn("lyric_align-placed-per-word-fill",
                      codes(result))

    def test_even_split_placed_blocks(self):
        lines = [{"text": "واحد اثنان ثلاثة", "words": [
            {"word": w, "start_s": i * 0.5, "end_s": i * 0.5 + 0.5,
             "source": "placed"}
            for i, w in enumerate(["واحد", "اثنان", "ثلاثة"])]}]
        result = g.lyric_align_check(g.lyric_align_plan(lines))
        self.assertIn("lyric_align-even-split-placed", codes(result))
        self.assertIn("lyric_align-all-placed", codes(result))

    def test_rtl_and_tashkeel_subchecks_block(self):
        # نص مرسوم منطقي خام + شدة بعد صوتها في كلمة أخرى
        lines = copy.deepcopy(good_align_lines())
        lines[0]["rendered_text"] = lines[0]["text"]
        result = g.lyric_align_check(g.lyric_align_plan(lines))
        self.assertIn("rtl-unshaped-export", codes(result))
        bad = [{"text": "لَ\u0651م", "words": [
            {"word": "لَ\u0651م", "start_s": 0.0, "end_s": 0.5,
             "source": "aligned"}]}]
        result = g.lyric_align_check(g.lyric_align_plan(bad))
        self.assertIn("tashkeel-shadda-after-vowel", codes(result))

    def test_visual_order_and_good_tashkeel(self):
        self.assertEqual(
            g.rtl_visual_order("سلام عليكم يا وردة".split()),
            ["وردة", "يا", "عليكم", "سلام"])
        good = "ب\u0650س\u0652م\u0650 ٱلل\u0651\u064eه\u0650"
        self.assertEqual(g.tashkeel_line_findings(good), [])


class LiveLyricsTests(unittest.TestCase):
    LINES = ["سلام عليكم", "يا وردة الصباح", "نورك يملأ الدار",
             "ويبقى الأثر"]

    def test_good_scroll_ships_and_frame_pins_active(self):
        result = g.HANDLERS["text.live_lyrics"](
            {"lines": self.LINES, "t": 2.3})
        self.assertTrue(result["ok"])
        self.assertEqual(result["plan"]["step_times"],
                         [1.6, 2.8, 4.0])
        frame = result["frame"]
        self.assertEqual(frame["active_index"], 1)
        self.assertAlmostEqual(frame["rows"][1]["y"], 540.0)
        self.assertEqual(frame["rows"][1]["opacity"], 1.0)
        self.assertLess(frame["rows"][0]["opacity"], 1.0)

    def test_step_count_and_overlap_raise_or_block(self):
        with self.assertRaises(ValueError):
            g.live_lyrics_plan(self.LINES, step_times=[1.0])
        plan = g.live_lyrics_plan(self.LINES,
                                  step_times=[1.0, 1.3, 3.0])
        result = g.live_lyrics_check(plan)
        self.assertIn("live-lyrics-steps-overlap", codes(result))

    def test_long_line_and_rtl_tashkeel_subchecks(self):
        lines = ["كلمة " * 12, "لَ\u0651م ؟", "سطر قصير"]
        plan = g.live_lyrics_plan(lines)
        result = g.live_lyrics_check(plan)
        self.assertFalse(result["ok"])
        self.assertIn("live-lyrics-line-too-long", codes(result))
        self.assertIn("tashkeel-shadda-after-vowel", codes(result))
        self.assertIn("rtl-orphan-punctuation", codes(result))

    def test_hearts_burst_window(self):
        plan = g.live_lyrics_plan(self.LINES + ["سطر خامس",
                                                "سطر سادس"])
        frame = g.live_lyrics_frame(plan, 5.2)
        self.assertTrue(frame["hearts_visible"])
        self.assertEqual(len(frame["hearts"]), 18)
        self.assertTrue(all(36 <= s <= 66
                            for s in frame["hearts"]))
        self.assertFalse(g.live_lyrics_frame(plan, 1.0)
                         ["hearts_visible"])


if __name__ == "__main__":
    unittest.main()
