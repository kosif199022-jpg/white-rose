"""Optional native Excalidraw tests; no installations or network during tests."""
import os
from pathlib import Path
import tempfile
import unittest

from living_pen import frame_exchange, unified_scene, workforce_dec6_visual, workforce_proof
from living_pen.workforce_visual_web import validate_raster


def packet():
    return frame_exchange.make_packet(unified_scene.LivingPenScene(workforce_proof.SPEC), 7)


class ExcalidrawProbeTest(unittest.TestCase):
    def test_missing_profile_is_not_verified(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(FileNotFoundError):
                workforce_dec6_visual.render(packet(), Path(root), None)

    def test_native_canvas_matches_points_and_is_repeatable(self):
        profile = os.environ.get("LIVING_PEN_EXCALIDRAW_PROFILE")
        if not profile:
            self.skipTest("optional Excalidraw profile is not configured")
        original = packet()
        shifted = packet()
        shifted["paths"][0]["points"] = [[x, y + 14_000] for x, y in shifted["paths"][0]["points"]]
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            results = []
            for i, probe in enumerate((original, original, shifted)):
                out = root / str(i)
                out.mkdir()
                output, version = workforce_dec6_visual.render(probe, out, profile)
                self.assertEqual(workforce_dec6_visual.VERSION, version)
                results.append(output)
        self.assertEqual(results[0], results[1])
        self.assertNotEqual(results[0], results[2])
        with self.assertRaisesRegex(ValueError, "missing predicted stroke location"):
            validate_raster(results[0], shifted)


if __name__ == "__main__":
    unittest.main()
