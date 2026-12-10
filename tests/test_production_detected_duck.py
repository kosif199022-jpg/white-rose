"""Measure automatically ducked audio after MP4 export."""
from array import array
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave

from white_rose import duck_audio
from white_rose.produce import produce

RATE=48000


def tone(hz, durations, channel_count=1):
    pcm=array("h",[0])*(3*RATE*channel_count)
    for start,end in durations:
        for i in range(start,end):
            value=round(12000*math.sin(math.tau*hz*i/RATE))
            pcm[i*channel_count]=value
            if channel_count==2:
                pcm[i*channel_count+1]=-value
    return pcm


def save(path,pcm):
    if sys.byteorder != "little":
        pcm=array("h",pcm)
        pcm.byteswap()
    with wave.open(str(path),"wb") as w:
        w.setparams((1,2,RATE,0,"NONE","not compressed"))
        w.writeframes(pcm.tobytes())


class DetectedDuck(unittest.TestCase):
    def test_antiphase_stereo_and_short_transient(self):
        pcm=tone(990,[(1000,1250),(RATE,2*RATE)],2)
        ranges,proof=duck_audio._detect(pcm,2,3*RATE,{"threshold_dbfs":None})
        self.assertEqual(ranges, [[920,2080]])
        self.assertEqual(proof["method"],"voice_stem_energy_20ms")
        self.assertEqual(len(proof["segments_sha256"]),64)

    def test_settings_and_silence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            save(root/"v.wav",tone(990,[]))
            save(root/"m.wav",tone(440,[(0,3*RATE)]))
            spec={"voice":"v.wav","music":"m.wav"}
            for flags in ({"detect_speech":True},{"detect_speech":{"threshold_dbfs":True}},
                          {"detect_speech":{"threshold_dbfs":float("nan")}},
                          {"detect_speech":{"unsupported":1}},
                          {"detect_speech":{},"speech_ms":[[0,200]]},{}):
                with self.subTest(flags=flags), self.assertRaises(ValueError):
                    duck_audio.prepare({**spec,**flags},root,48,16)
            plan=duck_audio.prepare({**spec,"detect_speech":{}},root,48,16)
            with self.assertRaisesRegex(ValueError,"no sustained activity"):
                duck_audio.mix(plan,root/"silent.wav")
            self.assertFalse((root/"silent.wav").exists())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
    def test_detection_drives_audible_export_without_moving_captions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            save(root/"v.wav",tone(990,[(RATE,2*RATE)]))
            save(root/"m.wav",tone(440,[(0,3*RATE)]))
            inputs=[(root/x).read_bytes() for x in ("v.wav","m.wav")]
            (root/"scene.json").write_text(json.dumps({"width":128,"height":144,
                "background":"#252e40","strokes":[]}))
            opts={"width":128,"height":144,"fps":16,"mode":"pro",
                  "sound_mix":{"voice":"v.wav","music":"m.wav","detect_speech":{},"duck_db":-18},
                  "words":[{"start_ms":1000,"end_ms":2000,"text":"صوت واضح"}],
                  "shots":[{"kind":"draw","source":"scene.json","frames":48}]}
            job=root/"job.json"
            job.write_text(json.dumps(opts))
            out=root/"mix.mp4"
            report=produce(job,out)
            self.assertTrue(report["decode_verified"])
            self.assertEqual(report["frames"],48)
            self.assertEqual(report["sound"]["speech_windows_ms"],[[920,2080]])
            self.assertIn("00:00:01,000 --> 00:00:02,000",out.with_suffix(".srt").read_text("utf8"))
            self.assertEqual([ (root/x).read_bytes() for x in ("v.wav","m.wav") ],inputs)
            pcm=array("h")
            pcm.frombytes(subprocess.check_output(["ffmpeg","-v","error","-i",out,
                         "-vn","-ac","1","-ar","48000","-f","s16le","-"]))
            if sys.byteorder!="little":
                pcm.byteswap()
            def level(hz,t):
                start=round(t*RATE)
                return abs(sum(pcm[i]*complex(math.cos(math.tau*hz*i/RATE),
                     math.sin(math.tau*hz*i/RATE)) for i in range(start,start+4800))/2400)
            self.assertGreater(level(440,.25),2000)
            self.assertLess(level(440,1.30),.20*level(440,.25))
            self.assertGreater(level(990,1.30),6000)
            self.assertGreater(level(440,2.70),.85*level(440,.25))
