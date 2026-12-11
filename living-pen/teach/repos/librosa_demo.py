"""ديمو درس Librosa — تحليل إيقاع ملف نقرات بـ beat_sync + librosa.

يستخدم engine/beat_sync.py:
1) يولّد ملف wav نقرات منتظمة 120 BPM (أرضية معلومة: 15 نقرة).
2) يحلّله بالمسار الخالص (numpy/scipy) دائمًا، وبـ librosa إن وُجدت.
3) يتحقق: الضربات المكتشفة تطابق المولَّدة (خلال 0.06 ث) والـ tempo
   قريب من 120 BPM.
4) إن وُجدت librosa: يحسب MFCC و chroma ويطبع شكليهما (كما في دروس
   librosa عن الطابع والتناغم).

التشغيل بالمسار الخالص:   python3 librosa_demo.py
التشغيل بمسار librosa:    ~/workspace/librosa-venv/bin/python librosa_demo.py
المخرجات: librosa_demo_out/ بجانب هذا الملف.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "engine"))

import numpy as np

from beat_sync import (HAS_LIBROSA, analyze_wav, generate_click_track,
                       segment_story)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "librosa_demo_out")
os.makedirs(OUT, exist_ok=True)


def check(name, res, truth, tol=0.06):
    beats = res["beats"]
    matched = sum(any(abs(b - t) <= tol for b in beats) for t in truth)
    tempo_ok = abs(res["tempo_bpm"] - 120.0) <= 3.0
    print(f"[{name}] backend={res['backend']} tempo={res['tempo_bpm']} "
          f"beats={len(beats)} matched={matched}/{len(truth)} "
          f"tempo_ok={tempo_ok}")
    return matched == len(truth) and tempo_ok and len(beats) == len(truth)


def main():
    wav = os.path.join(OUT, "clicks_120bpm.wav")
    truth = generate_click_track(wav, bpm=120.0, seconds=8.0)
    print(f"ground truth: {len(truth)} clicks at 120 BPM, "
          f"first={truth[0]}s last={truth[-1]}s")
    print(f"librosa available: {HAS_LIBROSA}")

    ok_pure = check("pure", analyze_wav(wav, use_librosa=False), truth)

    ok_lib = True
    if HAS_LIBROSA:
        import librosa
        res = analyze_wav(wav, use_librosa=True)
        ok_lib = check("librosa", res, truth)
        # MFCC + chroma كما في دروس librosa (الطابع والتناغم)
        y, sr = librosa.load(wav, sr=22050, mono=True)
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
        print(f"MFCC shape: {mfcc.shape} (13 coeffs x frames)")
        print(f"chroma shape: {chroma.shape} (12 pitch classes x frames)")
        print(f"chroma mean per class (top 3): "
              f"{np.argsort(chroma.mean(axis=1))[-3:][::-1].tolist()}")
    else:
        print("[librosa] not installed in this interpreter — "
              "pure path only (see lesson for install status)")

    # تقسيم قصة على الضربات
    res = analyze_wav(wav, use_librosa=False)
    scenes = segment_story(res["beats"], ["افتتاحية", "الذروة", "الخاتمة"])
    for s in scenes:
        print(f"scene {s['scene']}: beats {s['start_beat']}–{s['end_beat']} "
              f"({s['n_beats']} beats)")

    ok = ok_pure and ok_lib
    print("LIBROSA DEMO:", "PASS" if ok else "FAIL", "->", OUT)
    assert ok
    return 0


if __name__ == "__main__":
    sys.exit(main())
