from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest import mock

from white_rose import cindy_art


class CindyArtTests(unittest.TestCase):
    def test_invalid_sample_packet(self):
        with self.assertRaises(ValueError):
            cindy_art.verify(b'{"ctype":"list","value":[]}')

    def test_reject_changed_bundle_before_execution(self):
        with TemporaryDirectory() as d:
            profile = Path(d) / "dec8-cindy"
            profile.mkdir()
            (profile / "Cindy.js").write_bytes(b"not the approved bundle")
            output = Path(d) / "curve.svg"
            with mock.patch.object(cindy_art.subprocess, "run") as process:
                with self.assertRaisesRegex(ValueError, "hash mismatch"):
                    cindy_art.artwork(Path(d), output)
                process.assert_not_called()
            self.assertFalse(output.exists())

    def test_output_is_editable_svg_and_not_replaced(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            output = root / "curve.svg"
            with mock.patch.object(cindy_art, "geometry",
                                   return_value=([[[0,0],[1,1]]], {"points":2})):
                self.assertEqual(cindy_art.artwork(root, output), {"points":2})
                self.assertIn("<polyline", output.read_text())
                with self.assertRaises(FileExistsError):
                    cindy_art.artwork(root, output)
