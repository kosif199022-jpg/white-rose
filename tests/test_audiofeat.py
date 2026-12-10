import io
import math
import struct
import unittest
import wave
from white_rose import audiofeat

def click_track(sr=8000, seconds=4):
    samples = []
    for i in range(sr * seconds):
        t = i / sr
        beat = 1.0 if abs(t % 0.5) < 0.01 else 0.0
        samples.append(0.6 * beat * math.sin(2 * math.pi * 220 * t)
                       + 0.05 * math.sin(2 * math.pi * 440 * t))
    return samples

def bundle(**over):
    data = {"film": {"name": "dawn"}, "licence": "ISC",
            "source": {"link_mode": "optional-external"},
            "samples": click_track(), "sample_rate": 8000,
            "frame_size": 512, "hop": 256,
            "status": "completed", "accepted": []}
    data.update(over)
    return data

class AudiofeatTests(unittest.TestCase):
    def test_features_measured(self):
        out = audiofeat.audiofeat_compile(
            click_track(), sample_rate=8000,
            frame_size=512, hop=256)
        self.assertGreater(out["peak_rms"], 0.05)
        self.assertTrue(all("centroid_hz" in f for f in out["frames"]))
    def test_tempo_near_120(self):
        out = audiofeat.audiofeat_compile(
            click_track(), sample_rate=8000,
            frame_size=512, hop=256)
        self.assertIsNotNone(out["bpm"])
        self.assertTrue(100 <= out["bpm"] <= 140, out["bpm"])
        self.assertGreater(len(out["beat_times"]), 4)
    def test_wav_round_trip(self):
        buf = io.BytesIO()
        with wave.open(buf, "wb") as handle:
            handle.setnchannels(1); handle.setsampwidth(2)
            handle.setframerate(8000)
            handle.writeframes(b"".join(
                struct.pack("<h", int(10000 * math.sin(i / 10)))
                for i in range(8000)))
        samples, rate = audiofeat.audiofeat_wav_samples(buf.getvalue())
        self.assertEqual(rate, 8000)
        self.assertEqual(len(samples), 8000)
    def test_silence_blocks(self):
        report = audiofeat.HANDLERS["film.audiofeat"](
            bundle(samples=[0.0] * 8000))
        self.assertFalse(report["ok"])
    def test_handler_ships(self):
        report = audiofeat.HANDLERS["film.audiofeat"](bundle())
        self.assertTrue(report["ok"], report["text"])
    def test_bad_samples_refused(self):
        with self.assertRaises(ValueError):
            audiofeat.audiofeat_compile([2.0] * 1000)
    def test_external_status(self):
        self.assertEqual(
            audiofeat.audiofeat_external_status()["licence"], "ISC")
    def test_coverage_six(self):
        self.assertEqual(audiofeat.audiofeat_coverage()["enforced"], 6)

if __name__ == "__main__":
    unittest.main()
