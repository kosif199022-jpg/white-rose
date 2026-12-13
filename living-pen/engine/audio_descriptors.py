"""Living Pen — audio_descriptors: واصفات صوتية خالصة (numpy/scipy فقط).

تنفيذ من الصفر لأفكار Essentia/aubio (لا يُستورد أيٌّ منهما هنا):
طيف (centroid / rolloff / flatness / bandwidth)، MFCC، تدفّق طيفي
(spectral flux) وكشف onset، تقدير tempo بالارتباط الذاتي لنبضات الـ onset،
وكشف النغمة (pitch) بالارتباط الذاتي مع استيفاء قطع مكافئ.

الهدف في القلم الحي: مزامنة الريل على الإيقاع — أوقات النبضات (beats)
تُغذّي قصّات المشاهد وحركة النص والشخصيات.

الاستخدام:
    python3 audio_descriptors.py song.wav
    python3 audio_descriptors.py            # ديمو على wav مولَّد (120 BPM)
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import get_window

# ---------------------------------------------------------------- إعدادات
FRAME = 2048          # حجم الإطار (عينات)
HOP = 512             # خطوة الإطار (عينات)
MIN_BPM, MAX_BPM = 60.0, 200.0
MIN_F0, MAX_F0 = 50.0, 1000.0   # نطاق النغمة بالهرتز


# ---------------------------------------------------------------- قراءة الصوت
def load_wav(path: str | Path) -> tuple[np.ndarray, int]:
    """اقرأ wav وأعده أحاديًا float في [-1, 1]."""
    sr, data = wavfile.read(str(path))
    if data.ndim > 1:
        data = data.mean(axis=1)
    if np.issubdtype(data.dtype, np.integer):
        peak = float(np.iinfo(data.dtype).max)
        data = data.astype(np.float64) / peak
    else:
        data = np.asarray(data, dtype=np.float64)
    return data, int(sr)


def write_wav(path: str | Path, signal: np.ndarray, sr: int) -> None:
    """اكتب wav أحادي 16-bit من إشارة float في [-1, 1]."""
    pcm = np.clip(signal, -1.0, 1.0)
    wavfile.write(str(path), sr, (pcm * 32767).astype(np.int16))


# ---------------------------------------------------------------- طيف الإطارات
def stft_magnitude(signal: np.ndarray, frame: int = FRAME, hop: int = HOP):
    """مقدار STFT: مصفوفة (n_frames, frame//2+1) + ترددات كل خانة."""
    win = get_window("hann", frame, fftbins=True)
    n = max(0, (len(signal) - frame) // hop + 1)
    mags = np.empty((n, frame // 2 + 1), dtype=np.float64)
    for i in range(n):
        seg = signal[i * hop:i * hop + frame] * win
        mags[i] = np.abs(np.fft.rfft(seg))
    return mags


def spectral_descriptors(mags: np.ndarray, sr: int, frame: int = FRAME):
    """واصفات طيفية لكل إطار: centroid وrolloff(85%) وflatness وbandwidth وRMS."""
    freqs = np.fft.rfftfreq(frame, 1.0 / sr)
    eps = 1e-12
    power = mags ** 2 + eps
    total = power.sum(axis=1)
    centroid = (power * freqs).sum(axis=1) / total
    # rolloff: التردد الذي تحته 85% من الطاقة
    cum = np.cumsum(power, axis=1) / total[:, None]
    rolloff = freqs[(cum < 0.85).sum(axis=1)]
    # flatness: المتوسط الهندسي / المتوسط الحسابي للطيف
    geo = np.exp(np.log(power).mean(axis=1))
    flatness = geo / (power.mean(axis=1) + eps)
    # bandwidth: الانحراف المعياري حول الـ centroid
    var = (power * (freqs - centroid[:, None]) ** 2).sum(axis=1) / total
    bandwidth = np.sqrt(np.maximum(var, 0.0))
    return {
        "centroid_hz": centroid,
        "rolloff_hz": rolloff,
        "flatness": flatness,
        "bandwidth_hz": bandwidth,
    }


def mel_filterbank(n_mels: int, n_fft: int, sr: int,
                   fmin: float = 0.0, fmax: float | None = None):
    """بنك مرشحات mel مثلثية (صياغة Slaney) — من الصفر."""
    fmax = fmax or sr / 2.0
    hz_to_mel = lambda h: 2595.0 * np.log10(1.0 + h / 700.0)
    mel_to_hz = lambda m: 700.0 * (10.0 ** (m / 2595.0) - 1.0)
    mel_pts = np.linspace(hz_to_mel(fmin), hz_to_mel(fmax), n_mels + 2)
    hz_pts = mel_to_hz(mel_pts)
    bins = np.floor((n_fft + 1) * hz_pts / sr).astype(int)
    fb = np.zeros((n_mels, n_fft // 2 + 1))
    for m in range(1, n_mels + 1):
        lo, c, hi = bins[m - 1], bins[m], bins[m + 1]
        if c > lo:
            fb[m - 1, lo:c] = (np.arange(lo, c) - lo) / max(c - lo, 1)
        if hi > c:
            fb[m - 1, c:hi] = (hi - np.arange(c, hi)) / max(hi - c, 1)
    return fb


def mfcc(mags: np.ndarray, sr: int, n_mfcc: int = 13, n_mels: int = 40):
    """MFCC: طاقة mel بلوغاريتم ثم DCT من النوع الثاني (تقريب Essentia MFCC)."""
    fb = mel_filterbank(n_mels, 2 * (mags.shape[1] - 1), sr)
    mel_energy = np.maximum(mags ** 2 @ fb.T, 1e-12)
    log_mel = np.log(mel_energy)
    n = log_mel.shape[1]
    k = np.arange(n_mfcc)[:, None]
    n_idx = np.arange(n)[None, :]
    dct = np.cos(np.pi / n * (n_idx + 0.5) * k)
    return log_mel @ dct.T * np.sqrt(2.0 / n)


# ---------------------------------------------------------------- flux و onset
def spectral_flux(mags: np.ndarray) -> np.ndarray:
    """التدفق الطيفي: مجموع الزيادات الموجبة بين إطارين متتاليين (نصف موجة)."""
    diff = np.diff(mags, axis=0)
    return np.concatenate([[0.0], np.maximum(diff, 0.0).sum(axis=1)])


def detect_onsets(flux: np.ndarray, sr: int, hop: int = HOP,
                  min_gap_s: float = 0.08) -> list[float]:
    """قمم محلية في الـ flux فوق عتبة متكيفة (وسيط + 3× انحراف وسيطي)."""
    if len(flux) < 3:
        return []
    med = float(np.median(flux))
    mad = float(np.median(np.abs(flux - med))) or 1e-12
    thresh = med + 3.0 * 1.4826 * mad
    min_gap = max(1, int(min_gap_s * sr / hop))
    onsets, last = [], -min_gap
    for i in range(1, len(flux) - 1):
        if flux[i] > thresh and flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1]:
            if i - last >= min_gap:
                onsets.append(i * hop / sr)
                last = i
    return onsets


# ---------------------------------------------------------------- tempo
def estimate_tempo(flux: np.ndarray, sr: int, hop: int = HOP) -> dict:
    """تقدير tempo: ارتباط ذاتي لمغلّف الـ flux، نبحث عن دورة 60–200 BPM.

    نفضّل ضعف/نصف القمة إذا كان قريبًا منها (تصحيح أوكتاف الإيقاع).
    """
    env = flux - flux.mean()
    if np.all(env == 0):
        return {"bpm": None, "confidence": 0.0}
    ac = np.correlate(env, env, mode="full")[len(env) - 1:]
    ac /= max(ac[0], 1e-12)
    frame_rate = sr / hop
    lag_min = int(frame_rate * 60.0 / MAX_BPM)
    lag_max = int(frame_rate * 60.0 / MIN_BPM)
    lag_max = min(lag_max, len(ac) - 1)
    if lag_max <= lag_min:
        return {"bpm": None, "confidence": 0.0}
    best_lag = lag_min + int(np.argmax(ac[lag_min:lag_max + 1]))
    best = float(ac[best_lag])
    # تصحيح أوكتاف: إذا كانت القمة عند النصف/الضعف قوية بنفس القدر فاخترها
    for cand in (best_lag // 2, best_lag * 2):
        if lag_min <= cand <= lag_max and ac[cand] > 0.85 * best:
            best_lag, best = cand, float(ac[cand])
            break
    bpm = 60.0 * frame_rate / best_lag
    return {"bpm": round(float(bpm), 2), "confidence": round(best, 3)}


def beat_times(onsets: list[float], bpm: float | None) -> list[float]:
    """أوقات النبضات: شبكة منتظمة بدورتها 60/bpm مثبّتة على أول onset."""
    if not onsets or not bpm:
        return list(onsets)
    period = 60.0 / bpm
    start = onsets[0]
    beats, t = [], start
    while t <= onsets[-1] + period:
        beats.append(round(t, 3))
        t += period
    return beats


# ---------------------------------------------------------------- pitch
def estimate_pitch_frame(frame_sig: np.ndarray, sr: int) -> float | None:
    """نغمة إطار واحد بالارتباط الذاتي + استيفاء قطع مكافئ (روح YIN المبسطة)."""
    x = frame_sig - frame_sig.mean()
    if np.max(np.abs(x)) < 1e-4:
        return None
    ac = np.correlate(x, x, mode="full")[len(x) - 1:]
    ac /= max(ac[0], 1e-12)
    lag_min = int(sr / MAX_F0)
    lag_max = min(int(sr / MIN_F0), len(ac) - 1)
    if lag_max <= lag_min:
        return None
    lag = lag_min + int(np.argmax(ac[lag_min:lag_max + 1]))
    if ac[lag] < 0.3:  # لا دورية واضحة
        return None
    # استيفاء قطع مكافئ حول القمة لدقة أدق من عينة واحدة
    if 0 < lag < len(ac) - 1:
        a, b, c = ac[lag - 1], ac[lag], ac[lag + 1]
        shift = 0.5 * (a - c) / (a - 2 * b + c + 1e-12)
        lag = lag + float(np.clip(shift, -1.0, 1.0))
    return sr / lag


def estimate_pitch(signal: np.ndarray, sr: int) -> dict:
    """النغمة الوسيطة عبر إطارات الصوت (إطارات صامتة تُستبعد)."""
    vals = []
    for i in range(0, max(1, len(signal) - FRAME), HOP * 4):
        p = estimate_pitch_frame(signal[i:i + FRAME], sr)
        if p:
            vals.append(p)
    if not vals:
        return {"pitch_hz": None, "n_frames": 0}
    return {"pitch_hz": round(float(np.median(vals)), 1), "n_frames": len(vals)}


# ---------------------------------------------------------------- تحليل كامل
def analyze_wav(path: str | Path) -> dict:
    """حلّل ملف wav كاملًا وأعد قاموس الواصفات + النبضات."""
    signal, sr = load_wav(path)
    mags = stft_magnitude(signal)
    spec = spectral_descriptors(mags, sr)
    flux = spectral_flux(mags)
    onsets = detect_onsets(flux, sr)
    tempo = estimate_tempo(flux, sr)
    pitch = estimate_pitch(signal, sr)
    mfccs = mfcc(mags, sr)
    rms = float(np.sqrt(np.mean(signal ** 2)))
    zcr = float(np.mean(np.abs(np.diff(np.sign(signal)))) / 2.0)
    return {
        "file": str(path),
        "sample_rate": sr,
        "duration_s": round(len(signal) / sr, 3),
        "rms": round(rms, 4),
        "zero_crossing_rate": round(zcr, 4),
        "spectral_centroid_hz": round(float(np.mean(spec["centroid_hz"])), 1),
        "spectral_rolloff_hz": round(float(np.mean(spec["rolloff_hz"])), 1),
        "spectral_flatness": round(float(np.mean(spec["flatness"])), 4),
        "spectral_bandwidth_hz": round(float(np.mean(spec["bandwidth_hz"])), 1),
        "mfcc_mean": [round(float(v), 2) for v in mfccs.mean(axis=0)],
        "onsets_s": [round(t, 3) for t in onsets],
        "tempo": tempo,
        "beats_s": beat_times(onsets, tempo["bpm"]),
        "pitch": pitch,
    }


def make_test_wav(path: str | Path, sr: int = 44100) -> Path:
    """ولّد wav اختبار: نقرات 120 BPM + نغمة 440 هرتز + توافقي 880 هرتز."""
    dur = 4.0
    n = int(dur * sr)
    t = np.arange(n) / sr
    sig = 0.35 * np.sin(2 * np.pi * 440 * t) + 0.12 * np.sin(2 * np.pi * 880 * t)
    click = np.hanning(220) * 0.9
    for k in range(8):  # نقرة كل 0.5 ثانية = 120 BPM
        i = int(k * 0.5 * sr)
        sig[i:i + len(click)] += click
    write_wav(path, sig, sr)
    return Path(path)


def main(argv: list[str]) -> int:
    if len(argv) > 1:
        result = analyze_wav(argv[1])
    else:
        here = Path(__file__).resolve().parent
        wav = make_test_wav(here / "audio_descriptors_test.wav")
        result = analyze_wav(wav)
        print("demo wav:", wav, file=sys.stderr)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
