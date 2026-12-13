"""Tests for the bounded, optional native TIC-80 workforce raster."""
import io
import os
import struct
import tempfile
import unittest

from PIL import Image

from living_pen import frame_exchange, unified_scene, workforce_proof
from living_pen import workforce_dec7_tic80 as tic80


def packet():
    return frame_exchange.make_packet(unified_scene.LivingPenScene(workforce_proof.SPEC), 7)


class Tic80ProbeTest(unittest.TestCase):
    def test_cart_uses_only_generated_fixed_lua(self):
        original = packet()
        changed = packet()
        changed["paths"][0]["id"] = "exit()"
        cart, palette, coords = tic80._cart(original)
        self.assertEqual(cart, tic80._cart(changed)[0])
        self.assertEqual(struct.unpack("<BHB", cart[:4]), (5, len(cart)-4, 0))
        self.assertEqual(len(palette), 6)
        self.assertEqual(len(coords), len(original["paths"][0]["points"]))
        self.assertIn(b"line(", cart)
        changed["paths"][0]["points"][0] = ["exit()", 42000]
        with self.assertRaisesRegex(ValueError, "coordinate"):
            tic80._cart(changed)

    def test_unverified_and_missing_executables_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                tic80.render(packet(), tmp, None)
            with open(os.path.join(tmp,"tic80"),"wb") as f:
                f.write(b"not a pinned binary")
            if os.name == "posix" and os.uname().sysname == "Linux" and os.uname().machine == "x86_64":
                with self.assertRaisesRegex(ValueError,"hash mismatch"):
                    tic80.render(packet(), tmp, tmp)

    def test_framebuffer_must_have_native_palette_rows_and_stroke(self):
        probe = packet()
        _, palette, coords = tic80._cart(probe)
        header = b"LP_COLORS:" + palette.hex().encode() + b"\n"
        blank = (b"LP_ROW:" + b"0"*96 + b"\n") * 96
        with self.assertRaisesRegex(ValueError, "invalid"):
            tic80._decode(header, palette, coords, probe)
        with self.assertRaisesRegex(ValueError, "missed"):
            tic80._decode(header + blank, palette, coords, probe)

    def test_native_output_is_repeatable_and_tracks_shift(self):
        profile = os.environ.get("LIVING_PEN_TIC80_PROFILE")
        if not profile:
            self.skipTest("optional pinned TIC-80 profile is not configured")
        original = packet()
        shifted = packet()
        shifted["paths"][0]["points"] = [[x, y + 14_000] for x, y in shifted["paths"][0]["points"]]
        with tempfile.TemporaryDirectory() as tmp:
            a, version = tic80.render(original, tmp, profile)
            b, _ = tic80.render(original, tmp, profile)
            c, _ = tic80.render(shifted, tmp, profile)
        self.assertEqual(version, tic80.VERSION)
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)
        from PIL.ImageChops import offset
        with Image.open(io.BytesIO(a)) as source, Image.open(io.BytesIO(c)) as moved:
            self.assertEqual(offset(source, 0, 14).tobytes(), moved.tobytes())


if __name__ == "__main__":
    unittest.main()
