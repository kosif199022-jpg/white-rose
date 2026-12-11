"""Actual Living Pen output plus guard tests for original visual tool bridges."""
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest

from living_pen import workforce_b5_art as art


class ArtProofTests(unittest.TestCase):
    def test_rejects_unbounded_or_nonfinite_strokes(self):
        cases=[b"[]",b"x"*1_000_001,b"[[[NaN,3],[0,1]]]*",
               json.dumps([[[0,1],[True,22]]]*4).encode(),
               b"[[[NaN,0],[1,1]],[[0,0],[1,1]],[[0,0],[1,1]],[[0,0],[1,1]]]"]
        for payload in cases:
            with self.subTest(payload_size=len(payload)),self.assertRaises(ValueError):
                art.drawable(payload,[1,2,3])

    def test_modified_profile_not_executed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            probe=root/"probe";probe.mkdir()
            folder,pins=art.PINS["FishDraw"]
            profile=root/"art-native"/folder
            profile.mkdir(parents=True)
            (profile / next(iter(pins))).write_text("throw new Error('do not execute')")
            with self.assertRaisesRegex(ValueError,"hash mismatch"):
                art.tool("FishDraw",probe,root)
            self.assertFalse((probe/"fishdraw.png").exists())

    @unittest.skipUnless(os.environ.get("LIVING_PEN_B5_ART_PROFILE"),"pinned art profile missing")
    def test_end_to_end_twice(self):
        profiles=Path(os.environ["LIVING_PEN_B5_ART_PROFILE"])
        with tempfile.TemporaryDirectory() as tmp:
            for name in art.NAMES:
                digests=[]
                for attempt in range(2):
                    with self.subTest(name=name,attempt=attempt):
                        root=Path(tmp)/f"{name}-{attempt}";root.mkdir()
                        status,receipt=art.tool(name,root,profiles)
                        self.assertEqual(status,"verified_raster" if name=="Processing" else "verified_png")
                        self.assertEqual(receipt["executed"],name)
                        self.assertFalse(receipt["fallback"])
                        self.assertGreater(receipt["rendered_strokes"],0)
                        if name!="Processing":
                            self.assertGreater(receipt["marks"],120)
                        digest=hashlib.sha256((root/receipt["artifact"]).read_bytes()).hexdigest()
                        self.assertEqual(digest,receipt["artifact_sha256"])
                        if name=="LineDraw":
                            self.assertEqual(receipt["input_sha256"],hashlib.sha256((root/"fixture.png").read_bytes()).hexdigest())
                        digests.append((digest,receipt.get("geometry_sha256") or receipt["input_sha256"]))
                self.assertEqual(digests[0],digests[1])
