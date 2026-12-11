import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from white_rose.lensblock_view import render_view


def scene():
    return {"title": "push", "duration_s": 2,
            "objects": [{"id": "actor", "kind": "actor", "size": 0.5, "position": [0, 0, 0]},
                        {"id": "lamp", "kind": "prop", "size": 0.2, "position": [1, 0, 0]}],
            "cameras": [{"id": "camera", "keys": [
                {"t": 0, "position": [0, 0, 8], "look_at": [0, 0, 0], "fov": 60},
                {"t": 2, "position": [0, 0, 4], "look_at": [0, 0, 0], "fov": 60}]}],
            "nodes": [{"id": "s", "kind": "start"},
                      {"id": "a", "kind": "shot", "camera": "camera", "subject": "actor", "duration_s": 2},
                      {"id": "e", "kind": "end"}],
            "edges": [{"from": "s", "to": "a"}, {"from": "a", "to": "e"}]}


class LensblockViewTests(unittest.TestCase):
    def test_projected_proxy_grows_on_push_in_and_readback_matches(self):
        with TemporaryDirectory() as work:
            before, after = (Path(work, f"{x}.png") for x in ("before", "after"))
            p = render_view(scene(), 0, before, size=(192, 128))
            q = render_view(scene(), 2, after, size=(192, 128))
            actor = lambda proof: next(x for x in proof["proxies"] if x["id"] == "actor")
            self.assertEqual(actor(q)["center"], [96, 64])
            self.assertAlmostEqual(actor(q)["radius_px"] / actor(p)["radius_px"], 2)
            self.assertEqual(q["sha256"], hashlib.sha256(after.read_bytes()).hexdigest())
            with Image.open(before) as a, Image.open(after) as b:
                self.assertNotEqual(a.getpixel((104, 64)), b.getpixel((104, 64)))

    def test_behind_camera_omitted(self):
        with TemporaryDirectory() as work:
            s = scene()
            s["objects"].append({"id":"behind","position":[0,0,9],"size":0.5})
            result = render_view(s, 0, Path(work, "view.png"))
            self.assertNotIn("behind", [x["id"] for x in result["proxies"]])

    def test_missing_camera_leaves_no_file(self):
        with TemporaryDirectory() as work:
            s = scene()
            s["nodes"][1]["camera"] = "missing"
            o = Path(work, "view.png")
            with self.assertRaisesRegex(ValueError, "diagnostics"):
                render_view(s, 0, o)
            self.assertFalse(o.exists())
