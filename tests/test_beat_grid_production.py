"""Prove that beat-grid evidence corresponds to visible rendered accents."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from white_rose import audio_pulse, beat_map
from white_rose.produce import produce


class BeatGridProduction(unittest.TestCase):
    def test_option_validation(self):
        for options in ({"mode":"any"}, {"bpm":120}, {"mode":"beat_grid","bpm":500},
                        {"mode":"beat_grid","strength":.15}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                audio_pulse.read_options(options)

    def test_silence_and_single_hit_are_not_a_beat_grid(self):
        for onsets in ([], [.5]):
            with patch("white_rose.audio_pulse.beat_map.track_beats", return_value=(onsets, 120, onsets)):
                report = audio_pulse.beat_pulses([], 16, 16, .10, None)
            self.assertFalse(report["pixels_adjusted"])
            self.assertEqual(report["onset_frames"], [])
            self.assertEqual(report["method"], "beat_grid")

    @unittest.skipUnless(all(shutil.which(t) for t in ("ffmpeg","ffprobe")), "FFmpeg tools required")
    def test_120bpm_from_audio_acts_on_rendered_pixels(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            beats=beat_map.write_click_wav(root/"click.wav",seconds=4,first_beat=.5)
            (root/"scene.json").write_text(json.dumps({
                "width":64,"height":64,"background":"#545454","paper_grain":0,"strokes":[]}))
            job={"mode":"pro","width":64,"height":64,"fps":16,"sound":"click.wav",
                 "shots":[{"kind":"draw","source":"scene.json","frames":64}],
                 "audio_pulse":{"mode":"beat_grid","strength":.10},
                 "words":[{"start_ms":670,"end_ms":2600,"text":"الإيقاع والضوء"}]}
            cfg=root/"job.json"; cfg.write_text(json.dumps(job))
            out=root/"proof.mp4"; proof=produce(cfg,out)
            receipt=proof["audio_pulse"]
            self.assertTrue(proof["decode_verified"])
            self.assertAlmostEqual(receipt["beat_bpm"],120,delta=2)
            self.assertEqual(len(receipt["onset_frames"]),len(beats))
            for measured, expected in zip(receipt["onset_frames"], beats):
                self.assertAlmostEqual(measured, expected*16, delta=1)
            self.assertIn("00:00:00,670 --> 00:00:02,600",out.with_suffix(".srt").read_text())
            raw=subprocess.check_output([shutil.which("ffmpeg"),"-v","error","-i",str(out),
                "-an","-f","rawvideo","-pix_fmt","gray","-threads","1","-"])
            n=64*64
            self.assertEqual(len(raw),64*n)
            gray=[sum(raw[i*n:(i+1)*n])/n for i in range(64)]
            for frame in receipt["onset_frames"]:
                self.assertGreater(gray[frame],gray[0]+14)
            self.assertLess(abs(gray[4]-gray[0]),3)
