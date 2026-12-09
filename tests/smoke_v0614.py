"""Analyze real audio samples and prove the timed effect in decoded video."""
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

def make_audio(path, times):
    with wave.open(str(path),"wb") as w:
        w.setparams((1,2,16000,0,"NONE","not compressed"))
        w.writeframes(b"".join(struct.pack("<h",int(11000*math.sin(i*.19)) if
                     any(t <= i/16000 < t+.095 for t in times) else 0)
                     for i in range(32000)))

class AudioPulse(unittest.TestCase):
    def fixture(self, root, times):
        make_audio(root/"track.wav",times)
        (root/"scene.json").write_text(json.dumps({"width":64,"height":64,
                                "background":"#505050","paper_grain":0,"strokes":[]}))
        j={"mode":"pro","fps":16,"width":64,"height":64,"sound":"track.wav",
           "shots":[{"source":"scene.json","kind":"draw","frames":32}],
           "audio_pulse":{"strength":.15},
           "words":[{"start_ms":450,"end_ms":1770,"text":"النص ثابت"}]}
        (root/"job.json").write_text(json.dumps(j))
        return root/"job.json"

    def test_analysis_changes_pixels_only_near_two_measured_onsets(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); path=root/"render.mp4"
            try:
                r=produce(self.fixture(root,[.5,1.25]),path)
            except ValueError as exc:
                self.fail(str(exc))
            self.assertEqual(r["audio_pulse"]["onset_frames"],[8,20])
            self.assertIn("00:00:00,450 --> 00:00:01,770",path.with_suffix(".srt").read_text())
            raw=subprocess.check_output([shutil.which("ffmpeg"),"-v","error","-i",str(path),
                       "-an","-f","rawvideo","-pix_fmt","gray","-threads","1","-"])
            n=64*64
            self.assertEqual(len(raw),32*n)
            values=[sum(raw[i*n:(i+1)*n])/n for i in range(32)]
            self.assertGreater(values[8],values[4]+20)
            self.assertGreater(values[20],values[16]+20)
            self.assertLess(abs(values[7]-values[4]),3)
            self.assertLess(abs(values[28]-values[4]),3)

    def test_silence_does_not_invent_pulses(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            try:
                r=produce(self.fixture(root,[]),root/"render.mp4")
            except ValueError as exc:
                self.fail(str(exc))
            self.assertEqual(r["audio_pulse"]["onset_frames"],[])
            self.assertFalse(r["audio_pulse"]["pixels_adjusted"])
