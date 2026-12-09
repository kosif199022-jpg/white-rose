import array
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
import wave

from white_rose.wave_exact import align_wav, find_delay


def wav(path, data, rate=8000):
    samples=array.array("h",data)
    if sys.byteorder!="little":
        samples.byteswap()
    with wave.open(str(path),"wb") as f:
        f.setparams((1,2,rate,0,"NONE","not compressed"))
        f.writeframes(samples.tobytes())


class ExactPCM(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        rng=random.Random(941)
        self.samples=[rng.randrange(-18000,18000) for _ in range(16000)]
        self.a=self.root/"ref.wav"
        self.b=self.root/"target.wav"
        wav(self.a,self.samples)

    def test_positive_partial_millisecond_delay_is_exact_and_cli_matches(self):
        wav(self.b,[0]*137+self.samples+[0]*21)
        proof=find_delay(self.a,self.b)
        self.assertEqual((proof["delay_samples"],proof["verified_overlap_frames"]),(137,16000))
        self.assertAlmostEqual(proof["delay_ms"],17.125)
        run=subprocess.check_output([sys.executable,"-m","white_rose.wave_exact",str(self.a),str(self.b)])
        self.assertEqual(json.loads(run),proof)

    def test_cli_aligns_new_wav_without_altering_either_input(self):
        wav(self.b,[0]*137+self.samples+[0]*21)
        ref_bytes,target_bytes=self.a.read_bytes(),self.b.read_bytes()
        out=self.root/"aligned.wav"
        args=[sys.executable,"-m","white_rose.wave_exact",str(self.a),str(self.b),"--out",str(out)]
        proof=json.loads(subprocess.check_output(args))
        self.assertEqual(out.read_bytes(),ref_bytes)
        self.assertEqual((proof["output_frames"],proof["padded_frames"]),(16000,0))
        self.assertEqual(self.b.read_bytes(),target_bytes)
        self.assertNotEqual(subprocess.run(args,capture_output=True).returncode,0)
        self.assertEqual(out.read_bytes(),ref_bytes)

    def test_shortened_copy_detects_negative_delay(self):
        wav(self.b,self.samples[91:-47])
        proof=find_delay(self.a,self.b)
        self.assertEqual((proof["delay_samples"],proof["verified_overlap_frames"]),(-91,15862))
        out=self.root/"aligned.wav"
        result=align_wav(self.a,self.b,out)
        self.assertEqual(result["padded_frames"],138)
        expected=self.root/"expected.wav"
        wav(expected,[0]*91+self.samples[91:-47]+[0]*47)
        self.assertEqual(out.read_bytes(),expected.read_bytes())

    def test_single_changed_sample_prevents_exact_claim(self):
        target=self.samples.copy()
        target[1101]+=1
        wav(self.b,[0]*137+target)
        proof=find_delay(self.a,self.b)
        self.assertIsNone(proof["delay_samples"])
        self.assertEqual(proof["status"],"no_exact_match")
        output=self.root/"invalid.wav"
        with self.assertRaisesRegex(ValueError,"no unique exact"):
            align_wav(self.a,self.b,output)
        self.assertFalse(output.exists())

    def test_silence_and_repeating_patterns_are_unresolved(self):
        for signal in ([0]*8000,[12,205,323,880,-667]*1900):
            with self.subTest(signal=signal[:4]):
                wav(self.a,signal)
                wav(self.b,[0]*19+signal)
                self.assertIsNone(find_delay(self.a,self.b)["delay_samples"])

    def test_sample_rate_mismatch_fails_before_matching(self):
        wav(self.b,self.samples,16000)
        with self.assertRaisesRegex(ValueError,"format"):
            find_delay(self.a,self.b)
