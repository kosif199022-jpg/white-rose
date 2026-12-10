"""اختبارات بوابات التسليم السبع (white_rose.gates_delivery).

بيانات تركيبية مُعلنة فقط؛ لا ملفات ولا رندر ولا قياس خارجي.
"""
import copy
import unittest

from white_rose import gates_delivery as g

SHA_A = "a" * 64
SHA_B = "b" * 64


def codes(result):
    return {f["code"] for f in result["findings"]}


def good_publish():
    return {"title": "وردة", "duration_s": 30.0, "width": 1080,
            "height": 1920, "fps": 30, "container": "mp4",
            "audio_tracks": [{"kind": "voiceover", "loudness_lufs": -15.0}],
            "assets": [{"name": "bg", "kind": "image", "licence": "cc0"}],
            "has_words": True,
            "captions": [{"start_s": 0.0, "end_s": 29.0}],
            "visual_review": {"approved": True, "reviewer": "سارة"},
            "publish": True}


def good_motif():
    return {"duration_s": 30.0, "ship": True,
            "motifs": [{"name": "lt", "kind": "lower_third", "start_s": 1.0,
                        "end_s": 5.0, "deterministic": True}],
            "diff": {"checkpoint": True,
                     "changes": [{"kind": "added", "start_s": 1.0,
                                  "end_s": 5.0, "detail": "عنوان سفلي"}],
                     "decision": "approved", "reviewer": "سارة"},
            "tacks": [{"text": "اللون؟", "start_s": 2.0, "end_s": 3.0,
                       "status": "resolved"}],
            "review": {"approved": True, "reviewer": "سارة"}}


def good_ship():
    return {"ship": True,
            "file": {"path": "film.mp4", "container": "mp4",
                     "declared": {"duration_s": 30.0, "width": 1080,
                                  "height": 1920, "fps": 30},
                     "measured": {"duration_s": 30.02, "width": 1080,
                                  "height": 1920, "fps": 30,
                                  "has_audio": True, "loudness_lufs": -15.0,
                                  "narration_coverage": 0.99}},
            "narration": {"cues": [{"text": "أهلا", "start_s": 0.0,
                                    "end_s": 2.0, "covered": True}]},
            "frames": {"returned": True,
                       "review": {"status": "approved", "reviewer": "سارة"}},
            "version": {"number": 2, "previous": 1, "render_version": 5,
                        "latest_change_version": 5,
                        "overwrites_previous": False}}


def good_export():
    return {"upload": True,
            "file": {"path": "film.mp4", "container": "mp4",
                     "measured": {"duration_s": 30.0,
                                  "audio_duration_s": 30.0,
                                  "video_duration_s": 30.05,
                                  "black_frames_interior": 0,
                                  "loudness_lufs": -15.0,
                                  "true_peak_dbtp": -2.0,
                                  "sfx_declared": ["whoosh"],
                                  "sfx_present": ["whoosh"],
                                  "sha256": SHA_A, "recorded_sha256": SHA_A,
                                  "mtime": 200,
                                  "inputs": [{"path": "a.png", "mtime": 100}]}},
            "beats": [{"id": "b1", "start_s": 0.0, "end_s": 10.0,
                       "first_frame": True, "last_frame": True}],
            "sheet": {"read": True, "unconfirmed": [],
                      "review": {"status": "approved", "reviewer": "سارة"}},
            "taste": {"opening_hold_s": 2.0, "generated_share": 0.2,
                      "previous_similarity": 0.4}}


def good_two_gate():
    return {"film": {"name": "وردة"},
            "intent": {"approved": True, "reviewer": "سارة",
                       "approved_at": 10},
            "preview": {"height": 720, "rendered_at": 20,
                        "verdict": "approved", "reviewer": "سارة",
                        "verdict_at": 30, "changes_requested": []},
            "final": {"height": 720, "rendered_at": 40,
                      "changes_addressed": []}}


def good_determinism():
    return {"film": {"name": "وردة", "duration_s": 30.0},
            "closure": {"inputs": [{"path": "scene.py", "sha256": SHA_B}],
                        "hash": SHA_A},
            "seed": 42, "random": {"seeded": True, "unseeded_draws": 0},
            "clock": {"kind": "rational", "fps": 30},
            "renders": [{"label": "r1", "frame_hashes": [SHA_A, SHA_B]},
                        {"label": "r2", "frame_hashes": [SHA_A, SHA_B]}],
            "env": {"pinned": True,
                    "tools": [{"name": "ffmpeg", "version": "6.1"}]},
            "render_closure_hash": SHA_A}


