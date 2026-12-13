"""ديمو aubio — كشف النبض والنغمة والـ tempo بالمكتبة الحقيقية.

aubio 0.4.9 مثبّتة فعلًا في هذه البيئة (pip install aubio — نجح وبنى
العجلة من المصدر، انظر الدرس aubio.md). هذا الديمو يستخدم واجهتها الحقيقية:
  aubio.tempo   -> تقدير BPM (مثل aubiotempo / aubiotrack)
  aubio.onset   -> أوقات الـ onsets (مثل aubioonset)
  aubio.pitch   -> النغمة بطريقة YIN (مثل aubiopitch)
على wav مولَّد: نقرات 120 BPM + نغمة 440 هرتز.

ملاحظة مُقاسة: إطارات YIN الأولى غير مستقرة (قيم شاذة) — نأخذ وسيط
الإطارات المستقرة فقط، وإطارات aubio.tempo الأولى تُستخدم للإحماء.

التشغيل: .venv-aubio/bin/python aubio_demo.py   (من teach/؛ aubio 0.4.9
مثبّتة في .venv-aubio فقط — بايثون النظام و.venv-demos يفشلان فيها)
المخرجات: aubio_demo_clicks.wav + aubio_demo_drums.wav + aubio_demo_tone.wav
+ aubio_demo_result.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SR = 44100

try:
    import aubio
    HAVE_AUBIO = True
except ImportError:  # pragma: no cover
    HAVE_AUBIO = False
    print("aubio غير مثبّتة — ثبّتها بـ: pip install aubio", file=sys.stderr)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "engine"))
from audio_descriptors import write_wav  # noqa: E402


def make_click_wav(path: Path) -> Path:
    """4 ثوانٍ: نقرات 120 BPM (نقرة كل 0.5 ثانية)."""
    n = 4 * SR
    sig = np.zeros(n, dtype=np.float32)
    click = np.hanning(220) * 0.9
    for k in range(8):
        i = int(k * 0.5 * SR)
        sig[i:i + len(click)] += click.astype(np.float32)
    write_wav(path, sig, SR)
    return path


def make_drum_wav(path: Path) -> Path:
    """4 ثوانٍ: ضربات طبلة (انفجار ضجيج بهجوم حاد واضمحلال) كل 0.5 ثانية.

    النقرات القصيرة الناعمة (Hann) لا يلتقطها كاشف onset الافتراضي،
    أما ضربة الطبلة الحادة فيلتقطها — وهذا بحد ذاته درس في aubio.
    """
    rng = np.random.default_rng(3)
    sig = np.zeros(4 * SR)
    for k in range(8):
        i = int(k * 0.5 * SR)
        L = 4000
        env = np.exp(-np.arange(L) / 600.0)
        sig[i:i + L] += rng.standard_normal(L) * env * 0.9
    write_wav(path, sig.astype(np.float32), SR)
    return path


def make_tone_wav(path: Path) -> Path:
    """ثانيتان: نغمة 440 هرتز خالصة."""
    t = np.arange(2 * SR) / SR
    write_wav(path, (0.5 * np.sin(2 * np.pi * 440 * t)).astype(np.float32), SR)
    return path


def detect_tempo_and_onsets(click_wav: Path, drum_wav: Path):
    """tempo على ملف النقرات + onsets على ملف الطبلة، عبر aubio.source.

    الاستخدام الصحيح (من أمثلة aubio): `if onset(samples): t = onset.get_last()`
    — و`get_last()` في aubio 0.4.9 تُرجع الزمن **بالعينات** لا بالثواني
    (مُقاس هنا: 21555 عينة = 0.489 ثانية لنقرة عند 0.5 ثانية)، فنقسم على sr.
    """
    win_s, hop_s = 1024, 512
    src = aubio.source(str(click_wav), SR, hop_s)
    tempo = aubio.tempo("default", win_s, hop_s, SR)
    while True:
        samples, read = src()
        if read < hop_s:
            break
        tempo(samples)
    bpm = round(float(tempo.get_bpm()), 2)

    src = aubio.source(str(drum_wav), SR, hop_s)
    onset = aubio.onset("default", win_s, hop_s, SR)
    onsets = []
    while True:
        samples, read = src()
        if read < hop_s:
            break
        if onset(samples):
            t = float(onset.get_last()) / SR
            if t > 0.01:  # تجاهل إطلاق الإطار الأول عند 0.0
                onsets.append(round(t, 3))
    return bpm, onsets


def detect_pitch(wav: Path):
    """النغمة عبر aubio.pitch بطريقة YIN على ملف النغمة."""
    from scipy.io import wavfile
    _, data = wavfile.read(str(wav))
    sig = (data.astype(np.float32) / 32768.0).astype(np.float32)
    pitch_o = aubio.pitch("yin", 2048, 512, SR)
    pitch_o.set_unit("Hz")
    pitch_o.set_tolerance(0.8)
    vals = []
    for i in range(0, len(sig) - 512, 512):
        f0 = float(pitch_o(sig[i:i + 512])[0])
        if 100.0 < f0 < 2000.0:
            vals.append(f0)
    # الإطارات الأولى غير مستقرة — الوسيط على النصف الثاني فقط
    stable = vals[len(vals) // 2:]
    return round(float(np.median(stable)), 1), len(vals)


def main() -> int:
    assert HAVE_AUBIO, "aubio غير مثبّتة هنا"
    click_wav = make_click_wav(HERE / "aubio_demo_clicks.wav")
    drum_wav = make_drum_wav(HERE / "aubio_demo_drums.wav")
    tone_wav = make_tone_wav(HERE / "aubio_demo_tone.wav")
    bpm, onsets = detect_tempo_and_onsets(click_wav, drum_wav)
    pitch, n_frames = detect_pitch(tone_wav)
    result = {
        "source": "aubio/aubio 0.4.9 (real library, installed via pip)",
        "tempo_bpm": bpm,
        "onsets_s": onsets,
        "n_onsets": len(onsets),
        "pitch_hz": pitch,
        "pitch_frames": n_frames,
    }
    out = HERE / "aubio_demo_result.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    assert 110 <= bpm <= 130, f"tempo {bpm} != 120"
    assert len(onsets) >= 6, f"too few onsets: {onsets}"
    # الـ onsets على شبكة 0.5 ثانية (باستثناء الأولى عند ~0.49 لزمن النافذة)
    assert all(abs(o - round(o * 2) / 2) < 0.06 for o in onsets), onsets
    assert 430 <= pitch <= 450, f"pitch {pitch} != 440"
    print(f"AUBIO DEMO PASS: tempo = {bpm} BPM | onsets = {len(onsets)} "
          f"| pitch = {pitch} Hz")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
