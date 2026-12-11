import hashlib
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from living_pen import workforce_dec6_odin as probe, workforce_proof
from living_pen.workforce_dec4_batch6 import validate_leaf


class OdinProbe(unittest.TestCase):
    def test_unknown_probe_does_not_start_toolchain(self):
        with patch.object(probe.subprocess, "run") as calls:
            with self.assertRaises(ValueError):
                probe.geometry("Not Odin", Path("."), None)
            calls.assert_not_called()

    def test_missing_and_unrecognized_archives_do_not_execute(self):
        with tempfile.TemporaryDirectory() as tmp, \
             patch.object(probe.platform, "system", return_value="Linux"), \
             patch.object(probe.platform, "machine", return_value="x86_64"), \
             patch.object(probe.shutil, "which", return_value="/usr/bin/gcc"), \
             patch.object(probe.subprocess, "run") as calls:
            root = Path(tmp)
            with self.assertRaises(FileNotFoundError):
                probe.geometry("Odin", root, root)
            archive = root / probe.ARCHIVE
            archive.parent.mkdir()
            archive.write_bytes(b"not from the pinned release")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                probe.geometry("Odin", root, root)
            calls.assert_not_called()

    def test_oracle_rejects_correctly_shaped_wrong_geometry(self):
        raw = (probe.MARKER + "\n" + ("P 1000 2000\n" * 33 + "END\n") * 2).encode()
        with self.assertRaisesRegex(ValueError, "oracle"):
            validate_leaf(raw, probe.MARKER, "Odin")

    @unittest.skipUnless(os.environ.get("PEN_DEC6_PROFILES"), "isolated Odin profile required")
    def test_native_art(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            strokes, receipt = probe.geometry("Odin", root, Path(os.environ["PEN_DEC6_PROFILES"]))
            self.assertTrue(receipt["native"])
            self.assertFalse(receipt["fallback"])
            self.assertEqual(receipt["version"], f"Odin {probe.VERSION}")
            self.assertEqual([len(stroke) for stroke in strokes], [33, 33])
            self.assertEqual(strokes[0][0], [0.12, 0.76])
            self.assertEqual(strokes[1][-1], [0.88, 0.76])
            target = root / "odin.png"
            image = workforce_proof.write_png(workforce_proof.plan_strokes(strokes), target)
            self.assertEqual((image["width"], image["height"]), (256, 256))
            self.assertEqual(image["artifact_sha256"], hashlib.sha256(target.read_bytes()).hexdigest())
