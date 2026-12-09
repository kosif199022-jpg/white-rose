import json
import math
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest
import wave

from white_rose.produce import produce


def WAV(path,frames):
    with wave.open(str(path),"wb") as f:
        f.setparams((1,2,24000,0,"NONE","not compressed"))
        f.writeframes(frames)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"requires FFmpeg")
class SoundAlignment(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        a=self.root
        self.pcm=b"".join(struct.pack("<h",round(
            14000*math.sin(i*.2+.000001*i*i)*sum(math.exp(-((i-c)/230)**2) for c in (4100,18000,30800,41500))))
            for i in range(48000))
        WAV(a/"ref.wav",self.pcm)
        WAV(a/"late.wav",bytes(1442)+self.pcm)
        (a/"scene.json").write_text(json.dumps({"width":64,"height":64,"background":"#5a5770","strokes":[]}))
        self.job={"mode":"pro","width":64,"height":64,"fps":12,
                  "shots":[{"kind":"draw","source":"scene.json","frames":12} for _ in range(2)],
                  "words":[{"start_ms":650,"end_ms":1200,"text":"نفس التوقيت"}],
                  "audio_pulse":{"strength":.06}}

    def run_job(self,name,**changes):
        f=self.root/"job.json"
        f.write_text(json.dumps({**self.job,**changes}))
        out=self.root/f"{name}.mp4"
        return produce(f,out)

    def test_corrected_audio_matches_reference_in_final_mp4(self):
        baseline=self.run_job("reference",sound="ref.wav")
        result=self.run_job("corrected",sound="late.wav",sound_align_reference="ref.wav")
        self.assertEqual(result["sound"]["alignment"]["delay_samples"],721)
        self.assertEqual(result["sound"]["alignment"]["padded_frames"],0)
        self.assertEqual(result["audio_pulse"],baseline["audio_pulse"])
        self.assertEqual(result["cut_ranges"],baseline["cut_ranges"])
        self.assertEqual(result["subtitle_sha256"],baseline["subtitle_sha256"])
        self.assertFalse(result["source_audio_preserved"])
        def audio(name):
            return subprocess.check_output(["ffmpeg","-v","error","-i",str(self.root/f"{name}.mp4"),
                                            "-map","0:a:0","-f","s16le","-"])
        actual=audio("corrected")
        self.assertGreater(len(actual),90000)
        self.assertEqual(actual,audio("reference"))

    def test_bad_reference_or_wrong_audio_path_does_not_publish(self):
        WAV(self.root/"silence.wav",bytes(len(self.pcm)))
        for changes in ({"sound":"late.wav","sound_align_reference":"silence.wav"},
                        {"sound":"synthetic","sound_align_reference":"ref.wav"},
                        {"sound":"late.wav","sound_align_reference":"ref.wav","beat_cut_snap":{}}):
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError,"alignment|exact PCM"):
                self.run_job("bad",**changes)
        self.assertFalse((self.root/"bad.mp4").exists())
