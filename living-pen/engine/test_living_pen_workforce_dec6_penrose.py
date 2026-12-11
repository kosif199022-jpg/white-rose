import json
import os
from pathlib import Path
import tempfile
import unittest

from living_pen import workforce_dec6_penrose as probe
from living_pen import workforce_proof as proof


class NativePenrose(unittest.TestCase):
    def test_profile_required(self):
        with self.assertRaises(FileNotFoundError):
            probe.geometry("Penrose", None, None)

    def test_unsupported_probe_rejected(self):
        with self.assertRaises(ValueError):
            probe.geometry("another", None, None)

    def test_validator_rejects_wrong_coordinates_and_graph(self):
        before = [['`A`.ring',[30,0]], ['`B`.ring',[4,8]]]
        after = [['`A`.ring',[-62,18],35], ['`B`.ring',[62,-18],35],
                 ['`A`.link',[-61,18],[62,-18]]]
        raw = {"marker":probe.MARKER,"converged":True,"before":before,"after":after}
        with self.assertRaises(ValueError):
            probe.validate(json.dumps(raw).encode())
        after[2][1] = [-62,18]
        after[0][1][0] = 62
        with self.assertRaises(ValueError):
            probe.validate(json.dumps(raw).encode())

    @unittest.skipUnless(os.environ.get("LIVING_PEN_TEST_PENROSE"), "isolated Penrose profile required")
    def test_compiler_optimizer_and_nonblank_living_pen_render_are_repeatable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            profile = os.environ["LIVING_PEN_TEST_PENROSE"]
            strokes, meta = probe.geometry("Penrose", root, profile)
            second, second_meta = probe.geometry("Penrose", root, profile)
            self.assertEqual([len(s) for s in strokes], [2,65,65])
            self.assertEqual(strokes, second)
            self.assertEqual(meta["geometry_sha256"], second_meta["geometry_sha256"])
            self.assertEqual(strokes[0], [[0.2578125,0.4296875],[0.7421875,0.5703125]])
            self.assertTrue(meta["native"])
            self.assertFalse(meta["fallback"])
            self.assertEqual(meta["executed"], "Penrose")
            self.assertEqual(meta["points"], 132)
            target = root / "penrose.png"
            result = proof.write_png(proof.plan_strokes(strokes), target)
            again = proof.write_png(proof.plan_strokes(second), root / "penrose2.png")
            self.assertEqual(result["artifact_sha256"], again["artifact_sha256"])
