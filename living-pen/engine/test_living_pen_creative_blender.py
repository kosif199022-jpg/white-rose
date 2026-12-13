from argparse import ArgumentParser
from copy import deepcopy
import hashlib
from pathlib import Path
import shutil
import tempfile
import unittest

from living_pen import creative_blender as adapter, frame_exchange, unified_scene

SCENE = Path(unified_scene.__file__).with_name("sample_paper_rose.json")


class CreativeBlenderTests(unittest.TestCase):
    def test_register_bounded_cli(self):
        parser = ArgumentParser()
        adapter.register(parser.add_subparsers(dest="command", required=True))
        args = parser.parse_args(["creative-blender", "scene.json", "--frame", "12",
                                  "--out", "target.blend", "--approve-write"])
        self.assertEqual(args.frame, 12)
        self.assertIs(args.ext_func, adapter.handle)
        self.assertTrue(args.approve_write)

    def test_missing_approval_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"test.blend"
            with self.assertRaises(PermissionError):
                adapter.handoff(None, 0, out)
            self.assertFalse(out.exists())
            out.write_bytes(b"unchanged")
            with self.assertRaises(FileExistsError):
                adapter.handoff(None, 0, out, approved=True)
            self.assertEqual(out.read_bytes(), b"unchanged")

    def test_geometry_mismatch_rejected(self):
        p = dict(width=100, height=100, background=[245,250,255],
                 paths=[dict(id="ink", layer="marks", color=[3,5,6], opacity_permille=900,
                             width_mpx=2000, points=[[50000,50000],[51000,51000]])])
        data = dict(width=100, height=100, background=[245,250,255],
                    paths=[dict(id="ink", name="LivingPen_0", layer="marks",
                                rgba=[3/255,5/255,6/255,.9], bevel=.01,
                                points=[[0,0,0,1],[.01,-.01,0,1]])])
        self.assertEqual(adapter._validate_geometry(p, data),
                         [dict(stroke_id="ink", object_name="LivingPen_0", type="CURVE", points=2)])
        for key, value in (("points", [[0,0,0,1],[.2,0,0,1]]), ("id", "wrong"),
                           ("layer", "wrong"), ("bevel", 0), ("rgba", [0,0,0,1])):
            bad = deepcopy(data)
            bad["paths"][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                adapter._validate_geometry(p, bad)
        invalid = deepcopy(data)
        invalid["paths"].append(deepcopy(invalid["paths"][0]))
        with self.assertRaises(ValueError):
            adapter._validate_geometry(p, invalid)

    @unittest.skipUnless(shutil.which("blender"), "optional native Blender executable required")
    def test_reopened_native_editable_project(self):
        scene = unified_scene.load(SCENE)
        packet = frame_exchange.make_packet(scene, 55)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"verified.blend"
            receipt = adapter.handoff(scene, 55, out, approved=True)
            with out.open("rb") as f:
                self.assertEqual(f.read(7), b"BLENDER")
                f.seek(0)
                self.assertEqual(hashlib.file_digest(f, "sha256").hexdigest(), receipt["sha256"])
        self.assertTrue(receipt["native_reopened"])
        self.assertFalse(receipt["mcp"]["live_server_tested"])
        self.assertEqual(receipt["mcp"]["status"],"manual_handoff_only")
        actual = {v["stroke_id"]:v["points"] for v in receipt["editable_objects"]}
        self.assertEqual(actual, {v["id"]:len(v["points"]) for v in packet["paths"]})
        self.assertGreater(sum(actual.values()), 500)


if __name__ == "__main__":
    unittest.main()
