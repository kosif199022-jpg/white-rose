import json
import shutil
import subprocess
from pathlib import Path
import tempfile
import unittest

from white_rose.language_layers import make_scene
from white_rose.produce import produce


def node_types():
    node = shutil.which("node")
    return node and subprocess.run([
        node, "--experimental-strip-types", "-e", "const x: number=1"
    ], capture_output=True, timeout=5).returncode == 0


def lua():
    return any(shutil.which(exe) for exe in ("lua", "lua5.4", "lua5.3", "texlua"))


@unittest.skipUnless(node_types() and lua(), "requires TypeScript-capable Node and Lua")
class TypescriptLuaLayers(unittest.TestCase):
    def test_both_native_workers_are_repeatable_and_seed_sensitive(self):
        with tempfile.TemporaryDirectory() as tmp:
            def render(seed):
                return make_scene({"width":180, "height":320, "layers":[
                    {"language":"typescript", "seed":seed}, {"language":"lua","seed":seed}]}, tmp)
            scene, workers = render(9)
            self.assertEqual([x["language"] for x in workers], ["typescript", "lua"])
            self.assertEqual(len(scene["strokes"]), sum(x["strokes"] for x in workers))
            self.assertEqual((scene, workers), render(9))
            for before, after in zip(workers, render(10)[1]):
                self.assertNotEqual(before["stroke_sha256"], after["stroke_sha256"])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
    def test_both_workers_render_a_joint_production(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"scene.json").write_text(json.dumps({"width":72,"height":128,"layers":[
                {"language":"typescript","seed":90},{"language":"lua","seed":98}]}))
            (root/"project.json").write_text(json.dumps({"mode":"pro","width":72,"height":128,
                "fps":16,"sound":None,"shots":[{"kind":"language","source":"scene.json","frames":16}]}))
            output = root/"out.mp4"
            info = produce(root/"project.json", output)
            self.assertTrue(info["decode_verified"])
            self.assertEqual(info["frames"],16)
            self.assertEqual([x["language"] for x in info["shots"][0]["language_workers"]],
                             ["typescript","lua"])
            decoded = subprocess.check_output(["ffmpeg","-v","error","-i",str(output),
                                               "-f","framemd5","-"], text=True)
            hashes = [row.rsplit(",",1)[-1].strip() for row in decoded.splitlines()
                      if row and not row.startswith("#")]
            self.assertEqual(len(hashes),16)
            self.assertGreater(len(set(hashes)),8)
