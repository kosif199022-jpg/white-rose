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


N,RATE=52_800,48_000
SPEC={"first":"a.wav","second":"b.wav","after_shot":0,"overlap_ms":200}
SCENE={"width":96,"height":128,"background":"#434058","paper_grain":0,"strokes":[]}


def wav(path, samples):
    data=struct.pack("<"+"h"*len(samples),*samples)
    with wave.open(str(path),"wb") as w:
        w.setparams((1,2,RATE,0,"NONE","not compressed"))
        w.writeframes(data)


def tone(f):
    return [round(9000*math.sin(2*math.pi*f*i/RATE)) for i in range(N)]


def render(p,spec):
    (p/"scene.json").write_text(json.dumps(SCENE))
    (p/"job.json").write_text(json.dumps({"mode":"pro","width":96,"height":128,"fps":12,
        "sound_crossfade":spec,"shots":[{"kind":"draw","source":"scene.json","frames":12}]*2}))
    return produce(p/"job.json",p/"out.mp4")


class EqualPowerAudio(unittest.TestCase):
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"needs FFmpeg")
    def test_aac_has_both_tones_at_cut_and_leaves_picture_timing(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            wav(p/"a.wav",tone(400)); wav(p/"b.wav",tone(800))
            proof=render(p,SPEC)
            self.assertEqual(proof["frames"],24)
            self.assertEqual(proof["shots"][1]["start_frame"],12)
            self.assertFalse(proof["source_audio_preserved"])
            self.assertEqual(proof["sound"]["overlap_samples"],[43200,52800])
            self.assertEqual(proof["sound"]["sample_count"],96000)
            decoded=subprocess.check_output(["ffmpeg","-v","error","-i",str(p/"out.mp4"),
                                              "-vn","-f","s16le","-ac","1","-ar",str(RATE),"-"])
            samples=struct.unpack("<"+"h"*(len(decoded)//2),decoded)
            def power(t,f):
                block=samples[t:t+1200]
                c=sum(x*math.cos(2*math.pi*f*i/RATE) for i,x in enumerate(block))
                s=sum(x*math.sin(2*math.pi*f*i/RATE) for i,x in enumerate(block))
                return math.hypot(c,s)*2/len(block)
            self.assertGreater(power(12000,400),7500)
            self.assertLess(power(12000,800),350)
            self.assertGreater(power(47400,400),4800)
            self.assertGreater(power(47400,800),4800)
            self.assertLess(power(72000,400),350)
            self.assertGreater(power(72000,800),7500)

    def test_pcm_is_unchanged_outside_overlap_and_clipping_is_rejected(self):
        from white_rose import audio_crossfade
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            wav(p/"a.wav",[9000]*N); wav(p/"b.wav",[-3000]*N)
            plan=audio_crossfade.prepare(SPEC,p,[12,12],12)
            r=audio_crossfade.mix(plan,p/"mix.wav")
            with wave.open(str(p/"mix.wav")) as w:
                self.assertEqual(w.getnframes(),96000)
                samples=struct.unpack("<96000h",w.readframes(96000))
            self.assertTrue(all(x==9000 for x in samples[:43200]))
            self.assertTrue(all(x==-3000 for x in samples[52800:]))
            self.assertAlmostEqual(samples[48000],round((9000-3000)/math.sqrt(2)),delta=2)
            self.assertLess(r["max_step_in_join_pcm"],10)
            wav(p/"a.wav",[30000]*N); wav(p/"b.wav",[30000]*N)
            with self.assertRaisesRegex(ValueError,"would clip"):
                audio_crossfade.mix(plan,p/"clip.wav")
            self.assertFalse((p/"clip.wav").exists())

    def test_wrong_source_length_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)
            wav(p/"a.wav",[0]*(N-1)); wav(p/"b.wav",[0]*N)
            with self.assertRaisesRegex(ValueError,"source lengths"):
                render(p,SPEC)
            self.assertFalse((p/"out.mp4").exists())
