"""Unit tests for all 14 Sovereign Studio capabilities merged from 'كل الاكواد'."""

import tempfile
import unittest
from pathlib import Path
from PIL import Image, ImageDraw

from white_rose import agent_index, core


class SovereignStudioTests(unittest.TestCase):
    def test_all_fourteen_capabilities_registered_and_described(self):
        expected = {
            "prompt.golden_formula": "white_rose.golden_formula",
            "prompt.platform_dna": "white_rose.golden_formula",
            "prompt.viral_hook": "white_rose.golden_formula",
            "direct.creative_protocols": "white_rose.sovereign_studio",
            "direct.story_dna_protocol": "white_rose.sovereign_studio",
            "think.omni_council": "white_rose.sovereign_studio",
            "visual.forensic_deconstruct": "white_rose.sovereign_studio",
            "think.cinema_arsenal": "white_rose.sovereign_studio",
            "prompt.iterative_refine": "white_rose.sovereign_advanced",
            "direct.sovereign_pipeline": "white_rose.sovereign_advanced",
            "direct.consistency_anchor": "white_rose.sovereign_advanced",
            "motion.action_physics": "white_rose.sovereign_advanced",
            "look.brand_identity": "white_rose.sovereign_advanced",
            "direct.veo_extend": "white_rose.sovereign_advanced",
        }
        for cap_id, module_name in expected.items():
            self.assertIn(cap_id, core.HANDLERS)
            self.assertEqual(agent_index.describe(cap_id)["module"], module_name)

    def test_golden_formula_iron_rules_and_scoring(self):
        res = core.execute("prompt.golden_formula", {
            "subject": "A photo of a weathered Egyptian archaeologist holding an ancient brass lantern",
            "establishing": "colossal sandstone temple corridor at dusk with volumetric dust motes",
            "wardrobe": "raw linen tunic and weathered leather satchel",
            "camera": "ARRI Alexa 35, 35mm prime at f/2.0, rule of thirds low angle",
            "lighting": "Rembrandt 3:1 key light at 2700K with cool 5600K rim light",
            "color_grade": "warm amber #E3A857 and deep teal palette",
            "entity_codes": ["CHR-001", "LOC-001"],
        })["result"]
        self.assertFalse(res["master_prompt"].lower().startswith("a photo of"))
        self.assertTrue(res["iron_rules_audit"]["opener_fixes"])
        self.assertEqual(res["iron_rules_audit"]["buzzword_warnings"], [])
        self.assertGreaterEqual(res["aesthetic_score"]["score_out_of_10"], 8.0)
        self.assertEqual(len(res["multi_shot_2x2"]["panels"]), 4)
        self.assertIn("CHR-001", res["master_prompt"])

        bad = core.execute("prompt.golden_formula", {
            "subject": "warrior in 8k masterpiece with warm light and wooden sword",
        })["result"]
        flagged = {w["term"] for w in bad["iron_rules_audit"]["buzzword_warnings"]}
        self.assertTrue({"8k", "masterpiece", "warm light", "wooden"}.issubset(flagged))

    def test_platform_dna_all_eight_platforms_and_recommendation(self):
        res = core.execute("prompt.platform_dna", {
            "prompt": "Weathered explorer standing under temple arches, 35mm prime, 3200K key light",
            "platforms": ["all"],
            "aspect_ratio": "9:16",
            "camera_motion": "slow dolly-in",
            "dialogue": "المفتاح كان هنا طول الوقت",
            "nanobanana_mode": "cross_view",
            "target_view": "side profile",
            "text_in_image": "WHITE ROSE",
        })["result"]
        self.assertEqual(res["adapted_count"], 8)
        self.assertIn("--ar 9:16", res["platforms"]["midjourney"]["prompt"])
        self.assertTrue(res["platforms"]["runway"]["prompt"].startswith("camera: [slow dolly-in]"))
        self.assertIn("[NanoBanana:cross_view]", res["platforms"]["nanobanana"]["prompt"])
        self.assertIn('"WHITE ROSE"', res["platforms"]["flux"]["prompt"])
        self.assertEqual(res["recommended_platform"], "nanobanana")

    def test_viral_hook_budget_and_triggers(self):
        res = core.execute("prompt.viral_hook", {
            "subject": "الإضاءة السينمائية",
            "triggers": ["pattern_interrupt", "zeigarnik_loop"],
        })["result"]
        self.assertEqual(len(res["hooks"]), 2)
        self.assertEqual(res["retention_window_seconds"], 3)
        self.assertTrue(all(h["word_count"] > 0 for h in res["hooks"]))

    def test_creative_protocols_auto_and_explicit(self):
        auto = core.execute("direct.creative_protocols", {
            "brief": "مشهد غموض وتحقيق داخل معبد فرعوني قديم",
        })["result"]
        self.assertEqual(auto["selection_mode"], "auto_detected")
        self.assertIn("conan", auto["active_protocols"])
        self.assertIn("pharaoh", auto["active_protocols"])

        explicit = core.execute("direct.creative_protocols", {
            "brief": "Close-up portrait",
            "protocols": ["potter", "tao"],
        })["result"]
        self.assertEqual(explicit["active_protocols"], ["potter", "tao"])
        self.assertIn("2700K", explicit["directive_bundle"]["primary_lighting"])

    def test_story_dna_protocol_continuity_and_dialogue_budget(self):
        res = core.execute("direct.story_dna_protocol", {
            "title": "سر المعبد",
            "logline": "عالم آثار شاب يكتشف خريطة مخفية تقوده لسر قديم.",
            "characters": [{"name": "طارق", "description": "عالم آثار في الثلاثينات"}],
            "locations": [{"name": "المعبد السفلي", "description": "قاعة حجرية مضاءة بالشموع"}],
            "scenes": [
                {
                    "duration_s": 3,
                    "action": "طارق يرفع المصباح",
                    "dialogue": "ده مش مجرد نقش عادي على الحيطان ده خريطة كاملة",
                    "entity_codes": ["CHR-001", "LOC-001"],
                    "emotion": "دهشة",
                    "intensity": 80,
                },
                {
                    "duration_s": 6,
                    "action": "ظهور غامض",
                    "dialogue": "أهلاً بك يا طارق",
                    "entity_codes": ["CHR-999"],
                    "emotion": "توتر",
                    "intensity": 90,
                },
            ],
        })["result"]
        self.assertEqual(res["declared_codes"], ["CHR-001", "LOC-001"])
        self.assertFalse(res["scenes"][0]["dialogue_budget"]["passed"])
        self.assertTrue(res["scenes"][1]["dialogue_budget"]["passed"])
        self.assertFalse(res["continuity_audit"]["passed"])
        self.assertEqual(len(res["emotion_arc"]), 2)
        self.assertIn("CHR-001", res["scenes"][0]["arabic_guidance"])

    def test_omni_council_routing(self):
        res = core.execute("think.omni_council", {
            "task": "أريد تصميم برومبت سينمائي وتحليل صورة وإخراج قصة غموض لريل فيروسي",
        })["result"]
        self.assertEqual(len(res["omni_thinking_trace"]), 10)
        spec_ids = {s["id"] for s in res["active_specialists"]}
        self.assertTrue({"prompt_engineer", "forensic_analyst", "story_architect", "viral_strategist"}.issubset(spec_ids))
        self.assertIn("conan", res["suggested_protocols"])

    def test_forensic_deconstruct_pillow_image_and_video_gates(self):
        with tempfile.TemporaryDirectory() as tmp:
            img_path = Path(tmp) / "sample.png"
            im = Image.new("RGB", (180, 320), (220, 150, 80))
            draw = ImageDraw.Draw(im)
            draw.rectangle((40, 80, 140, 220), fill=(30, 50, 90))
            im.save(img_path)

            res = core.execute("visual.forensic_deconstruct", {
                "image_path": str(img_path),
                "video_duration_s": 12.5,
                "face_bboxes": [[100, 200, 450, 600]],
                "shots": [
                    {"start": "00:00", "end": "00:04.5", "camera": "35mm dolly", "motion": "push-in"},
                    {"start": "00:04.5", "end": "00:12.5", "camera": "85mm close-up", "motion": "static"},
                ],
            })["result"]
            self.assertEqual(res["image_forensics"]["width"], 180)
            self.assertEqual(res["image_forensics"]["height"], 320)
            self.assertEqual(len(res["image_forensics"]["dominant_palette_hex"]), 5)
            self.assertEqual(res["inspiration_sample_timestamps_s"], [1.0, 5.0, 10.0])
            self.assertEqual(res["total_shot_duration_s"], 12.5)
            self.assertEqual(res["face_bboxes"][0]["box_0_1000"], [100, 200, 450, 600])

            with self.assertRaises(ValueError):
                core.execute("visual.forensic_deconstruct", {"face_bboxes": [[500, 100, 200, 400]]})

    def test_cinema_arsenal_search_dashboard_and_secret_safe_dna_vault(self):
        search = core.execute("think.cinema_arsenal", {"mode": "search", "query": "جنائي"})["result"]
        self.assertGreaterEqual(search["matched_count"], 1)

        dash = core.execute("think.cinema_arsenal", {"mode": "dashboard"})["result"]
        self.assertEqual(dash["mode"], "dashboard")
        self.assertGreaterEqual(dash["mapped_white_rose_capabilities_count"], 12)

        exported = core.execute("think.cinema_arsenal", {
            "mode": "export_dna",
            "project_state": {
                "title": "Test Film",
                "GEMINI_API_KEY": "AIzaSyFAKEKEY12345678901234567890",
                "notes": "safe note with token sk-1234567890123456789012345",
            },
        })["result"]
        self.assertGreaterEqual(exported["redacted_secrets_count"], 2)
        self.assertEqual(exported["sanitized_state"]["GEMINI_API_KEY"], "[REDACTED]")
        self.assertNotIn("sk-1234567890123456789012345", exported["sanitized_state"]["notes"])

        verified = core.execute("think.cinema_arsenal", {
            "mode": "verify_dna",
            "sanitized_state": exported["sanitized_state"],
            "sha256": exported["sha256"],
        })["result"]
        self.assertTrue(verified["verified"])

    def test_iterative_refine_three_rounds_and_score_gain(self):
        res = core.execute("prompt.iterative_refine", {
            "prompt": "A photo of a knight in 8k masterpiece with warm light and wooden shield",
            "protocol": "pharaoh",
            "entity_codes": ["CHR-007"],
        })["result"]
        self.assertEqual(len(res["rounds"]), 3)
        self.assertGreater(res["final_score"], res["initial_score"])
        self.assertNotIn("8k", res["final_prompt"].lower())
        self.assertIn("CHR-007", res["final_prompt"])

    def test_sovereign_pipeline_end_to_end(self):
        res = core.execute("direct.sovereign_pipeline", {
            "title": "أسطورة الواحة",
            "idea": "مطاردة أكشن وغموض داخل معبد فرعوني قديم في سيوة",
            "platforms": ["veo", "midjourney", "grok"],
        })["result"]
        self.assertEqual(len(res["scenes"]), 3)
        self.assertIn("veo", res["scenes"][0]["platform_prompts"])
        self.assertIn("midjourney", res["scenes"][0]["platform_prompts"])
        self.assertTrue(res["story_dna"]["continuity_audit"]["passed"])
        self.assertEqual(len(res["dna_fingerprint_sha256"]), 64)

    def test_consistency_anchor_age_progression_and_drift_detection(self):
        built = core.execute("direct.consistency_anchor", {
            "name": "نور",
            "code": "CHR-001",
            "age_years": 25,
            "years_offset": 15,
            "skin_hex": "#C68642",
            "hair_hex": "#1A1614",
            "eye_hex": "#3B2F2F",
            "signature_accessories": ["brass compass", "linen scarf"],
            "emotion": "determination",
            "pose": "heroic",
        })["result"]
        self.assertEqual(built["age_progression"]["target_age"], 40)
        self.assertIn("AU4", built["facs_expression"]["action_units"])
        self.assertIn("CHR-001", built["prompt_lock_clause"])

        drift = core.execute("direct.consistency_anchor", {
            "mode": "compare",
            "locked_anchor": built["anchor"],
            "candidate_anchor": {
                **built["anchor"],
                "eye_hex": "#00AAFF",
                "signature_accessories": ["linen scarf"],
            },
        })["result"]
        self.assertFalse(drift["consistent"])
        self.assertEqual(drift["drift_count"], 2)

    def test_action_physics_kinematics_and_slowmo_frames(self):
        res = core.execute("motion.action_physics", {
            "speed_mps": 16.0,
            "angle_deg": 45.0,
            "mass_kg": 80.0,
            "base_fps": 24,
            "slowmo_fps": 120,
        })["result"]
        self.assertGreater(res["kinematics"]["peak_height_m"], 6.0)
        self.assertEqual(res["slowmo_breakpoints"]["slowmo_factor"], 5.0)
        self.assertEqual(res["slowmo_breakpoints"]["recommended_shutter_deg"], 45)
        self.assertGreater(res["slowmo_breakpoints"]["total_screen_time_s"], res["kinematics"]["total_flight_s"])

    def test_brand_identity_wcag_verification(self):
        res = core.execute("look.brand_identity", {
            "brand_name": "الوردة البيضاء",
            "industry": "AI Cinema Studio",
            "primary_hex": "#1B3B5F",
            "harmony": "split_complementary",
            "dark_mode": True,
        })["result"]
        self.assertTrue(res["wcag_audit"]["body_passes_aaa"])
        self.assertEqual(len(res["mockup_prompts"]), 3)
        self.assertIn("primary", res["wcag_audit"]["swatches"])

    def test_veo_extend_long_film_segments(self):
        res = core.execute("direct.veo_extend", {
            "last_frame_state": "Explorer pushes open heavy carved stone door",
            "next_progression": "Walks into illuminated gold chamber and discovers floating map",
            "total_seconds": 18,
            "clip_seconds": 6,
            "lighting_kelvin": 2700,
        })["result"]
        self.assertEqual(res["segment_count"], 3)
        self.assertEqual(res["segments"][0]["transition_in"], "tail_frame_lock")
        self.assertEqual(res["segments"][-1]["end_s"], 18.0)

    def test_planner_routes_all_new_capabilities(self):
        plan = core.plan(
            "بناء برومبت الصيغة الذهبية وتحسين تكراري وتكييف platform dna مع بروتوكول كونان "
            "وخط إنتاج شامل ومرساة اتساق وفيزياء أكشن وهوية بصرية وتمديد فيديو"
        )
        step_ids = {s["id"] for s in plan["steps"]}
        self.assertTrue({
            "prompt.golden_formula",
            "prompt.iterative_refine",
            "prompt.platform_dna",
            "direct.creative_protocols",
            "direct.sovereign_pipeline",
            "direct.consistency_anchor",
            "motion.action_physics",
            "look.brand_identity",
            "direct.veo_extend",
        }.issubset(step_ids))


    def test_studio_server_dispatch_and_web_ui(self):
        from white_rose import studio_server
        self.assertTrue((studio_server.WEB_DIR / "sovereign-studio.html").is_file())
        code, health = studio_server.dispatch_api("/api/health")
        self.assertEqual(code, 200)
        self.assertTrue(health["ok"])
        self.assertEqual(health["sovereign_count"], 16)

        code, res = studio_server.dispatch_api("/api/execute", {
            "capability": "motion.action_physics",
            "payload": {"speed_mps": 12.0, "angle_deg": 35.0, "mass_kg": 70.0},
        })
        self.assertEqual(code, 200)
        self.assertIn("kinematics", res["result"])

        bad_code, _ = studio_server.dispatch_api("/api/execute", {"capability": "unknown.cap", "payload": {}})
        self.assertEqual(bad_code, 403)

    def test_studio_server_hardening(self):
        from white_rose import studio_server as s
        # only the sixteen sovereign capabilities are reachable from a browser
        code, _ = s.dispatch_api("/api/execute", {"capability": "design.slop_audit", "payload": {"source": "x"}})
        self.assertEqual(code, 403)
        # no disk paths over HTTP
        code, res = s.dispatch_api("/api/execute", {"capability": "render.sovereign_storyboard_png",
                                                    "payload": {"output_path": "/tmp/x.png"}})
        self.assertEqual(code, 403)
        self.assertEqual(res["fields"], ["output_path"])
        code, _ = s.dispatch_api("/api/execute", {"capability": "visual.forensic_deconstruct",
                                                  "payload": {"image_path": "/etc/passwd"}})
        self.assertEqual(code, 403)
        # DNS rebinding and cross-site origins are refused
        self.assertTrue(s.request_allowed("127.0.0.1:8765", None, 8765))
        self.assertTrue(s.request_allowed("localhost:8765", "http://localhost:8765", 8765))
        self.assertFalse(s.request_allowed("evil.example:8765", None, 8765))
        self.assertFalse(s.request_allowed("127.0.0.1:8765", "https://evil.example", 8765))
        self.assertFalse(s.request_allowed(None, None, 8765))

    def test_renderer_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            existing = Path(tmp) / "keep.png"
            existing.write_bytes(b"owner file")
            with self.assertRaises(ValueError):
                core.execute("render.sovereign_storyboard_png", {"width": 64, "height": 80, "output_path": str(existing)})
            self.assertEqual(existing.read_bytes(), b"owner file")
            with self.assertRaises(ValueError):
                core.execute("render.sovereign_storyboard_png", {"width": 64, "height": 80, "output_path": str(Path(tmp) / "x.jpg")})


    def test_real_png_and_mp4_rendering(self):
        with tempfile.TemporaryDirectory() as tmp:
            png_path = Path(tmp) / "hero.png"
            png_res = core.execute("render.sovereign_storyboard_png", {
                "title": "TEST SCENE",
                "protocol": "potter",
                "mode": "grid_2x2",
                "width": 320,
                "height": 400,
                "output_path": str(png_path),
                "include_base64": False,
            })["result"]
            self.assertTrue(png_path.is_file())
            self.assertEqual(png_res["width"], 320)
            self.assertEqual(png_res["height"], 400)
            self.assertEqual(len(png_res["sha256"]), 64)

            mp4_path = Path(tmp) / "reel.mp4"
            mp4_res = core.execute("render.sovereign_reel_mp4", {
                "title": "TEST REEL",
                "protocol": "action",
                "width": 240,
                "height": 320,
                "fps": 12,
                "duration_s": 1.0,
                "with_audio": True,
                "output_path": str(mp4_path),
            })["result"]
            self.assertTrue(mp4_path.is_file())
            self.assertEqual(mp4_res["ffprobe_verified"]["codec_name"], "h264")
            self.assertEqual(int(mp4_res["ffprobe_verified"]["nb_frames"]), 12)


if __name__ == "__main__":
    unittest.main()
