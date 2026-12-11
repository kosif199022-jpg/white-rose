from io import BytesIO
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import wave

from white_rose.eventsfx_wav import render


RATE = 8000


def mono(path, duration, amplitude, rate=RATE):
    with wave.open(str(path), "wb") as f:
        f.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        f.writeframes(struct.pack("<h", amplitude)*round(rate*duration))


def frames(data):
    with wave.open(BytesIO(data)) as f:
        assert f.getsampwidth() == 2 and f.getnchannels() == 2 and f.getframerate() == RATE
        return list(struct.iter_unpack("<hh", f.readframes(f.getnframes())))


def sound(sid, duration, priority, cooldown=0, variations=1):
    return dict(id=sid, duration_s=duration, priority=priority, gain_db=0,
                cooldown_s=cooldown, variations=variations, max_voices=1)


def event(eid, sound_id, time, *, pan=-1, offset=0):
    return dict(id=eid, kind="impact", sound=sound_id, time_s=time, pan=pan,
                intensity=1, distance_m=1, sync_offset_ms=offset)


def setup(folder):
    assets = {("step", 1): folder/"step1.wav", ("step", 2): folder/"step2.wav",
              ("bell", 1): folder/"bell.wav"}
    mono(assets["step", 1], .8, 7000)
    mono(assets["step", 2], .8, 11000)
    mono(assets["bell", 1], .3, 8500)
    job = dict(title="Timing proof", duration_s=2, max_voices=1,
               sounds=[sound("step", .8, 20, .2, 2), sound("bell", .3, 80)],
               events=[event("a", "step", .25, offset=20),
                       event("muted", "step", .4), event("b", "bell", .5, pan=1),
                       event("dropped", "step", .63), event("c", "step", 1)])
    return job, assets


class EventSfxWavTest(unittest.TestCase):
    def test_compiled_variants_priority_and_offsets_reach_actual_samples(self):
        with tempfile.TemporaryDirectory() as d:
            job, assets = setup(Path(d))
            snapshot = {k: p.read_bytes() for k, p in assets.items()}
            out = frames(render(job, assets, RATE))
            self.assertEqual(len(out), 16000)
            self.assertEqual(out[2159:2161], [(0, 0), (7000, 0)])
            self.assertEqual(out[3200], (7000, 0))  # cooldown retry did not replace the variant
            self.assertTrue(0 < out[3980][0] < 7000)
            self.assertEqual(out[3999:4001], [(0, 0), (0, 8500)])
            self.assertEqual(out[5040], (0, 8500))  # low priority event is dropped
            self.assertEqual(out[6399:6401], [(0, 8500), (0, 0)])
            self.assertEqual(out[7999:8001], [(0, 0), (11000, 0)])
            self.assertEqual(out[14399:14401], [(11000, 0), (0, 0)])
            self.assertEqual({k: p.read_bytes() for k, p in assets.items()}, snapshot)

    def test_rejects_missing_variants_wrong_length_and_strict_cooldown(self):
        with tempfile.TemporaryDirectory() as d:
            job, assets = setup(Path(d))
            with self.assertRaisesRegex(ValueError, "Missing selected"):
                render(job, {k:v for k,v in assets.items() if k != ("step", 2)}, RATE)
            with self.assertRaisesRegex(ValueError, "strict_cooldown"):
                render(dict(job, strict_cooldown=True), assets, RATE)
            mono(assets["step", 2], .7, 11000)
            with self.assertRaisesRegex(ValueError, "sample duration"):
                render(job, assets, RATE)
            job["events"][0]["sync_offset_ms"] = 100
            with self.assertRaisesRegex(ValueError, "sync_off"):
                render(job, assets, RATE)

    def test_cli_and_mix_clipping_without_overwriting(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            job, assets = setup(root)
            source, out = root/"job.json", root/"out.wav"
            source.write_text(json.dumps(job), encoding="utf-8")
            cmd = [sys.executable, "-m", "white_rose.eventsfx_wav", str(source), str(out),
                   "--sample-rate", str(RATE)]
            for (sid, variant), wav in assets.items():
                cmd += ["--asset", sid, str(variant), str(wav)]
            subprocess.run(cmd, check=True, capture_output=True)
            before = out.read_bytes()
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(out.read_bytes(), before)
            job["max_voices"] = 2
            mono(assets["step", 1], .8, 30000)
            mono(assets["bell", 1], .3, 30000)
            job["events"][2]["pan"] = -1
            with self.assertRaisesRegex(ValueError, "clips"):
                render(job, assets, RATE)
