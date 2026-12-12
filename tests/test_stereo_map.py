import random
import struct
import tempfile
import unittest
import wave
from pathlib import Path
from white_rose import stereo_map


class StereoMapTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        r = random.Random(9)
        self.a = [(r.randrange(-2500, 2501), r.randrange(-3000, 3001)) for _ in range(8000)]

    def write(self, name, samples, rate=8000):
        p = self.folder / name
        with wave.open(str(p), "wb") as f:
            f.setparams((2, 2, rate, 0, "NONE", "not compressed"))
            f.writeframes(b"".join(struct.pack("<hh", *xy) for xy in samples))
        return p

    def analyze(self, src, out):
        return stereo_map.audit(self.write("src.wav", src), self.write("out.wav", out))

    def test_preserves_order_independent_of_gain_and_dc(self):
        r = self.analyze(self.a, [(x*2+31,y+16) for x,y in self.a])
        self.assertTrue(r["passed"])
        self.assertEqual(r["mapping"], {"left": "left", "right": "right"})

    def test_swap_and_inversion_can_coexist(self):
        r = self.analyze(self.a, [(y,-x) for x,y in self.a])
        self.assertFalse(r["passed"])
        self.assertEqual(r["mapping"], {"left": "right", "right": "left"})
        self.assertEqual(r["inverted_output"], ["right"])

    def test_coherent_source_is_indeterminate(self):
        src = [(x,-x) for x,_ in self.a]
        r = self.analyze(src, src)
        self.assertIsNone(r["passed"])
        self.assertEqual(r["status"], "ambiguous_reference")

    def test_silence_or_copied_channel_does_not_pass(self):
        for output in ([(x,0) for x,_ in self.a], [(x,x) for x,_ in self.a]):
            with self.subTest(first=output[0]):
                self.assertIsNone(self.analyze(self.a, output)["passed"])

    def test_mismatched_length_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "aligned"):
            self.analyze(self.a, self.a[:-1])
