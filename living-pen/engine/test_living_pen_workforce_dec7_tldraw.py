"""Verify the unmodified tldraw SDK's development-only renderer without network."""
import os
from pathlib import Path
import tempfile
import unittest

from living_pen import frame_exchange, unified_scene, workforce_dec7_tldraw, workforce_proof
from living_pen.workforce_visual_web import validate_raster


def packet():
    return frame_exchange.make_packet(unified_scene.LivingPenScene(workforce_proof.SPEC), 7)


class TldrawProbeTest(unittest.TestCase):
    def test_unconfigured_is_not_verified(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(FileNotFoundError):
                workforce_dec7_tldraw.render(packet(), root, None)

    def test_native_png_is_repeatable_and_follows_moved_geometry(self):
        profile = os.environ.get("LIVING_PEN_TLDRAW_PROFILE")
        if not profile:
            self.skipTest("optional tldraw development profile is not configured")
        original, shifted = packet(), packet()
        shifted["paths"][0]["points"] = [[x, y + 14_000] for x, y in shifted["paths"][0]["points"]]
        with tempfile.TemporaryDirectory() as root:
            outputs = []
            for i, probe in enumerate((original, original, shifted)):
                target = Path(root) / str(i)
                target.mkdir()
                raw, version = workforce_dec7_tldraw.render(probe, target, profile)
                self.assertEqual(workforce_dec7_tldraw.VERSION, version)
                outputs.append(raw)
        self.assertEqual(outputs[0], outputs[1])
        self.assertNotEqual(outputs[0], outputs[2])
        with self.assertRaisesRegex(ValueError, "missing predicted stroke location"):
            validate_raster(outputs[0], shifted)


if __name__ == "__main__":
    unittest.main()
