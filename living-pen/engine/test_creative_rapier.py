"""React Three Rapier fixed-rig contract and optional native smoke test."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree as ET

from living_pen import creative_rapier as rap
from living_pen.unified_scene import LivingPenScene


def fixture():
    return LivingPenScene({
        "version": 1, "width": 160, "height": 160, "fps": 24, "frames": 48,
        "layers": [{"id": "ink", "strokes": [{
            "id": "leaf", "points": [[40, 25], [65, 18], [75, 35]], "color": [180, 160, 52],
        }]}],
    })


class RapierTest(unittest.TestCase):
    def test_reject_missing_profile_and_fake_receipt(self):
        with self.assertRaises(FileNotFoundError):
            rap.native(None)
        with self.assertRaises(ValueError):
            rap.verify_native(dict(schema=rap.NATIVE, backend="react-three-rapier",
                                   version="2.2.0", rapier="0.19.2", fps=60, poses=[[0,3,0]]*121))

    def test_no_unapproved_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"no.json"
            with self.assertRaises(PermissionError):
                rap.export(fixture(), "leaf", 0, None, out)
            self.assertFalse(out.exists())

    @unittest.skipUnless(os.environ.get("LIVING_PEN_RAPIER_PROFILE"), "native React Three Rapier profile not set")
    def test_real_react_wasm_contact_moves_pen_svg(self):
        env = os.environ["LIVING_PEN_RAPIER_PROFILE"]
        with tempfile.TemporaryDirectory() as tmp:
            trace, svg = (Path(tmp)/name for name in ("motion.json", "motion.svg"))
            self.assertEqual(rap.export(fixture(), "leaf", 0, env, trace, approved=True)["poses"], 121)
            plan = json.loads(trace.read_bytes())
            self.assertEqual(plan["geometry"]["paths"][0]["id"], "leaf")
            offsets = plan["y_down_offsets_mpx"]
            self.assertEqual(offsets[0], 0)
            self.assertGreater(offsets[45], offsets[58])
            self.assertGreater(offsets[120], offsets[58])
            rap.export(fixture(), "leaf", 0, env, svg, approved=True)
            root = ET.fromstring(svg.read_bytes())
            animation = root.find(".//{%s}animateTransform" % rap.NS)
            self.assertEqual(len(animation.get("values").split(";")), 121)
            self.assertEqual(animation.get("values").split(";")[-1], f"0 {offsets[-1]/1000:.3f}")
            with self.assertRaises(FileExistsError):
                rap.export(fixture(), "leaf", 0, env, svg, approved=True)
