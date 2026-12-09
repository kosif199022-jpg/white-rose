import json
from pathlib import Path
import shutil
import struct
import tempfile
import unittest
import wave

from white_rose import beat_cut_review, produce


class BeatCutReviewTests(unittest.TestCase):
    def test_no_audio_and_no_cuts_are_distinct(self):
        def fail(*args,**kwargs):
            raise AssertionError("must not decode audio")
        cuts = [{"start_frame":0},{"start_frame":18}]
        opts = beat_cut_review.options({"bpm":120})
        self.assertEqual(beat_cut_review.report(fail,None,None,16,48,cuts,False,opts)["status"],
                         "no_soundtrack")
        self.assertEqual(beat_cut_review.report(fail,None,None,16,48,cuts[:1],True,opts)["status"],
                         "no_cuts")

    def test_review_does_not_trust_unsupported_grid(self):
        from unittest.mock import patch
        with patch("white_rose.beat_cut_review.audio_pulse.analyze",
                   return_value={"supported_grid_frames":[8,16,24],"onset_support":.45}):
            cuts = [{"start_frame":0},{"start_frame":16}]
            result = beat_cut_review.report(None,None,None,16,48,cuts,True,(120,1))
        self.assertEqual(result["status"],"no_supported_beat_grid")
        self.assertEqual(result["cuts"],[])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
    def test_measures_onbeat_and_offbeat_cuts_after_aac_export(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            rate=16000
            samples=bytearray(4*rate*2)
            for j in range(1,8):
                at=j*rate//2
                for i in range(420):
                    struct.pack_into("<h",samples,2*(at+i),
                                     round(17000*(1-i/420)*(1 if i%20<10 else -1)))
            with wave.open(str(root/"click.wav"),"wb") as w:
                w.setparams((1,2,rate,0,"NONE","not compressed"))
                w.writeframes(samples)
            Image.new("RGB",(72,128),(24,65,130)).save(root/"graphic.png")
            project=root/"project.json"
            project.write_text(json.dumps({"mode":"pro","fps":16,"width":72,"height":128,
                    "sound":"click.wav","beat_cut_review":{"bpm":120},
                    "shots":[{"kind":"reveal","frames":n,"source":"graphic.png"} for n in (16,19,29)]}))
            r=produce.produce(project,root/"out.mp4")
            proof=r["beat_cut_review"]
            self.assertEqual(r["frames"],64)
            self.assertEqual(proof["status"],"measured")
            self.assertEqual(proof["aligned_count"],1)
            self.assertEqual([p["cut_frame"] for p in proof["cuts"]],[16,35])
            self.assertEqual([p["aligned"] for p in proof["cuts"]],[True,False])
            self.assertEqual([p["nearest_supported_beat_frame"] for p in proof["cuts"]],[16,32])
            self.assertFalse(proof["retimed"])
