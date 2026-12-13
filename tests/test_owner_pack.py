import unittest
from white_rose import core, owner_pack


class OwnerPackTests(unittest.TestCase):
    def test_registry_count(self):
        self.assertEqual(len(core.HANDLERS), 407)
        for cid in owner_pack.HANDLERS:
            self.assertIn(cid, core.HANDLERS)

    def test_font_rewrite_good_and_weak(self):
        good = {"method": "rewrite", "font_file": "x.ttf", "ink_height_px": 92,
                "iou": 0.94, "missing_glyphs": 0, "diacritic_collisions": 0,
                "supersample": 4}
        self.assertTrue(owner_pack.font_rewrite_gate(good)["ok"])
        weak = dict(good, iou=0.7)
        self.assertFalse(owner_pack.font_rewrite_gate(weak)["ok"])
        weak["weak_match_disclosed"] = True
        out = owner_pack.font_rewrite_gate(weak)
        self.assertTrue(out["ok"] and out["warnings"])
        crop = dict(good, method="crop")
        self.assertFalse(owner_pack.font_rewrite_gate(crop)["ok"])

    def test_dua_routes(self):
        base = {"audio_stream_copied": True, "text_method": "rewrite",
                "handle": "@elkosif", "clips_reused": 0, "width": 1080,
                "height": 1920, "first_frame_black": False}
        out = owner_pack.dua_intake_gate(dict(base, dua_source="a", scene_source="b"))
        self.assertTrue(out["ok"])
        self.assertEqual(out["route"], "dua_text_audio_plus_scene_picture")
        out = owner_pack.dua_intake_gate(dict(base, dua_source="a"))
        self.assertEqual(out["ask"], ["scene_source"])

    def test_font_pack(self):
        manifest = {f: True for _, f, _, _ in owner_pack.DXHMEN_FONTS}
        out = owner_pack.font_pack_registry(
            {"manifest": manifest, "licence_files": ["OFL.txt"],
             "commercial_fonts_copied": False})
        self.assertTrue(out["ok"])
        self.assertEqual(len(out["roles"]), 9)

    def test_parcel_qa(self):
        good = {"original_aac_bitstream_verified": True,
                "image_method": "2.5D projected textured mesh",
                "cadence": {"cadence_ok": True, "frame_count_ok": True,
                            "bad_frame_count": 0},
                "temporal": {"visual_review_required": True},
                "black_tail_frames": 0, "flash_frames": 0}
        self.assertTrue(owner_pack.parcel_qa_gate(good)["ok"])
        self.assertFalse(owner_pack.parcel_qa_gate(
            dict(good, black_tail_frames=2))["ok"])

    def test_toolchain_doctor(self):
        obs = {t: {"state": "verified"} for t in owner_pack.TOOLCHAIN}
        out = owner_pack.toolchain_doctor({"observations": obs})
        self.assertTrue(out["ok"])
        out = owner_pack.toolchain_doctor({"observations": {}})
        self.assertFalse(out["ok"])
        self.assertIn("ffmpeg", out["missing"])

    def test_external_skill_intake(self):
        out = owner_pack.external_skill_intake(
            {"candidates": [{"name": "x"}], "installed": []})
        self.assertFalse(out["ok"])
        self.assertFalse(out["auto_install"])
        out = owner_pack.external_skill_intake(
            {"candidates": [{"name": "x", "source": "s", "licence": "MIT",
                             "owner_approved": True}], "installed": []})
        self.assertTrue(out["ok"])


if __name__ == "__main__":
    unittest.main()