def good_segment():
    return {"film": {"name": "وردة", "duration_s": 10.0}, "fps": 30,
            "segments": [
                {"name": "s1", "start_s": 0.0, "duration_s": 4.0,
                 "measured_s": 4.01},
                {"name": "s2", "start_s": 4.0, "duration_s": 6.0,
                 "measured_s": 5.99}],
            "done": True, "last_frame_s": 10.0}


class PublishTests(unittest.TestCase):
    def test_clean_ships(self):
        plan = g.film_publish_gate_plan(good_publish())
        self.assertTrue(plan["ok"] and plan["publish_ready"])
        self.assertEqual(plan["verdict"], "ships")

    def test_blocked_licence_and_format(self):
        bad = good_publish()
        bad.update({"fps": 12, "container": "mov",
                    "assets": [{"name": "x", "licence": "gpl-3.0"}]})
        result = g.film_publish_gate_check(g.film_publish_gate_plan(bad))
        self.assertFalse(result["ok"])
        self.assertTrue({"publish-bad-fps", "publish-bad-container",
                         "publish-asset-blocked-licence"} <= codes(result))

    def test_no_visual_review_never_publishes(self):
        film = good_publish()
        del film["visual_review"]
        plan = g.film_publish_gate_plan(film)
        self.assertIn("publish-visual-missing", codes(plan))
        self.assertEqual(plan["verdict"], "blocked")

    def test_waiver_needs_reason_and_known_code(self):
        film = good_publish()
        film["other_gate_findings"] = [{"code": "x-1", "severity": "error"}]
        film["waivers"] = [{"code": "x-1", "reason": ""}]
        self.assertIn("publish-unresolved-finding",
                      codes(g.film_publish_gate_plan(film)))
        film["waivers"] = [{"code": "x-1", "reason": "مقبول"}]
        self.assertTrue(g.film_publish_gate_plan(film)["publish_ready"])

    def test_check_rederives_and_coverage(self):
        plan = g.film_publish_gate_plan(good_publish())
        plan["fps"] = 12  # tamper after planning; check must catch it
        self.assertFalse(g.film_publish_gate_check(plan)["ok"])
        self.assertEqual(g.film_publish_gate_coverage()["total"], 6)


class MotifTests(unittest.TestCase):
    def test_clean_ships(self):
        plan = g.motif_review_plan(good_motif())
        self.assertTrue(plan["ship_ready"])
        self.assertEqual(plan["verdict"], "ships")

    def test_custom_without_recipe_and_nondeterministic(self):
        film = good_motif()
        film["motifs"] = [{"name": "c", "kind": "custom", "start_s": 0.0,
                           "end_s": 99.0, "deterministic": False}]
        found = codes(g.motif_review_plan(film))
        self.assertTrue({"motif-custom-no-recipe",
                         "motif-not-deterministic",
                         "motif-outside-film"} <= found)

    def test_open_and_outdated_tacks_block(self):
        film = good_motif()
        film["tacks"] = [
            {"text": "أ", "start_s": 1.0, "end_s": 2.0, "status": "open"},
            {"text": "ب", "start_s": 3.0, "end_s": 4.0,
             "status": "resolved", "outdated": True}]
        found = codes(g.motif_review_plan(film))
        self.assertTrue({"motif-tack-open", "motif-tack-outdated"} <= found)

    def test_undecided_diff_blocks_only_when_shipping(self):
        film = good_motif()
        film["diff"]["decision"] = None
        self.assertIn("motif-diff-undecided",
                      codes(g.motif_review_plan(film)))
        film["ship"] = False
        plan = g.motif_review_plan(film)
        self.assertIn("motif-diff-pending", codes(plan))
        self.assertTrue(plan["ok"])  # warning only, but not ship_ready-free
        self.assertEqual(g.motif_review_coverage()["enforced"], 6)


