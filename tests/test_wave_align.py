"""اختبارات محاذاة الموجة (white_rose.wave_align).

كل مادة الاختبار تركيبية: موجات جيبية مولّدة بوحدتي wave وmath
داخل الاختبار، بتأخير معروف.
"""
import math
import os
import tempfile
import unittest
import wave

from white_rose import wave_align

RATE = 8000
# نمط سعة مميز كل 0.5 ثانية — بدونه يكون المغلّف مسطّحًا
# ولا يُعرَف التأخير.
PATTERN = [1.0, 0.2, 0.8, 0.0, 0.6, 0.1, 1.0, 0.3,
           0.9, 0.0, 0.5, 0.7, 0.2, 1.0, 0.4, 0.0]


def _tone_samples(duration_s, pattern=PATTERN, freq=440.0):
    out = []
    total = int(duration_s * RATE)
    for i in range(total):
        seg = int(i / RATE / 0.5) % len(pattern)
        amp = pattern[seg]
        out.append(amp * math.sin(2.0 * math.pi * freq * i / RATE))
    return out


def _write_wav(path, samples, channels=1, width=2):
    with wave.open(path, "wb") as writer:
        writer.setnchannels(channels)
        writer.setsampwidth(width)
        writer.setframerate(RATE)
        frames = bytearray()
        for value in samples:
            if width == 2:
                code = max(-32768, min(32767, int(value * 32767)))
                frames += code.to_bytes(2, "little", signed=True)
            else:
                code = max(0, min(255, int(value * 127.5 + 127.5)))
                frames.append(code)
        if channels == 2:
            doubled = bytearray()
            for i in range(0, len(frames), width):
                doubled += frames[i:i + width] * 2
            frames = doubled
        writer.writeframes(bytes(frames))


class WaveAlignTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ref = os.path.join(self.tmp.name, "ref.wav")
        _write_wav(self.ref, _tone_samples(8.0))
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def _delayed(self, delay_s, name="target.wav"):
        path = os.path.join(self.dir, name)
        silence = [0.0] * int(delay_s * RATE)
        _write_wav(path, silence + _tone_samples(8.0))
        return path

    def test_known_delay_2_5s_detected(self):
        target = self._delayed(2.5)
        result = wave_align.find_delay(self.ref, target)
        self.assertTrue(result["alignable"])
        self.assertAlmostEqual(result["delay_s"], 2.5, delta=0.1)
        self.assertGreaterEqual(result["confidence"], 0.8)

    def test_zero_delay(self):
        target = self._delayed(0.0)
        result = wave_align.find_delay(self.ref, target)
        self.assertTrue(result["alignable"])
        self.assertAlmostEqual(result["delay_s"], 0.0, delta=0.1)
        self.assertGreaterEqual(result["confidence"], 0.9)

    def test_negative_delay_target_ahead(self):
        # الهدف مقطوع منه أول ثانية → متقدم ثانية عن المرجع.
        path = os.path.join(self.dir, "ahead.wav")
        _write_wav(path, _tone_samples(8.0)[RATE:])
        result = wave_align.find_delay(self.ref, path)
        self.assertTrue(result["alignable"])
        self.assertAlmostEqual(result["delay_s"], -1.0, delta=0.1)

    def test_silent_file_not_alignable(self):
        path = os.path.join(self.dir, "silent.wav")
        _write_wav(path, [0.0] * (8 * RATE))
        result = wave_align.find_delay(self.ref, path)
        self.assertFalse(result["alignable"])
        self.assertIsNone(result["delay_s"])
        self.assertEqual(result["reason"], "silent")

    def test_too_short_file_not_alignable(self):
        path = os.path.join(self.dir, "short.wav")
        _write_wav(path, _tone_samples(0.3))
        result = wave_align.find_delay(self.ref, path)
        self.assertFalse(result["alignable"])
        self.assertEqual(result["reason"], "too-short")

    def test_non_wav_file_rejected(self):
        path = os.path.join(self.dir, "notwav.txt")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("هذا ليس ملف WAV\n")
        with self.assertRaises(ValueError):
            wave_align.find_delay(self.ref, path)

    def test_8bit_wav_rejected(self):
        path = os.path.join(self.dir, "eight.wav")
        _write_wav(path, _tone_samples(8.0), width=1)
        with self.assertRaises(ValueError):
            wave_align.find_delay(self.ref, path)

    def test_sample_rate_mismatch_rejected(self):
        path = os.path.join(self.dir, "rate.wav")
        with wave.open(path, "wb") as writer:
            writer.setnchannels(1)
            writer.setsampwidth(2)
            writer.setframerate(16000)
            writer.writeframes(b"\x00\x00" * 16000)
        with self.assertRaises(ValueError):
            wave_align.find_delay(self.ref, path)

    def test_stereo_downmixed(self):
        path = os.path.join(self.dir, "stereo.wav")
        silence = [0.0] * int(2.5 * RATE)
        _write_wav(path, silence + _tone_samples(8.0), channels=2)
        result = wave_align.find_delay(self.ref, path)
        self.assertTrue(result["alignable"])
        self.assertAlmostEqual(result["delay_s"], 2.5, delta=0.1)

    def test_plan_report_text_and_check(self):
        target = self._delayed(2.5)
        plan = wave_align.wave_align_plan(self.ref, target)
        self.assertEqual(plan["kind"], wave_align.WAVE_ALIGN_KIND)
        check = wave_align.wave_align_check(plan)
        self.assertTrue(check["ok"])
        self.assertEqual(check["errors"], 0)
        report = wave_align.wave_align_report(plan)
        self.assertEqual(report["capability"], "audio.wave_align")
        self.assertTrue(report["ok"])
        self.assertEqual(report["delay_s"], 2.5)
        self.assertIn("2.500", report["text"])

    def test_silent_plan_check_blocks_delivery(self):
        path = os.path.join(self.dir, "silent.wav")
        _write_wav(path, [0.0] * (8 * RATE))
        plan = wave_align.wave_align_plan(self.ref, path)
        check = wave_align.wave_align_check(plan)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "silent"
                            for f in check["findings"]))

    def test_handler_registered_and_runs(self):
        target = self._delayed(2.5)
        result = wave_align.HANDLERS["audio.wave_align"](
            {"ref_path": self.ref, "target_path": target})
        self.assertEqual(result["capability"], "audio.wave_align")
        self.assertTrue(result["ok"])
        self.assertEqual(result["delay_s"], 2.5)

    def test_handler_bad_payload_rejected(self):
        with self.assertRaises(ValueError):
            wave_align.HANDLERS["audio.wave_align"]({})
        with self.assertRaises(ValueError):
            wave_align.HANDLERS["audio.wave_align"](
                {"ref_path": self.ref})

    def test_info_names_capability(self):
        self.assertIn("audio.wave_align", wave_align.INFO)
        purpose, inputs = wave_align.INFO["audio.wave_align"]
        self.assertIn("±6", purpose)
        self.assertEqual(inputs, "ref_path, target_path")


if __name__ == "__main__":
    unittest.main()
