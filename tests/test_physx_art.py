import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest import mock

from white_rose import physx_art


class PhysXArtTests(unittest.TestCase):
    def test_missing_profile_writes_no_svg(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            with mock.patch.object(physx_art.shutil, "which", return_value="/usr/bin/node"):
                with self.assertRaises(FileNotFoundError):
                    physx_art.artwork(root, root / "new.svg")
            self.assertFalse((root / "new.svg").exists())

    def test_wrong_profile_is_rejected_before_execution(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "dec11-physx").mkdir()
            (root / "dec11-physx" / "physx-js-webidl.mjs").write_bytes(b"wrong")
            with mock.patch.object(physx_art.shutil, "which", return_value="/usr/bin/node"):
                with mock.patch.object(physx_art.subprocess, "run") as child:
                    with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                        physx_art.artwork(root, root / "new.svg")
                    child.assert_not_called()

    def test_reject_wrong_engine_or_sample_count(self):
        with self.assertRaises(ValueError):
            physx_art.validate_physics(json.dumps({"version":"0", "points":[]}))
        with self.assertRaises(ValueError):
            physx_art.validate_physics(json.dumps({"version":"5.12.0", "points":[]}))

    def test_svg_dimensions_and_no_overwrite(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            out = root / "new.svg"
            with mock.patch.object(physx_art, "physics",
                                   return_value=([[[0,0],[1,1]]], {"points":2})):
                self.assertEqual(physx_art.artwork(root, out), {"points":2})
                self.assertIn('points="16.000,16.000 496.000,496.000"', out.read_text())
                with self.assertRaises(FileExistsError):
                    physx_art.artwork(root, out)
