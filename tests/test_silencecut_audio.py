import struct
import tempfile
import unittest
import wave
from pathlib import Path

from white_rose.silencecut import silencecut_compile
from white_rose.silencecut_audio import render


class SilenceAudioTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source, self.out = (Path(tmp.name)/p for p in ("source.wav", "trim.wav"))
        self.rate = 8000
        self.left = struct.pack("<hh", 1700, -1400)*8000
        self.right = struct.pack("<hh", -2300, 2900)*8000
        self.write_source(b"\x00"*32000)
        self.plan = silencecut_compile("test", [{"label":"pause", "start_s":1, "end_s":2}], 3,
                                      keep_pad_s=.125, speech=[{"start_s":0,"end_s":1},
                                                                {"start_s":2,"end_s":3}])

    def write_source(self, middle):
        with wave.open(str(self.source), "wb") as file:
            file.setparams((2, 2, self.rate, 0, "NONE", "not compressed"))
            file.writeframes(self.left + middle + self.right)

    def test_removed_pause_keeps_every_other_stereo_sample(self):
        proof = render(self.source, self.plan, self.out)
        with wave.open(str(self.out), "rb") as file:
            self.assertEqual((file.getframerate(),file.getnchannels(),file.getnframes()),
                             (8000,2,17000))
            self.assertEqual(file.readframes(17000),self.left+b"\x00"*4000+self.right)
        self.assertEqual(proof["removed_frames"],7000)
        self.assertEqual(proof["spans"],[[0,8500],[15500,24000]])
        with self.assertRaisesRegex(ValueError,"new"):
            render(self.source,self.plan,self.out)

    def test_declared_silence_with_audible_sample_fails_without_export(self):
        self.write_source(b"\x00"*16000+struct.pack("<hh",0,-5000)+b"\x00"*15996)
        with self.assertRaisesRegex(ValueError, "not quiet"):
            render(self.source,self.plan,self.out)
        self.assertFalse(self.out.exists())

    def test_declared_speech_is_protected_even_in_a_quiet_interval(self):
        plan = silencecut_compile("test", [{"label":"pause","start_s":1,"end_s":2}],3,
                                  keep_pad_s=.125,speech=[{"start_s":1.2,"end_s":1.3}])
        with self.assertRaisesRegex(ValueError,"speech"):
            render(self.source,plan,self.out)
        self.assertFalse(self.out.exists())

    def test_stale_plan_and_source_duration_fail(self):
        self.plan["title"] = "mismatch"
        with self.assertRaisesRegex(ValueError,"hash"):
            render(self.source,self.plan,self.out)
        self.plan["title"] = "test"
        self.write_source(b"\x00"*32004)
        with self.assertRaisesRegex(ValueError,"duration"):
            render(self.source,self.plan,self.out)
        self.assertFalse(self.out.exists())
