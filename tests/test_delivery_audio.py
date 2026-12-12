import tempfile
import unittest
import wave
from pathlib import Path
from white_rose import delivery_audio


def make_wav(path, pairs, rate=8000):
    import struct
    with wave.open(str(path), "wb") as stream:
        stream.setparams((2, 2, rate, 0, "NONE", "not compressed"))
        stream.writeframes(b"".join(struct.pack("<hh", *p) for p in pairs))


class DeliveryAudioTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.a, self.b, self.c = [root / name for name in ("approved.wav", "export.wav", "review.wav")]
        self.pairs = [((37*i % 2041)-1020, (61*i % 1069)-534) for i in range(2400)]

    def test_only_explicit_end_padding_is_trimmed(self):
        make_wav(self.a, self.pairs)
        make_wav(self.b, self.pairs + [(0,0)]*12)
        with self.assertRaisesRegex(ValueError, "padding"):
            delivery_audio.align_tail(self.a, self.b, self.c, 0)
        self.assertEqual(delivery_audio.align_tail(self.a, self.b, self.c, 12), (self.c, 12))
        self.assertEqual(self.c.read_bytes(), self.a.read_bytes())

    def test_short_or_different_rate_outputs_rejected(self):
        make_wav(self.a, self.pairs)
        make_wav(self.b, self.pairs[:-1])
        with self.assertRaisesRegex(ValueError, "shorter"):
            delivery_audio.align_tail(self.a, self.b, self.c, 4096)
        make_wav(self.b, self.pairs, 9000)
        with self.assertRaisesRegex(ValueError, "sample rate"):
            delivery_audio.align_tail(self.a, self.b, self.c, 0)

    def test_reports_independent_gates(self):
        make_wav(self.a, self.pairs)
        make_wav(self.b, [(r,l) for l,r in self.pairs])
        r = delivery_audio.check_wav(self.b, self.a, self.c, 0)
        self.assertFalse(r["passed"])
        self.assertTrue(r["mono"]["passed"])
        self.assertEqual(r["stereo_reference"]["status"], "routing_changed")

    def test_optional_reference_and_quiet_not_approved(self):
        make_wav(self.b, [(0,0)]*2400)
        r = delivery_audio.check_wav(self.b, None, self.c, 0)
        self.assertFalse(r["passed"])
        self.assertIsNone(r["stereo_reference"])
        self.assertEqual(r["mono"]["status"], "inconclusive_quiet")
