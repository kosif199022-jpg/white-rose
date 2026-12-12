"""blender.bpyscene: spec -> bpy script, AST validation, stub dry-run.

Blender is not installed; nothing here claims a real scene or render.
"""
import ast
import json
import unittest

from white_rose import bpyscene

SPEC = {
    "name": "Demo",
    "collections": ["Props", {"name": "Hero", "parent": "Props"}],
    "materials": {"Gold": {"base_color": [0.8, 0.6, 0.1, 1.0],
                           "metallic": 1.0, "roughness": 0.25}},
    "objects": [
        {"name": "Ball", "type": "sphere", "radius": 1.2,
         "location": [0, 0, 1.2], "material": "Gold", "collection": "Hero",
         "keyframes": [{"frame": 1, "location": [0, 0, 1.2]},
                       {"frame": 48, "location": [0, 0, 3.0],
                        "rotation_deg": [0, 0, 90]}]},
        {"name": "Box", "type": "cube", "size": 2, "location": [3, 0, 1]},
        {"name": "Pillar", "type": "cylinder", "radius": 0.5, "depth": 3,
         "location": [-3, 0, 1.5]},
        {"name": "Floor", "type": "plane", "size": 12},
        {"name": "Cam", "type": "camera", "location": [6, -8, 4],
         "rotation_deg": [70, 0, 35], "lens": 40},
        {"name": "Key", "type": "light", "light_type": "AREA",
         "location": [4, -4, 6], "energy": 800},
    ],
    "world": {"color": [0.02, 0.03, 0.05, 1.0], "strength": 0.6},
    "render": {"engine": "CYCLES", "resolution": [1080, 1920],
               "samples": 128, "filepath": "/tmp/out/frame_",
               "frame_end": 96},
    "save_as": "/tmp/demo.blend",
    "render_still": True,
}


class BuildTests(unittest.TestCase):
    def test_script_parses_and_validates(self):
        src = bpyscene.build_bpy_script(SPEC)
        ast.parse(src)
        check = bpyscene.validate_bpy_script(src)
        self.assertTrue(check["ok"], check["errors"])
        self.assertEqual(check["ops_calls"],
                         ["bpy.ops.render.render",
                          "bpy.ops.wm.save_as_mainfile"])

    def test_deterministic(self):
        self.assertEqual(bpyscene.build_bpy_script(SPEC),
                         bpyscene.build_bpy_script(SPEC))

    def test_data_api_first(self):
        src = bpyscene.build_bpy_script(SPEC)
        for token in ("bpy.data.objects.new", "bpy.data.collections.new",
                      "bpy.data.materials.new", "objects.link",
                      "keyframe_insert", "scene.cycles.samples",
                      "scene.camera"):
            self.assertIn(token, src)
        self.assertNotIn("primitive_cube_add", src)

    def test_eevee_fallback_and_samples(self):
        spec = {"objects": [{"name": "C", "type": "camera"}],
                "render": {"engine": "EEVEE", "samples": 32}}
        src = bpyscene.build_bpy_script(spec)
        self.assertIn("BLENDER_EEVEE_NEXT", src)
        self.assertIn("BLENDER_EEVEE'", src)
        self.assertIn("taa_render_samples = 32", src)

    def test_no_code_injection_via_names(self):
        spec = {"name": "x'); import os; os.system('id",
                "objects": [{"name": "A\nimport os", "type": "cube"}]}
        src = bpyscene.build_bpy_script(spec)
        check = bpyscene.validate_bpy_script(src)
        self.assertTrue(check["ok"], check["errors"])
        self.assertNotIn("\nimport os", src)

    def test_invalid_specs_rejected(self):
        bad = [
            {},
            {"objects": []},
            {"objects": [{"name": "A", "type": "torus"}]},
            {"objects": [{"name": "A", "type": "cube"},
                         {"name": "A", "type": "cube"}]},
            {"objects": [{"name": "A", "type": "cube",
                          "material": "Nope"}]},
            {"objects": [{"name": "A", "type": "cube",
                          "collection": "Nope"}]},
            {"objects": [{"name": "A", "type": "light",
                          "light_type": "LASER"}]},
            {"objects": [{"name": "A", "type": "cube", "scale": 0}]},
            {"objects": [{"name": "A", "type": "cube",
                          "keyframes": [{"frame": 1}]}]},
            {"objects": [{"name": "A", "type": "cube"}], "bogus": 1},
            {"objects": [{"name": "A", "type": "cube"}],
             "render": {"engine": "VRAY"}},
            {"objects": [{"name": "A", "type": "cube"}],
             "render_still": True, "render_animation": True},
            {"objects": [{"name": "A", "type": "cube"}],
             "active_camera": "A"},
            {"materials": {"M": {"roughness": 2}},
             "objects": [{"name": "A", "type": "cube"}]},
        ]
        for spec in bad:
            with self.assertRaises(ValueError, msg=str(spec)):
                bpyscene.build_bpy_script(spec)


class ValidateTests(unittest.TestCase):
    def test_rejects_syntax_and_forbidden(self):
        self.assertFalse(bpyscene.validate_bpy_script("def (")["ok"])
        self.assertFalse(
            bpyscene.validate_bpy_script("import bpy\neval('1')\n")["ok"])
        self.assertFalse(
            bpyscene.validate_bpy_script("print(1)\n")["ok"])


class DryRunTests(unittest.TestCase):
    def test_records_everything(self):
        run = bpyscene.dry_run(SPEC)
        self.assertTrue(run["ok"])
        self.assertFalse(run["blender_present"])
        self.assertEqual(run["objects_created"], 6)
        self.assertEqual(run["collections_created"], 2)
        self.assertEqual(run["materials_created"], 1)
        self.assertEqual(run["meshes_created"], 4)
        self.assertEqual(run["keyframes"], 3)
        self.assertEqual(run["ops_calls"],
                         ["bpy.ops.render.render",
                          "bpy.ops.wm.save_as_mainfile"])
        json.dumps(run)  # proof artifact must be JSON-able

    def test_handler(self):
        result = bpyscene.HANDLERS["blender.bpyscene"]({"spec": SPEC})
        self.assertTrue(result["validation"]["ok"])
        self.assertEqual(result["dry_run"]["objects_created"], 6)
        self.assertNotIn("calls", result["dry_run"])


if __name__ == "__main__":
    unittest.main()
