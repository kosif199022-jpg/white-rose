from io import BytesIO
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import wave

from white_rose.foleychamber_wav import render


RATE = 8000


def wav(path, samples, rate=RATE):
    with wave.open(str(path), "wb") as out:
        out.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        out.writeframes(struct.pack("<" + "h" * len(samples), *samples))


def job(decay=.5):
    return {
        "title": "Footsteps across a room",
        "duration_s": 2,
        "fps": 20,
        "chamber": {"width_m": 6, "depth_m": 4, "echo_s": .1, "echo_decay": decay},
        "sources": [{"id": "step", "kind": "foley", "gain": .5}],
        "cues": [{"id": "a", "source": "step", "start_s": .25, "duration_s": .65,
                  "keyframes": [{"t": 0, "x": 0, "y": 0, "door": 1},
                                {"t": .5, "x": 6, "y": 0, "door": 1}]}],
    }


def frames(raw):
    with wave.open(BytesIO(raw), "rb") as w:
        assert w.getnchannels() == 2 and w.getsampwidth() == 2
        return w.getframerate(), list(struct.iter_unpack("<hh", w.readframes(w.getnframes())))


class FoleyChamberWavTests(unittest.TestCase):
    def test_real_pcm_pan_and_echo_at_exact_samples(self):
        with tempfile.TemporaryDirectory() as folder:
            stem = Path(folder) / "source.wav"
            wav(stem, [12000] + [0]*3999 + [12000])
            source = stem.read_bytes()
            rate, stereo = frames(render(job(), {"step": stem}, RATE))
            self.assertEqual(rate, RATE)
            self.assertEqual(len(stereo), RATE*2)
            self.assertTrue(all(item == (0, 0) for item in stereo[:2000]))
            # At x=0/6, range loss is 1/(1+.35*3), gain .5.
            dry = round(12000 * .5 / 2.05)
            self.assertEqual(stereo[2000], (dry, 0))
            self.assertEqual(stereo[6000], (0, dry))
            self.assertEqual(stereo[2800], (round(12000 * .5 / 2.05 * .25), 0))
            self.assertEqual(stereo[6800], (0, round(12000 * .5 / 2.05 * .25)))
            self.assertEqual(stereo[6799], (0, 0))
            self.assertEqual(stereo[8400], (0, round(12000 * .5 / 2.05 * .0625)))
            self.assertEqual(stem.read_bytes(), source)

    def test_rate_length_overlap_and_tail_fail_closed(self):
        with tempfile.TemporaryDirectory() as folder:
            stem = Path(folder) / "source.wav"
            wav(stem, [32767], 16000)
            with self.assertRaisesRegex(ValueError, "sample rate"):
                render(job(), {"step": stem}, RATE)
            wav(stem, [32767] * 6000)
            with self.assertRaisesRegex(ValueError, "without trimming"):
                render(job(), {"step": stem}, RATE)
            wav(stem, [32767])
            scene = job(0)
            scene["sources"][0]["gain"] = 1.5
            scene["cues"][0]["keyframes"] = [{"t": 0, "x": 3, "y": 0}]
            scene["cues"].append(dict(scene["cues"][0], id="b"))
            with self.assertRaisesRegex(ValueError, "mix clips"):
                render(scene, {"step": stem}, RATE)
            scene = job()
            scene["cues"][0]["start_s"] = 1.8
            scene["cues"][0]["duration_s"] = .1
            scene["cues"][0]["keyframes"] = scene["cues"][0]["keyframes"][:1]
            with self.assertRaisesRegex(ValueError, "echo would extend"):
                render(scene, {"step": stem}, RATE)

    def test_cli_no_overwrite_even_after_success(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            stem, out, scene = (root / p for p in ("source.wav", "mix.wav", "scene.json"))
            wav(stem, [1000, 0, 2000])
            scene.write_text(json.dumps(job()), encoding="utf-8")
            cmd = [sys.executable, "-m", "white_rose.foleychamber_wav", str(scene),
                   str(out), "--asset", "step", str(stem), "--sample-rate", str(RATE)]
            subprocess.run(cmd, check=True, capture_output=True)
            old = out.read_bytes()
            p = subprocess.run(cmd, capture_output=True)
            self.assertNotEqual(p.returncode, 0)
            self.assertEqual(out.read_bytes(), old)
            self.assertEqual(frames(old)[1][2000][0], 244)
