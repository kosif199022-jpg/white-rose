"""Tests for the film_audio v2 voice / bed / SFX / trim follow-ups.

Run: python3 -m pytest test_film_audio_v2.py
or: python3 test_film_audio_v2.py (via the shared runner below).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_audio import (
    MASTER_LUFS,
    TALKCRAFT_MASTER_LUFS,
    analyse_reference,
    apply_bed_envelope,
    apply_muffled_eq,
    beat_grid,
    bed_envelope,
    check_sfx_cues,
    cuts_json,
    db_to_gain,
    diagnose_muffled,
    euclid_pattern,
    loudnorm_apply_command,
    loudnorm_measure_command,
    muffled_eq_recipe,
    note_freq,
    parse_chord_symbol,
    parse_note_name,
    parse_song_text,
    picture_sound_delay_check,
    picture_sound_delay_plan,
    picture_sound_delay_report,
    picture_sound_delay_text,
    scratch_voice_plan,
    sfx_cue_table,
    sfx_level_for_voice,
    snap_to_frame,
    snap_to_subdivision,
    song_score_check,
    song_score_intensity,
    song_score_plan,
    song_score_render,
    song_score_report,
    song_score_text,
    subdivision_grid,
    voice_normalise_command,
    voice_normalise_params,
    voice_pre_trim,
    sfx_master_plan,
    sfx_recipe_plan,
)


def _sine(freq, n, sr, amp=0.5, phase=0.0):
    t = np.arange(n) / sr
    return amp * np.sin(2 * np.pi * freq * t + phase)


# ------------------------------------------------------- voice normalise
def test_voice_normalise_params():
    params = voice_normalise_params()
    assert params == {"standard": "ITU-R BS.1770-4",
                      "target_lkfs": -16.0,
                      "target_dbtp": -2.0,
                      "mode": "Independent"}


def test_voice_normalise_command():
    cmd = voice_normalise_command("voice.wav", "voice_norm.wav")
    joined = " ".join(cmd)
    assert "loudnorm=I=-16" in joined
    assert "TP=-2.0" in joined
    assert cmd[-1] == "voice_norm.wav"


# ------------------------------------------------------ muffled diagnosis
def test_diagnose_muffled_clean_voice():
    sr = 8000
    n = sr
    y = (_sine(200, n, sr, 0.5) + _sine(1000, n, sr, 0.3)
         + _sine(3500, n, sr, 0.15))
    res = diagnose_muffled(y, sr)
    assert res["muffled"] is False
    # 3 kHz+ band ~12 dB below the total (clean is 10-15 dB).
    assert 10.0 <= res["hf_below_db"] <= 15.0


def test_diagnose_muffled_covered_mic():
    sr = 8000
    n = sr
    y = _sine(150, n, sr, 0.5) + _sine(280, n, sr, 0.4)
    res = diagnose_muffled(y, sr)
    assert res["muffled"] is True
    assert res["hf_below_db"] > 18.0
    assert res["low_share"] > 0.9
    assert any("3 kHz+" in r for r in res["reasons"])


def test_diagnose_muffled_dual_mono():
    sr = 8000
    n = sr
    sig = _sine(440, n, sr, 0.5)
    y = np.column_stack([sig, sig])
    res = diagnose_muffled(y, sr)
    assert res["dual_mono"] is True
    assert res["two_mic_suspect"] is not True


def test_diagnose_muffled_two_mic_sum():
    sr = 8000
    n = sr
    left = _sine(440, n, sr, 0.5)
    right = _sine(440, n, sr, 0.4, phase=0.7)
    y = np.column_stack([left, right])
    res = diagnose_muffled(y, sr)
    assert res["dual_mono"] is False
    assert res["two_mic_suspect"] is True
    assert any("two-mic" in r for r in res["reasons"])


def test_muffled_eq_recipe_values():
    recipe = muffled_eq_recipe()
    assert recipe["highpass_hz"] == 80
    assert recipe["low_cut"] == {"freq_hz": 250, "gain_db": -3, "q": 1.2}
    assert recipe["presence"] == {"freq_hz": 3500, "gain_db": 3, "q": 1.0}
    assert recipe["air_shelf"] == {"freq_hz": 10000, "gain_db": 2}


def _band_ratio(before, after, sr, freq, half_width=0.1):
    def band(y):
        spec = np.abs(np.fft.rfft(y * np.hanning(len(y)))) ** 2
        freqs = np.fft.rfftfreq(len(y), d=1.0 / sr)
        mask = (freqs >= freq * (1 - half_width)) & \
            (freqs <= freq * (1 + half_width))
        return float(np.sum(spec[mask]))
    return band(after) / band(before)


def test_apply_muffled_eq_band_moves():
    sr = 44100
    n = sr
    y = (_sine(250, n, sr, 0.5) + _sine(3500, n, sr, 0.5)
         + _sine(15000, n, sr, 0.5))
    out = apply_muffled_eq(y, sr)
    assert len(out) == n
    assert np.all(np.isfinite(out))
    # 250 Hz cut, 3.5 kHz boost, 10 kHz+ shelf boost.
    assert _band_ratio(y, out, sr, 250) < 1.0
    assert _band_ratio(y, out, sr, 3500) > 1.2
    assert _band_ratio(y, out, sr, 15000) > 1.1


def test_apply_muffled_eq_deterministic():
    sr = 8000
    y = _sine(440, sr, sr)
    assert np.array_equal(apply_muffled_eq(y, sr),
                          apply_muffled_eq(y, sr))


# --------------------------------------------------------- music-bed bed
def test_bed_envelope_levels():
    sr = 100
    env = bed_envelope([(0.0, 2.0), (5.0, 8.0)], [(2.0, 5.0)],
                       duration_s=8.0, sr=sr)
    assert len(env) == 800
    assert abs(env[50] - db_to_gain(-14.0)) < 1e-9   # speech: -14 dB
    assert env[350] == 1.0                          # mid B-roll: full
    assert 0.3 < env[150] < 0.7                     # mid-rise
    assert env[490] < 0.4                           # falling to speech
    assert env[-1] == db_to_gain(-14.0)             # back under speech


def test_apply_bed_envelope():
    bed = np.ones(100)
    env = np.full(100, 0.5)
    out = apply_bed_envelope(bed, env)
    assert np.allclose(out, 0.5)


# -------------------------------------------------------------- SFX cues
def test_sfx_cue_table_clean():
    cues = [{"t": 1.0, "name": "whoosh", "vol": 0.3},
            {"t": 2.0, "name": "thud", "vol": 0.2}]
    res = sfx_cue_table(cues, fps=30)
    assert res["violations"] == []
    assert len(res["cues"]) == 2


def test_sfx_cue_table_too_loud_and_too_dense():
    cues = [{"t": 1.0, "name": "whoosh", "vol": 0.3},
            {"t": 1.01, "name": "thud", "vol": 0.3},
            {"t": 2.0, "name": "ding", "vol": 0.5}]
    violations = check_sfx_cues(cues, fps=30)
    rules = [v["rule"] for v in violations]
    assert rules.count("sfx_too_dense") == 1
    assert rules.count("sfx_too_loud") == 1
    assert sfx_cue_table(cues, fps=30)["cues"][2]["vol"] == 0.5


def test_sfx_level_for_voice():
    assert sfx_level_for_voice(-12.0) == -24.0


# ------------------------------------------------------- pre-trim + EDL
def test_snap_to_frame():
    assert snap_to_frame(1.234, fps=30) == round(1.234 * 30) / 30
    assert snap_to_frame(1.0, fps=30) == 1.0


def test_voice_pre_trim_plan():
    plan = voice_pre_trim(10.0, remove_ranges=[(2.0, 2.5)],
                          long_pauses=[(5.0, 6.0)])
    kept = plan["kept"]
    # Kept times are rounded to 4 decimals; 0.25 s is not on the
    # 30 fps grid, so the head snaps to 8/30 s.
    head = round(snap_to_frame(0.25, 30), 4)
    assert kept[0] == (head, 2.0, 0.0)
    # Long pause 5.0-6.0 s compressed to 0.35 s (frame-snapped).
    assert kept[1][0] == 2.5
    assert abs(kept[1][1] - 5.35) < 1.0 / 30.0
    assert abs(kept[1][2] - (2.0 - head)) < 1e-9
    assert kept[2][0] == 6.0
    assert kept[2][1] == 9.5  # tail 0.5 s trimmed
    assert abs(plan["new_duration"] - 8.07) < 0.02
    assert plan["removed_s"] > 1.0


def test_voice_pre_trim_short_pause_kept():
    plan = voice_pre_trim(5.0, long_pauses=[(2.0, 2.5)])  # 0.5 s < 0.7 s
    head = round(snap_to_frame(0.25, 30), 4)
    assert plan["kept"] == [(head, 4.5, 0.0)]
    assert plan["new_duration"] == round(4.5 - head, 4)


def test_cuts_json_edl():
    plan = voice_pre_trim(10.0, remove_ranges=[(2.0, 2.5)],
                          long_pauses=[(5.0, 6.0)])
    edl = cuts_json(plan)
    assert edl["format"] == "cuts.json"
    assert len(edl["cuts"]) == 3
    assert edl["cuts"][0] == {
        "source_start": round(snap_to_frame(0.25, 30), 4),
        "source_end": 2.0, "new_start": 0.0}
    assert edl["new_duration"] == plan["new_duration"]


# --------------------------------------------------- scratch voice first
def test_scratch_voice_plan():
    plan = scratch_voice_plan(["Hello world",
                               "This is a test of the voice"])
    assert plan["sentences"][0]["words"] == 2
    assert plan["sentences"][0]["duration_s"] == 0.8   # 2 words @ 2.5 w/s
    assert plan["sentences"][1]["start_s"] == 1.1      # 0.8 + 0.3 gap
    assert plan["sentences"][1]["words"] == 7
    assert plan["total_s"] == 3.9
    assert plan["wpm"] == 150.0


# ------------------------------------------------------------ loudnorm
def test_loudnorm_measure_command():
    cmd = loudnorm_measure_command("mix.wav")
    joined = " ".join(cmd)
    assert "loudnorm=I=-14.0:TP=-1.5:LRA=11:print_format=json" in joined
    assert cmd[-2:] == ["null", "-"]


def test_loudnorm_apply_command_master():
    measured = {"input_i": -18.2, "input_tp": -3.1, "input_lra": 9.5,
                "input_thresh": -34.0, "target_offset": 0.4}
    cmd = loudnorm_apply_command("mix.wav", "master.wav", measured)
    joined = " ".join(cmd)
    assert "linear=true" in joined
    assert "I=-14" in joined
    assert "-ar" in cmd and "48000" in cmd
    assert "-c:a" in cmd and "aac" in cmd
    assert "measured_I=-18.2" in joined
    assert cmd[-1] == "master.wav"


def test_loudnorm_apply_command_talkcraft_variant():
    measured = {"input_i": -18.2, "input_tp": -3.1, "input_lra": 9.5,
                "input_thresh": -34.0, "target_offset": 0.4}
    assert MASTER_LUFS == -14.0
    assert TALKCRAFT_MASTER_LUFS == -15.0
    cmd = loudnorm_apply_command("mix.wav", "master.wav", measured,
                                 target_lufs=TALKCRAFT_MASTER_LUFS)
    assert "I=-15" in " ".join(cmd)


def test_loudnorm_apply_command_missing_measured():
    try:
        loudnorm_apply_command("mix.wav", "master.wav", {"input_i": -18.0})
    except ValueError as exc:
        assert "measured" in str(exc)
        return
    raise AssertionError("missing measured values accepted")


# ------------------------------------------------- subdivision grid
def test_subdivision_grid_sixteenths():
    # 120 BPM: beat = 0.5 s, 16th = 0.125 s.
    grid = subdivision_grid(120.0, 1.0, per_beat=4)
    assert grid == [0.0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875]
    assert subdivision_grid(120.0, 1.0, per_beat=2) == [0.0, 0.25, 0.5, 0.75]
    assert subdivision_grid(120.0, 1.0, offset=0.1, per_beat=4)[0] == 0.1


def test_snap_to_subdivision():
    assert snap_to_subdivision(0.30, 120.0, per_beat=4) == 0.25
    assert snap_to_subdivision(0.32, 120.0, per_beat=4) == 0.375
    assert snap_to_subdivision(-1.0, 120.0, per_beat=4) == 0.0
    assert snap_to_subdivision(0.5, 120.0, per_beat=4) == 0.5


def test_subdivision_bad_inputs_raise():
    for fn in (lambda: subdivision_grid(0, 1.0),
               lambda: subdivision_grid(120.0, 1.0, per_beat=0),
               lambda: snap_to_subdivision(0.1, -120.0)):
        try:
            fn()
        except ValueError:
            continue
        raise AssertionError("bad input accepted")



def test_sfx_recipe_plan_variants_deterministic():
    plan = sfx_recipe_plan("whoosh", variants=3, seed=10)
    assert plan["category"] == "motion" and plan["source"] == "procedural"
    assert [v["seed"] for v in plan["variants"]] == [10, 11, 12]
    assert "peak<=1.0" in plan["checks"]
    assert sfx_recipe_plan("step")["category"] == "impact"


def test_sfx_recipe_plan_rejects_unknown():
    for fn in (lambda: sfx_recipe_plan("explosion"),
               lambda: sfx_recipe_plan("pop", variants=0)):
        try:
            fn()
        except ValueError:
            continue
        raise AssertionError("bad recipe plan accepted")


def test_sfx_master_plan_ducks_and_flags_masking():
    plan = sfx_master_plan(
        [{"name": "pop", "at_s": 1.01, "level_db": 3.0},
         {"name": "ding", "at_s": 3.0, "level_db": -12.0}],
        voice_windows=[(0.5, 2.0)], fps=30)
    pop, ding = plan["events"]
    assert pop["frame"] == 30 and pop["ducked"] and pop["masking_risk"]
    assert pop["level_db"] == -9.0
    assert not ding["ducked"] and not ding["masking_risk"]
    assert plan["master_gain_db"] is None and plan["linear_only"]


def test_sfx_master_plan_single_linear_gain_capped_by_peak():
    plan = sfx_master_plan([], measured_lufs=-20.0,
                           measured_true_peak_db=-2.0)
    # Loudness wants +6 dB; the -1 dBTP ceiling allows only +1.
    assert plan["master_gain_db"] == 1.0
    plan2 = sfx_master_plan([], measured_lufs=-16.0,
                            measured_true_peak_db=-6.0)
    assert plan2["master_gain_db"] == 2.0


def test_analyse_reference_real_wav():
    # Audit 2026-12-08 (run 6/6): analyse_reference was public API
    # (__all__) with no caller and no test. The engine's own test wav
    # analyses on the pure path: a real tempo, real beats.
    here = os.path.dirname(os.path.abspath(__file__))
    result = analyse_reference(os.path.join(here,
                                            "audio_descriptors_test.wav"))
    assert result["backend"] in ("pure", "librosa")
    assert isinstance(result["bpm"], float) and result["bpm"] > 0
    beats = result["beats"]
    assert beats and all(beats[i] < beats[i + 1]
                         for i in range(len(beats) - 1))
    assert all(isinstance(b, float) for b in beats)


def test_analyse_reference_missing_file_falls_back():
    result = analyse_reference("no-such-reference.wav")
    assert result == {"bpm": 100.0,
                      "beats": beat_grid(100.0, 10.0),
                      "backend": "fallback"}


# --- song-as-code (v3, walzer model) -------------------------------------
_SONG_DEMO = """bpm 100
bars 2
note "c3 e3 g3 b3" fast 2 layer melody
sound "bd*4 sn" layer drums
chord "<Cm7 Abmaj7>" layer pad intensity 0.6 duck
"""


def test_parse_note_name_values():
    assert parse_note_name("c4") == 60
    assert parse_note_name("a4") == 69
    assert parse_note_name("c#4") == 61
    assert parse_note_name("bb3") == 58
    assert parse_note_name("C5") == 72
    assert abs(note_freq(69) - 440.0) < 1e-9
    assert abs(note_freq(60) - 261.6256) < 1e-3


def test_parse_note_name_rejects_bad():
    for bad in ("h4", "c", "c9x", "r4"):
        try:
            parse_note_name(bad)
        except ValueError:
            continue
        raise AssertionError(f"bad note accepted: {bad!r}")


def test_euclid_pattern_known():
    assert euclid_pattern(3, 8) == [1, 0, 0, 1, 0, 0, 1, 0]
    assert euclid_pattern(2, 5) == [1, 0, 1, 0, 0]
    assert euclid_pattern(0, 4) == [0, 0, 0, 0]
    assert euclid_pattern(4, 4) == [1, 1, 1, 1]
    try:
        euclid_pattern(5, 4)
    except ValueError:
        return
    raise AssertionError("euclid hits > steps accepted")


def test_parse_chord_symbol_values():
    assert parse_chord_symbol("C") == [60, 64, 67]
    assert parse_chord_symbol("Cm7") == [60, 63, 67, 70]
    assert parse_chord_symbol("Abmaj7") == [68, 72, 75, 79]
    assert parse_chord_symbol("G7") == [67, 71, 74, 77]
    try:
        parse_chord_symbol("Cxyz")
    except ValueError:
        return
    raise AssertionError("unknown chord quality accepted")


def test_parse_song_text_demo():
    src = parse_song_text(_SONG_DEMO)
    assert src["bpm"] == 100.0 and src["bars"] == 2
    assert len(src["tracks"]) == 3
    note, sound, chord = src["tracks"]
    assert note["kind"] == "note" and note["fast"] == 2
    assert note["layer"] == "melody" and note["line"] == 3
    assert sound["kind"] == "sound" and sound["layer"] == "drums"
    assert chord["kind"] == "chord" and chord["intensity"] == 0.6
    assert chord["duck"] is True


def test_parse_song_text_bad_line_raises():
    for bad in ("note c4 d4\n",  # pattern must be quoted
                "note \"c4\" wobble 3\n",
                "flute \"c4\"\n"):
        try:
            parse_song_text(bad)
        except ValueError as exc:
            assert "line" in str(exc)
            continue
        raise AssertionError(f"bad song text accepted: {bad!r}")


def test_song_score_plan_timing_and_notes():
    score = song_score_plan("bpm 120\nbars 1\nnote \"c4 d4\"\n", seed=1)
    assert score["loop_seconds"] == 2.0
    assert score["schema"] == "living-pen-song-score/1"
    events = score["tracks"][0]["events"]
    assert len(events) == 16  # 2-note pattern tiles the 16-step loop
    assert events[0] == {"t": 0.0, "dur": 0.125, "note": "c4",
                         "midi": 60, "freq": 261.6256, "velocity": 1.0,
                         "gain": 1.0}
    assert events[1]["note"] == "d4" and events[1]["t"] == 0.125
    assert events[-1]["t"] == 1.875
    assert all(e["gain"] == 1.0 for e in events)


def test_song_score_plan_chord_alternation():
    score = song_score_plan("bpm 120\nbars 2\n"
                            "chord \"<Cm7 Abmaj7>\"\n", seed=1)
    events = score["tracks"][0]["events"]
    assert len(events) == 8  # 2 chords x 4 tones
    assert [e["midi"] for e in events[:4]] == [60, 63, 67, 70]
    assert [e["midi"] for e in events[4:]] == [68, 72, 75, 79]
    assert events[4]["t"] == 2.0  # second bar starts at 2.0 s
    assert events[0]["dur"] == 2.0  # one bar long


def test_song_score_plan_sound_euclid_and_repeat():
    score = song_score_plan("bpm 100\nbars 1\nsound \"x(3,8)\"\n",
                            seed=1)
    events = score["tracks"][0]["events"]
    assert len(events) == 6  # 3 hits per 8 steps, tiled twice
    assert [e["t"] for e in events] == [0.0, 0.45, 0.9, 1.2, 1.65, 2.1]
    assert all(e["sound"] == "bd" for e in events)
    score2 = song_score_plan("bpm 100\nbars 1\nsound \"bd*4 sn\"\n",
                             seed=1)
    ev2 = score2["tracks"][0]["events"]
    assert [e["sound"] for e in ev2[:5]] == ["bd", "bd", "bd", "bd", "sn"]
    assert ev2[4]["t"] == 0.6


def test_song_score_plan_rejects_bad():
    for bad in ("bpm 20\nnote \"c4\"\n",          # bpm too low
                "bars 9\nnote \"c4\"\n",          # too many bars
                "note \"c4\" intensity 1.5\n",     # intensity out of range
                "note \"h4\"\n",                  # bad note
                "sound \"boom\"\n",               # unknown sound
                "note \"c4\" fast 9\n"):          # fast out of range
        try:
            song_score_plan(bad, seed=1)
        except ValueError:
            continue
        raise AssertionError(f"bad song accepted: {bad!r}")


def test_song_score_check_and_report():
    score = song_score_plan(_SONG_DEMO, seed=3)
    assert song_score_check(score) == []
    report = song_score_report(score)
    assert report["passed"] is True
    assert report["events"] == 64 + 32 + 8
    assert report["layers"] == ["melody", "drums", "pad"]
    assert report["loop_seconds"] == 4.8
    bad = {"bpm": 100.0, "bars": 1, "loop_seconds": 2.4, "tracks": [
        {"kind": "note", "layer": "empty", "intensity": 1.0,
         "events": []},
        {"kind": "note", "layer": "high", "intensity": 1.0, "events": [
            {"t": 0.0, "dur": 0.1, "note": "c9", "midi": 120,
             "freq": 8372.0, "velocity": 1.0, "gain": 1.0}]},
    ]}
    findings = song_score_check(bad)
    assert any(f["level"] == "error" and "no events" in f["message"]
               for f in findings)
    assert any(f["level"] == "error" and "outside 21..108" in f["message"]
               for f in findings)
    assert song_score_report(bad)["passed"] is False


def test_song_score_intensity_curve():
    score = song_score_plan(_SONG_DEMO, seed=3)
    curved = song_score_intensity(score, [
        {"t": 0.0, "layers": {"melody": 0.0, "drums": 0.0, "pad": 1.0}},
        {"t": 2.4, "layers": {"melody": 1.0, "drums": 1.0, "pad": 0.8}},
    ])
    # The input score is untouched.
    assert score["tracks"][0]["events"][0]["gain"] == 1.0
    melody = curved["tracks"][0]["events"]
    drums = curved["tracks"][1]["events"]
    pad = curved["tracks"][2]["events"]
    assert melody[0]["gain"] == 0.0      # silent in the intro
    assert drums[0]["gain"] == 0.0
    assert pad[0]["gain"] == 0.6         # pad intensity 0.6 x curve 1.0
    late = [e for e in melody if e["t"] >= 2.4][0]
    assert late["gain"] == 1.0           # full after the breakpoint
    mid = [e for e in melody if abs(e["t"] - 1.2) < 1e-9][0]
    assert abs(mid["gain"] - 0.5) < 1e-6  # halfway up the ramp
    try:
        song_score_intensity(score, [{"t": 0.0, "layers": {"pad": 2.0}}])
    except ValueError:
        return
    raise AssertionError("intensity curve > 1 accepted")


def test_song_score_render_deterministic_and_sized():
    score = song_score_plan(_SONG_DEMO, seed=3)
    sr = 8000
    a = song_score_render(score, sr=sr, seed=3)
    b = song_score_render(score, sr=sr, seed=3)
    assert len(a) == int(4.8 * sr)
    assert np.array_equal(a, b)  # same seed, same samples
    assert np.max(np.abs(a)) <= 1.0 + 1e-9
    assert np.max(np.abs(a)) > 0.05  # actually sounds
    # Seamless loop: the tail is folded into the head, so the last
    # sample flows into the first with no jump at the wrap.
    assert abs(a[-1] - a[0]) < 0.05 * np.max(np.abs(a))
    c = song_score_render(score, sr=sr, seed=4)
    assert not np.array_equal(a, c)  # a different seed differs


def test_song_score_render_duck_quieter():
    # One quiet drum track (bd at 0.2) + one single-note track at
    # 0.5: the plain mix peaks below 1.0, so no normalisation can
    # hide the duck. Drums hit every 0.15 s, so the -6 dB duck dips
    # the melody almost continuously in the first half-second.
    plain = song_score_plan("bpm 100\nbars 1\n"
                            "sound \"bd*4 sn\" intensity 0.2\n"
                            "note \"c4\" layer melody intensity 0.5\n",
                            seed=1)
    ducked = song_score_plan("bpm 100\nbars 1\n"
                             "sound \"bd*4 sn\" intensity 0.2\n"
                             "note \"c4\" layer melody intensity 0.5 duck\n",
                             seed=1)
    sr = 8000
    y_plain = song_score_render(plain, sr=sr, seed=1)
    y_duck = song_score_render(ducked, sr=sr, seed=1)
    assert np.max(np.abs(y_plain)) <= 1.0  # no normalisation happened

    def rms(y, t0, t1):
        seg = y[int(t0 * sr):int(t1 * sr)]
        return float(np.sqrt(np.mean(seg ** 2)))

    assert rms(y_duck, 0.0, 0.5) < 0.8 * rms(y_plain, 0.0, 0.5)


def test_song_score_text_mentions_layers():
    score = song_score_plan(_SONG_DEMO, seed=3)
    text = song_score_text(score)
    assert "100.0 BPM" in text and "4.8 s" in text
    assert "melody" in text and "drums" in text and "pad" in text
    assert "duck" in text  # the pad's effect is listed


# ------------------------------------------- picture-derived sound (v4)
def _picture_sound_events():
    return [
        {"name": "cannon", "distance_m": 343.0, "picture_time_s": 2.0,
         "lateral_m": 0.0, "level_db": 0.0},
        {"name": "gallop", "distance_m": 68.6, "picture_time_s": 1.0,
         "lateral_m": 34.3, "level_db": -6.0},
    ]


def _picture_sound_cues(plan):
    return [{"name": event["name"],
             "heard_time_s": event["heard_time_s"],
             "pan": event["pan"],
             "level_db": event["heard_level_db"]}
            for event in plan["events"]]


def test_picture_sound_delay_math():
    plan = picture_sound_delay_plan(_picture_sound_events())
    assert plan["ok"] is True
    cannon, gallop = plan["events"]
    assert cannon["delay_s"] == 1.0 and cannon["heard_time_s"] == 3.0
    assert cannon["pan"] == 0.0
    assert abs(cannon["heard_level_db"] - -50.705882) < 1e-6
    assert gallop["delay_s"] == 0.2 and gallop["heard_time_s"] == 1.2
    assert gallop["pan"] == 0.5
    assert abs(gallop["heard_level_db"] - -42.726482) < 1e-6
    assert plan["speed_of_sound_m_s"] == 343.0


def test_picture_sound_plan_rejects_bad():
    assert picture_sound_delay_plan([])["ok"] is False
    assert picture_sound_delay_plan(
        [{"name": "x", "distance_m": -1, "picture_time_s": 0}])[
            "ok"] is False
    assert picture_sound_delay_plan(
        [{"name": "x", "distance_m": 10, "picture_time_s": 0,
          "lateral_m": 11}])["ok"] is False
    assert picture_sound_delay_plan(
        [{"name": "x", "distance_m": 10, "picture_time_s": 0},
         {"name": "x", "distance_m": 10, "picture_time_s": 1}])[
            "ok"] is False
    try:
        picture_sound_delay_check(
            picture_sound_delay_plan(
                [{"name": "x", "distance_m": -1,
                  "picture_time_s": 0}]))
    except ValueError:
        pass
    else:
        raise AssertionError("not-ok plan accepted by the check")


def test_picture_sound_check_good_and_bad():
    plan = picture_sound_delay_plan(_picture_sound_events())
    good = picture_sound_delay_check(plan, _picture_sound_cues(plan))
    assert good["ok"] is True and good["errors"] == 0 \
        and good["warnings"] == 0
    assert good["max_delay_s"] == 1.0 \
        and good["max_heard_time_s"] == 3.0
    bad = picture_sound_delay_check(plan, [
        {"name": "cannon", "heard_time_s": 2.5, "pan": 0.0,
         "level_db": -50.7},
        {"name": "thunder", "heard_time_s": 0.5}])
    assert bad["errors"] == 3
    assert {f["code"] for f in bad["findings"]} == \
        {"picture-sound-heard-time", "picture-sound-missing-cue",
         "picture-sound-unknown-cue"}


def test_picture_sound_check_pan_level_and_warnings():
    plan = picture_sound_delay_plan(_picture_sound_events())
    cues = _picture_sound_cues(plan)
    cues[1]["pan"] = -0.5
    result = picture_sound_delay_check(plan, cues)
    assert {f["code"] for f in result["findings"]} == \
        {"picture-sound-pan"}
    cues[1]["pan"] = 0.5
    cues[1]["level_db"] = -30.0
    result = picture_sound_delay_check(plan, cues)
    assert {f["code"] for f in result["findings"]} == \
        {"picture-sound-level"}
    far = picture_sound_delay_plan(
        [{"name": "far", "distance_m": 1200.0, "picture_time_s": 0.0}])
    result = picture_sound_delay_check(far)
    assert result["warnings"] == 2
    assert {f["code"] for f in result["findings"]} == \
        {"picture-sound-late-arrival", "picture-sound-inaudible"}


def test_picture_sound_report_and_text():
    plan = picture_sound_delay_plan(_picture_sound_events())
    cues = _picture_sound_cues(plan)
    report = picture_sound_delay_report(plan, cues)
    assert report["passes"] is True and report["events"] == 2
    text = picture_sound_delay_text(plan, cues)
    assert "343 m/s" in text and "cannon" in text and "gallop" in text
    assert "3.00 s" in text and "No findings" in text
    bad_text = picture_sound_delay_text(
        plan, [{"name": "cannon", "heard_time_s": 2.5}])
    assert "fails:" in bad_text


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
