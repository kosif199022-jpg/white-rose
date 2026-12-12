from pathlib import Path
import tempfile
import unittest
from unittest import mock

from white_rose import nodebox_art


class NodeBoxArtTests(unittest.TestCase):
    def test_reject_sample_count(self):
        with self.assertRaises(ValueError):
            nodebox_art.validate(b"0 0\n")

    def test_profile_hash_checked_before_class_execution(self):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root) / "dec09-nodebox" / "classes"
            folder.mkdir(parents=True)
            (folder / "Probe.class").write_bytes(b"not approved")
            dst = Path(root)/"curve.svg"
            with mock.patch.object(nodebox_art.shutil, "which", return_value="/usr/bin/java"):
                with mock.patch.object(nodebox_art.subprocess, "run") as child:
                    with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                        nodebox_art.artwork(Path(root), dst)
                    child.assert_not_called()
            self.assertFalse(dst.exists())

    def test_svg_create_is_exclusive(self):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root)/"curve.svg"
            with mock.patch.object(nodebox_art, "geometry",
                                   return_value=([[[0,0],[1,1]]], {"points":2})):
                self.assertEqual(nodebox_art.artwork(Path(root), p), {"points":2})
                self.assertIn("<polyline", p.read_text())
                with self.assertRaises(FileExistsError):
                    nodebox_art.artwork(Path(root), p)