class ShipTests(unittest.TestCase):
    def test_clean_ships(self):
        plan = g.ship_gate_plan(good_ship())
        self.assertTrue(plan["ship_ready"])
        self.assertEqual(plan["verdict"], "ships")

    def test_mismatch_loudness_coverage(self):
        bad = good_ship()
        bad["file"]["measured"].update(
            {"duration_s": 31.0, "loudness_lufs": -20.0,
             "narration_coverage": 0.80})
        found = codes(g.ship_gate_plan(bad))
        self.assertTrue({"ship-declared-mismatch",
                         "ship-loudness-out-of-range",
                         "ship-narration-coverage-low"} <= found)

    def test_stale_and_overwrite_block(self):
        bad = good_ship()
        bad["version"].update({"render_version": 4,
                               "overwrites_previous": True, "number": 1})
        found = codes(g.ship_gate_plan(bad))
        self.assertTrue({"ship-stale-render", "ship-overwrites-previous",
                         "ship-version-not-increased"} <= found)

    def test_accepted_exact_code_with_reason(self):
        bad = good_ship()
        bad["file"]["measured"]["loudness_lufs"] = -20.0
        bad["accepted"] = [{"code": "ship-loudness-out-of-range",
                            "reason": "منصة تطبّع"}]
        plan = g.ship_gate_plan(bad)
        self.assertTrue(plan["ok"])
        self.assertEqual(plan["waived"], ["ship-loudness-out-of-range"])
        bad["accepted"] = [{"code": "nope", "reason": "x"}]
        self.assertIn("ship-accept-unknown-code",
                      codes(g.ship_gate_plan(bad)))

    def test_not_checked_never_ships(self):
        bad = good_ship()
        bad["frames"]["review"] = {"status": "not_checked"}
        plan = g.ship_gate_plan(bad)
        self.assertIn("ship-visual-not-checked", codes(plan))
        self.assertEqual(plan["verdict"], "blocked")


class ExportTests(unittest.TestCase):
    def test_clean_ships(self):
        plan = g.export_check_plan(good_export())
        self.assertTrue(plan["export_ready"])
        self.assertEqual(plan["verdict"], "ships")

    def test_av_drift_black_peak_sfx(self):
        bad = good_export()
        bad["file"]["measured"].update(
            {"audio_duration_s": 29.0, "black_frames_interior": 3,
             "true_peak_dbtp": -0.5, "sfx_present": []})
        found = codes(g.export_check_plan(bad))
        self.assertTrue({"export-av-length-mismatch", "export-black-frames",
                         "export-true-peak-high",
                         "export-sfx-missing"} <= found)

    def test_stale_and_checksum_block(self):
        bad = good_export()
        bad["file"]["measured"].update(
            {"mtime": 50, "recorded_sha256": SHA_B})
        found = codes(g.export_check_plan(bad))
        self.assertTrue({"export-stale-film",
                         "export-checksum-mismatch"} <= found)

    def test_taste_warns_never_blocks(self):
        film = good_export()
        film["taste"] = {"opening_hold_s": 9.0, "generated_share": 0.9,
                         "previous_similarity": 0.95}
        plan = g.export_check_plan(film)
        self.assertTrue(plan["ok"] and plan["export_ready"])
        self.assertEqual(plan["warnings"], 3)
        self.assertEqual(g.export_check_coverage()["total"], 8)


class TwoGateTests(unittest.TestCase):
    def test_clean_ships(self):
        plan = g.two_gate_approval_plan(good_two_gate())
        self.assertTrue(plan["two_gate_ready"])
        self.assertEqual(plan["verdict"], "ships")

    def test_preview_must_be_720_and_1080_justified(self):
        bad = good_two_gate()
        bad["preview"]["height"] = 1080
        bad["final"]["height"] = 1080
        found = codes(g.two_gate_approval_plan(bad))
        self.assertTrue({"two_gate-preview-not-720",
                         "two_gate-final-not-720-unjustified"} <= found)
        bad["final"]["justification_1080"] = "شاشة كبيرة"
        self.assertNotIn("two_gate-final-not-720-unjustified",
                         codes(g.two_gate_approval_plan(bad)))

    def test_rejected_preview_never_proceeds(self):
        bad = good_two_gate()
        bad["preview"]["verdict"] = "rejected"
        plan = g.two_gate_approval_plan(bad)
        self.assertIn("two_gate-rejected-proceeds", codes(plan))
        self.assertEqual(plan["verdict"], "blocked")

    def test_order_and_unaddressed_changes(self):
        bad = good_two_gate()
        bad["intent"]["approved_at"] = 25
        bad["preview"].update({"verdict": "changes_requested",
                               "changes_requested": ["لون", "نص"]})
        bad["final"]["changes_addressed"] = ["لون"]
        found = codes(g.two_gate_approval_plan(bad))
        self.assertTrue({"two_gate-intent-late",
                         "two_gate-changes-unaddressed"} <= found)


