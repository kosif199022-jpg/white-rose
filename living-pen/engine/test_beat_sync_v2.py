"""Tests for the beat_sync v2 transcript-cut / voice-clock follow-ups.

Run: python3 -m pytest test_beat_sync_v2.py
or: python3 test_beat_sync_v2.py (via the shared runner below).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from beat_sync import (
    align_lyrics_to_audio,
    align_to_bar_line,
    align_waveforms,
    bgm_section_alignment,
    build_timing_map,
    check_shot_timing,
    check_words_per_second,
    cut_beat_error,
    detect_beats,
    enhanced_lrc_check,
    enhanced_lrc_plan,
    enhanced_lrc_report,
    enhanced_lrc_text,
    flag_off_beat_cuts,
    generate_click_track,
    count_readable_chars,
    estimate_line_duration,
    lead_in_fill_plan,
    load_wav,
    onset_curves,
    parse_enhanced_lrc_text,
    parse_lrc_text,
    pause_settings,
    plan_segment_durations,
    resolve_musical_label,
    scene_edges,
    score_beats,
    score_hit_times,
    sentence_beats,
    shorten_pause,
    shift_word_times,
    silence_map,
    split_air,
    srt_line_duration,
    timing_map_report,
    voice_clock_beat,
    word_edges,
)


def _signal_with_gap(sr=8000):
    """2 s: tone 0-0.5 s, silence 0.5-1.0 s, tone 1.0-2.0 s."""
    t = np.arange(2 * sr) / sr
    y = 0.5 * np.sin(2 * np.pi * 440.0 * t)
    y[int(0.5 * sr):int(1.0 * sr)] = 0.0
    return y, sr


def test_silence_map_finds_gap():
    y, sr = _signal_with_gap()
    spans = silence_map(y, sr)
    assert len(spans) == 1
    start, end = spans[0]
    assert abs(start - 0.5) <= 0.02
    assert abs(end - 1.0) <= 0.02


def test_silence_map_short_gap_ignored():
    sr = 8000
    t = np.arange(2 * sr) / sr
    y = 0.5 * np.sin(2 * np.pi * 440.0 * t)
    y[int(0.5 * sr):int(0.6 * sr)] = 0.0  # 0.1 s < 0.25 s minimum
    assert silence_map(y, sr) == []


def test_silence_map_empty():
    assert silence_map(np.array([]), 8000) == []


def test_word_edges():
    assert word_edges(1.0, 1.5) == (0.92, 1.62)


def test_scene_edges():
    assert scene_edges(1.0, 5.0) == (0.5, 5.6)


def test_pause_settings():
    assert pause_settings("class") == {"max_pause": 0.5, "pause_keep": 0.3}
    assert pause_settings("vlog") == {"max_pause": 1.0, "pause_keep": 0.6}


def test_shorten_pause():
    assert shorten_pause(0.8, "vlog") == 0.8   # under the vlog max
    assert shorten_pause(1.5, "vlog") == 0.6   # over -> keep 0.6
    assert shorten_pause(0.8, "class") == 0.3  # over the class max
    assert shorten_pause(0.4, "class") == 0.4


def test_split_air():
    assert split_air(1.0) == (0.4, 0.6)
    before, after = split_air(2.5)
    assert before + after == 2.5


def test_voice_clock_beat():
    assert voice_clock_beat(5.0) == 5.3


def test_sentence_beats():
    assert sentence_beats([(0.0, 1.0), (1.3, 2.5)]) == [1.3, 2.8]


def test_check_words_per_second():
    res = check_words_per_second(7, 2.0)
    assert res == {"words_per_second": 3.5, "ok": True}
    assert check_words_per_second(8, 2.0)["ok"] is False
    assert check_words_per_second(8, 2.0)["words_per_second"] == 4.0


def test_check_shot_timing_all_ok():
    res = check_shot_timing(0.0, 4.0, [1.0, 3.0],
                            [(1.0, 1.0), (3.0, 3.0)])
    assert all(r["ok"] for r in res)
    assert [r["check"] for r in res] == [
        "empty_stage", "nothing_before_word_anchor", "shot_tail",
        "nothing_before_word_anchor", "shot_tail"]


def test_check_shot_timing_empty_stage():
    res = check_shot_timing(0.0, 4.0, [2.0], [(2.0, 2.0)])
    empty = [r for r in res if r["check"] == "empty_stage"][0]
    assert empty["ok"] is False
    assert empty["level"] == "fail"


def test_check_shot_timing_no_motion_anchor():
    res = check_shot_timing(0.0, 4.0, [1.0], [])
    assert res[0]["check"] == "empty_stage"
    assert res[0]["ok"] is False


def test_check_shot_timing_nothing_before_word_anchor():
    res = check_shot_timing(0.0, 4.0, [1.0], [(0.9, 1.0)])
    bad = [r for r in res
           if r["check"] == "nothing_before_word_anchor"][0]
    assert bad["ok"] is False
    assert bad["level"] == "fail"


def test_check_shot_timing_shot_tail():
    res = check_shot_timing(0.0, 4.0, [3.8], [(3.8, 3.8)])
    tail = [r for r in res if r["check"] == "shot_tail"][0]
    assert tail["ok"] is False
    assert tail["level"] == "fail"
    res = check_shot_timing(0.0, 4.0, [3.4], [(3.4, 3.4)])
    tail = [r for r in res if r["check"] == "shot_tail"][0]
    assert tail["ok"] is True
    assert tail["level"] == "warn"  # 0.6 s: inside the 0.7 s warn band


def test_cut_beat_error():
    beats = [0.5, 1.0, 1.5]
    err = cut_beat_error(1.02, beats)
    assert err["nearest_beat"] == 1.0
    assert err["error_s"] == 0.02
    assert err["error_frames_30fps"] == 0.6
    assert cut_beat_error(1.02, []) is None


def test_flag_off_beat_cuts():
    beats = [0.5, 1.0, 1.5, 2.0]
    flagged = flag_off_beat_cuts([1.02, 1.6], beats)
    assert len(flagged) == 1
    assert flagged[0]["cut"] == 1.6
    assert abs(flagged[0]["error_s"] - 0.1) < 1e-9
    assert flag_off_beat_cuts([1.02], beats) == []


def test_align_to_bar_line():
    res = align_to_bar_line(5.1, bpm=120.0)
    assert res["bar_line"] == 6.0
    assert res["offset_s"] == -0.9
    res = align_to_bar_line(2.05, bpm=120.0)
    assert res["bar_line"] == 2.0
    assert res["offset_s"] == 0.05


def test_bgm_section_alignment():
    res = bgm_section_alignment(120.0, [0.1, 2.1, 4.2])
    assert [r["bar_line"] for r in res] == [0.0, 2.0, 4.0]


# ---------------------------------------------------------------- v3: كاشف AMV
def _clicks_track(bpm=120.0, seconds=8.0, sr=22050):
    """مسار نقرات منتظم + الحقيقة الأرضية (ملف مؤقت عبر generate/load)."""
    import tempfile
    tmp = tempfile.mkdtemp()
    path = os.path.join(tmp, f"clicks_{int(bpm)}.wav")
    truth = generate_click_track(path, bpm=bpm, seconds=seconds, sr=sr)
    y, sr_out = load_wav(path)
    return y, sr_out, truth


def _kick_snare_track(sr=22050, bpm=120.0, seconds=8.0):
    """بارات 4/4: kick (نبضة 100 Hz) على الضربتين 1 و3، snare
    (ضجيج 1–5 kHz) على 2 و4. يعيد (y, sr, kick_truth, snare_truth)."""
    n = int(seconds * sr)
    y = np.zeros(n)
    period = 60.0 / bpm
    klen = int(0.09 * sr)
    kt = np.arange(klen) / sr
    kick = np.sin(2 * np.pi * 100.0 * kt) * np.exp(-kt / 0.03)
    # هجوم 5 ms: kick حقيقي لا ينطلق من الصفر فورًا، فيقلّ تسرّب الطيف
    # إلى النطاق المتوسط (وإلا اختلط بالـ snare في oMid).
    kick = kick * np.minimum(1.0, kt / 0.005)
    rng = np.random.default_rng(7)
    slen = int(0.12 * sr)
    snoise = rng.standard_normal(slen)
    spec = np.fft.rfft(snoise)
    freqs = np.fft.rfftfreq(slen, 1 / sr)
    spec[(freqs < 1000) | (freqs > 5000)] = 0
    snare = np.fft.irfft(spec, slen) * np.exp(-np.arange(slen) / sr / 0.04)
    snare = snare / max(1e-9, np.abs(snare).max()) * 0.8
    t, beat = 0.5, 0
    truth_kick, truth_snare = [], []
    while t < seconds - 0.1:
        start = int(t * sr)
        if beat % 4 in (0, 2):
            y[start:start + klen] += kick
            truth_kick.append(round(t, 4))
        else:
            y[start:start + slen] += snare
            truth_snare.append(round(t, 4))
        beat += 1
        t += period
    return y, sr, truth_kick, truth_snare


def _matched(found, truth, tol=0.05):
    return sum(any(abs(f - t) <= tol for f in found) for t in truth)


def test_amv_curves_four_same_length():
    y, sr, _ = _clicks_track()
    curves = onset_curves(y, sr)
    for name in ("oAll", "oLow", "oKick", "oMid"):
        assert name in curves
        assert len(curves[name]) == len(curves["oAll"])
        assert np.all(np.isfinite(curves[name]))
    assert curves["hop_length"] == 128
    assert curves["oAll"].max() > 0


def test_amv_tempo_120_clicks():
    y, sr, truth = _clicks_track(bpm=120.0)
    det = detect_beats(y, sr)
    assert abs(det["tempo_bpm"] - 120.0) <= 0.5
    assert _matched(det["beats"], truth) >= len(truth) - 1


def test_amv_tempo_160_clicks():
    y, sr, truth = _clicks_track(bpm=160.0)
    det = detect_beats(y, sr)
    assert abs(det["tempo_bpm"] - 160.0) <= 0.5
    assert _matched(det["beats"], truth) >= len(truth) - 1


def test_amv_beats_json_shape():
    y, sr, _ = _clicks_track(bpm=120.0)
    det = detect_beats(y, sr)
    assert det["schema"] == "living-pen-beats/1"
    assert det["detector"] == "amv-4curve/1"
    assert det["period_s"] == 0.5
    assert det["bars"], "bars must not be empty on a click track"
    diffs = np.diff(det["bars"])
    assert set(diffs.tolist()) == {4}, "bars every 4 beats"
    for key in ("intro", "build", "drop_beat", "drop_s", "outro"):
        assert key in det["sections"]
    assert det["sections"]["drop_beat"] is not None
    for key in ("kick", "snare", "impact"):
        assert key in det["hits"]
    assert det["duration_s"] == 8.0
    import json
    json.dumps(det)  # JSON-able


def test_amv_kick_snare_classification():
    y, sr, truth_kick, truth_snare = _kick_snare_track()
    det = detect_beats(y, sr)
    assert abs(det["tempo_bpm"] - 120.0) <= 0.5
    kicks = [h["time"] for h in det["hits"]["kick"]]
    snares = [h["time"] for h in det["hits"]["snare"]]
    assert _matched(kicks, truth_kick) >= len(truth_kick) - 2
    assert _matched(snares, truth_snare) >= len(truth_snare) - 2
    # لا خلط: kick مكتشف قرب زمن snare حقيقي = خطأ تصنيف، والعكس.
    assert _matched(kicks, truth_snare) <= 1
    assert _matched(snares, truth_kick) <= 1
    assert all(0.0 <= h["strength"] <= 1.0
               for h in det["hits"]["kick"] + det["hits"]["snare"])


def test_amv_sections_quiet_intro():
    y, sr, _ = _clicks_track(bpm=120.0)
    y[:int(4.0 * sr)] *= 0.15  # مقدمة هادئة 4 ث ثم كامل الصوت
    det = detect_beats(y, sr)
    drop = det["sections"]["drop_beat"]
    assert drop is not None
    assert 5 <= drop <= 9, f"drop should follow the quiet intro, got {drop}"
    assert det["sections"]["build"] is not None
    assert det["sections"]["build"]["end_beat"] == drop


def test_amv_bpm_hint_limits_search():
    y, sr, _ = _clicks_track(bpm=120.0)
    det = detect_beats(y, sr, bpm_hint=120.0)
    assert abs(det["tempo_bpm"] - 120.0) <= 0.5
    # تلميح 60 يحدّ البحث إلى ±8% → يجد نصف الوقت (~60) لا 120.
    det60 = detect_beats(y, sr, bpm_hint=60.0)
    assert 55.0 <= det60["tempo_bpm"] <= 65.0


def test_amv_silence_returns_empty():
    det = detect_beats(np.zeros(4 * 22050), 22050)
    assert det["beats"] == []
    assert det["bars"] == []
    assert det["hits"] == {"kick": [], "snare": [], "impact": []}
    assert det["tempo_bpm"] == 120.0


# ------------------------------------------------- v4: محاذاة الموجة ±6 ث
def _bursts(sr=8000, times=(0.4, 1.3, 2.1, 3.6, 4.4, 5.5), delay=0.0,
            seconds=8.0):
    """دفعات ضجيج قصيرة في أزمنة غير دورية — قمّة ارتباط وحيدة."""
    rng = np.random.default_rng(7)
    n = int(seconds * sr)
    y = np.zeros(n)
    for t0 in times:
        i0 = int(t0 * sr)
        ln = int(0.08 * sr)
        y[i0:i0 + ln] += rng.standard_normal(ln)
    if delay == 0.0:
        return y, sr
    d = int(round(delay * sr))
    out = np.zeros(n + abs(d) + sr)
    if d >= 0:
        out[d:d + n] = y
    else:
        # الهدف متقدّم: يبدأ من منتصف المرجع (يُقطع أول |delay| منه).
        return y[-d:], sr
    return out, sr


def _words():
    return [{"word": "وحبك", "start": 0.4, "end": 0.7},
            {"word": "قد", "start": 1.3, "end": 1.6},
            {"word": "عنيا", "start": 2.1, "end": 2.5}]


def test_align_waveforms_recovers_delay():
    ref, sr = _bursts()
    tgt, _ = _bursts(delay=2.5)
    res = align_waveforms(ref, tgt, sr)
    assert abs(res["lag_s"] - 2.5) < 0.02, res
    assert res["correlation"] > 0.9, res
    assert res["confidence"] == "high", res


def test_align_waveforms_recovers_lead():
    ref, sr = _bursts()
    tgt, _ = _bursts(delay=-1.5)
    res = align_waveforms(ref, tgt, sr)
    assert abs(res["lag_s"] + 1.5) < 0.02, res
    assert res["correlation"] > 0.9, res


def test_align_waveforms_identical():
    ref, sr = _bursts()
    res = align_waveforms(ref, ref, sr)
    assert abs(res["lag_s"]) < 0.01, res
    assert abs(res["correlation"] - 1.0) < 0.01, res
    assert abs(res["gain"] - 1.0) < 0.02, res


def test_align_waveforms_silent():
    res = align_waveforms(np.zeros(8000), np.zeros(8000), 8000)
    assert res["correlation"] == 0.0
    assert res["confidence"] == "none"


def test_align_waveforms_beyond_window():
    # تأخير 8 ث خارج نافذة ±6 ث: لا يجوز أن يدّعي 8 ث.
    ref, sr = _bursts()
    tgt, _ = _bursts(delay=8.0)
    res = align_waveforms(ref, tgt, sr)
    assert abs(res["lag_s"]) <= 6.0, res


def test_shift_word_times():
    shifted = shift_word_times(_words(), 2.5)
    assert shifted[0] == {"word": "وحبك", "start": 2.9, "end": 3.2}
    assert shifted[2]["end"] == 5.0
    # إزاحة سالبة تُسقِط الكلمة التي تنتهي قبل 0 وتثبّت الباقي عند 0.
    shifted = shift_word_times(_words(), -0.6)
    assert shifted[0] == {"word": "وحبك", "start": 0.0, "end": 0.1}
    assert len(shifted) == 3
    assert shift_word_times(_words(), -3.0) == []


def test_lead_in_fill_plan():
    plan = lead_in_fill_plan(2.5, fps=30)
    assert plan == {"needed": True, "fill": "frozen",
                    "seconds": 2.5, "frames": 75}
    assert lead_in_fill_plan(0.0)["needed"] is False
    assert lead_in_fill_plan(-1.0)["needed"] is False
    assert lead_in_fill_plan(1.0, fps=30, fill="black")["fill"] == "black"
    try:
        lead_in_fill_plan(1.0, fill="blue")
    except ValueError:
        pass
    else:
        raise AssertionError("bad fill must raise ValueError")


def test_align_lyrics_to_audio_end_to_end():
    ref, sr = _bursts()
    tgt, _ = _bursts(delay=2.5)
    out = align_lyrics_to_audio(_words(), ref, tgt, sr)
    assert out["verdict"] == "aligned", out
    assert abs(out["alignment"]["lag_s"] - 2.5) < 0.02
    assert out["words"][0]["start"] == 2.9
    assert out["lead_in"] == {"needed": True, "fill": "frozen",
                              "seconds": 2.5, "frames": 75}



def test_count_readable_chars():
    assert count_readable_chars("وحبك قد عنيا") == 10  # 12 حرفًا مع فراغين
    assert count_readable_chars("abc def") == 6
    assert count_readable_chars("") == 0
    assert count_readable_chars("   ") == 0


def test_estimate_line_duration():
    assert estimate_line_duration("abcdefghij") == 2.222  # 10 / 4.5
    assert estimate_line_duration("") == 0.0
    assert estimate_line_duration("abcdefghij", chars_per_second=5.0) == 2.0
    assert estimate_line_duration("وحبك قد عنيا") == 2.222  # 10 أحرف
    try:
        estimate_line_duration("abc", chars_per_second=0)
    except ValueError:
        pass
    else:
        raise AssertionError("cps <= 0 must raise ValueError")


def test_srt_line_duration_prefers_srt():
    out = srt_line_duration({"text": "abcdefghij",
                             "start": 0.4, "end": 2.9})
    assert out == {"text": "abcdefghij", "start": 0.4, "end": 2.9,
                   "duration_s": 2.5, "source": "srt"}


def test_srt_line_duration_estimates_without_srt():
    out = srt_line_duration({"text": "abcdefghij"})
    assert out["duration_s"] == 2.222
    assert out["source"] == "estimate"
    assert out["start"] is None and out["end"] is None


def test_srt_line_duration_invalid_srt_falls_back():
    # end <= start ليست أزمنة SRT صالحة: يعود إلى التقدير.
    out = srt_line_duration({"text": "abc", "start": 2.0, "end": 2.0})
    assert out["duration_s"] == 0.667
    assert out["source"] == "estimate"


def test_srt_line_duration_missing_raises():
    for bad in ({}, {"text": ""}, {"start": 5.0, "end": 5.0},
                {"text": "", "start": 1.0, "end": 1.0}):
        try:
            srt_line_duration(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"must raise ValueError: {bad}")


def test_plan_segment_durations_mixed():
    plan = plan_segment_durations([
        {"text": "وحبك قد عنيا", "start": 0.4, "end": 2.9},
        {"text": "يا حبيبي يا"},
        {"text": "من أولها", "start": 3.0, "end": 4.5},
        {"start": 5.0, "end": 5.0},
    ])
    assert plan["total_s"] == 6.0  # 2.5 + 2.0 + 1.5
    assert plan["srt"] == 2
    assert plan["estimated"] == 1
    assert len(plan["unplanned"]) == 1
    assert plan["segments"][3] == {"text": "", "start": None, "end": None,
                                   "duration_s": None, "source": "missing"}
    # لا تخمين أبدًا: لا مدة افتراضية 5 ث في أي موضع.
    assert all(s["duration_s"] != 5.0 for s in plan["segments"]
               if s["duration_s"] is not None)


# ---------------------------------------------------------------- v6
# خريطة التوقيت الموسيقية + قواعد التسمية (نموذج beatframe).

def _timing_detection():
    """كشف AMV مصنوع: 120 BPM، 16 ضربة في 8 ث، 4 بارات."""
    beats = [round(i * 0.5, 4) for i in range(16)]
    return {"schema": "living-pen-beats/1", "detector": "amv-4curve/1",
            "tempo_bpm": 120.0, "period_s": 0.5, "beats": beats,
            "bars": [0, 4, 8, 12],
            "sections": {
                "intro": {"start_beat": 0, "end_beat": 4,
                          "start_s": 0.0, "end_s": 2.0},
                "build": {"start_beat": 4, "end_beat": 8,
                          "start_s": 2.0, "end_s": 4.0},
                "drop_beat": 8, "drop_s": 4.0,
                "outro": {"start_beat": 12, "end_beat": 15,
                          "start_s": 6.0, "end_s": 7.5}},
            "hits": {"kick": [{"time": 0.0, "strength": 1.0},
                              {"time": 2.0, "strength": 0.9}],
                     "snare": [{"time": 1.0, "strength": 0.8}],
                     "impact": [4.0, 6.0]},
            "onsets": beats, "duration_s": 8.0}


def _timing_lines():
    return [{"text": "وحبك قد عنيا", "start": 0.4, "end": 2.9},
            {"text": "يا حبيبي يا", "start": 3.0, "end": 4.5},
            {"text": "من أولها", "start": 4.6, "end": 6.0}]


def _timing_map():
    return build_timing_map(_timing_detection(),
                            lyric_lines=_timing_lines())


def test_timing_map_bars_from_downbeats():
    tmap = _timing_map()
    assert tmap["schema"] == "living-pen-timing-map/1"
    assert tmap["tempo_bpm"] == 120.0
    assert tmap["period_s"] == 0.5
    assert tmap["bar_s"] == 2.0
    assert len(tmap["bars"]) == 4
    assert tmap["bars"][1] == {"bar": 2, "start_beat": 4, "start_s": 2.0,
                               "beats": [2.0, 2.5, 3.0, 3.5]}
    assert tmap["bars"][0]["beats"] == [0.0, 0.5, 1.0, 1.5]


def test_timing_map_bars_derived_when_missing():
    det = _timing_detection()
    det["bars"] = []
    tmap = build_timing_map(det)
    assert [b["start_s"] for b in tmap["bars"]] == [0.0, 2.0, 4.0, 6.0]


def test_timing_map_sections_and_hits():
    tmap = _timing_map()
    names = [s["name"] for s in tmap["sections"]]
    assert names == ["intro", "build", "outro", "drop"]
    drop = [s for s in tmap["sections"] if s["name"] == "drop"][0]
    assert drop["start_s"] == 4.0 and drop["start_beat"] == 8
    assert tmap["hits"]["impact"] == [{"index": 1, "time": 4.0},
                                      {"index": 2, "time": 6.0}]
    assert tmap["hits"]["kick"][1] == {"index": 2, "time": 2.0,
                                       "strength": 0.9}
    assert [ln["label"] for ln in tmap["lyric_lines"]] == ["L1", "L2", "L3"]
    assert tmap["loudness_per_bar"] == []
    assert tmap["loudness_source"] == "not measured"


def test_timing_map_loudness_measured_with_audio():
    sr = 8000
    t = np.arange(8 * sr) / sr
    y = 0.5 * np.sin(2 * np.pi * 440.0 * t)
    tmap = build_timing_map(_timing_detection(), y=y, sr=sr)
    assert tmap["loudness_source"] == "measured"
    assert [b["bar"] for b in tmap["loudness_per_bar"]] == [1, 2, 3, 4]
    assert all(b["loudness"] > 0 for b in tmap["loudness_per_bar"])


def test_timing_map_rejects_bad_input():
    det = _timing_detection()
    det["beats"] = []
    try:
        build_timing_map(det)
    except ValueError:
        pass
    else:
        raise AssertionError("empty beats must raise")
    det = _timing_detection()
    det["tempo_bpm"] = 0
    try:
        build_timing_map(det)
    except ValueError:
        pass
    else:
        raise AssertionError("tempo 0 must raise")
    try:
        build_timing_map(_timing_detection(),
                         lyric_lines=[{"text": "x", "start": 2.0,
                                       "end": 1.0}])
    except ValueError:
        pass
    else:
        raise AssertionError("end <= start must raise")


def test_resolve_lyric_labels():
    tmap = _timing_map()
    assert resolve_musical_label("L1", tmap) == 0.4
    assert resolve_musical_label("L2", tmap) == 3.0
    assert resolve_musical_label("L1+2beats", tmap) == 1.4
    assert resolve_musical_label("L2-1beat", tmap) == 2.5
    assert resolve_musical_label("L3+1beat", tmap) == 5.1


def test_resolve_hit_labels():
    tmap = _timing_map()
    assert resolve_musical_label("hit:1", tmap) == 4.0
    assert resolve_musical_label("hit:2", tmap) == 6.0
    assert resolve_musical_label("hit:1-0.25s", tmap) == 3.75
    assert resolve_musical_label("hit:2+0.5s", tmap) == 6.5
    assert resolve_musical_label("kick:2", tmap) == 2.0
    assert resolve_musical_label("snare:1", tmap) == 1.0


def test_resolve_bar_labels():
    tmap = _timing_map()
    assert resolve_musical_label("bar:1", tmap) == 0.0
    assert resolve_musical_label("bar:2", tmap) == 2.0
    assert resolve_musical_label("bar:1+2beats", tmap) == 1.0
    assert resolve_musical_label("bar:3-1beat", tmap) == 3.5


def test_resolve_section_and_end_labels():
    tmap = _timing_map()
    assert resolve_musical_label("section:intro", tmap) == 0.0
    assert resolve_musical_label("section:build", tmap) == 2.0
    assert resolve_musical_label("section:drop", tmap) == 4.0
    assert resolve_musical_label("section:outro", tmap) == 6.0
    assert resolve_musical_label("end", tmap) == 8.0
    assert resolve_musical_label("end-2bars", tmap) == 4.0
    assert resolve_musical_label("end-1bar", tmap) == 6.0


def test_resolve_label_errors_never_guess():
    tmap = _timing_map()
    for bad in ("", "foo", "L0", "L99", "hit:0", "hit:3", "kick:3",
                "bar:0", "bar:5", "section:chorus", "section:drop:2",
                "end-5bars", "L1+1s", "beat:3", "L1-2beats"):
        try:
            resolve_musical_label(bad, tmap)
        except ValueError:
            continue
        raise AssertionError(f"{bad!r} must raise ValueError")
    # بلا سطور: L1 ترفع بدل أن تخمّن.
    bare = build_timing_map(_timing_detection())
    try:
        resolve_musical_label("L1", bare)
    except ValueError:
        pass
    else:
        raise AssertionError("L1 without lyric lines must raise")


def test_parse_lrc_text():
    text = ("[ti:Test]\n[00:01.00]وحبك قد عنيا\n"
            "[00:03.50]يا حبيبي\n[00:05.00]من أولها\n")
    lines = parse_lrc_text(text)
    assert lines[0] == {"text": "وحبك قد عنيا", "start": 1.0, "end": 3.5}
    assert lines[1]["start"] == 3.5 and lines[1]["end"] == 5.0
    assert lines[2]["start"] == 5.0 and lines[2]["end"] is None
    try:
        parse_lrc_text("no timestamp here\n")
    except ValueError:
        pass
    else:
        raise AssertionError("timestamp-less line must raise")


_GOOD_ENHANCED_LRC = (
    "[ti:Test enhanced]\n"
    "[00:01.00]<00:01.00>يا <00:01.50>حبيبي <00:02.10>يا <00:02.60>نور\n"
    "[00:03.50]<00:03.50>الدنيا <00:03.90>بتحلو <00:04.60>معاك\n"
    "[00:05.20]\n")


def test_parse_enhanced_lrc_text():
    lines = parse_enhanced_lrc_text(_GOOD_ENHANCED_LRC)
    assert len(lines) == 2
    assert lines[0]["text"] == "يا حبيبي يا نور"
    assert lines[0]["start"] == 1.0 and lines[0]["end"] == 3.5
    assert lines[0]["words"] == [
        {"word": "يا", "start": 1.0, "end": 1.5},
        {"word": "حبيبي", "start": 1.5, "end": 2.1},
        {"word": "يا", "start": 2.1, "end": 2.6},
        {"word": "نور", "start": 2.6, "end": 3.5}]
    assert lines[1]["words"][-1] == {"word": "معاك", "start": 4.6,
                                     "end": 5.2}
    assert lines[1]["end"] == 5.2


def test_parse_enhanced_lrc_rejects_bad_input():
    cases = [
        # plain line: no word tags -- belongs to parse_lrc_text.
        "[00:01.00]يا حبيبي\n",
        # word time before its line tag.
        "[00:02.00]<00:01.00>يا <00:02.50>حبيبي\n",
        # word times must increase inside a line.
        "[00:01.00]<00:01.00>يا <00:01.00>حبيبي\n",
        # a timestamp with no word after it.
        "[00:01.00]<00:01.00>يا <00:01.50>\n",
        # text before the first word timestamp.
        "[00:01.00]يا <00:01.00>حبيبي\n",
        # closing timestamp with no line before it.
        "[00:05.00]\n",
        # repeated line tags belong to plain LRC.
        "[00:01.00][00:05.00]<00:01.00>يا\n",
    ]
    for text in cases:
        try:
            parse_enhanced_lrc_text(text)
        except ValueError:
            pass
        else:
            raise AssertionError(
                "bad enhanced LRC must raise: %r" % text)


def test_enhanced_lrc_plan_and_check():
    plan = enhanced_lrc_plan(_GOOD_ENHANCED_LRC)
    assert plan["kind"] == "living-pen-enhanced-lrc/1"
    assert plan["line_count"] == 2
    assert plan["word_count"] == 7
    assert plan["dropped_open_words"] == 0
    assert len(plan["word_times"]) == 7
    assert plan["word_times"][0] == ("يا", 1.0, 1.5)
    result = enhanced_lrc_check(plan)
    assert result["ok"] is True
    assert result["errors"] == 0 and result["warnings"] == 0
    report = enhanced_lrc_report(plan)
    assert report["timed_words"] == 7 and report["ok"] is True
    assert enhanced_lrc_text(plan).startswith(
        "enhanced LRC: 2 lines, 7 words (7 timed) — OK")
    # without the closing line the last word stays open: dropped,
    # warned, never guessed.
    open_plan = enhanced_lrc_plan(
        "[00:01.00]<00:01.00>يا <00:01.50>حبيبي\n")
    assert open_plan["dropped_open_words"] == 1
    assert len(open_plan["word_times"]) == 1
    result = enhanced_lrc_check(open_plan)
    assert result["ok"] is True  # a warning, not an error
    assert result["warnings"] == 1
    assert result["findings"][0]["code"] == "open-final-word"


def test_enhanced_lrc_check_flags_bad_timings():
    # even split: every word 0.5 s -- faked timing, not transcribed.
    even = enhanced_lrc_plan(
        "[00:01.00]<00:01.00>يا <00:01.50>حبيبي <00:02.00>يا\n"
        "[00:02.50]<00:02.50>نور <00:03.00>عيني <00:03.50>يا\n"
        "[00:04.00]\n")
    result = enhanced_lrc_check(even)
    assert result["errors"] == 1
    assert result["findings"][0]["code"] == "karaoke-timing"
    # a word of 0.05 s cannot be read.
    fast = enhanced_lrc_plan(
        "[00:01.00]<00:01.00>يا <00:01.05>حبيبي <00:01.60>نور\n"
        "[00:02.20]<00:02.20>عيني <00:02.80>يا <00:03.40>حبيبي\n"
        "[00:04.00]\n")
    result = enhanced_lrc_check(fast)
    assert result["errors"] == 1
    assert result["findings"][0]["code"] == "word-too-short"
    # a non-plan dict is rejected, not silently accepted.
    try:
        enhanced_lrc_check({"kind": "nope"})
    except ValueError:
        pass
    else:
        raise AssertionError("non-plan must raise")


def test_timing_map_report_resolves_labels():
    tmap = _timing_map()
    rep = timing_map_report(tmap, labels=["L1", "hit:2", "bar:2", "end"])
    assert rep["n_beats"] == 16
    assert rep["n_bars"] == 4
    assert rep["n_hits"] == 2
    assert rep["n_lines"] == 3
    assert rep["resolved"] == {"L1": 0.4, "hit:2": 6.0, "bar:2": 2.0,
                               "end": 8.0}


def test_timing_map_from_real_detector():
    # نهاية-إلى-نهاية: كاشف AMV على نقرات 120 BPM → خريطة → تسميات.
    import tempfile

    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, "clicks.wav")
        generate_click_track(wav, bpm=120.0, seconds=8.0)
        from beat_sync import detect_beats_wav, load_wav

        det = detect_beats_wav(wav)
        y, sr = load_wav(wav)
        tmap = build_timing_map(det, lyric_lines=_timing_lines(),
                                y=y, sr=sr)
        assert abs(tmap["tempo_bpm"] - 120.0) <= 1.0
        assert len(tmap["beats"]) >= 14
        assert len(tmap["bars"]) >= 3
        assert tmap["loudness_source"] == "measured"
        assert resolve_musical_label("L1", tmap) == 0.4
        assert resolve_musical_label("bar:2", tmap) == tmap["bars"][1]["start_s"]
        assert resolve_musical_label("end", tmap) == tmap["duration_s"]


def test_score_beats_and_hit_times():
    # A score compiled by film_audio: the beats are the score's own
    # grid, the hits are the drum-track event times (cut points).
    from film_audio import song_score_plan
    score = song_score_plan("bpm 120\nbars 1\n"
                            "note \"c4 e4\"\n"
                            "sound \"bd*4 sn\"\n", seed=1)
    assert score_beats(score) == [0.0, 0.5, 1.0, 1.5]
    hits = score_hit_times(score)
    assert hits == [0.0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875,
                    1.0, 1.125, 1.25, 1.375, 1.5, 1.625, 1.75, 1.875]
    melody = score_hit_times(score, kinds=("note",))
    assert melody[0] == 0.0 and len(melody) == 16
    try:
        score_beats({"bpm": 0.0, "loop_seconds": 2.0})
    except ValueError:
        return
    raise AssertionError("score_beats accepted bpm 0")


if __name__ == "__main__":
    import traceback
    names = [n for n in sorted(dir()) if n.startswith("test_")]
    failed = 0
    for name in names:
        try:
            globals()[name]()
            print(f"PASS {name}")
        except Exception:
            failed += 1
            print(f"FAIL {name}")
            traceback.print_exc()
    print(f"{len(names) - failed}/{len(names)} passed")
    raise SystemExit(1 if failed else 0)
