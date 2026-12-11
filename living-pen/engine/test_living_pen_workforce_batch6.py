"""Contract checks for batch-6 native routes (C#, AnimCJK, Shan Shui, PyMO)."""
from fractions import Fraction
import os
from pathlib import Path
import tempfile
import unittest

from living_pen import workforce_dec4_batch6 as b6
from living_pen import workforce_proof

SVG = b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">
<path id="d1" d="M0 0Z"/>
<path style="--d:1s;" clip-path="url(#c1)" d="M421 74L554 171"/>
<path style="--d:2s;" clip-path="url(#c2)" d="M305 317L464 286L511 319"/>
<path style="--d:3s;" clip-path="url(#c3)" d="M110 506L183 515"/>
<path style="--d:4s;" clip-path="url(#c4)" d="M723 273L752 341"/>
<path style="--d:5s;" clip-path="url(#c5)" d="M534 466L771 721"/>
</svg>"""


def csharp_output():
    rows = [b6.CS_MARKER]
    for ctrl in b6.CS_CURVES:
        rows += ["P %d %d" % b6._casteljau(ctrl, Fraction(i, 32)) for i in range(33)] + ["END"]
    return ("\r\n".join(rows) + "\r\n").encode()


class Batch6Tests(unittest.TestCase):
    def test_registered_as_probes(self):
        for name in b6.NAMES:
            self.assertIn(name, workforce_proof.PROBES)
        rows = {r["name"]: r for r in workforce_proof.inventory()["entries"]}
        self.assertTrue(all(rows[n]["registered_probe"] for n in b6.NAMES))

    def test_csharp_exact_oracle_and_tamper(self):
        strokes = b6.validate_csharp(csharp_output())
        self.assertEqual([len(s) for s in strokes], [33, 33])
        self.assertEqual(strokes[0][0], [0.12, 0.76])
        bad = csharp_output().replace(b"P 1200 7600", b"P 1201 7600", 1)
        with self.assertRaises(ValueError):
            b6.validate_csharp(bad)
        with self.assertRaises(ValueError):
            b6.validate_csharp(csharp_output().replace(b"END", b"", 1))

    def test_animcjk_order_and_bounds(self):
        strokes = b6.animcjk_strokes(SVG)
        self.assertEqual(len(strokes), 5)
        self.assertEqual(strokes[1], [(305, 317), (464, 286), (511, 319)])
        with self.assertRaises(ValueError):
            b6.animcjk_strokes(SVG.replace(b"--d:3s;", b"--d:9s;"))
        with self.assertRaises(ValueError):
            b6.animcjk_strokes(SVG.replace(b"L183 515", b"L1830 515"))

    def test_normalise_bounds_and_dedupe(self):
        out = b6._normalise([[[0, 0], [0, 0], [10, 5]], [[5, 5], [10, 10]]])
        for s in out:
            for x, y in s:
                self.assertTrue(0.08 - 1e-9 <= x <= 0.92 + 1e-9 and 0.08 - 1e-9 <= y <= 0.92 + 1e-9)
        self.assertEqual(len(out[0]), 2)

    def test_missing_or_tampered_profile_is_not_verified(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("AnimCJK", "Shan Shui", "Pymo"):
                with self.subTest(name=name), self.assertRaises(FileNotFoundError):
                    b6.strokes(name, Path(tmp), tmp)
            fake = Path(tmp) / b6.ANIMCJK_FILE[0]
            fake.parent.mkdir(parents=True)
            fake.write_bytes(SVG)
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                b6.strokes("AnimCJK", Path(tmp), tmp)

    @unittest.skipUnless(os.name == "nt" and Path(os.environ.get("WINDIR", "C:/Windows"),
                         "Microsoft.NET/Framework64/v4.0.30319/csc.exe").is_file(), "Windows csc.exe required")
    def test_native_csharp(self):
        with tempfile.TemporaryDirectory() as tmp:
            strokes, meta = b6.csharp(Path(tmp))
        self.assertEqual(len(strokes), 2)
        self.assertFalse(meta["fallback"])
        self.assertIn("Visual C# Compiler", meta["version"])


if __name__ == "__main__":
    unittest.main()
