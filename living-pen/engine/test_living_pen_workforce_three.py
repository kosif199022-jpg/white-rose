import hashlib
from pathlib import Path
import shutil
import tempfile
import unittest

from living_pen import (
    frame_exchange, unified_scene, workforce_extras, workforce_proof,
    workforce_three_native as native,
)


class NativeEditableScenes(unittest.TestCase):
    def packet(self):
        scene = unified_scene.LivingPenScene(workforce_proof.SPEC)
        return frame_exchange.make_packet(scene, 7)

    def check_tool(self, name, state, native_types):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            packet = self.packet()
            actual, proof = native.tool(name,root,packet)
            self.assertEqual(state,actual)
            self.assertIn(proof["native_type"],native_types)
            self.assertEqual(proof["points"],sum(len(p["points"]) for p in packet["paths"]))
            self.assertFalse(proof["fallback"])
            output = root/proof["artifact"]
            self.assertEqual(proof["artifact_sha256"],hashlib.sha256(output.read_bytes()).hexdigest())
            with self.assertRaises(FileExistsError):
                native.tool(name,root,packet)

    @unittest.skipUnless(shutil.which("blender"),"Blender missing")
    def test_native_grease_pencil_scene(self):
        self.check_tool("Grease Pencil","verified_blend",("GREASEPENCIL","GPENCIL"))

    @unittest.skipUnless(shutil.which("godot4") or shutil.which("godot"),"Godot missing")
    def test_native_godot_scene(self):
        self.check_tool("Godot","verified_scene",("Line2D",))

    @unittest.skipUnless(shutil.which("godot4") or shutil.which("godot"),"Godot missing")
    def test_native_gdscript_geometry_renders(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            pts, version = native.geometry("GDScript",root)
            self.assertTrue(version.startswith("4."))
            verified = workforce_extras.verify_curve(pts)
            proof = workforce_proof.write_png(workforce_proof.plan_points(verified),root/"native.png")
            self.assertEqual(proof["height"],256)
            self.assertEqual(proof["width"],256)

    def test_bad_receipts_not_accepted(self):
        with self.assertRaises(ValueError):
            native.receipt("incorrect")
        with self.assertRaises(ValueError):
            native.receipt('PEN_RECEIPT {}\nPEN_RECEIPT {}')
