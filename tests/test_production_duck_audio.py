from array import array
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import wave

from white_rose import duck_audio, produce


def _wav(path, hz, windows):
    v = array("h", [0]) * (48000*3)
    for start,end in windows:
        for i in range(start,end):
            v[i] = round(12000*math.sin(math.tau*hz*i/48000))
    with wave.open(str(path),"wb") as output:
        output.setparams((1,2,48000,0,"NONE","not compressed"))
        output.writeframes(v.tobytes())


class DuckAudioTests(unittest.TestCase):
    def test_window_merging_and_rejection(self):
        with tempfile.TemporaryDirectory() as temp:
            d=Path(temp)
            for name in ("v.wav","m.wav"):
                _wav(d/name,440,[(0,48000*3)])
            cfg={"voice":"v.wav","music":"m.wav","speech_ms":[[600,900],[1000,1600]],
                 "attack_ms":120,"release_ms":220,"duck_db":-18}
            plan=duck_audio.prepare(cfg,d,48,16)
            self.assertEqual(plan["windows"],[(28800,76800)])
            for patch in ({"duck_db":2},{"speech_ms":[[1700,1800],[600,700]]},
                          {"speech_ms":[[500,3100]]},{"voice":"m.wav"},
                          {"voice_gain":.8,"music_gain":.5}):
                with self.subTest(patch=patch), self.assertRaises(ValueError):
                    duck_audio.prepare({**cfg,**patch},d,48,16)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
    def test_exported_bed_ducks_but_voice_stays_audible(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            _wav(root/"v.wav",990,[(48000,96000)])
            _wav(root/"m.wav",440,[(0,144000)])
            scene={"width":144,"height":256,"fps":16,"frames":48,"grain":0,
                   "strokes":[{"points":[[72,108]],"radius":14,"color":"#e2ca8f"}]}
            (root/"scene.json").write_text(json.dumps(scene))
            mix={"voice":"v.wav","music":"m.wav","speech_ms":[[1000,2000]],"duck_db":-18}
            job={"width":144,"height":256,"fps":16,"mode":"pro","sound_mix":mix,
                 "shots":[{"kind":"draw","source":"scene.json","frames":48}]}
            (root/"job.json").write_text(json.dumps(job))
            before=(root/"v.wav").read_bytes(),(root/"m.wav").read_bytes()
            out=root/"duck.mp4"
            r=produce.produce(root/"job.json",out)
            self.assertTrue(r["decode_verified"])
            self.assertEqual(r["sound"]["type"],"voice_over_music_duck")
            self.assertEqual(r["sound"]["sample_count"],144000)
            self.assertEqual(before,((root/"v.wav").read_bytes(),(root/"m.wav").read_bytes()))
            pcm=subprocess.check_output(["ffmpeg","-v","error","-i",str(out),"-vn","-ac","1","-ar","48000",
                                         "-f","s16le","-"])
            a=array("h");a.frombytes(pcm)
            def tone(hz,t):
                start=round(t*48000); end=start+4800
                return abs(sum(a[i]*complex(math.cos(math.tau*hz*i/48000),math.sin(math.tau*hz*i/48000))
                               for i in range(start,end))/2400)
            self.assertGreater(tone(440,.30),2000)
            self.assertLess(tone(440,1.30),tone(440,.30)*.20)
            self.assertGreater(tone(990,1.30),6000)
            self.assertGreater(tone(440,2.70),tone(440,.30)*.85)
