"""Living Pen — beat_sync: تحليل الإيقاع ومزامنة القصة مع الضربات.

الأفكار مأخوذة من دراسة مكتبة librosa/librosa (ISC) — دروسها عن كشف
الـ onsets (05-onsets) وتحليل الإيقاع (06-rhythm): غلاف قوّة الـ onset
هو الفرق الموجب بين أعمدة لوغاريتم الطيف المتتالية، والـ tempo يُقدَّر
من أول قمّة بارزة في الارتباط الذاتي لذلك الغلاف، والـ beat tracker
يختار قمم الغلاف المتباعدة بانتظام وفق الـ tempo (طريقة Ellis).

هنا التنفيذ من الصفر بـ numpy/scipy فقط (لا cv2 ولا librosa إجبارية):
إن وُجدت librosa في البيئة استُخدمت دوالها الجاهزة كمسار بديل، وإلا
عمل المسار الخالص — والنتيجتان متكافئتان على إشارة نقرات منتظمة.

الدوال الرئيسية:
* ``load_wav`` — قراءة wav أحادي/ستيريو إلى float أحادي.
* ``onset_envelope`` — غلاف قوّة الـ onset (spectral flux).
* ``detect_onsets`` — قمم الغلاف (كشف بدايات الأحداث).
* ``estimate_tempo`` — تقدير BPM بالارتباط الذاتي.
* ``track_beats`` — أزمنة الضربات (شبكة tempo مثبتة على أقرب onset).
* ``analyze_wav`` — كل ما سبق في قاموس واحد (+ backend المستخدم).
* ``segment_story`` — توزيع مشاهد القصة على الضربات.
* (v3) كاشف AMV بأربع منحنيات: ``onset_curves`` (oAll/oLow/oKick/oMid)،
  ``estimate_tempo_amv`` (‏60–200 BPM‏ بخطوات 0.25)، ``pulse_train_fit``
  (ملاءمة قطار نبضات + تقريب BPM صحيح − ‏6 ms‏)، ``detect_sections``
  (intro/build/drop/outro)، ``detect_downbeats`` (bars)، ``detect_hits``
  (kick/snare/impact)، و``detect_beats`` (مخطط beats.json كامل).
  النموذج من دراسة anime-amv-maker (MIT)؛ التنفيذ من الصفر هنا.
* ``align_waveforms`` (v4) — محاذاة موجتين بالارتباط المتقاطع المطبَّع
  داخل نافذة ±6.0 ث + ``shift_word_times`` + ``lead_in_fill_plan``
  + ``align_lyrics_to_audio`` (محاذاة كلمات الأغنية على الصوت الفعلي
  مع خطة ملء المقدمة black/white/frozen). النموذج من دراسة
  karaoke-studio/karaoke-studio (GPL-3.0 — نموذج وأرقام فقط، بلا كود):
  نافذة المحاذاة ±6.0 ث، وملء المقدمة أسود/أبيض/أول-إطار-مجمّد.
* ``plan_segment_durations`` (v5) — مدة كل مقطع: مع SRT تُستخدم أزمنة
  SRT (in/out)، وبدونها تُقدَّر بسرعة قراءة 4.5 أحرف/ثانية، والمقطع
  بلا نص وبلا SRT يُبلَّغ كمفقود ولا تُخمَّن له مدة أبدًا. النموذج من
  دراسة eian-riso-broll (ترخيص غير تجاري — نموذج وأرقام فقط، بلا كود).
* ``build_timing_map`` / ``resolve_musical_label`` (v6) — خريطة توقيت
  موسيقية + قواعد تسمية: المشاهد تُبنى على تسميات (``hit:2``، ``L5``،
  ``bar:9+2beats``، ``section:chorus:2``، ``end-2bars``) بدل ثوانٍ
  مخمَّنة؛ التحليل من كاشف AMV الموجود (``detect_beats``)، وهذه الطبقة
  تبني الخريطة من ناتجه وتحلّ التسمية إلى ثوانٍ. النموذج من دراسة
  chamikalakshan/beatframe (MIT — نموذج وأرقام فقط، بلا كود).
* ``parse_enhanced_lrc_text`` / ``enhanced_lrc_plan`` /
  ``enhanced_lrc_check`` (v7) — استيراد LRC المُحسَّن (enhanced LRC):
  كل كلمة تحمل وسمها الزمني ``<mm:ss.xx>`` داخل السطر، فيُعرف متى
  تبدأ كل كلمة وتنتهي بدل تقسيم السطر بالتساوي؛ السطر الأخير يُغلَق
  بسطر وسمٍ وحيد ``[mm:ss.xx]`` وإلا بقيت كلمته الأخيرة بلا نهاية
  (تُسجَّل ولا تُخمَّن). النموذج من دراسة altqx/hikari (GPL-3.0 —
  نموذج وأرقام فقط، بلا كود): توقيت الكلمة من الملف نفسه لا من
  تقسيم متساوٍ، والكلمة الأقصر من 0.10 ث لا تُقرأ.
"""

from __future__ import annotations

import math
import os
import re

import numpy as np
from scipy.io import wavfile
from scipy.signal import find_peaks, lfilter

__all__ = [
    "load_wav",
    "onset_envelope",
    "detect_onsets",
    "estimate_tempo",
    "track_beats",
    "analyze_wav",
    "segment_story",
    "generate_click_track",
    "HAS_LIBROSA",
    # v2: transcript-cut / voice-clock / beat-grid numbers.
    "silence_map",
    "word_edges",
    "scene_edges",
    "pause_settings",
    "shorten_pause",
    "split_air",
    "voice_clock_beat",
    "sentence_beats",
    "check_words_per_second",
    "check_shot_timing",
    "cut_beat_error",
    "flag_off_beat_cuts",
    "align_to_bar_line",
    "bgm_section_alignment",
    # v3: كاشف AMV بأربع منحنيات + مخطط beats.json.
    "onset_curves",
    "estimate_tempo_amv",
    "pulse_train_fit",
    "detect_sections",
    "detect_downbeats",
    "detect_hits",
    "detect_beats",
    "detect_beats_wav",
    # v4: محاذاة الموجة ±6.0 ث + ملء المقدمة (نموذج karaoke-studio).
    "align_waveforms",
    "shift_word_times",
    "lead_in_fill_plan",
    "align_lyrics_to_audio",
    # v5: نموذج مدة المقطع (eian-riso-broll: SRT أولًا، وإلا 4.5 حرف/ث).
    "count_readable_chars",
    "estimate_line_duration",
    "srt_line_duration",
    "plan_segment_durations",
    "RISO_CHARS_PER_SECOND",
    # v6: خريطة التوقيت الموسيقية + قواعد التسمية (نموذج beatframe).
    "parse_lrc_text",
    # v7: كلمات LRC المُحسَّن (توقيت كل كلمة، نموذج hikari).
    "parse_enhanced_lrc_text",
    "enhanced_lrc_plan",
    "enhanced_lrc_check",
    "enhanced_lrc_report",
    "enhanced_lrc_text",
    "ENHANCED_LRC_MIN_WORD_S",
    "build_timing_map",
    "resolve_musical_label",
    "timing_map_report",
    "TIMING_MAP_SCHEMA",
    "ALIGN_MAX_LAG_S",
    "ALIGN_CORR_HIGH",
    "ALIGN_CORR_LOW",
    "LEAD_IN_FILLS",
    "AMV_FFT",
    "AMV_HOP",
    "AMV_MIN_BPM",
    "AMV_MAX_BPM",
    "AMV_BPM_STEP",
    "AMV_ONSET_LAG_S",
    "AMV_KICK_MIN_STRENGTH",
    "AMV_SNARE_MIN_STRENGTH",
    "AMV_BUILD_BEATS",
    "SILENCE_DB",
    "SILENCE_MIN_S",
    "WORD_EDGE_START_S",
    "WORD_EDGE_END_S",
    "SCENE_LEAD_S",
    "SCENE_TAIL_S",
    "PAUSE_SETTINGS",
    "VOICE_BEAT_OFFSET_S",
    "MAX_WORDS_PER_SECOND",
    "SHOT_TAIL_MIN_S",
    "SHOT_TAIL_WARN_S",
    "EMPTY_STAGE_MAX_S",
    "CUT_OFF_BEAT_MAX_S",
    # Audit 2026-12-09: live public functions that were missing from
    # __all__ -- `from beat_sync import *` silently dropped them.
    "score_beats",
    "score_hit_times",
]

try:
    import librosa  # noqa: F401  (اختياري: مسار بديل فقط)
    HAS_LIBROSA = True
except Exception:  # pragma: no cover
    librosa = None
    HAS_LIBROSA = False


# ---------------------------------------------------------------- تحميل
def load_wav(path):
    """اقرأ ملف wav → (إشارة float أحادية في [-1, 1]، معدّل العيّنة)."""
    sr, data = wavfile.read(path)
    if data.ndim > 1:
        data = data.mean(axis=1)
    if np.issubdtype(data.dtype, np.integer):
        info = np.iinfo(data.dtype)
        y = data.astype(np.float64) / max(abs(info.min), info.max)
    else:
        y = data.astype(np.float64)
    return y, int(sr)


def generate_click_track(path, bpm=120.0, seconds=8.0, sr=22050,
                         first_beat=0.5, click_hz=1000.0, click_ms=40):
    """ولّد ملف wav نقرات منتظمة (أرضية اختبار معلومة مسبقًا).

    يعيد قائمة أزمنة النقرات الحقيقية (ground truth).
    """
    n = int(seconds * sr)
    y = np.zeros(n, dtype=np.float64)
    period = 60.0 / bpm
    times = []
    t = first_beat
    click_len = int(click_ms / 1000 * sr)
    click = np.sin(2 * np.pi * click_hz * np.arange(click_len) / sr)
    click *= np.hanning(click_len)
    while t < seconds - 0.05:
        start = int(t * sr)
        y[start:start + click_len] += click
        times.append(round(t, 4))
        t += period
    y = np.clip(y, -1, 1)
    wavfile.write(path, sr, (y * 32767).astype(np.int16))
    return times


