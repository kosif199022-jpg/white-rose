from io import BytesIO
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import wave

from white_rose.reelcue_wav import render


RATE = 8000


def wav(path, count, sample=(12000,), rate=RATE):
    with wave.open(str(path), "wb") as f:
        f.setparams((len(sample), 2, rate, 0, "NONE", "not compressed"))
        f.writeframes(struct.pack("<" + "h"*len(sample), *sample)*count)


def frames(data):
    with wave.open(BytesIO(data)) as f:
        assert f.getsampwidth() == 2 and f.getnchannels() == 2 and f.getframerate() == RATE
        return list(struct.iter_unpack("<hh", f.readframes(f.getnframes())))


def scene():
    return dict(title="Cue mix", duration_s=2, cues=[
        dict(id="theme", kind="score", tempo_bpm=120, start_s=.25, end_s=1.75,
             fade_in_s=.125, fade_out_s=.125, gain_db=0, duck_under_dialogue=True, duck_db=-12),
    ], dialogue=[
        dict(id="voice-a", start_s=.5, end_s=.9),
        dict(id="voice-b", start_s=.7, end_s=1.25),
    ])


class ReelCueWavTests(unittest.TestCase):
    def test_mix_uses_fades_union_duck_exact_positions_and_stereo(self):
        with tempfile.TemporaryDirectory() as d:
            theme, sfx, voice = (Path(d) / p for p in ("theme.wav", "sfx.wav", "voice.wav"))
            wav(theme, 12000, (12000, -6000))
            wav(sfx, 1000, (500,))
            wav(voice, 16000, (700, 900))
            originals = [p.read_bytes() for p in (theme, sfx, voice)]
            job = scene()
            job["cues"].append(dict(id="hit", kind="sfx", start_s=.75, end_s=.875, gain_db=0))
            out = frames(render(job, {"theme": theme, "hit": sfx}, RATE, voice))
            self.assertEqual(len(out), 16000)
            self.assertEqual(out[1999:2001], [(700, 900)]*2)
            self.assertEqual(out[2500], (6706, -2103))
            self.assertEqual(out[3999:4001], [(12700, -5100)]*2)
            self.assertGreater(out[4060][0], out[4120][0])
            self.assertEqual(out[4120], (3714, -607))
            self.assertEqual(out[5999:6001], [(3714, -607), (4214, -107)])
            self.assertEqual(out[6999:7001], [(4214, -107), (3714, -607)])
            self.assertEqual(out[7200], (3714, -607))  # overlapping windows do not restart the gain ramp
            self.assertEqual(out[9999:10001], [(12700, -5100)]*2)
            self.assertEqual(out[13999:14001], [(700, 900)]*2)
            self.assertEqual([p.read_bytes() for p in (theme, sfx, voice)], originals)

    def test_wrong_sample_count_rate_and_clipped_mix_fail(self):
        with tempfile.TemporaryDirectory() as d:
            src, voice = Path(d)/"theme.wav", Path(d)/"voice.wav"
            wav(src, 11999)
            with self.assertRaisesRegex(ValueError, "sample duration"):
                render(scene(), {"theme": src}, RATE)
            wav(src, 12000, rate=16000)
            with self.assertRaisesRegex(ValueError, "sample rate"):
                render(scene(), {"theme": src}, RATE)
            wav(src, 12000, (30000,))
            wav(voice, 16000, (15000,))
            with self.assertRaisesRegex(ValueError, "clips"):
                render(scene(), {"theme": src}, RATE, voice)

    def test_cli_keeps_existing_file_and_refuses_duplicate_mapping(self):
        with tempfile.TemporaryDirectory() as d:
            job, theme, out = (Path(d) / p for p in ("job.json", "theme.wav", "out.wav"))
            job.write_text(json.dumps(scene()), encoding="utf-8")
            wav(theme, 12000)
            cmd = [sys.executable, "-m", "white_rose.reelcue_wav", str(job), str(out),
                   "--stem", "theme", str(theme), "--sample-rate", str(RATE)]
            self.assertNotEqual(subprocess.run([*cmd, "--stem", "theme", str(theme)],
                                               capture_output=True).returncode, 0)
            self.assertFalse(out.exists())
            subprocess.run(cmd, capture_output=True, check=True)
            before = out.read_bytes()
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(out.read_bytes(), before)