class DeterminismTests(unittest.TestCase):
    def test_clean_ships(self):
        plan = g.determinism_plan(good_determinism())
        self.assertTrue(plan["determinism_ready"] and plan["repeat_verified"])
        self.assertEqual(plan["verdict"], "ships")

    def test_hash_mismatch_names_frame(self):
        bad = good_determinism()
        bad["renders"][1]["frame_hashes"] = [SHA_A, SHA_A]
        plan = g.determinism_plan(bad)
        self.assertIn("determinism-hash-mismatch", codes(plan))
        self.assertFalse(plan["repeat_verified"])

    def test_unseeded_wall_clock_unpinned(self):
        bad = good_determinism()
        bad.update({"seed": None, "clock": {"kind": "wall"},
                    "env": {"pinned": False}})
        bad["random"] = {"seeded": False, "unseeded_draws": 3}
        found = codes(g.determinism_plan(bad))
        self.assertTrue({"determinism-no-seed", "determinism-wall-clock",
                         "determinism-env-unpinned",
                         "determinism-unseeded"} <= found)

    def test_stale_render_and_single_render(self):
        bad = good_determinism()
        bad["render_closure_hash"] = SHA_B
        bad["renders"] = bad["renders"][:1]
        found = codes(g.determinism_plan(bad))
        self.assertTrue({"determinism-stale-render",
                         "determinism-no-repeat"} <= found)


class SegmentTests(unittest.TestCase):
    def test_clean_ships(self):
        plan = g.segment_sync_plan(good_segment())
        self.assertTrue(plan["segment_sync_ready"])
        self.assertEqual(plan["total_declared_s"], 10.0)
        self.assertEqual(plan["verdict"], "ships")

    def test_drift_error_and_warning_bands(self):
        bad = good_segment()
        bad["segments"][0]["measured_s"] = 4.20
        bad["segments"][1]["measured_s"] = 6.03
        found = codes(g.segment_sync_plan(bad))
        self.assertTrue({"segment_sync-segment-drift",
                         "segment_sync-segment-drift-warn"} <= found)

    def test_gap_overlap_and_total(self):
        bad = good_segment()
        bad["segments"][1]["start_s"] = 5.0
        bad["film"]["duration_s"] = 12.0
        found = codes(g.segment_sync_plan(bad))
        self.assertTrue({"segment_sync-gap", "segment_sync-total-drift",
                         "segment_sync-uncovered-tail"} <= found)
        bad["segments"][1]["start_s"] = 3.0
        self.assertIn("segment_sync-overlap",
                      codes(g.segment_sync_plan(bad)))

    def test_not_done_blocks(self):
        bad = good_segment()
        bad.update({"done": False, "last_frame_s": 8.0})
        plan = g.segment_sync_plan(bad)
        self.assertTrue({"segment_sync-not-done",
                         "segment_sync-early-end"} <= codes(plan))
        self.assertEqual(plan["verdict"], "blocked")


class RegistryTests(unittest.TestCase):
    def test_handlers_and_info_seven(self):
        self.assertEqual(len(g.HANDLERS), 7)
        self.assertEqual(set(g.HANDLERS), set(g.INFO))
        for cap, (desc, inputs) in g.INFO.items():
            self.assertTrue(desc and inputs, cap)

    def test_handler_reports_json_able(self):
        import json
        payloads = {
            "edit.film_publish_gate": {"film": good_publish()},
            "edit.motif_review": {"film": good_motif()},
            "edit.ship_gate": {"delivery": good_ship()},
            "edit.export_check": {"export": good_export()},
            "edit.two_gate_approval": good_two_gate(),
            "edit.determinism": good_determinism(),
            "edit.segment_sync": good_segment(),
        }
        for cap, payload in payloads.items():
            result = g.HANDLERS[cap](copy.deepcopy(payload))
            json.dumps(result, ensure_ascii=False)
            self.assertTrue(result["ok"], cap)
            self.assertEqual(result["verdict"], "ships", cap)
            self.assertIn("findings", result)


if __name__ == "__main__":
    unittest.main()