# ---------------------------------------------------------------- غلاف الـ onset
def _stft_mag(y, frame_length=2048, hop_length=512):
    """مقدار STFT (نافذة Hann) — تنفيذ خالص بـ numpy."""
    window = np.hanning(frame_length)
    n_frames = 1 + max(0, (len(y) - frame_length) // hop_length)
    mag = np.empty((frame_length // 2 + 1, n_frames), dtype=np.float64)
    for i in range(n_frames):
        start = i * hop_length
        frame = y[start:start + frame_length] * window
        if len(frame) < frame_length:
            frame = np.pad(frame, (0, frame_length - len(frame)))
        mag[:, i] = np.abs(np.fft.rfft(frame))
    return mag


def onset_envelope(y, sr, frame_length=2048, hop_length=512):
    """غلاف قوّة الـ onset: متوسط الزيادة الموجبة في لوغاريتم الطيف.

    الفكرة من درس librosa 05-onsets: ``diff(log|S|)`` الموجب فقط، ثم
    المتوسط على الترددات. يعيد (envelope, hop_length).
    """
    mag = _stft_mag(y, frame_length, hop_length)
    log_mag = np.log1p(mag * 100.0)
    diff = np.diff(log_mag, axis=1, prepend=log_mag[:, :1])
    diff = np.maximum(diff, 0.0)
    env = diff.mean(axis=0)
    return env, hop_length


def detect_onsets(env, sr, hop_length=512, min_distance_s=0.08,
                  height_ratio=0.25, frame_length=2048):
    """قمم غلاف الـ onset → أزمنة بالثواني.

    قمّة محلية مرتفعة بما يكفي عن جوارها، ومفصولة زمنيًا عن سابقتها.
    زمن الإطار هو مركز نافذة STFT (بداية الإطار + نصف طولها)، لا بدايتها،
    وإلا جاءت الـ onsets مبكّرة بنحو نصف النافذة.
    """
    if len(env) == 0 or env.max() <= 0:
        return []
    distance = max(1, int(min_distance_s * sr / hop_length))
    peaks, _ = find_peaks(env, height=env.max() * height_ratio,
                          distance=distance)
    offset = frame_length / 2 / sr
    return [round(float(p) * hop_length / sr + offset, 4) for p in peaks]


# ---------------------------------------------------------------- tempo و beats
def estimate_tempo(env, sr, hop_length=512, min_bpm=40.0, max_bpm=240.0):
    """قدّر الـ tempo بالارتباط الذاتي لغلاف الـ onset.

    أول قمّة بارزة بعد قمّة lag=0 في نطاق [60/max_bpm, 60/min_bpm]
    هي دورة النبضة؛ BPM = 60 / الدورة. (درس librosa 06-rhythm).
    يعيد (bpm, period_seconds).
    """
    env = np.asarray(env, dtype=np.float64)
    env = env - env.mean()
    if env.std() == 0:
        return 120.0, 0.5
    corr = np.correlate(env, env, mode="full")[len(env) - 1:]
    corr = corr / corr[0]
    frame_s = hop_length / sr
    min_lag = max(1, int((60.0 / max_bpm) / frame_s))
    max_lag = int((60.0 / min_bpm) / frame_s)
    max_lag = min(max_lag, len(corr) - 1)
    if max_lag <= min_lag:
        return 120.0, 0.5
    seg = corr[min_lag:max_lag + 1]
    peaks, _ = find_peaks(seg)
    if len(peaks) == 0:
        lag = min_lag + int(np.argmax(seg))
    else:
        # أول قمّة بارزة (≥ 60% من أعلى قمّة في النطاق) — لا أعلى قمّة
        # مطلقًا، لأن مضاعفات الدورة (2×، 3×) أعلى أحيانًا.
        best = seg[peaks].max()
        first = peaks[seg[peaks] >= 0.6 * best][0]
        lag = min_lag + int(first)
    # استيفاء قطعي مكافئ حول القمّة: الدورة 0.5 ث ليست مضاعفًا صحيحًا
    # لخطوة الإطار (512/22050 ≈ 0.0232 ث)، وبدونه ينحرف الـ tempo
    # بضع BPM. الانحناء يصحّح موقع القمّة إلى ما بين إطارين.
    if 0 < lag < len(corr) - 1:
        a, b, c = corr[lag - 1], corr[lag], corr[lag + 1]
        denom = a - 2 * b + c
        if denom != 0:
            lag = lag + 0.5 * (a - c) / denom
    period = lag * frame_s
    return round(60.0 / period, 2), round(period, 4)


def track_beats(y, sr, hop_length=512, bpm=None):
    """أزمنة الضربات: شبكة tempo مثبتة على أقرب onset.

    1) غلاف onset + كشف onsets.
    2) تقدير tempo (أو استخدام المعطى).
    3) تثبيت الشبكة: أول onset قوي هو الضربة الأولى، ثم كل ضربة
       تُسحب إلى أقرب onset في حدود نصف دورة.
    يعيد (beat_times, tempo_bpm, onset_times).
    """
    env, hop = onset_envelope(y, sr, hop_length=hop_length)
    onsets = detect_onsets(env, sr, hop)
    if bpm is None:
        bpm, period = estimate_tempo(env, sr, hop)
    else:
        period = 60.0 / bpm
    duration = len(y) / sr
    if not onsets:
        # بلا onsets: شبكة منتظمة من الصفر
        beats = [round(i * period, 4) for i in range(int(duration / period))]
        return beats, round(float(bpm), 2), onsets
    anchor = onsets[0]
    beats = []
    t = anchor
    while t < duration:
        # اسحب الشبكة إلى أقرب onset
        near = [o for o in onsets if abs(o - t) <= period * 0.4]
        beats.append(round(min(near, key=lambda o: abs(o - t)), 4)
                     if near else round(t, 4))
        t += period
    # أزل التكرارات (onset واحد قد يجذب ضربتين متجاورتين)
    dedup = []
    for b in beats:
        if not dedup or b - dedup[-1] > period * 0.5:
            dedup.append(b)
    return dedup, round(float(bpm), 2), onsets


def _librosa_analysis(path):
    """المسار البديل بـ librosa (عند توفّرها): onset + beat_track.

    ملاحظة مُقاسة على librosa 1.0.1: تمرير الإشارة الخام ``y=`` إلى
    ``beat_track`` أعاد tempo=0 وبلا ضربات على ملف النقرات المنتظمة،
    بينما تمرير غلاف الـ onset المحسوب مسبقًا (``onset_envelope=``)
    أعاد tempo=117.45 و15 ضربة مطابقة. لذلك نمرّر الغلاف دائمًا.
    """
    y, sr = librosa.load(path, sr=22050, mono=True)
    onset_env = librosa.onset.onset_strength(y=y, sr=sr)
    tempo, beats = librosa.beat.beat_track(onset_envelope=onset_env,
                                            sr=sr, units="time")
    onsets = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr,
                                        units="time")
    tempo_val = float(np.atleast_1d(tempo)[0])
    return {
        "backend": "librosa",
        "tempo_bpm": round(tempo_val, 2),
        "period_s": round(60.0 / tempo_val, 4),
        "beats": [round(float(b), 4) for b in beats],
        "onsets": [round(float(o), 4) for o in onsets],
        "duration_s": round(float(len(y) / sr), 3),
    }


def analyze_wav(path, bpm=None, use_librosa=None):
    """حلّل ملف wav: tempo + beats + onsets.

    ``use_librosa``: None = استخدم librosa إن وُجدت، وإلا المسار الخالص.
    يعيد قاموسًا فيه ``backend`` ("librosa" أو "pure").
    """
    if use_librosa is None:
        use_librosa = HAS_LIBROSA
    if use_librosa and HAS_LIBROSA:
        try:
            result = _librosa_analysis(path)
            if bpm is not None:
                result["tempo_bpm"] = float(bpm)
            return result
        except Exception:
            pass  # سقط إلى المسار الخالص
    y, sr = load_wav(path)
    beats, tempo, onsets = track_beats(y, sr, bpm=bpm)
    return {
        "backend": "pure",
        "tempo_bpm": tempo,
        "period_s": round(60.0 / tempo, 4),
        "beats": beats,
        "onsets": onsets,
        "duration_s": round(float(len(y) / sr), 3),
    }


def segment_story(beats, scenes):
    """قسّم مشاهد القصة على الضربات: كل مشهد يأخذ ضربات متتالية.

    ``scenes``: قائمة أسماء/عناوين المشاهد. يعيد قائمة قواميس
    {scene, start_beat, end_beat, start_time, end_time}.
    """
    if not beats:
        return [{"scene": s, "start_beat": None, "end_beat": None,
                 "start_time": None, "end_time": None} for s in scenes]
    if not scenes:
        return []
    n = len(beats)
    per, rem = divmod(n, len(scenes))
    out, idx = [], 0
    for i, scene in enumerate(scenes):
        count = per + (1 if i < rem else 0)
        chunk = beats[idx:idx + count]
        idx += count
        out.append({
            "scene": scene,
            "start_beat": chunk[0] if chunk else None,
            "end_beat": chunk[-1] if chunk else None,
            "start_time": chunk[0] if chunk else None,
            "end_time": chunk[-1] if chunk else None,
            "n_beats": len(chunk),
        })
    return out


# ---------------------------------------------------------------- v2
# Transcript-cut / voice-clock / beat-grid numbers, from the studied
# editing skills (video-editor-skills, animate, huashu-motion,
# video-shotcraft, video-talkcraft, vibe-knowledge-film, lemomo-opuscar).
# Own implementation from the published numbers; no code copied.

SILENCE_DB = -43.0       # silence map: below -43 dB counts as silence
SILENCE_MIN_S = 0.25     # ... for at least 0.25 s
WORD_EDGE_START_S = -0.08  # word edges: start -0.08 s, end +0.12 s
WORD_EDGE_END_S = 0.12
SCENE_LEAD_S = 0.5       # scene edges: 0.5 s before the first word
SCENE_TAIL_S = 0.6       # ... 0.6 s after the last word
# Pause settings (max_pause / pause_keep): class/tutorial is tight,
# vlog keeps breathing room.
PAUSE_SETTINGS = {
    "class": {"max_pause": 0.5, "pause_keep": 0.3},
    "vlog": {"max_pause": 1.0, "pause_keep": 0.6},
}
VOICE_BEAT_OFFSET_S = 0.3  # voice is the clock: beat ~0.3 s after a
                           # sentence ends
MAX_WORDS_PER_SECOND = 3.5  # script pace ceiling
SHOT_TAIL_MIN_S = 0.5      # shot-tail protection band: hard floor
SHOT_TAIL_WARN_S = 0.7     # ... warn when a motion lands inside 0.7 s
EMPTY_STAGE_MAX_S = 1.5    # no empty stage: > 1.5 s to first motion
CUT_OFF_BEAT_MAX_S = 0.08  # cuts > 80 ms off a beat are flagged


def silence_map(y, sr, threshold_db=SILENCE_DB, min_s=SILENCE_MIN_S,
                window_s=0.01):
    """Silence spans in a waveform: below ``threshold_db`` for >= ``min_s``.

    RMS per 10 ms window, dBFS. Returns ``[(start_s, end_s), ...]``.
    """
    y = np.asarray(y, dtype=np.float64)
    if y.ndim > 1:
        y = y.mean(axis=1)
    if len(y) == 0:
        return []
    win = max(1, int(window_s * sr))
    n_win = int(math.ceil(len(y) / win))
    spans = []
    cur = None
    for i in range(n_win):
        seg = y[i * win:(i + 1) * win]
        rms = float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0
        db = 20.0 * math.log10(rms) if rms > 0 else -120.0
        if db < threshold_db and cur is None:
            cur = i * win
        elif db >= threshold_db and cur is not None:
            end = i * win
            if (end - cur) / sr >= min_s:
                spans.append((round(cur / sr, 4), round(end / sr, 4)))
            cur = None
    if cur is not None and (len(y) - cur) / sr >= min_s:
        spans.append((round(cur / sr, 4), round(len(y) / sr, 4)))
    return spans


def word_edges(word_start_s, word_end_s):
    """Word edges: start -0.08 s, end +0.12 s (soft consonants kept)."""
    return (round(float(word_start_s) + WORD_EDGE_START_S, 4),
            round(float(word_end_s) + WORD_EDGE_END_S, 4))


def scene_edges(first_word_start_s, last_word_end_s):
    """Scene edges: 0.5 s before the first word, 0.6 s after the last."""
    return (round(float(first_word_start_s) - SCENE_LEAD_S, 4),
            round(float(last_word_end_s) + SCENE_TAIL_S, 4))


def pause_settings(style):
    """Pause settings for a style: ``{"max_pause", "pause_keep"}``.

    ``"class"`` (tutorial): 0.5 / 0.3 — tight. ``"vlog"``: 1.0 / 0.6 —
    breathing room (0.5/0.3 felt "popping" in vlogs).
    """
    return dict(PAUSE_SETTINGS[style])


def shorten_pause(pause_s, style="vlog"):
    """Shorten a pause to the style's keep length, or leave it alone."""
    s = PAUSE_SETTINGS[style]
    return s["pause_keep"] if float(pause_s) > s["max_pause"] else float(pause_s)


def split_air(leftover_s):
    """Split leftover air 40% before / 60% after a shortened pause."""
    return (round(0.4 * float(leftover_s), 4),
            round(0.6 * float(leftover_s), 4))


def voice_clock_beat(sentence_end_s):
    """The voice is the clock: the next beat starts ~0.3 s after the
    previous sentence ends."""
    return round(float(sentence_end_s) + VOICE_BEAT_OFFSET_S, 4)


def sentence_beats(sentences):
    """``sentences`` = ``[(start_s, end_s), ...]`` -> beat times."""
    return [voice_clock_beat(end) for _, end in sentences]


def check_words_per_second(word_count, duration_s):
    """Script pace: <= 3.5 words/s. Returns ``{words_per_second, ok}``."""
    wps = (float(word_count) / float(duration_s)
           if float(duration_s) > 0 else float("inf"))
    return {"words_per_second": round(wps, 3),
            "ok": wps <= MAX_WORDS_PER_SECOND}


def check_shot_timing(shot_start_s, shot_end_s, word_anchors,
                      motion_anchors):
    """Shot-timing gates for one shot.

    ``word_anchors``: ``[t, ...]`` word times (unused by the gates
    below except as documentation — the gates are about motion).
    ``motion_anchors``: ``[(motion_t, word_t), ...]`` — each visual
    motion pinned to the word it belongs to.

    Checks, each ``{check, ok, level, time, detail}``:
    * ``empty_stage`` — gap from shot open to first motion anchor
      must be <= 1.5 s (else it needs real B-roll / carry-over).
    * ``nothing_before_word_anchor`` — a motion must not show before
      its word anchor.
    * ``shot_tail`` — a motion landing < 0.5 s before the shot exit
      is swallowed by the transition (warn inside 0.7 s).
    """
    out = []
    start = float(shot_start_s)
    end = float(shot_end_s)
    if motion_anchors:
        first = min(m for m, _ in motion_anchors)
        gap = first - start
        out.append({"check": "empty_stage",
                    "ok": gap <= EMPTY_STAGE_MAX_S,
                    "level": "fail" if gap > EMPTY_STAGE_MAX_S else "ok",
                    "time": round(start, 4),
                    "detail": f"first motion {gap:.2f}s after shot open "
                              f"(max {EMPTY_STAGE_MAX_S}s)"})
    else:
        out.append({"check": "empty_stage", "ok": False, "level": "fail",
                    "time": round(start, 4),
                    "detail": "no motion anchor in the shot at all"})
    for motion_t, word_t in motion_anchors:
        m, w = float(motion_t), float(word_t)
        out.append({"check": "nothing_before_word_anchor",
                    "ok": m >= w,
                    "level": "fail" if m < w else "ok",
                    "time": round(m, 4),
                    "detail": f"motion at {m:.2f}s vs word anchor {w:.2f}s"})
        tail = end - m
        if tail < SHOT_TAIL_MIN_S:
            level = "fail"
        elif tail < SHOT_TAIL_WARN_S:
            level = "warn"
        else:
            level = "ok"
        out.append({"check": "shot_tail", "ok": level != "fail",
                    "level": level, "time": round(m, 4),
                    "detail": f"motion lands {tail:.2f}s before shot exit "
                              f"(floor {SHOT_TAIL_MIN_S}s)"})
    return out


def cut_beat_error(cut_t, beat_times):
    """Nearest beat to a cut: ``{cut, nearest_beat, error_s,
    error_frames_30fps}`` (None when there are no beats)."""
    if not beat_times:
        return None
    nearest = min(beat_times, key=lambda b: abs(b - float(cut_t)))
    err = float(cut_t) - float(nearest)
    return {"cut": round(float(cut_t), 4),
            "nearest_beat": round(float(nearest), 4),
            "error_s": round(err, 4),
            "error_frames_30fps": round(err * 30.0, 2)}


def flag_off_beat_cuts(cut_times, beat_times,
                       tolerance_s=CUT_OFF_BEAT_MAX_S):
    """Cuts more than 80 ms off a beat, each as :func:`cut_beat_error`."""
    out = []
    for c in cut_times:
        e = cut_beat_error(c, beat_times)
        if e is not None and abs(e["error_s"]) > tolerance_s:
            out.append(e)
    return out


def align_to_bar_line(t, bpm, bar_start=0.0, beats_per_bar=4):
    """Snap a section start to the nearest BGM bar line.

    Returns ``{time, bar_line, offset_s}``; the biggest reveal lands
    on the music's re-entry beat, sections start on bar lines.
    """
    bar_s = beats_per_bar * 60.0 / float(bpm)
    n = round((float(t) - bar_start) / bar_s)
    aligned = bar_start + n * bar_s
    return {"time": round(float(t), 4),
            "bar_line": round(aligned, 4),
            "offset_s": round(float(t) - aligned, 4)}


def bgm_section_alignment(bpm, section_starts, bar_start=0.0,
                          beats_per_bar=4):
    """Align every BGM section start to its nearest bar line."""
    return [align_to_bar_line(t, bpm, bar_start, beats_per_bar)
            for t in section_starts]


def score_beats(score):
    """Beat times of a compiled song score (``film_audio``).

    The score's own grid — ``bpm`` over ``loop_seconds`` — so cuts
    and lyric lines can be scheduled on the song instead of on a
    detected recording. Raises ``ValueError`` when the score has no
    usable bpm / loop length.
    """
    bpm = float(score.get("bpm") or 0.0)
    loop_s = float(score.get("loop_seconds") or 0.0)
    if bpm <= 0 or loop_s <= 0:
        raise ValueError("score_beats: score needs bpm and "
                         "loop_seconds")
    period = 60.0 / bpm
    times = []
    t = 0.0
    while t < loop_s:
        times.append(round(t, 6))
        t += period
    return times


def score_hit_times(score, kinds=("sound",)):
    """Sorted event start times of a score's tracks of given kinds.

    Default is the drum tracks (``kind == "sound"``) — the hit times
    a cut or a lyric line lands on. ``kinds=("note", "chord")``
    returns the melodic event times instead.
    """
    kinds = tuple(kinds)
    times = sorted({round(float(ev["t"]), 6)
                    for tr in score.get("tracks", [])
                    if tr.get("kind") in kinds
                    for ev in tr.get("events", [])})
    return times


# ---------------------------------------------------------------- v3
# كاشف AMV بأربع منحنيات + مخطط beats.json.
# النموذج من دراسة anime-amv-maker (MIT، beats.mjs): FFT ‏1024‏/hop ‏128‏،
# أربعة منحنيات onset، tempo ‏60–200 BPM‏ بخطوات 0.25، ملاءمة قطار نبضات،
# أقسام intro/build/drop/outro، downbeats، وضربات kick/snare/impact.
# التنفيذ هنا من الصفر بـ numpy/scipy — الأرقام من الدراسة، والكود كود القلم.

AMV_FFT = 1024
AMV_HOP = 128
AMV_MIN_BPM = 60.0
AMV_MAX_BPM = 200.0
AMV_BPM_STEP = 0.25
AMV_TEMPO_PRIOR_LO = 80.0      # أولوية الـ tempo: 80–180 BPM
AMV_TEMPO_PRIOR_HI = 180.0
AMV_TEMPO_PRIOR_CENTER = 125.0  # ... وقمّة قرب 125 (حارس نصف/ضعف الوقت)
AMV_ONSET_LAG_S = 0.006        # قمّة الـ flux تتأخر 6 ms عن الـ onset الحقيقي
AMV_FLUX_LAG_FRAMES = 4        # الـ flux يقارن الإطار بإطار قبله بأربعة
AMV_DETREND_S = 0.25           # إزالة الاتجاه: متوسط متحرك 0.25 ث
AMV_HIT_WINDOW_S = 0.045       # القمّة أقصى محلية في ±45 ms
AMV_HIT_LOCAL_S = 0.4          # ... و≥ 2.5× متوسط الجوار 0.4 ث
AMV_HIT_LOCAL_RATIO = 2.5
AMV_KICK_MIN_STRENGTH = 0.45   # قوّة الـ kick الدنيا (بعد تطبيع p90)
AMV_SNARE_MIN_STRENGTH = 0.25  # قوّة الـ snare الدنيا
AMV_DROP_LEVEL = 0.70          # أول ضربة تبلغ 70% من أقصى مستوى تبدأ بحث الـ drop
AMV_OUTRO_LEVEL = 0.60         # آخر ضربة فوق 60% من مستوى الـ drop
AMV_BUILD_BEATS = 8            # الـ build = 8 ضربات (باران) قبل الـ drop
AMV_DOWNBEAT_BONUS = 1.5       # مكافأة الطور الذي يحمل الـ drop
AMV_PULSE_PERIOD_TOL = 0.03    # ملاءمة قطار النبضات: الدورة ±3%


def _moving_average(x, win):
    """متوسط متحرك (نافذة مستوية) — لإزالة الاتجاه والمتوسطات المحلية."""
    x = np.asarray(x, dtype=np.float64)
    if len(x) == 0 or win <= 1:
        return x.copy()
    kernel = np.ones(win) / win
    return np.convolve(x, kernel, mode="same")


def _lowpass_150hz(y, sr):
    """مرشّح تمرير منخفض 150 Hz (قطب واحد، مرّتان — تقريب biquad الدراسة)."""
    a = 1.0 - math.exp(-2.0 * math.pi * 150.0 / sr)
    b = np.array([a])
    aa = np.array([1.0, -(1.0 - a)])
    out = lfilter(b, aa, np.asarray(y, dtype=np.float64))
    return lfilter(b, aa, out)


def _scale_p99(curve):
    """قسّم المنحنى على مئينه الـ 99 (تطبيع القوّة بين المنحنيات)."""
    curve = np.asarray(curve, dtype=np.float64)
    if len(curve) == 0:
        return curve.copy()
    p99 = float(np.percentile(curve, 99))
    return curve / p99 if p99 > 0 else curve.copy()


def _detrend(curve, sr, hop_length):
    """أزل الاتجاه: اطرح متوسطًا متحركًا 0.25 ث من المنحنى."""
    win = max(1, int(round(AMV_DETREND_S * sr / hop_length)))
    return np.asarray(curve, dtype=np.float64) - _moving_average(curve, win)


def onset_curves(y, sr, frame_length=AMV_FFT, hop_length=AMV_HOP):
    """منحنيات الـ onset الأربعة (نموذج AMV).

    * ``oAll`` — flux الطيف الكامل (log-magnitude، مقابل 4 إطارات سابقة).
    * ``oLow`` — flux تحت 150 Hz (kick/808).
    * ``oKick`` — موجة مرشّحة 150 Hz: غلاف قمّة لكل hop، والارتفاع على 3 hops
      (توقيت أدق من إطار FFT ‏46 ms‏).
    * ``oMid`` — انفجار عريض 1–5 kHz ناقص ما فوق 6 kHz (يفصل الـ snare
      عن النوتات المسمّاة والـ hats).
    كل منحنى يُقسَّم على مئينه الـ 99 ثم تُزال عنه اتجاهه بمتوسط متحرك
    0.25 ث. يعيد قاموسًا فيه المنحنيات + ``hop_length`` + ``times``.
    """
    y = np.asarray(y, dtype=np.float64)
    if y.ndim > 1:
        y = y.mean(axis=1)
    mag = _stft_mag(y, frame_length, hop_length)
    log_mag = np.log1p(mag * 100.0)
    lag = AMV_FLUX_LAG_FRAMES
    flux = np.zeros_like(log_mag)
    flux[:, lag:] = np.maximum(log_mag[:, lag:] - log_mag[:, :-lag], 0.0)
    freqs = np.fft.rfftfreq(frame_length, 1.0 / sr)
    low_bins = freqs < 150.0
    mid_bins = (freqs >= 1000.0) & (freqs <= 5000.0)
    high_bins = freqs > 6000.0
    o_all = flux.mean(axis=0)
    o_low = flux[low_bins].mean(axis=0) if low_bins.any() else np.zeros_like(o_all)
    mid = flux[mid_bins].mean(axis=0) if mid_bins.any() else np.zeros_like(o_all)
    high = flux[high_bins].mean(axis=0) if high_bins.any() else np.zeros_like(o_all)
    o_mid = np.maximum(mid - high, 0.0)
    # oKick: غلاف قمّة الموجة المرشّحة، والارتفاع على 3 hops.
    y_low = _lowpass_150hz(y, sr)
    n_frames = mag.shape[1]
    peaks = np.zeros(n_frames, dtype=np.float64)
    for i in range(n_frames):
        seg = np.abs(y_low[i * hop_length:(i + 1) * hop_length])
        peaks[i] = float(seg.max()) if len(seg) else 0.0
    o_kick = np.zeros(n_frames, dtype=np.float64)
    o_kick[3:] = np.maximum(peaks[3:] - peaks[:-3], 0.0)
    curves = {}
    for name, curve in (("oAll", o_all), ("oLow", o_low),
                        ("oKick", o_kick), ("oMid", o_mid)):
        curves[name] = _detrend(_scale_p99(curve), sr, hop_length)
    curves["hop_length"] = hop_length
    curves["frame_length"] = frame_length
    curves["times"] = (np.arange(n_frames) * hop_length
                       + frame_length / 2) / sr
    return curves


def estimate_tempo_amv(curves, sr, hop_length=AMV_HOP, bpm_hint=None):
    """قدّر الـ tempo بنموذج AMV: غلاف النبض ``oAll + 2×oLow``.

    الارتباط الذاتي يُسجَّل عند تأخيرات 1 و2 و4 ضربات لكل BPM مرشّح
    ‏60–200‏ بخطوات 0.25؛ أولوية 80–180 وقمّة قرب 125 (حارس نصف/ضعف
    الوقت). ``bpm_hint`` يحدّ البحث إلى ±8% حول التلميح.
    يعيد (bpm, period_seconds).
    """
    env = np.asarray(curves["oAll"], dtype=np.float64) \
        + 2.0 * np.asarray(curves["oLow"], dtype=np.float64)
    env = env - env.mean()
    if len(env) < 8 or env.std() == 0:
        return 120.0, 0.5
    corr = np.correlate(env, env, mode="full")[len(env) - 1:]
    if corr[0] != 0:
        corr = corr / corr[0]
    hop_s = hop_length / sr
    lo, hi = AMV_MIN_BPM, AMV_MAX_BPM
    if bpm_hint is not None:
        lo = max(AMV_MIN_BPM, float(bpm_hint) * 0.92)
        hi = min(AMV_MAX_BPM, float(bpm_hint) * 1.08)
    lags = np.arange(len(corr), dtype=np.float64)

    def ac_at(lag_frames):
        return float(np.interp(lag_frames, lags, corr))

    best_bpm, best_score = 120.0, -np.inf
    bpm = lo
    while bpm <= hi + 1e-9:
        lag = (60.0 / bpm) / hop_s
        score = ac_at(lag) + 0.5 * ac_at(2 * lag) + 0.25 * ac_at(4 * lag)
        prior = 1.0 if AMV_TEMPO_PRIOR_LO <= bpm <= AMV_TEMPO_PRIOR_HI else 0.85
        prior *= 1.0 + 0.15 * math.exp(
            -((bpm - AMV_TEMPO_PRIOR_CENTER) / 30.0) ** 2)
        score *= prior
        if score > best_score:
            best_score, best_bpm = score, float(bpm)
        bpm += AMV_BPM_STEP
    return round(best_bpm, 2), round(60.0 / best_bpm, 4)


def pulse_train_fit(env, sr, hop_length, bpm, duration_s):
    """ملاءمة قطار نبضات: الدورة ±3% والطور الذي يعظّم متوسط الغلاف
    عند النبضات؛ ثم تقريب الـ BPM إلى عدد صحيح إن كان ضمن 0.05 BPM
    (أو 3/duration ث)، وطرح 6 ms من كل ضربة (تأخر قمّة الـ flux).

    يعيد (bpm, period_s, beat_times).
    """
    env = np.asarray(env, dtype=np.float64)
    hop_s = hop_length / sr
    period0 = 60.0 / float(bpm)
    if duration_s <= 0 or len(env) == 0 or env.max() <= 0:
        return round(float(bpm), 2), round(period0, 4), []
    periods = np.linspace(period0 * (1 - AMV_PULSE_PERIOD_TOL),
                          period0 * (1 + AMV_PULSE_PERIOD_TOL), 121)
    best = None  # (mean_env, period, phase)
    for p in periods:
        n_pulses = max(1, int(duration_s / p))
        phases = np.arange(0.0, p, hop_s)
        times = phases[:, None] + np.arange(n_pulses)[None, :] * p
        idx = np.clip(np.round(times / hop_s).astype(int), 0, len(env) - 1)
        means = env[idx].mean(axis=1)
        j = int(np.argmax(means))
        if best is None or float(means[j]) > best[0]:
            best = (float(means[j]), float(p), float(phases[j]))
    _, period, phase = best
    bpm_ref = 60.0 / period
    snap_tol = max(0.05, 3.0 / duration_s)
    if abs(bpm_ref - round(bpm_ref)) <= snap_tol:
        bpm_ref = float(round(bpm_ref))
        period = 60.0 / bpm_ref
    beats = []
    t = phase
    while t < duration_s:
        b = round(t - AMV_ONSET_LAG_S, 4)
        if b >= 0.0:
            beats.append(b)
        t += period
    return round(bpm_ref, 2), round(period, 4), beats


def _beat_energies(y, sr, beats, duration_s):
    """طاقة RMS لكل ضربة: كاملة + النطاق المنخفض (للبحث عن الـ drop)."""
    y = np.asarray(y, dtype=np.float64)
    if y.ndim > 1:
        y = y.mean(axis=1)
    y_low = _lowpass_150hz(y, sr)
    bounds = list(beats) + [duration_s]
    out = []
    for i in range(len(beats)):
        a, b = int(bounds[i] * sr), int(bounds[i + 1] * sr)
        seg = y[a:b]
        seg_low = y_low[a:b]
        if len(seg) == 0:
            out.append(0.0)
            continue
        full = float(np.sqrt(np.mean(seg ** 2)))
        low = float(np.sqrt(np.mean(seg_low ** 2)))
        out.append(full + low)
    return out


def detect_sections(beats, y, sr, duration_s=None):
    """أقسام الأغنية (نموذج AMV): intro / build / drop / outro.

    مستوى الصوت = RMS لكل ضربة (متوسط نوافذ 16 ضربة)؛ أول ضربة تبلغ
    70% من أقصى مستوى تبدأ بحث الـ drop؛ داخل الضربات الـ 12 التالية،
    الـ drop هي الضربة صاحبة أكبر قفزة في الطاقة (متوسط ضربتين بعدها
    مقابل ضربة قبلها)؛ الـ build = 8 ضربات قبلها؛ الـ outro بعد آخر
    ضربة فوق 60% من مستوى الـ drop (وإلا آخر 8 ضربات).
    يعيد قاموسًا فيه الضربات والأزمنة، أو قيم None بلا ضربات.
    """
    if duration_s is None:
        duration_s = len(np.asarray(y)) / sr if sr else 0.0
    empty = {"intro": None, "build": None, "drop_beat": None,
             "drop_s": None, "outro": None}
    if not beats:
        return empty
    n = len(beats)
    energy = _beat_energies(y, sr, beats, duration_s)
    win = min(AMV_BUILD_BEATS * 2, n)
    levels = [float(np.mean(energy[i:i + win])) for i in range(n)]
    max_level = max(levels) if levels else 0.0
    if max_level <= 0:
        return empty
    start = next((i for i, lv in enumerate(levels)
                  if lv >= AMV_DROP_LEVEL * max_level), 0)
    drop = start
    best_jump = -np.inf
    for i in range(start, min(start + 12, n - 2)):
        if i < 1:
            continue
        jump = float(np.mean(energy[i + 1:i + 3])) - energy[i - 1]
        if jump > best_jump:
            best_jump, drop = jump, i
    build_start = max(0, drop - AMV_BUILD_BEATS)
    threshold = AMV_OUTRO_LEVEL * energy[drop]
    above = [i for i in range(drop + 1, n) if energy[i] > threshold]
    outro_start = (above[-1] + 1) if above else max(drop + 1, n - AMV_BUILD_BEATS)
    outro_start = min(outro_start, n - 1) if n > 1 else outro_start

    def span(a, b):
        if a is None or b is None or a >= b:
            return None
        return {"start_beat": int(a), "end_beat": int(b),
                "start_s": round(float(beats[a]), 4),
                "end_s": round(float(beats[b]), 4)}

    return {"intro": span(0, build_start),
            "build": span(build_start, drop),
            "drop_beat": int(drop),
            "drop_s": round(float(beats[drop]), 4),
            "outro": span(outro_start, n - 1)}


def detect_downbeats(beats, curves, sr, hop_length, drop_beat):
    """بارات 4/4: لكل طور من 4 أطوار عدّاد الضربات اجمع قوّة الـ onset
    (منخفض + عريض) عند ضرباته؛ مكافأة 1.5× للطور الذي يحمل الـ drop.
    يعيد قائمة مؤشرات ضربات بدايات البارات.
    """
    if not beats:
        return []
    env = np.asarray(curves["oLow"], dtype=np.float64) \
        + np.asarray(curves["oAll"], dtype=np.float64)
    hop_s = hop_length / sr
    scores = [0.0, 0.0, 0.0, 0.0]
    for i, b in enumerate(beats):
        idx = int(round(float(b) / hop_s))
        if 0 <= idx < len(env):
            scores[i % 4] += float(env[idx])
    if drop_beat is not None:
        scores[int(drop_beat) % 4] *= AMV_DOWNBEAT_BONUS
    phase = int(np.argmax(scores))
    first = next((i for i in range(len(beats)) if i % 4 == phase), None)
    if first is None:
        return []
    return [i for i in range(first, len(beats), 4)]


def _curve_peaks(curve, sr, hop_length):
    """قمم منحنى: أقصى محلية في ±45 ms و≥ 2.5× متوسط الجوار 0.4 ث."""
    curve = np.asarray(curve, dtype=np.float64)
    if len(curve) == 0 or curve.max() <= 0:
        return []
    win = max(1, int(round(AMV_HIT_LOCAL_S * sr / hop_length)))
    local = _moving_average(curve, win)
    dist = max(1, int(round(2 * AMV_HIT_WINDOW_S * sr / hop_length)))
    peaks, _ = find_peaks(curve, distance=dist)
    out = []
    for p in peaks:
        if curve[p] >= AMV_HIT_LOCAL_RATIO * max(float(local[p]), 1e-12):
            out.append(int(p))
    return out


def _scale_strengths(values):
    """قوّة القمم: قسّم على المئين الـ 90، واقطع عند 1."""
    if not values:
        return []
    p90 = float(np.percentile(np.asarray(values, dtype=np.float64), 90))
    if p90 <= 0:
        return [0.0] * len(values)
    return [min(1.0, float(v) / p90) for v in values]


def _frame_time(p, sr, hop_length, frame_length):
    """زمن قمّة إطار: مركز نافذة STFT ناقص 6 ms تأخر الـ flux."""
    return round(float(p) * hop_length / sr
                 + frame_length / (2 * sr) - AMV_ONSET_LAG_S, 4)


def detect_hits(curves, sr, hop_length, beats, sections, bars):
    """ضربات kick/snare/impact (نموذج AMV).

    * kick: قمّة في oAll يدعمها ارتفاع النطاق المنخفض في [−2, +9] إطارات،
      والارتفاع يُقرأ على oKick (الموجة المرشّحة 150 Hz — أدق توقيتًا
      من إطار FFT، ويفصل الـ kick عن الـ snare فصلًا نظيفًا)، قوّة ≥ 0.45.
    * snare: قمّة في oMid، قوّة ≥ 0.25.
    * impact: downbeat الـ drop دائمًا + downbeat الـ outro إن جلس
      عليها kick قوي.
    يعيد ``{"kick": [{time, strength}], "snare": [...], "impact": [...]}``.
    """
    frame_length = curves.get("frame_length", AMV_FFT)
    o_all = np.asarray(curves["oAll"], dtype=np.float64)
    o_kick = np.asarray(curves["oKick"], dtype=np.float64)
    o_mid = np.asarray(curves["oMid"], dtype=np.float64)
    # Kick: قمم oAll + دعم منخفض يُقرأ على oKick (بوابة 25% من أقصى oKick).
    kick_gate = 0.25 * float(o_kick.max()) if len(o_kick) else 0.0
    kick_peaks = []
    for p in _curve_peaks(o_all, sr, hop_length):
        lo = o_kick[max(0, p - 2):p + 10]
        if kick_gate > 0 and len(lo) and float(lo.max()) >= kick_gate:
            kick_peaks.append(p)
    kick_strengths = _scale_strengths([float(o_all[p]) for p in kick_peaks])
    kicks = [{"time": _frame_time(p, sr, hop_length, frame_length),
              "strength": round(s, 3)}
             for p, s in zip(kick_peaks, kick_strengths)
             if s >= AMV_KICK_MIN_STRENGTH]
    # Snare: قمم oMid.
    snare_peaks = _curve_peaks(o_mid, sr, hop_length)
    snare_strengths = _scale_strengths([float(o_mid[p]) for p in snare_peaks])
    snares = [{"time": _frame_time(p, sr, hop_length, frame_length),
               "strength": round(s, 3)}
              for p, s in zip(snare_peaks, snare_strengths)
              if s >= AMV_SNARE_MIN_STRENGTH]
    # Impact: downbeat الـ drop + downbeat الـ outro (مع kick قوي).
    impacts = []
    drop_beat = sections.get("drop_beat") if sections else None
    if drop_beat is not None and beats:
        impacts.append(round(float(beats[int(drop_beat)]), 4))
    outro = sections.get("outro") if sections else None
    if outro and bars and beats and kicks:
        outro_beat = int(outro["start_beat"])
        near_bars = [b for b in bars if abs(beats[b] - beats[outro_beat]) <= 1.0]
        for b in near_bars:
            if any(abs(k["time"] - beats[b]) <= 60.0 / 120.0
                   for k in kicks):
                impacts.append(round(float(beats[b]), 4))
    return {"kick": kicks, "snare": snares, "impact": sorted(set(impacts))}


def detect_beats(y, sr, bpm_hint=None):
    """كاشف AMV الكامل → مخطط beats.json.

    ``y`` إشارة أحادية (أو ستيريو تُحوَّل للمتوسط). يعيد قاموسًا JSON-able:
    ``schema``/``detector``/``tempo_bpm``/``period_s``/``beats``/``bars``
    (مؤشرات بدايات البارات)/``sections``/``hits``/``onsets``/``duration_s``.
    على الصمت يعيد ضربات فارغة و tempo ‏120‏.
    """
    y = np.asarray(y, dtype=np.float64)
    if y.ndim > 1:
        y = y.mean(axis=1)
    duration_s = len(y) / sr if sr else 0.0
    curves = onset_curves(y, sr)
    if curves["oAll"].max() <= 0 and curves["oLow"].max() <= 0:
        return {"schema": "living-pen-beats/1", "detector": "amv-4curve/1",
                "tempo_bpm": 120.0, "period_s": 0.5, "beats": [], "bars": [],
                "sections": {"intro": None, "build": None, "drop_beat": None,
                             "drop_s": None, "outro": None},
                "hits": {"kick": [], "snare": [], "impact": []},
                "onsets": [], "duration_s": round(float(duration_s), 3)}
    bpm, _period = estimate_tempo_amv(curves, sr, bpm_hint=bpm_hint)
    env = curves["oAll"] + 2.0 * curves["oLow"]
    bpm, period, beats = pulse_train_fit(env, sr, AMV_HOP, bpm, duration_s)
    sections = detect_sections(beats, y, sr, duration_s)
    bars = detect_downbeats(beats, curves, sr, AMV_HOP,
                            sections.get("drop_beat"))
    # Snap الـ outro إلى خط بار إن كان على بعد ضربة أو أقل.
    outro = sections.get("outro")
    if outro and bars and beats:
        period_s = 60.0 / bpm
        outro_t = beats[int(outro["start_beat"])]
        near = [b for b in bars if abs(beats[b] - outro_t) <= period_s]
        if near:
            b0 = min(near, key=lambda b: abs(beats[b] - outro_t))
            outro = dict(outro)
            outro["start_beat"] = int(b0)
            outro["start_s"] = round(float(beats[b0]), 4)
            sections = dict(sections)
            sections["outro"] = outro
    hits = detect_hits(curves, sr, AMV_HOP, beats, sections, bars)
    onsets = [_frame_time(p, sr, AMV_HOP, AMV_FFT)
              for p in _curve_peaks(curves["oAll"], sr, AMV_HOP)]
    return {"schema": "living-pen-beats/1",
            "detector": "amv-4curve/1",
            "tempo_bpm": bpm,
            "period_s": period,
            "beats": beats,
            "bars": bars,
            "sections": sections,
            "hits": hits,
            "onsets": onsets,
            "duration_s": round(float(duration_s), 3)}


def detect_beats_wav(path, bpm_hint=None):
    """اقرأ wav وحلّله بكاشف AMV → مخطط beats.json."""
    y, sr = load_wav(path)
    return detect_beats(y, sr, bpm_hint=bpm_hint)


# ---------------------------------------------------------------- v4
# محاذاة الموجة ±6.0 ث + ملء المقدمة — نموذج karaoke-studio (GPL-3.0،
# نموذج وأرقام فقط، بلا كود): نافذة الارتباط المتقاطع ±6.0 ث، وملء
# المقدمة أسود/أبيض/أول-إطار-مجمّد. التنفيذ هنا من الصفر بـ numpy/scipy.
# يكمّل فحص الحضور في film_check (نافذته ±1 ث): هنا المحاذاة نفسها
# تُستخدم لنقل أزمنة الكلمات إلى خط زمن الصوت الفعلي.

ALIGN_RATE = 8000           # معدّل الارتباط الداخلي (مثل فحص الحضور)
ALIGN_MAX_LAG_S = 6.0       # نافذة المحاذاة ±6.0 ث (رقم karaoke-studio)
ALIGN_CORR_HIGH = 0.7       # ثقة عالية — نفس عتبة «present» في film_check
ALIGN_CORR_LOW = 0.2        # ثقة منعدمة — نفس عتبة «missing» في film_check
LEAD_IN_FILLS = ("frozen", "black", "white")


def _to_mono_8k(y, sr):
    """أحادي float يُعاد تشكيله إلى 8 kHz (معدّل الارتباط الداخلي)."""
    y = np.asarray(y, dtype=np.float64)
    if y.ndim > 1:
        y = y.mean(axis=1)
    if int(sr) != ALIGN_RATE:
        from scipy.signal import resample_poly
        g = math.gcd(ALIGN_RATE, int(sr))
        y = resample_poly(y, ALIGN_RATE // g, int(sr) // g)
    return y


def align_waveforms(reference, target, sr, max_lag_s=ALIGN_MAX_LAG_S):
    """حاذِ ``target`` على ``reference`` بالارتباط المتقاطع المطبَّع.

    ``lag_s`` موجب = الهدف متأخر عن المرجع بهذا القدر (أي أزمنة الكلمات
    المقيسة على المرجع تُزاح +lag_s لتقع على خط زمن الهدف). النافذة
    ±``max_lag_s`` (الافتراضي 6.0 ث)؛ التطبيع لكل إزاحة بطاقة الجزء
    المتداخل فقط، ونصف الإشارة الأقصر على الأقل يجب أن يتداخل، حتى لا
    يعطي تداخل بضع عيّنات ارتباطًا زائفًا ~1.0. ``gain`` هو كسب
    المربعات الصغرى للهدف مقابل المرجع عند أفضل إزاحة.
    يعيد ``{lag_s, correlation, gain, overlap_s, confidence}``؛
    ``confidence`` من عتبات film_check نفسها: high ‏>=0.7‏، low ‏<=0.2‏،
    وبينهما weak، وnone لإشارة فارغة أو صامتة.
    """
    r = _to_mono_8k(reference, sr)
    t = _to_mono_8k(target, sr)
    r = r - float(r.mean())
    t = t - float(t.mean())
    empty = {"lag_s": 0.0, "correlation": 0.0, "gain": 0.0,
             "overlap_s": 0.0, "confidence": "none"}
    if len(r) == 0 or len(t) == 0:
        return empty
    if float(np.dot(r, r)) == 0 or float(np.dot(t, t)) == 0:
        return empty
    # np.correlate(target, reference): القمّة عند lag موجب تعني الهدف
    # متأخرًا عن المرجع بذلك القدر (مثبت باختبار تأخير معروف).
    full = np.correlate(t, r, mode="full")
    centre = len(r) - 1
    min_overlap = max(1, min(len(r), len(t)) // 2)
    max_lag = min(int(float(max_lag_s) * ALIGN_RATE),
                  len(r) - min_overlap, len(t) - min_overlap)
    max_lag = max(0, max_lag)
    cr = np.concatenate([[0.0], np.cumsum(r * r)])
    ct = np.concatenate([[0.0], np.cumsum(t * t)])
    lags = np.arange(-max_lag, max_lag + 1)
    norm = np.zeros(len(lags), dtype=np.float64)
    for i, lag in enumerate(lags):
        if lag >= 0:
            overlap = min(len(t) - int(lag), len(r))
            et = ct[int(lag) + overlap] - ct[int(lag)]
            er = cr[overlap] - cr[0]
        else:
            k = -int(lag)
            overlap = min(len(t), len(r) - k)
            et = ct[overlap] - ct[0]
            er = cr[k + overlap] - cr[k]
        norm[i] = math.sqrt(er * et) if er > 0 and et > 0 else 0.0
    vals = full[centre - max_lag:centre + max_lag + 1]
    corr_vals = np.where(norm > 0, vals / np.where(norm > 0, norm, 1.0),
                         0.0)
    best = int(np.argmax(corr_vals))
    lag = int(lags[best])
    corr = float(corr_vals[best])
    if lag >= 0:
        overlap = min(len(t) - lag, len(r))
        t_seg = t[lag:lag + overlap]
        r_seg = r[:overlap]
    else:
        k = -lag
        overlap = min(len(t), len(r) - k)
        t_seg = t[:overlap]
        r_seg = r[k:k + overlap]
    ss = float(np.dot(r_seg, r_seg)) if len(r_seg) else 0.0
    gain = float(np.dot(t_seg, r_seg) / ss) if ss > 0 else 0.0
    if corr >= ALIGN_CORR_HIGH:
        confidence = "high"
    elif corr <= ALIGN_CORR_LOW:
        confidence = "low"
    else:
        confidence = "weak"
    return {"lag_s": round(lag / float(ALIGN_RATE), 4),
            "correlation": round(corr, 4),
            "gain": round(gain, 4),
            "overlap_s": round(overlap / float(ALIGN_RATE), 4),
            "confidence": confidence}


def shift_word_times(words, lag_s):
    """أزِح أزمنة الكلمات بمقدار ``lag_s`` (ثوانٍ).

    الكلمات قواميس ``{word, start, end}`` أو ثلاثيات
    ``(word, start, end)``. البداية تُثبَّت عند 0، والكلمة التي ينتهي
    زمنها عند 0 أو قبله تُسقَط (غُنّيت قبل بداية خط الزمن الهدف).
    """
    lag = float(lag_s)
    out = []
    for w in words:
        if isinstance(w, dict):
            word = w.get("word", "")
            start, end = float(w.get("start", 0.0)), float(w.get("end", 0.0))
        else:
            word, start, end = w[0], float(w[1]), float(w[2])
        start += lag
        end += lag
        if end <= 0.0:
            continue
        out.append({"word": word,
                    "start": round(max(0.0, start), 4),
                    "end": round(end, 4)})
    return out


def lead_in_fill_plan(offset_s, fps=30, fill="frozen"):
    """خطة ملء المقدمة عندما يبدأ الصوت بعد بداية الفيديو.

    ``offset_s`` > 0: الثواني الأولى من خط الزمن بلا صوت مطابق وتُملأ
    بـ ``fill``: ``frozen`` (أول إطار مجمّد — الافتراضي)، أو ``black``
    أو ``white`` (نموذج karaoke-studio الثلاثي). يعيد
    ``{needed, fill, seconds, frames}``.
    """
    if fill not in LEAD_IN_FILLS:
        raise ValueError(f"lead_in_fill_plan: fill must be one of "
                         f"{LEAD_IN_FILLS}, got {fill!r}")
    offset = float(offset_s)
    if offset <= 0:
        return {"needed": False, "fill": fill, "seconds": 0.0, "frames": 0}
    return {"needed": True, "fill": fill,
            "seconds": round(offset, 4),
            "frames": int(round(offset * float(fps)))}


def align_lyrics_to_audio(words, reference, target, sr, fps=30,
                          fill="frozen", max_lag_s=ALIGN_MAX_LAG_S):
    """من النهاية إلى النهاية: حاذِ كلمات على صوت، وأزِحها، وخطّط للمقدمة.

    ``words`` أزمنتها مقيسة على ``reference``؛ يعيد
    ``{alignment, words, lead_in, verdict}`` حيث ``words`` الأزمنة
    المزاحة على خط زمن ``target``، و``lead_in`` خطة الملء إن كان الهدف
    متأخرًا، و``verdict``: aligned (ثقة high) أو weak أو no-signal
    (ارتباط ‏<=0.2‏ أو إشارة فارغة/صامتة — لا تُعتمَد المحاذاة).
    """
    res = align_waveforms(reference, target, sr, max_lag_s=max_lag_s)
    lag = res["lag_s"]
    shifted = shift_word_times(words, lag)
    lead_in = lead_in_fill_plan(lag, fps=fps, fill=fill)
    if res["confidence"] == "high":
        verdict = "aligned"
    elif res["confidence"] == "weak":
        verdict = "weak"
    else:
        verdict = "no-signal"
    return {"alignment": res, "words": shifted,
            "lead_in": lead_in, "verdict": verdict}


# ------------------------------------------------------------------ v5
# نموذج مدة المقطع (eian-riso-broll — نموذج وأرقام فقط، بلا كود):
# مع SRT تُستخدم أزمنة SRT (in/out)؛ وبدونها تُقدَّر المدة بسرعة قراءة
# 4.5 أحرف/ثانية؛ ولا يُخمَّن أبدًا — لا مدة افتراضية (لا 5 ث).
RISO_CHARS_PER_SECOND = 4.5  # eian-riso-broll duration model


def count_readable_chars(text):
    """عدد الأحرف المقروءة في سطر: كل الأحرف عدا الفراغات."""
    return len([ch for ch in str(text) if not ch.isspace()])


def estimate_line_duration(text, chars_per_second=RISO_CHARS_PER_SECOND):
    """قدّر مدة سطر من عدد أحرفه: ``chars / chars_per_second``.

    نص فارغ -> 0.0. السرعة الافتراضية 4.5 حرف/ث (نموذج eian-riso-broll).
    """
    cps = float(chars_per_second)
    if cps <= 0:
        raise ValueError("chars_per_second must be > 0")
    return round(count_readable_chars(text) / cps, 3)


def srt_line_duration(line, chars_per_second=RISO_CHARS_PER_SECOND):
    """مدة سطر واحد: SRT أولًا، والتقدير بديلًا، ولا تخمين أبدًا.

    ``line`` = ``{text, start?, end?}`` — إن وُجد ``start`` و``end``
    وكان ``end > start`` فالمدة من SRT (``source: "srt"``)؛ وإلا فمن
    عدد الأحرف (``source: "estimate"``). سطر بلا نص وبلا أزمنة SRT
    صالحة يرفع ``ValueError`` — لا مدة افتراضية.
    """
    text = line.get("text", "") if isinstance(line, dict) else ""
    start = line.get("start") if isinstance(line, dict) else None
    end = line.get("end") if isinstance(line, dict) else None
    if start is not None and end is not None:
        try:
            start_f, end_f = float(start), float(end)
        except (TypeError, ValueError):
            start_f = end_f = None
        if start_f is not None and end_f > start_f:
            return {"text": text, "start": round(start_f, 3),
                    "end": round(end_f, 3),
                    "duration_s": round(end_f - start_f, 3),
                    "source": "srt"}
    if text:
        return {"text": text, "start": None, "end": None,
                "duration_s": estimate_line_duration(
                    text, chars_per_second=chars_per_second),
                "source": "estimate"}
    raise ValueError("line has neither SRT times nor text: "
                     "duration must never be guessed")


def plan_segment_durations(segments,
                           chars_per_second=RISO_CHARS_PER_SECOND):
    """خطّط مدة كل مقطع في قائمة: SRT أو تقدير، والمفقود يُبلَّغ لا يُخمَّن.

    ``segments`` = ``[{text, start?, end?}, ...]``. يعيد
    ``{segments, total_s, srt, estimated, unplanned}`` حيث كل مقطع
    مخطَّط يحمل ``duration_s`` و``source``، والمقطع بلا نص وبلا SRT
    يظهر في ``unplanned`` مع السبب و``duration_s: None`` ولا يدخل
    في ``total_s`` — ولا يُخمَّن له شيء.
    """
    planned = []
    unplanned = []
    total = 0.0
    for seg in segments:
        try:
            item = srt_line_duration(seg,
                                     chars_per_second=chars_per_second)
        except ValueError as exc:
            unplanned.append({"segment": seg, "reason": str(exc),
                              "duration_s": None})
            text = seg.get("text", "") if isinstance(seg, dict) else ""
            planned.append({"text": text, "start": None, "end": None,
                            "duration_s": None, "source": "missing"})
            continue
        planned.append(item)
        total += item["duration_s"]
    n_srt = sum(1 for p in planned if p["source"] == "srt")
    n_est = sum(1 for p in planned if p["source"] == "estimate")
    return {"segments": planned, "total_s": round(total, 3),
            "srt": n_srt, "estimated": n_est, "unplanned": unplanned}


# ---------------------------------------------------------------- v6
# خريطة التوقيت الموسيقية + قواعد التسمية — نموذج chamikalakshan/beatframe
# (MIT — نموذج وأرقام فقط، بلا كود): المحلّل يحوّل الصوت إلى timing.json
# فيه الـ tempo وكل ضربة وبدايات البارات والضربات الكبيرة (hits) وجهارة
# كل بار وسطور الكلمات من SRT/LRC، والمشاهد تُبنى على تسميات موسيقية
# (hit:2، L5، bar:9+2beats، section:chorus:2، end-2bars) بدل ثوانٍ
# مخمَّنة. التحليل نفسه من كاشف AMV الموجود (detect_beats) — لا كاشف
# مكرر هنا؛ هذه الطبقة تبني الخريطة من ناتجه وتحلّ التسميات إلى ثوانٍ.

TIMING_MAP_SCHEMA = "living-pen-timing-map/1"

_LRC_LINE_RE = re.compile(
    r"^\s*\[(?P<mm>\d+):(?P<ss>\d{1,2}(?:\.\d{1,3})?)\]\s*(?P<text>.*?)\s*$")
_LRC_TAG_RE = re.compile(r"^\s*\[[a-zA-Z]+:.*\]\s*$")


def parse_lrc_text(text):
    """سطّر LRC ``[mm:ss.xx]text`` → ``[{text, start, end}]``.

    سطر بلا وسم زمني يرفع ``ValueError`` (لا يُخمَّن زمنه)؛ وسم بيانات
    مثل ``[ti:...]`` يُتخطَّى. نهاية كل سطر هي بداية التالي، ونهاية
    الأخير ``None`` (غير معلومة — لا تُخمَّن).
    """
    lines = []
    for raw in str(text).splitlines():
        if not raw.strip():
            continue
        if _LRC_TAG_RE.match(raw):
            continue
        m = _LRC_LINE_RE.match(raw)
        if not m:
            raise ValueError(f"LRC line has no timestamp: {raw!r}")
        start = float(m.group("mm")) * 60.0 + float(m.group("ss"))
        lines.append({"text": m.group("text"), "start": round(start, 3),
                      "end": None})
    for i in range(len(lines) - 1):
        lines[i]["end"] = lines[i + 1]["start"]
    return lines


# ---------------------------------------------------------------- v7
# LRC المُحسَّن (enhanced LRC): توقيت كل كلمة — نموذج altqx/hikari
# (GPL-3.0 — نموذج وأرقام فقط، بلا كود). الصيغة: وسم السطر ثم وسم
# زمني ``<mm:ss.xx>`` قبل كل كلمة:
#   [00:01.00]<00:01.00>يا <00:01.50>حبيبي <00:02.10>يا <00:02.60>نور
# نهاية كل كلمة هي بداية التالية، ونهاية آخر كلمة في السطر هي بداية
# السطر التالي؛ سطرٌ وحيد الوسم ``[00:05.00]`` في النهاية يغلق آخر
# كلمة، وبدونه تبقى بلا نهاية (تُسقَط من word_times وتُسجَّل، لا تُخمَّن).

ENHANCED_LRC_MIN_WORD_S = 0.10
ENHANCED_LRC_KIND = "living-pen-enhanced-lrc/1"

_ENHANCED_LINE_RE = re.compile(
    r"^\s*\[(?P<mm>\d+):(?P<ss>\d{1,2}(?:\.\d{1,3})?)\]\s*(?P<rest>.*)$")
_ENHANCED_WORD_RE = re.compile(
    r"<(?P<mm>\d+):(?P<ss>\d{1,2}(?:\.\d{1,3})?)>")
_ENHANCED_BARE_RE = re.compile(
    r"^\s*\[\d+:\d{1,2}(?:\.\d{1,3})?\]\s*$")


def _enhanced_ts(mm, ss):
    return round(float(mm) * 60.0 + float(ss), 3)


def parse_enhanced_lrc_text(text):
    """سطّر LRC المُحسَّن → ``[{text, start, end, words}]``.

    كل كلمة ``{word, start, end}``؛ نهاية آخر كلمة في السطر هي بداية
    السطر التالي، ونهاية آخر كلمة في الملف ``None`` ما لم يغلقها سطر
    وسمٍ وحيد. سطر بيانات مثل ``[ti:...]`` يُتخطَّى، وسطر بلا وسوم
    كلمات يرفع ``ValueError`` (هذا للصيغة المُحسَّنة؛ السطر العادي
    مكانه :func:`parse_lrc_text`)، وكذلك الكلمة بلا نص، والزمن غير
    المتزايد، وكلمة تبدأ قبل وسم سطرها، وسطر الوسم الوحيد بلا سطر
    سابق. نص السطر هو كلماته مفصولة بمسافة واحدة.
    """
    lines = []
    for raw in str(text).splitlines():
        if not raw.strip():
            continue
        if _LRC_TAG_RE.match(raw):
            continue
        if _ENHANCED_BARE_RE.match(raw):
            if not lines:
                raise ValueError(
                    "closing timestamp with no previous line: %r" % raw)
            m = _ENHANCED_LINE_RE.match(raw)
            close = _enhanced_ts(m.group("mm"), m.group("ss"))
            last = lines[-1]["words"][-1]
            if close <= last["start"]:
                raise ValueError(
                    "closing timestamp %s must be after the last word "
                    "at %s" % (raw.strip(), last["start"]))
            last["end"] = close
            lines[-1]["end"] = close
            continue
        m = _ENHANCED_LINE_RE.match(raw)
        if not m:
            raise ValueError(f"enhanced LRC line has no timestamp: {raw!r}")
        rest = m.group("rest")
        if rest.startswith("["):
            raise ValueError(
                "repeated line tags belong to plain LRC, not enhanced "
                f"LRC: {raw!r}")
        start = _enhanced_ts(m.group("mm"), m.group("ss"))
        tags = list(_ENHANCED_WORD_RE.finditer(rest))
        if not tags:
            raise ValueError(
                "enhanced LRC line has no word timestamps "
                f"(use parse_lrc_text for plain lines): {raw!r}")
        if rest[:tags[0].start()].strip():
            raise ValueError(
                f"text before the first word timestamp: {raw!r}")
        words = []
        for i, tag in enumerate(tags):
            wstart = _enhanced_ts(tag.group("mm"), tag.group("ss"))
            seg_end = (tags[i + 1].start() if i + 1 < len(tags)
                       else len(rest))
            word = rest[tag.end():seg_end].strip()
            if not word:
                raise ValueError(
                    f"word timestamp with no word text: {raw!r}")
            if words and wstart <= words[-1]["start"]:
                raise ValueError(
                    f"word times must increase within a line: {raw!r}")
            if not words and wstart < start:
                raise ValueError(
                    f"first word at {wstart}s starts before its line "
                    f"at {start}s: {raw!r}")
            words.append({"word": word, "start": wstart, "end": None})
        for i in range(len(words) - 1):
            words[i]["end"] = words[i + 1]["start"]
        lines.append({"text": " ".join(w["word"] for w in words),
                      "start": start, "end": None, "words": words})
    for i in range(len(lines) - 1):
        lines[i]["end"] = lines[i + 1]["start"]
        lines[i]["words"][-1]["end"] = lines[i + 1]["start"]
    return lines


def enhanced_lrc_plan(text):
    """حلل نص LRC المُحسَّن إلى خطة ``living-pen-enhanced-lrc/1``.

    ``word_times`` قائمة ``(word, start, end)`` جاهزة لـ
    ``karaoke_triples`` في film_typography؛ الكلمة المفتوحة الأخيرة
    (بلا نهاية) تُسقَط منها ويُسجَّل عددها في
    ``dropped_open_words`` — لا تُخمَّن لها نهاية أبدًا.
    """
    lines = parse_enhanced_lrc_text(text)
    word_times = []
    dropped = 0
    for line in lines:
        for w in line["words"]:
            if w["end"] is None:
                dropped += 1
                continue
            word_times.append((w["word"], w["start"], w["end"]))
    return {"kind": ENHANCED_LRC_KIND, "lines": lines,
            "word_times": word_times, "dropped_open_words": dropped,
            "line_count": len(lines),
            "word_count": sum(len(l["words"]) for l in lines)}


def _enhanced_lrc_require_plan(plan):
    if (not isinstance(plan, dict)
            or plan.get("kind") != ENHANCED_LRC_KIND):
        raise ValueError("not an enhanced_lrc_plan dict")


def enhanced_lrc_check(plan):
    """تحقق من خطة LRC المُحسَّن؛ يعيد ``{findings, errors, warnings,
    ok}``.

    كل كلمة أقصر من ``ENHANCED_LRC_MIN_WORD_S`` خطأ (لا تُقرأ)، وكل
    مخالفة توقيت كاريوكي (تقسيم متساوٍ، تداخل، مدة صفر) خطأ، والكلمة
    الأخيرة المفتوحة تحذير. شكل الملاحظة مثل arabic_copy:
    ``{line, code, severity, message, hint}``.
    """
    _enhanced_lrc_require_plan(plan)
    from film_typography import check_karaoke_timing
    findings = []
    for message in check_karaoke_timing(plan["word_times"]):
        findings.append({"line": None, "code": "karaoke-timing",
                         "severity": "error", "message": message,
                         "hint": "re-transcribe for real word timings, "
                                 "never fake them"})
    for i, (word, start, end) in enumerate(plan["word_times"]):
        if float(end) - float(start) < ENHANCED_LRC_MIN_WORD_S:
            findings.append({"line": None, "code": "word-too-short",
                             "severity": "error",
                             "message": "word %r lasts %.3fs, under "
                             "%.2fs — too fast to read"
                             % (word, float(end) - float(start),
                                ENHANCED_LRC_MIN_WORD_S),
                             "hint": "re-time the word or merge it with "
                                     "the next word"})
    if plan["dropped_open_words"]:
        findings.append({"line": None, "code": "open-final-word",
                         "severity": "warning",
                         "message": "%d final word(s) have no end time "
                         "and were dropped from the karaoke timings"
                         % plan["dropped_open_words"],
                         "hint": "end the file with a lone [mm:ss.xx] "
                                 "line to close the last word"})
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {"findings": findings, "errors": errors,
            "warnings": warnings, "ok": errors == 0}


def enhanced_lrc_report(plan):
    """تقرير الخطة: أعداد + ملاحظات، جاهز لـ JSON."""
    _enhanced_lrc_require_plan(plan)
    result = enhanced_lrc_check(plan)
    return {"kind": ENHANCED_LRC_KIND,
            "line_count": plan["line_count"],
            "word_count": plan["word_count"],
            "timed_words": len(plan["word_times"]),
            "dropped_open_words": plan["dropped_open_words"],
            "errors": result["errors"], "warnings": result["warnings"],
            "ok": result["ok"], "findings": result["findings"]}


def enhanced_lrc_text(plan):
    """سطر واحد يلخص الخطة: ``enhanced LRC: N lines, M words — OK``."""
    _enhanced_lrc_require_plan(plan)
    result = enhanced_lrc_check(plan)
    status = ("OK" if result["ok"]
              else "%d error(s), %d warning(s) -- BLOCKED"
              % (result["errors"], result["warnings"]))
    return ("enhanced LRC: %d lines, %d words (%d timed) — %s"
            % (plan["line_count"], plan["word_count"],
               len(plan["word_times"]), status))


def _timing_map_sections(sections):
    """أقسام detect_beats → قائمة موحّدة ``[{name, start_beat, ...}]``."""
    out = []
    if not isinstance(sections, dict):
        return out
    for name in ("intro", "build", "outro"):
        span = sections.get(name)
        if isinstance(span, dict) and span.get("start_s") is not None:
            out.append({"name": name,
                        "start_beat": span.get("start_beat"),
                        "start_s": round(float(span["start_s"]), 4),
                        "end_beat": span.get("end_beat"),
                        "end_s": (round(float(span["end_s"]), 4)
                                  if span.get("end_s") is not None
                                  else None)})
    drop_beat = sections.get("drop_beat")
    drop_s = sections.get("drop_s")
    if drop_beat is not None and drop_s is not None:
        out.append({"name": "drop", "start_beat": int(drop_beat),
                    "start_s": round(float(drop_s), 4),
                    "end_beat": None, "end_s": None})
    return out


def _timing_map_hits(hits):
    """hits من detect_beats → قوائم مفهرسة من 1 (``hit:2`` = الثاني)."""
    out = {"kick": [], "snare": [], "impact": []}
    if not isinstance(hits, dict):
        return out
    for kind in ("kick", "snare"):
        for i, item in enumerate(hits.get(kind) or []):
            t = item.get("time") if isinstance(item, dict) else item
            if t is None:
                continue
            entry = {"index": i + 1, "time": round(float(t), 4)}
            if isinstance(item, dict) and item.get("strength") is not None:
                entry["strength"] = item["strength"]
            out[kind].append(entry)
    for i, t in enumerate(hits.get("impact") or []):
        out["impact"].append({"index": i + 1, "time": round(float(t), 4)})
    return out


def build_timing_map(detection, lyric_lines=None, y=None, sr=None,
                     beats_per_bar=4):
    """ابنِ خريطة توقيت موسيقية من ناتج ``detect_beats``.

    ``detection``: قاموس living-pen-beats/1 (tempo/beats/bars/sections/
    hits/duration_s). ``lyric_lines``: ``[{text, start, end?}]`` من SRT
    أو من ``parse_lrc_text``. ``y``/``sr``: الصوت الخام لقياس جهارة كل
    بار؛ بدونهما تبقى ``loudness_per_bar`` فارغة وتُسجَّل «not measured»
    (لا تُخمَّن الجهارة). ضربات فارغة أو tempo غير موجب يرفعان
    ``ValueError`` — بلا ضربات لا خريطة.
    """
    if not isinstance(detection, dict):
        raise ValueError("detection must be a living-pen-beats/1 dict")
    beats = [round(float(b), 4) for b in (detection.get("beats") or [])]
    if not beats:
        raise ValueError("no beats in detection: timing map needs beats")
    if any(beats[i] >= beats[i + 1] for i in range(len(beats) - 1)):
        raise ValueError("beats must be strictly increasing")
    tempo = float(detection.get("tempo_bpm") or 0.0)
    if tempo <= 0:
        raise ValueError("tempo_bpm must be > 0")
    period = float(detection.get("period_s") or 60.0 / tempo)
    if period <= 0:
        raise ValueError("period_s must be > 0")
    bpb = int(beats_per_bar)
    if bpb < 1:
        raise ValueError("beats_per_bar must be >= 1")
    duration = float(detection.get("duration_s") or beats[-1])
    bar_s = round(period * bpb, 4)
    # البارات: من مؤشرات detect_downbeats، وإلا من الضربة 0 كل bpb.
    bar_idx = [int(i) for i in (detection.get("bars") or [])
               if 0 <= int(i) < len(beats)]
    if not bar_idx:
        bar_idx = list(range(0, len(beats), bpb))
    bars = [{"bar": n + 1, "start_beat": i,
             "start_s": beats[i],
             "beats": beats[i:i + bpb]}
            for n, i in enumerate(bar_idx)]
    sections = _timing_map_sections(detection.get("sections"))
    hits = _timing_map_hits(detection.get("hits"))
    lines = []
    for raw in (lyric_lines or []):
        if not isinstance(raw, dict):
            raise ValueError("lyric line must be a dict {text, start, end?}")
        text = raw.get("text", "")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("lyric line needs non-empty text")
        if raw.get("start") is None:
            raise ValueError(f"lyric line {text!r} needs a start time")
        start = float(raw["start"])
        end = raw.get("end")
        if end is not None:
            end = float(end)
            if end <= start:
                raise ValueError(
                    f"lyric line {text!r}: end must be > start")
        lines.append({"line": len(lines) + 1, "label": f"L{len(lines) + 1}",
                      "text": text, "start_s": round(start, 4),
                      "end_s": round(end, 4) if end is not None else None})
    if y is not None and sr:
        energies = _beat_energies(y, sr, beats, duration)
        loudness = []
        for bar in bars:
            idx = range(bar["start_beat"],
                        min(bar["start_beat"] + bpb, len(beats)))
            vals = [energies[i] for i in idx]
            loudness.append({"bar": bar["bar"],
                             "loudness": round(float(np.mean(vals)), 4)
                             if vals else 0.0})
        loudness_source = "measured"
    else:
        loudness = []
        loudness_source = "not measured"
    return {"schema": TIMING_MAP_SCHEMA,
            "tempo_bpm": tempo, "period_s": round(period, 4),
            "bar_s": bar_s, "duration_s": round(duration, 4),
            "beats": beats, "bars": bars, "sections": sections,
            "hits": hits, "loudness_per_bar": loudness,
            "loudness_source": loudness_source,
            "lyric_lines": lines}


def resolve_musical_label(label, timing_map):
    """حلّ تسمية موسيقية إلى ثوانٍ (نموذج beatframe).

    القواعد: ``L<n>`` بداية السطر n؛ ``L<n>±<k>beat(s)``؛ ``hit:<n>`` /
    ``kick:<n>`` / ``snare:<n>`` الضربة الكبيرة n (impact = الـ drops)؛
    ``hit:<n>±<x>s``؛ ``bar:<n>`` بداية البار n؛ ``bar:<n>±<k>beat(s)``؛
    ``section:<name>`` أول occurrence أو ``section:<name>:<n>``؛ ``end``
    نهاية الأغنية؛ ``end-<n>bars``. أي تسمية مجهولة أو فهرس خارج النطاق
    أو نتيجة سالبة ترفع ``ValueError`` — لا تخمين ولا تقريب صامت أبدًا.
    """
    if not isinstance(label, str) or not label.strip():
        raise ValueError("label must be a non-empty string")
    text = label.strip()
    period = float(timing_map["period_s"])
    bar_s = float(timing_map["bar_s"])
    duration = float(timing_map["duration_s"])

    def _nth(items, n, what):
        if not items:
            raise ValueError(f"{label}: no {what} in this timing map")
        if n < 1 or n > len(items):
            raise ValueError(
                f"{label}: {what} {n} out of range (1..{len(items)})")
        return items[n - 1]

    def _with_offset(base, m, unit):
        if m is None:
            return base
        sign = -1.0 if m.group("sign") == "-" else 1.0
        amount = float(m.group("amount"))
        if unit == "beat":
            return base + sign * amount * period
        return base + sign * amount

    # end / end-<n>bars
    m = re.fullmatch(r"end", text)
    if m:
        return round(duration, 4)
    m = re.fullmatch(r"end-(?P<n>\d+)bars?", text)
    if m:
        t = duration - int(m.group("n")) * bar_s
        if t < 0:
            raise ValueError(f"{label}: before the song starts")
        return round(t, 4)
    # L<n>[±<k>beat(s)]
    m = re.fullmatch(r"L(?P<n>\d+)"
                     r"(?P<off>[+-](?P<amount>\d+(?:\.\d+)?)beats?)?", text)
    if m:
        line = _nth(timing_map.get("lyric_lines") or [], int(m.group("n")),
                    "lyric lines")
        off = None
        if m.group("off"):
            off = re.match(r"(?P<sign>[+-])(?P<amount>\d+(?:\.\d+)?)",
                           m.group("off"))
        t = _with_offset(line["start_s"], off, "beat")
        if t < 0:
            raise ValueError(f"{label}: before the song starts")
        return round(t, 4)
    # hit:/kick:/snare:<n>[±<x>s]
    m = re.fullmatch(r"(?P<kind>hit|kick|snare):(?P<n>\d+)"
                     r"(?P<off>[+-](?P<amount>\d+(?:\.\d+)?)s)?", text)
    if m:
        kind = m.group("kind")
        key = "impact" if kind == "hit" else kind
        item = _nth(timing_map.get("hits", {}).get(key) or [],
                    int(m.group("n")),
                    "impact hits" if kind == "hit" else f"{kind} hits")
        off = None
        if m.group("off"):
            off = re.match(r"(?P<sign>[+-])(?P<amount>\d+(?:\.\d+)?)s?",
                           m.group("off"))
        t = _with_offset(item["time"], off, "s")
        if t < 0:
            raise ValueError(f"{label}: before the song starts")
        return round(t, 4)
    # bar:<n>[±<k>beat(s)]
    m = re.fullmatch(r"bar:(?P<n>\d+)"
                     r"(?P<off>[+-](?P<amount>\d+(?:\.\d+)?)beats?)?", text)
    if m:
        bar = _nth(timing_map.get("bars") or [], int(m.group("n")), "bars")
        off = None
        if m.group("off"):
            off = re.match(r"(?P<sign>[+-])(?P<amount>\d+(?:\.\d+)?)",
                           m.group("off"))
        t = _with_offset(bar["start_s"], off, "beat")
        if t < 0:
            raise ValueError(f"{label}: before the song starts")
        return round(t, 4)
    # section:<name>[:<n>]
    m = re.fullmatch(r"section:(?P<name>[A-Za-z0-9_-]+)"
                     r"(?::(?P<n>\d+))?", text)
    if m:
        name = m.group("name")
        found = [s for s in (timing_map.get("sections") or [])
                 if s["name"] == name]
        n = int(m.group("n")) if m.group("n") else 1
        item = _nth(found, n, f"sections named {name!r}")
        return round(float(item["start_s"]), 4)
    raise ValueError(f"unknown musical label: {label!r}")


def timing_map_report(timing_map, labels=None):
    """ملخص الخريطة + حلّ عيّنة تسميات (للتقرير/الديمو)."""
    hits = timing_map.get("hits") or {}
    resolved = {}
    for label in (labels or []):
        resolved[label] = resolve_musical_label(label, timing_map)
    return {"schema": TIMING_MAP_SCHEMA,
            "tempo_bpm": timing_map["tempo_bpm"],
            "period_s": timing_map["period_s"],
            "bar_s": timing_map["bar_s"],
            "duration_s": timing_map["duration_s"],
            "n_beats": len(timing_map.get("beats") or []),
            "n_bars": len(timing_map.get("bars") or []),
            "n_hits": len(hits.get("impact") or []),
            "n_kicks": len(hits.get("kick") or []),
            "n_lines": len(timing_map.get("lyric_lines") or []),
            "loudness_source": timing_map.get("loudness_source"),
            "resolved": resolved}


# ---------------------------------------------------------------- ديمو
if __name__ == "__main__":
    import sys
    import json

    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "beat_sync_out")
    os.makedirs(out_dir, exist_ok=True)
    wav = os.path.join(out_dir, "clicks_120bpm.wav")
    truth = generate_click_track(wav, bpm=120.0, seconds=8.0)
    print("ground truth clicks:", len(truth), truth[:4], "...")

    for label, kwargs in (("pure", {"use_librosa": False}),
                          ("librosa", {"use_librosa": True})):
        res = analyze_wav(wav, **kwargs)
        beats = res["beats"]
        # المطابقة: كل ضربة مولَّدة لها ضربة مكتشفة خلال 0.06 ث
        matched = sum(any(abs(b - t) <= 0.06 for b in beats) for t in truth)
        print(f"[{label}] backend={res['backend']} tempo={res['tempo_bpm']} "
              f"beats={len(beats)} matched={matched}/{len(truth)} "
              f"accuracy={matched / len(truth) * 100:.0f}%")
        print(f"[{label}] beats[:5] =", beats[:5])

    res = analyze_wav(wav, use_librosa=False)
    scenes = segment_story(res["beats"],
                           ["افتتاحية", "الذروة", "الخاتمة"])
    print(json.dumps(scenes, ensure_ascii=False, indent=1))

    # v3: كاشف AMV بأربع منحنيات — 120 و160 BPM، مع beats.json كدليل.
    for bpm_target in (120.0, 160.0):
        wav_amv = os.path.join(out_dir, f"clicks_{int(bpm_target)}bpm.wav")
        truth_amv = generate_click_track(wav_amv, bpm=bpm_target, seconds=8.0)
        det = detect_beats_wav(wav_amv)
        beats_amv = det["beats"]
        matched = sum(any(abs(b - t) <= 0.05 for b in beats_amv)
                      for t in truth_amv)
        out_json = os.path.join(out_dir, f"beats_{int(bpm_target)}bpm.json")
        with open(out_json, "w", encoding="utf-8") as fh:
            json.dump(det, fh, ensure_ascii=False, indent=1)
        print(f"[amv-{int(bpm_target)}] tempo={det['tempo_bpm']} "
              f"beats={len(beats_amv)} matched={matched}/{len(truth_amv)} "
              f"accuracy={matched / len(truth_amv) * 100:.0f}% "
              f"bars={det['bars'][:4]} drop_beat={det['sections']['drop_beat']} "
              f"kicks={len(det['hits']['kick'])} "
              f"snares={len(det['hits']['snare'])} -> {out_json}")
    # v4: محاذاة الموجة ±6 ث + ملء المقدمة (نموذج karaoke-studio):
    # دفعات ضجيج في أزمنة غير دورية، ونسخة متأخرة 2.5 ث.
    rng = np.random.default_rng(7)
    sr_a = 8000
    burst_times = [0.4, 1.3, 2.1, 3.6, 4.4, 5.5]
    ref = np.zeros(int(6.0 * sr_a))
    for t0 in burst_times:
        i0 = int(t0 * sr_a)
        ln = int(0.08 * sr_a)
        ref[i0:i0 + ln] += rng.standard_normal(ln)
    tgt = np.zeros(int(8.5 * sr_a))
    tgt[int(2.5 * sr_a):int(2.5 * sr_a) + len(ref)] = ref
    words = [{"word": w, "start": t0, "end": round(t0 + 0.3, 4)}
             for w, t0 in zip(["وحبك", "قد", "عنيا", "يا", "حبيبي", "يا"],
                              burst_times)]
    proof = align_lyrics_to_audio(words, ref, tgt, sr_a)
    out_json = os.path.join(out_dir, "align_proof.json")
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(proof, fh, ensure_ascii=False, indent=1)
    print(f"[align] lag={proof['alignment']['lag_s']}s "
          f"corr={proof['alignment']['correlation']} "
          f"verdict={proof['verdict']} "
          f"lead_in={proof['lead_in']} -> {out_json}")
    # v5: نموذج مدة المقطع (eian-riso-broll): SRT أولًا، وإلا 4.5 حرف/ث،
    # والمقطع بلا نص وبلا SRT صالحة يُبلَّغ كمفقود ولا تُخمَّن له مدة.
    segments = [
        {"text": "وحبك قد عنيا", "start": 0.4, "end": 2.9},
        {"text": "يا حبيبي يا"},
        {"text": "من أولها", "start": 3.0, "end": 4.5},
        {"start": 5.0, "end": 5.0},
    ]
    plan = plan_segment_durations(segments)
    out_json = os.path.join(out_dir, "duration_proof.json")
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(plan, fh, ensure_ascii=False, indent=1)
    print(f"[duration] total={plan['total_s']}s srt={plan['srt']} "
          f"estimated={plan['estimated']} "
          f"unplanned={len(plan['unplanned'])} -> {out_json}")
    # v6: خريطة توقيت موسيقية (نموذج beatframe) — مشاهد على تسميات
    # (hit:2، L5، bar:9+2beats) بدل ثوانٍ مخمَّنة؛ التحليل من كاشف AMV.
    det120 = detect_beats_wav(os.path.join(out_dir, "clicks_120bpm.wav"))
    y120, sr120 = load_wav(os.path.join(out_dir, "clicks_120bpm.wav"))
    lines = [{"text": "وحبك قد عنيا", "start": 0.4, "end": 2.9},
             {"text": "يا حبيبي يا", "start": 3.0, "end": 4.5},
             {"text": "من أولها", "start": 4.6, "end": 6.0}]
    tmap = build_timing_map(det120, lyric_lines=lines, y=y120, sr=sr120)
    labels = ["L1", "L2+1beat", "bar:2", "bar:1+2beats", "end-2bars", "end"]
    if tmap["hits"]["impact"]:
        labels.insert(2, "hit:1")
        labels.insert(3, "hit:1-0.25s")
    if any(s["name"] == "drop" for s in tmap["sections"]):
        labels.insert(3, "section:drop")
    report = timing_map_report(tmap, labels=labels)
    proof = {"timing_map": tmap, "report": report}
    out_json = os.path.join(out_dir, "timing_map_proof.json")
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(proof, fh, ensure_ascii=False, indent=1)
    print(f"[timing-map] tempo={tmap['tempo_bpm']} "
          f"beats={len(tmap['beats'])} bars={len(tmap['bars'])} "
          f"hits={len(tmap['hits']['impact'])} "
          f"lines={len(tmap['lyric_lines'])} "
          f"loudness={tmap['loudness_source']} "
          f"resolved={report['resolved']} -> {out_json}")
    print("OK beat_sync demo ->", out_dir)
