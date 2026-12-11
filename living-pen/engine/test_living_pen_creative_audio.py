import argparse
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import wave

import numpy as np

from living_pen.creative_audio import analyse_audio, apply_reveals, register
from living_pen.frame_exchange import make_packet
from living_pen.unified_scene import LivingPenScene


def _pinned_librosa():
    """The audio profile is pinned; another installed librosa is not that profile."""
    if not importlib.util.find_spec("librosa"):
        return False
    from importlib.metadata import version
    return version("librosa") == "0.11.0"


def write_track(path, bpm=120, silence=False):
    rate = 22050
    samples = np.zeros(rate * 10)
    if not silence:
        rng = np.random.default_rng(17)
        click = rng.uniform(-1, 1, 640) * np.exp(-np.arange(640) / 88)
        for t in np.arange(.5, 9.75, 60 / bpm):
            start = round(rate * t)
            samples[start:start + len(click)] = click
    left = np.asarray(samples * 29000, dtype="<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(np.stack((left, -left), axis=-1).tobytes())


def sample_scene():
    return {"version": 1, "width": 96, "height": 96, "fps": 24, "frames": 96,
            "layers": [{"id": "ink", "strokes": [
                {"id": "stem", "points": [[10, 42], [60, 30]], "color": [150, 70, 100]}
            ]}]}


class BeatTimelineTest(unittest.TestCase):
    def test_schedule_uses_beat_windows_for_actual_pen_visibility(self):
        s = sample_scene()
        tl = {"fps": 24, "beats": [{"frame": t} for t in (12, 24, 36, 48)]}
        out = apply_reveals(s, tl)
        self.assertEqual(out["layers"][0]["strokes"][0]["reveal"], [12, 24])
        self.assertNotIn("reveal", s["layers"][0]["strokes"][0])
        self.assertEqual(make_packet(LivingPenScene(out), 0)["paths"], [])
        self.assertEqual(make_packet(LivingPenScene(out), 26)["paths"][0]["id"], "stem")
        self.assertEqual(apply_reveals(out, tl), out)
        with self.assertRaisesRegex(ValueError, "not enough"):
            apply_reveals(s, {"fps": 24, "beats": []})

    @unittest.skipUnless(_pinned_librosa(), "requires optional librosa==0.11.0 profile")
    def test_librosa_tracks_known_120_bpm_opposite_phase_stereo(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "click.wav"
            write_track(path)
            r = analyse_audio(path, 24)
            self.assertEqual(r["engine"], "librosa")
            self.assertAlmostEqual(r["estimated_bpm"], 120, delta=3)
            self.assertGreaterEqual(len(r["beats"]), 14)
            self.assertEqual(r["frames"], 240)
            beat_frames = [b["frame"] for b in r["beats"]]
            self.assertEqual(beat_frames, sorted(set(beat_frames)))
            self.assertTrue(all(11 <= b-a <= 13 for a,b in zip(beat_frames,beat_frames[1:])))
            first = r["beats"][0]["seconds"]
            self.assertLess(abs(first * 2 - round(first * 2)), .16)
            output = Path(root) / "timeline.json"
            scene = Path(root) / "scene.json"
            scene.write_text(json.dumps(sample_scene()), encoding="utf-8")
            parser = argparse.ArgumentParser()
            register(parser.add_subparsers())
            args = parser.parse_args(["creative-beats", str(path), "--scene", str(scene),
                                      "--out", str(output), "--approve-write"])
            self.assertEqual(args.ext_func(args), 0)
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(payload["beats"], r["beats"])
            self.assertEqual(payload["reveal_scene"]["layers"][0]["strokes"][0]["reveal"], beat_frames[:2])
            self.assertEqual(args.ext_func(args), 1)

    @unittest.skipUnless(_pinned_librosa(), "requires optional librosa==0.11.0 profile")
    def test_silent_audio_and_frame_bound(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "silent.wav"
            write_track(path, silence=True)
            r = analyse_audio(path, 30)
        self.assertEqual(r["status"], "no_beats_detected")
        self.assertEqual(r["beats"], [])
        self.assertEqual(r["estimated_bpm"], 0)
        with self.assertRaisesRegex(ValueError, "fps"):
            analyse_audio(path, 0)


if __name__ == "__main__":
    unittest.main()
