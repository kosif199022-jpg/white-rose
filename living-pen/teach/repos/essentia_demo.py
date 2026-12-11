"""ديمو Essentia — واصفات طيفية (تنفيذنا الخالص بـ numpy/scipy).

Essentia نفسها (MTG/essentia) غير مثبّتة هنا — انظر الدرس essentia.md
لخطوات التثبيت. هذا الديمو يطبّق روح خوارزمياتها من الصفر على wav مولَّد:
  Spectrum -> SpectralCentroid / RollOff / Flatness (مثل essentia.standard)
  + MFCC (مثل MFCC: بنك mel من 40 خانة + DCT إلى 13 معاملًا)
  + SpectralFlux -> OnsetDetection (مثل OnsetDetection + Onsets)
  + تصدير الواصفات JSON كما يفعل MusicExtractor.

التشغيل: python3 essentia_demo.py
المخرجات: essentia_demo.wav + essentia_demo_descriptors.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import get_window

HERE = Path(__file__).resolve().parent
SR = 44100
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "engine"))

# نستورد أدواتنا الخالصة من وحدة المحرك (لا من Essentia نفسها)
from audio_descriptors import (  # noqa: E402
    load_wav, write_wav, stft_magnitude, spectral_descriptors,
    spectral_flux, detect_onsets, mfcc,
)


def make_wav(path: Path) -> Path:
    """4 ثوانٍ: نغمة 440 هرتز + توافقي 880 + نقرات 120 BPM + ضجيج خفيف."""
    dur = 4.0
    n = int(dur * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(7)
    sig = (0.35 * np.sin(2 * np.pi * 440 * t)
           + 0.12 * np.sin(2 * np.pi * 880 * t)
           + 0.02 * rng.standard_normal(n))
    click = np.hanning(220) * 0.9
    for k in range(8):  # نقرة كل 0.5 ثانية = 120 BPM
        i = int(k * 0.5 * SR)
        sig[i:i + len(click)] += click
    write_wav(path, sig, SR)
    return path


def main() -> int:
    wav = make_wav(HERE / "essentia_demo.wav")
    signal, sr = load_wav(wav)
    mags = stft_magnitude(signal)
    spec = spectral_descriptors(mags, sr)
    flux = spectral_flux(mags)
    onsets = detect_onsets(flux, sr)
    mfccs = mfcc(mags, sr)

    # مقطع نغمة خالصة (بدون نقرات) للتحقق من الـ centroid
    tone = signal[int(0.6 * sr):int(0.9 * sr)]
    tone_mags = stft_magnitude(tone)
    tone_centroid = float(np.mean(
        spectral_descriptors(tone_mags, sr)["centroid_hz"]))

    result = {
        "source": "MTG/essentia (idea only — executed with our own numpy/scipy code)",
        "file": wav.name,
        "duration_s": round(len(signal) / sr, 3),
        "spectral_centroid_hz": round(float(np.mean(spec["centroid_hz"])), 1),
        "tone_only_centroid_hz": round(tone_centroid, 1),
        "spectral_rolloff_hz": round(float(np.mean(spec["rolloff_hz"])), 1),
        "spectral_flatness": round(float(np.mean(spec["flatness"])), 4),
        "spectral_bandwidth_hz": round(float(np.mean(spec["bandwidth_hz"])), 1),
        "mfcc_mean_13": [round(float(v), 2) for v in mfccs.mean(axis=0)],
        "onsets_s": [round(x, 3) for x in onsets],
        "n_onsets": len(onsets),
    }
    out = HERE / "essentia_demo_descriptors.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))

    # ---- فحوصات: القيم المولَّدة معروفة سلفًا
    # النغمة 440 + توافقي 880 + ضجيج عريض يرفع الـ centroid فوق 440
    assert 380 <= tone_centroid <= 600, f"tone centroid {tone_centroid}"
    assert len(onsets) >= 6, f"too few onsets: {onsets}"
    assert all(abs(o - round(o * 2) / 2) < 0.06 for o in onsets), onsets
    assert len(result["mfcc_mean_13"]) == 13
    print("ESSENTIA DEMO PASS: centroid(نغمة خالصة) =",
          round(tone_centroid, 1), "Hz | onsets =", len(onsets))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
