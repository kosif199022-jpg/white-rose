"""Living Pen — film_audio: procedural sound design for local films.

No recordings, no paid libraries, no network: every sound is
synthesised from NumPy, on the beat grid.

- ``beat_grid`` — beat times for a BPM over a duration (the pure
  path; ``beat_sync.track_beats`` can replace it when a real wav is
  analysed — see ``analyse_reference``).
- ``music_bed`` — a gentle arpeggio bed: sine + triangle partials,
  one note per beat, a soft attack and a decay that never overlaps
  the next beat harshly. Deterministic for a given (bpm, root, seed).
- ``whoosh`` — filtered-noise sweep (a pass-by), ``impact`` — a low
  sine thump plus a noise burst (a landing / title hit).
- ``mix_plan`` / ``mix_tracks`` — voice / music / SFX levels in dB,
  summed and normalised without clipping.
- ``write_wav`` / ``ffmpeg_mux_command`` — write the mix to wav and
  build the ffmpeg command that muxes it over a silent video.

v2 (measurement / verification follow-ups from the studied film skills):
- voice normalise -16 LKFS / -2 dBTP (ITU-R BS.1770-4, Independent),
  muffled-voice diagnosis (L-R phase + 3 kHz+ spectrum) + EQ recipe,
  music-bed envelope (full on B-roll, -14 dB under speech), SFX cue
  tables (film volume <= 0.35, ~12 dB under voice, <= 1 cue/frame),
  voice pre-trim + EDL cuts.json, scratch-voice-first timing, and
  two-pass loudnorm with the -14 LUFS master (the -15 LUFS talkcraft
  variant is a named constant, not the default).

v3 (song-as-code, walzer model, MIT — model + numbers only):
- a few-line song (mini-notation: note / sound / chord tracks,
  ``*n`` repeats, ``x(k,n)`` Euclid rhythms, ``<...>`` chord
  alternation, ``.fast`` / ``.lpf`` / ``.room`` / ``.duck`` effects)
  compiles to a portable JSON score — one loop of notes, sounds and
  effects, no code left — that an agent can read and check; mistakes
  fail fast with a plain message + line number.
- intensity layers (0-1) fade tracks in/out over the scene, so the
  music follows the picture; the render is deterministic (seeded)
  and folds its tail back into the head so the loop repeats
  seamlessly, carrying the reverb tail across the wrap.

v4 (picture-derived sound, Austerlitz model — record only, ideas +
numbers, no code copied):
- every seen event is heard late by distance / 343 m/s, panned by
  its lateral offset and levelled by the inverse square, so the mix
  is checked against the picture instead of the editor's guess.

All audio is float64 mono in [-1, 1] at the given sample rate until
it is written out.
"""

from __future__ import annotations

import copy
import math
import re

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

__all__ = [
    "beat_grid",
    "subdivision_grid",
    "snap_to_subdivision",
    "analyse_reference",
    "music_bed",
    "whoosh",
    "impact",
    "mix_plan",
    "mix_tracks",
    "write_wav",
    "ffmpeg_mux_command",
    "db_to_gain",
    # v2: voice / bed / SFX / trim / loudnorm follow-ups.
    "voice_normalise_params",
    "voice_normalise_command",
    "diagnose_muffled",
    "muffled_eq_recipe",
    "apply_muffled_eq",
    "bed_envelope",
    "apply_bed_envelope",
    "sfx_cue_table",
    "check_sfx_cues",
    "sfx_level_for_voice",
    "snap_to_frame",
    "voice_pre_trim",
    "cuts_json",
    "scratch_voice_plan",
    "loudnorm_measure_command",
    "loudnorm_apply_command",
    "VOICE_LKFS",
    "VOICE_DBTP",
    "MASTER_LUFS",
    "TALKCRAFT_MASTER_LUFS",
    "MASTER_TP_DB",
    "MASTER_LRA",
    "MUFFLED_HF_BELOW_DB",
    "MUFFLED_EQ_RECIPE",
    "BED_FULL_LUFS",
    "BED_UNDER_SPEECH_DB",
    "BED_RISE_S",
    "BED_RISE_LEAD_S",
    "BED_FALL_S",
    "SFX_FILM_VOLUME_MAX",
    "SFX_UNDER_VOICE_DB",
    "SFX_MAX_CUES_PER_FRAME",
    "SFX_GENRES",
    "LONG_PAUSE_COMPRESS_S",
    "LONG_PAUSE_KEEP_S",
    "TRIM_HEAD_S",
    "TRIM_TAIL_S",
    "SFX_RECIPES",
    "sfx_recipe_plan",
    "sfx_master_plan",
    # v3: song-as-code (walzer model).
    "parse_note_name",
    "note_freq",
    "euclid_pattern",
    "parse_chord_symbol",
    "parse_song_text",
    "song_score_plan",
    "song_score_check",
    "song_score_report",
    "song_score_text",
    "song_score_intensity",
    "song_score_render",
    "SCORE_STEPS_PER_BEAT",
    "SCORE_MAX_BARS",
    "SCORE_SOUNDS",
    "SCORE_SOUND_VELOCITY",
    "SCORE_CHORD_QUALITIES",
    # v4: picture-derived sound (Austerlitz model).
    "picture_sound_delay_plan",
    "picture_sound_delay_check",
    "picture_sound_delay_report",
    "picture_sound_delay_text",
    "SOUND_SPEED_M_S",
    "PICTURE_SOUND_REF_DISTANCE_M",
    "PICTURE_SOUND_LATE_WARN_S",
    "PICTURE_SOUND_INAUDIBLE_DB",
    "PICTURE_SOUND_PAN_TOL",
    "PICTURE_SOUND_LEVEL_TOL_DB",
]

# --- v2 numbers -----------------------------------------------------------
# Voice normalise (Resolve "Normalize Audio Level", last build step):
# mode ITU-R BS.1770-4, target -2.0 dBTP, target loudness -16 LKFS,
# set level Independent.
VOICE_LKFS = -16.0
VOICE_DBTP = -2.0
# Delivery master: two-pass loudnorm, -14 LUFS / TP -1.5 / LRA 11.
MASTER_LUFS = -14.0
MASTER_TP_DB = -1.5
MASTER_LRA = 11
# Talkcraft's delivery-master variant for narration films: -15 LUFS.
# Recorded as a named constant, NOT the default.
TALKCRAFT_MASTER_LUFS = -15.0
# Muffled-voice diagnosis: a clean voice has its 3 kHz+ band roughly
# 10-15 dB below the total; the measured muffled case was ~22 dB below.
MUFFLED_HF_FLOOR_HZ = 3000.0
MUFFLED_HF_BELOW_DB = 18.0
MUFFLED_LOW_HZ = 300.0
# EQ recipe for a muffled voice (by hand; EQ is not scriptable in
# Resolve): high-pass 80 Hz; -3 dB at 250 Hz Q 1.2; +3 dB at 3.5 kHz
# Q 1; +2 dB high shelf at 10 kHz.
MUFFLED_EQ_RECIPE = {
    "highpass_hz": 80,
    "low_cut": {"freq_hz": 250, "gain_db": -3, "q": 1.2},
    "presence": {"freq_hz": 3500, "gain_db": 3, "q": 1.0},
    "air_shelf": {"freq_hz": 10000, "gain_db": 2},
}
# Music-bed envelope: full on B-roll (-16 LUFS), -14 dB under speech;
# rise 1.2 s starting ~0.9 s before the B-roll; fall 1.0 s ending as
# the next sentence starts.
BED_FULL_LUFS = -16.0
BED_UNDER_SPEECH_DB = -14.0
BED_RISE_S = 1.2
BED_RISE_LEAD_S = 0.9
BED_FALL_S = 1.0
# SFX discipline: film volume <= 0.35, ~12 dB under voice, at most
# one cue per frame.
SFX_FILM_VOLUME_MAX = 0.35
SFX_UNDER_VOICE_DB = -12.0
SFX_MAX_CUES_PER_FRAME = 1
SFX_GENRES = ("whoosh", "impact", "riser", "sparkle", "transition")
# Voice pre-trim: pauses >= 0.7 s compressed to 0.35 s; head 0.25 s,
# tail 0.5 s trimmed.
LONG_PAUSE_COMPRESS_S = 0.7
LONG_PAUSE_KEEP_S = 0.35
TRIM_HEAD_S = 0.25
TRIM_TAIL_S = 0.5

# A gentle pentatonic ladder above the root (semitone offsets).
_ARPEGGIO_STEPS = (0, 3, 5, 7, 10, 12, 10, 7)


def db_to_gain(db):
    """Decibels to a linear gain."""
    return 10.0 ** (float(db) / 20.0)


def beat_grid(bpm, duration, offset=0.0):
    """Beat times (seconds) for *bpm* over *duration*, first at *offset*.

    Deterministic: beats land exactly on ``offset + k * 60 / bpm``.
    """
    if float(bpm) <= 0 or float(duration) <= 0:
        raise ValueError("bpm and duration must be positive")
    period = 60.0 / float(bpm)
    times = []
    t = float(offset)
    while t < float(duration):
        times.append(round(t, 6))
        t += period
    return times


def subdivision_grid(bpm, duration, offset=0.0, per_beat=4):
    """Sub-beat grid times: major moves on beats, secondary on subdivisions.

    Audio-first model (studied 2026-12-05, jack-reson8/pro-motion,
    MIT — model only, implemented from scratch): every major move
    lands on a mapped music event; secondary moves land on 8ths /
    16ths, i.e. ``offset + k * 60 / bpm / per_beat``. ``per_beat=2``
    gives 8ths, ``per_beat=4`` gives 16ths. Deterministic.
    """
    if int(per_beat) < 1:
        raise ValueError("per_beat must be >= 1")
    if float(bpm) <= 0 or float(duration) <= 0:
        raise ValueError("bpm and duration must be positive")
    step = 60.0 / float(bpm) / int(per_beat)
    times = []
    t = float(offset)
    while t < float(duration):
        times.append(round(t, 6))
        t += step
    return times


def snap_to_subdivision(t, bpm, offset=0.0, per_beat=4):
    """Snap time *t* to the nearest subdivision-grid point (>= offset)."""
    if int(per_beat) < 1 or float(bpm) <= 0:
        raise ValueError("bpm must be positive and per_beat >= 1")
    step = 60.0 / float(bpm) / int(per_beat)
    k = max(0, round((float(t) - float(offset)) / step))
    return round(float(offset) + k * step, 6)


def analyse_reference(wav_path):
    """Analyse a reference wav with ``beat_sync`` (pure path first).

    Returns ``{"bpm": ..., "beats": [...], "backend": ...}``. Used
    when the music bed should follow a real recording's tempo instead
    of a chosen BPM. Falls back to a 100 BPM grid if the file cannot
    be analysed.
    """
    from beat_sync import analyze_wav

    try:
        result = analyze_wav(wav_path)
        return {"bpm": float(result.get("tempo_bpm", 100.0)),
                "beats": [float(b) for b in result.get("beats", [])],
                "backend": result.get("backend", "pure")}
    except Exception:  # noqa: BLE001 - analysis is best-effort
        return {"bpm": 100.0, "beats": beat_grid(100.0, 10.0),
                "backend": "fallback"}


def _note_freq(root_hz, semitones):
    return float(root_hz) * (2.0 ** (float(semitones) / 12.0))


def _pluck(freq, n, sr, decay=3.0):
    """One soft plucked note: sine + a quiet triangle-ish 2nd partial."""
    t = np.arange(n, dtype=np.float64) / sr
    env = np.exp(-decay * t / (n / sr)) * np.minimum(1.0, t * 200.0)
    sine = np.sin(2 * np.pi * freq * t)
    tri = 2.0 * np.abs(2.0 * (freq * t % 1.0) - 1.0) - 1.0
    return (sine + 0.25 * tri) * env


def music_bed(bpm=100.0, duration=6.0, sr=44100, root_hz=220.0,
              seed=7, level=0.5):
    """A procedural music bed: an arpeggio on the beat grid.

    One note per beat, cycling the pentatonic ladder; every fourth
    beat the root returns an octave lower as a soft bass. Returns a
    float64 mono array in [-1, 1]. Deterministic for fixed arguments.
    """
    sr = int(sr)
    n = int(float(duration) * sr)
    y = np.zeros(n, dtype=np.float64)
    beats = beat_grid(bpm, duration)
    period = 60.0 / float(bpm)
    note_len = int(period * sr)
    rng = np.random.default_rng(int(seed))
    # A fixed, gentle variation of the ladder order (seeded, repeatable).
    order = list(_ARPEGGIO_STEPS)
    rng.shuffle(order)
    for i, bt in enumerate(beats):
        start = int(bt * sr)
        if start >= n:
            break
        step = order[i % len(order)]
        note = _pluck(_note_freq(root_hz, step),
                      min(note_len, n - start), sr)
        y[start:start + len(note)] += note * 0.55
        if i % 4 == 0:
            bass = _pluck(_note_freq(root_hz, -12),
                          min(note_len * 2, n - start), sr, decay=1.5)
            y[start:start + len(bass)] += bass * 0.45
    peak = np.max(np.abs(y)) if n else 0.0
    if peak > 0:
        y = y / peak * float(level)
    return y


def whoosh(duration=0.6, sr=44100, seed=11, level=0.6):
    """A soft whoosh: band-limited noise sweeping up then down."""
    sr = int(sr)
    n = max(1, int(float(duration) * sr))
    rng = np.random.default_rng(int(seed))
    noise = rng.standard_normal(n)
    # Simple one-pole low-pass whose cutoff rises then falls.
    t = np.arange(n) / sr
    cutoff = 400.0 + 2400.0 * np.sin(np.pi * t / float(duration))
    alpha = np.clip(cutoff / sr, 0.001, 0.5)
    out = np.zeros(n, dtype=np.float64)
    prev = 0.0
    for i in range(n):
        prev += alpha[i] * (noise[i] - prev)
        out[i] = prev
    env = np.sin(np.pi * t / float(duration)) ** 1.5
    out *= env
    peak = np.max(np.abs(out))
    if peak > 0:
        out = out / peak * float(level)
    return out


def impact(duration=0.5, sr=44100, freq=70.0, level=0.8):
    """A soft impact: a low sine thump plus a short noise burst."""
    sr = int(sr)
    n = max(1, int(float(duration) * sr))
    t = np.arange(n, dtype=np.float64) / sr
    thump = np.sin(2 * np.pi * float(freq) * t) * np.exp(-9.0 * t)
    rng = np.random.default_rng(3)
    burst = rng.standard_normal(n) * np.exp(-28.0 * t)
    y = thump + 0.3 * burst
    peak = np.max(np.abs(y))
    if peak > 0:
        y = y / peak * float(level)
    return y


def mix_plan(voice_db=-12.0, music_db=-18.0, sfx_db=-15.0):
    """Mix levels: voice sits above music, SFX between them.

    Returns ``{"voice": gain, "music": gain, "sfx": gain}`` in linear
    gains, plus the dB values for the report.
    """
    return {
        "voice_db": float(voice_db),
        "music_db": float(music_db),
        "sfx_db": float(sfx_db),
        "voice": db_to_gain(voice_db),
        "music": db_to_gain(music_db),
        "sfx": db_to_gain(sfx_db),
    }


def mix_tracks(tracks, plan=None, sr=44100, normalise_to=0.89):
    """Sum named tracks (``{"music": y, "sfx": y, ...}``) at plan gains.

    Tracks are placed at their own start offsets of 0 unless given as
    ``(array, start_seconds)`` tuples. The mix is normalised to
    *normalise_to* peak so it never clips. Returns float64 mono.
    """
    plan = plan or mix_plan()
    length = 0
    prepared = []
    for name, value in tracks.items():
        if isinstance(value, tuple):
            y, start = value
        else:
            y, start = value, 0.0
        y = np.asarray(y, dtype=np.float64)
        gain = plan.get(name, 1.0)
        start_n = int(float(start) * int(sr))
        prepared.append((y * float(gain), start_n))
        length = max(length, start_n + len(y))
    mix = np.zeros(max(length, 1), dtype=np.float64)
    for y, start_n in prepared:
        mix[start_n:start_n + len(y)] += y
    peak = np.max(np.abs(mix)) if len(mix) else 0.0
    if peak > float(normalise_to) > 0:
        mix = mix / peak * float(normalise_to)
    return np.clip(mix, -1.0, 1.0)


# ------------------------------------------------------------------ v2
# Voice / bed / SFX / trim / loudnorm follow-ups. Own implementation
# from the published numbers/rules; no code copied from the studied repos.

def voice_normalise_params():
    """Voice normalise, always as the last build step.

    Mode ITU-R BS.1770-4, target level -2.0 dBTP, target loudness
    -16 LKFS, set level Independent.
    """
    return {"standard": "ITU-R BS.1770-4",
            "target_lkfs": VOICE_LKFS,
            "target_dbtp": VOICE_DBTP,
            "mode": "Independent"}


def voice_normalise_command(input_path, output_path):
    """ffmpeg command that normalises a voice track to -16 LKFS / -2 dBTP."""
    return ["ffmpeg", "-y", "-i", str(input_path), "-af",
            f"loudnorm=I={VOICE_LKFS}:TP={VOICE_DBTP}:LRA={MASTER_LRA}",
            "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
            str(output_path)]


def _band_energy(freqs, power, lo, hi):
    mask = (freqs >= lo) & (freqs < hi)
    return float(np.sum(power[mask])) if np.any(mask) else 0.0


def diagnose_muffled(y, sr):
    """Diagnose a "muffled / underwater" voice before touching anything.

    ``y`` is mono (1D) or stereo (``(n, 2)``) float audio.
    (1) Phase check: are L and R identical (true dual mono)? Compute
    L-R — if two different mics are summed (camera mic + lav), comb
    filtering causes exactly this sound: use one channel only.
    (2) Spectrum: band levels of a talking section — below 300 Hz,
    around 1 kHz, above 3 kHz, above 6 kHz. A clean voice has its
    3 kHz+ band roughly 10-15 dB below the total; the measured
    muffled case was ~22 dB below with most energy under 300 Hz.

    Returns ``{dual_mono, two_mic_suspect, lr_correlation,
    hf_below_db, low_share, muffled, reasons}``.
    """
    y = np.asarray(y, dtype=np.float64)
    mono = y.mean(axis=1) if y.ndim > 1 else y
    reasons = []
    dual_mono = None
    two_mic_suspect = None
    lr_corr = None
    if y.ndim > 1 and y.shape[1] >= 2:
        left, right = y[:, 0], y[:, 1]
        lr = left - right
        lr_rms = float(np.sqrt(np.mean(lr ** 2)))
        l_rms = float(np.sqrt(np.mean(left ** 2)))
        dual_mono = lr_rms < 0.02 * max(l_rms, 1e-12)
        if dual_mono:
            reasons.append("L and R are identical (true dual mono)")
        elif l_rms > 1e-9 and float(np.sqrt(np.mean(right ** 2))) > 1e-9:
            two_mic_suspect = True
            reasons.append("L and R differ — possible two-mic sum "
                           "(camera mic + lav): comb filtering; "
                           "use one channel only")
        else:
            two_mic_suspect = False
        if np.std(left) > 0 and np.std(right) > 0:
            lr_corr = round(float(np.corrcoef(left, right)[0, 1]), 4)
    # Spectrum of the mono mix.
    n = len(mono)
    if n == 0:
        return {"dual_mono": dual_mono, "two_mic_suspect": two_mic_suspect,
                "lr_correlation": lr_corr, "hf_below_db": float("inf"),
                "low_share": 0.0, "muffled": True,
                "reasons": reasons + ["empty audio"]}
    spec = np.fft.rfft(mono * np.hanning(n))
    power = np.abs(spec) ** 2
    freqs = np.fft.rfftfreq(n, d=1.0 / float(sr))
    total = float(np.sum(power))
    hf = _band_energy(freqs, power, MUFFLED_HF_FLOOR_HZ, float("inf"))
    low = _band_energy(freqs, power, 0.0, MUFFLED_LOW_HZ)
    if total <= 0 or hf <= 0:
        hf_below = float("inf")
    else:
        hf_below = 10.0 * math.log10(total / hf)
    low_share = low / total if total > 0 else 0.0
    muffled = hf_below > MUFFLED_HF_BELOW_DB
    if muffled:
        reasons.append(f"3 kHz+ band is {hf_below:.1f} dB below the total "
                       f"(clean is 10-15 dB) — mic covered or badly placed")
    return {"dual_mono": dual_mono, "two_mic_suspect": two_mic_suspect,
            "lr_correlation": lr_corr,
            "hf_below_db": round(hf_below, 2) if hf_below != float("inf")
            else float("inf"),
            "low_share": round(low_share, 4),
            "muffled": bool(muffled), "reasons": reasons}


def muffled_eq_recipe():
    """The EQ recipe for a muffled voice (a copy of the constant)."""
    import copy
    return copy.deepcopy(MUFFLED_EQ_RECIPE)


def _rbj_peaking(freq, gain_db, q, sr):
    """RBJ peaking-filter biquad coefficients (b, a)."""
    a_gain = 10.0 ** (float(gain_db) / 40.0)
    w0 = 2.0 * math.pi * float(freq) / float(sr)
    alpha = math.sin(w0) / (2.0 * float(q))
    cos_w0 = math.cos(w0)
    b0 = 1.0 + alpha * a_gain
    b1 = -2.0 * cos_w0
    b2 = 1.0 - alpha * a_gain
    a0 = 1.0 + alpha / a_gain
    a1 = -2.0 * cos_w0
    a2 = 1.0 - alpha / a_gain
    return (np.array([b0, b1, b2]) / a0,
            np.array([a0, a1, a2]) / a0)


def _first_order_high_shelf(freq, gain_db, sr):
    """First-order high shelf (bilinear transform of the analog
    prototype ``(1 + A s/w0) / (1 + s/w0)``): gain 1 at low
    frequencies, ``A`` at high frequencies, ``A`` = 10**(dB/20)."""
    a_gain = 10.0 ** (float(gain_db) / 20.0)
    k = math.tan(math.pi * float(freq) / float(sr))
    # s = (2/T)(1-z^-1)/(1+z^-1); with T = 1: H(z) =
    # ((1 + A k) + (A k - 1) z^-1) / ((1 + k) + (k - 1) z^-1).
    b = np.array([1.0 + a_gain * k, a_gain * k - 1.0]) / (1.0 + k)
    a = np.array([1.0, (k - 1.0) / (1.0 + k)])
    return b, a


def apply_muffled_eq(y, sr):
    """Apply the muffled-voice EQ recipe to mono audio.

    High-pass 80 Hz, -3 dB at 250 Hz (Q 1.2), +3 dB at 3.5 kHz
    (Q 1), +2 dB high shelf at 10 kHz. Returns a float64 array of
    the same length. Deterministic.
    """
    y = np.asarray(y, dtype=np.float64)
    recipe = MUFFLED_EQ_RECIPE
    sos_b, sos_a = butter(2, recipe["highpass_hz"], btype="highpass",
                          fs=float(sr))
    out = lfilter(sos_b, sos_a, y)
    for key in ("low_cut", "presence"):
        band = recipe[key]
        b, a = _rbj_peaking(band["freq_hz"], band["gain_db"],
                            band["q"], sr)
        out = lfilter(b, a, out)
    shelf = recipe["air_shelf"]
    b, a = _first_order_high_shelf(shelf["freq_hz"], shelf["gain_db"], sr)
    out = lfilter(b, a, out)
    return out


def bed_envelope(speech_windows, broll_windows, duration_s, sr=44100):
    """Music-bed gain envelope: full on B-roll, -14 dB under speech.

    ``speech_windows`` / ``broll_windows`` are ``[(start_s, end_s)]``.
    Full level is 1.0 (the bed itself is normalised to -16 LUFS);
    under speech the gain is -14 dB (~0.20). The rise takes 1.2 s
    starting ~0.9 s before the B-roll; the fall takes 1.0 s ending
    as the next sentence starts. Returns a float64 array.
    """
    sr = int(sr)
    n = max(1, int(float(duration_s) * sr))
    speech_gain = db_to_gain(BED_UNDER_SPEECH_DB)
    env = np.full(n, speech_gain, dtype=np.float64)
    speech_starts = sorted(s for s, _ in speech_windows)
    for bs, be in sorted(broll_windows):
        bs, be = float(bs), float(be)
        rise_start = bs - BED_RISE_LEAD_S
        rise_end = rise_start + BED_RISE_S
        i0 = max(0, int(rise_start * sr))
        i1 = min(n, int(rise_end * sr))
        if i1 > i0:
            env[i0:i1] = np.linspace(speech_gain, 1.0, i1 - i0,
                                     endpoint=False)
        j0 = max(0, int(rise_end * sr))
        j1 = min(n, int(be * sr))
        if j1 > j0:
            env[j0:j1] = 1.0
        nxt = [s for s in speech_starts if s >= be]
        fall_end = nxt[0] if nxt else be + BED_FALL_S
        fall_start = fall_end - BED_FALL_S
        k0 = max(0, int(fall_start * sr))
        k1 = min(n, int(fall_end * sr))
        if k1 > k0:
            env[k0:k1] = np.linspace(1.0, speech_gain, k1 - k0,
                                     endpoint=False)
    return np.clip(env, 0.0, 1.0)


def apply_bed_envelope(bed, envelope):
    """Apply a bed envelope to a music bed (same length, or truncated
    to the shorter of the two)."""
    bed = np.asarray(bed, dtype=np.float64)
    env = np.asarray(envelope, dtype=np.float64)
    n = min(len(bed), len(env))
    return bed[:n] * env[:n]


def sfx_cue_table(cues, fps=30):
    """Validate an SFX cue table: ``[{t, name, vol, ...}]``.

    Film rules: volume <= 0.35, at most one cue per frame, SFX ~12 dB
    under voice. Returns ``{cues, violations}``; violations are
    ``{cue, rule, message}`` dicts (the cues themselves are kept
    as given, so the caller can fix them).
    """
    violations = []
    seen_frames = {}
    out = []
    for cue in cues:
        c = dict(cue)
        vol = float(c.get("vol", 0.0))
        if vol > SFX_FILM_VOLUME_MAX:
            violations.append({"cue": c.get("name"),
                               "rule": "sfx_too_loud",
                               "message": f"volume {vol} exceeds the film "
                                          f"max {SFX_FILM_VOLUME_MAX}"})
        frame = int(float(c.get("t", 0.0)) * fps)
        if frame in seen_frames:
            violations.append({"cue": c.get("name"),
                               "rule": "sfx_too_dense",
                               "message": f"second cue in frame {frame} "
                                          f"(first: {seen_frames[frame]!r})"})
        else:
            seen_frames[frame] = c.get("name")
        out.append(c)
    return {"cues": out, "violations": violations}


def check_sfx_cues(cues, fps=30):
    """Just the violations of an SFX cue table (see :func:`sfx_cue_table`)."""
    return sfx_cue_table(cues, fps=fps)["violations"]


def sfx_level_for_voice(voice_db):
    """SFX level ~12 dB under the voice, in dB."""
    return float(voice_db) + SFX_UNDER_VOICE_DB


def snap_to_frame(t, fps=30):
    """Snap a time to the frame grid (cut points snap to frames)."""
    return round(float(t) * fps) / float(fps)


def voice_pre_trim(duration_s, remove_ranges=(), long_pauses=(),
                   head_s=TRIM_HEAD_S, tail_s=TRIM_TAIL_S, fps=30):
    """Voice pre-trim plan, before word timestamps (order is load-bearing).

    ``remove_ranges``: ``[(start, end)]`` filler / stutter / repeat
    segments to cut entirely (script is ground truth — only cut
    inserted segments NOT in the script). ``long_pauses``: pauses
    >= 0.7 s, compressed to 0.35 s (keeps the quietest real room-tone
    window, never digital zero). Head 0.25 s / tail 0.5 s trimmed.
    Cut points snap to the frame grid. Returns ``{kept, new_duration,
    removed_s, head_s, tail_s}`` where ``kept`` is ``[(source_start,
    source_end, new_start), ...]`` — the source -> new timeline map.
    """
    start = snap_to_frame(head_s, fps)
    end = snap_to_frame(float(duration_s) - tail_s, fps)
    if end <= start:
        return {"kept": [], "new_duration": 0.0, "removed_s": 0.0,
                "head_s": head_s, "tail_s": tail_s}
    removed = []
    for a, b in remove_ranges:
        removed.append((snap_to_frame(a, fps), snap_to_frame(b, fps)))
    for a, b in long_pauses:
        if float(b) - float(a) >= LONG_PAUSE_COMPRESS_S:
            removed.append((snap_to_frame(float(a) + LONG_PAUSE_KEEP_S, fps),
                            snap_to_frame(b, fps)))
    removed.sort()
    kept = []
    cur = start
    new_t = 0.0
    for a, b in removed:
        a2, b2 = max(a, start), min(b, end)
        if b2 <= cur:
            continue
        if a2 > cur:
            kept.append((round(cur, 4), round(a2, 4), round(new_t, 4)))
            new_t += a2 - cur
        cur = max(cur, b2)
    if cur < end:
        kept.append((round(cur, 4), round(end, 4), round(new_t, 4)))
        new_t += end - cur
    return {"kept": kept, "new_duration": round(new_t, 4),
            "removed_s": round((end - start) - new_t, 4),
            "head_s": head_s, "tail_s": tail_s}


def cuts_json(plan):
    """The pre-trim plan as an EDL (``cuts.json``): the same EDL cuts
    the host's video too, so audio and picture stay frame-identical."""
    return {"format": "cuts.json", "version": 1,
            "cuts": [{"source_start": s, "source_end": e, "new_start": n}
                     for s, e, n in plan["kept"]],
            "new_duration": plan["new_duration"]}


def scratch_voice_plan(sentences, wpm=150.0, gap_s=0.3):
    """Scratch-voice-first timing: build the picture before the voice
    exists, then re-time automatically on the real voice.

    ``sentences`` is a list of script lines; each gets
    ``words / (wpm/60)`` seconds, with ``gap_s`` (0.3 s, the
    voice-as-clock gap) between sentences. Returns ``{sentences,
    total_s, wpm, gap_s, note}``.
    """
    wps = float(wpm) / 60.0
    out = []
    t = 0.0
    for text in sentences:
        words = len(str(text).split())
        dur = words / wps if words else 0.0
        out.append({"text": str(text), "words": words,
                    "start_s": round(t, 4), "end_s": round(t + dur, 4),
                    "duration_s": round(dur, 4)})
        t += dur + gap_s
    total = out[-1]["end_s"] if out else 0.0
    return {"sentences": out, "total_s": round(total, 4),
            "wpm": float(wpm), "gap_s": float(gap_s),
            "note": "Scratch timing voice (never shipped): build the "
                    "picture to these times; re-time automatically when "
                    "the real voice lands."}


def loudnorm_measure_command(input_path, target_lufs=MASTER_LUFS,
                             tp=MASTER_TP_DB, lra=MASTER_LRA):
    """First pass of two-pass loudnorm: measure, print JSON, discard."""
    return ["ffmpeg", "-i", str(input_path), "-vn", "-af",
            f"loudnorm=I={target_lufs}:TP={tp}:LRA={lra}:print_format=json",
            "-f", "null", "-"]


def loudnorm_apply_command(input_path, output_path, measured,
                           target_lufs=MASTER_LUFS, tp=MASTER_TP_DB,
                           lra=MASTER_LRA):
    """Second pass of two-pass loudnorm: linear, with the measured values.

    ``measured`` is the JSON from the measure pass:
    ``{input_i, input_tp, input_lra, input_thresh, target_offset}``.
    One pass is dynamic mode and crushes SFX transients; loudnorm
    upsamples internally to 192 kHz, so ``-ar 48000`` is set to keep
    96 kHz out of the AAC. Default target -14 LUFS (the master);
    pass ``target_lufs=TALKCRAFT_MASTER_LUFS`` (-15) for the narration-
    film variant.
    """
    required = ("input_i", "input_tp", "input_lra", "input_thresh",
                "target_offset")
    missing = [k for k in required if k not in measured]
    if missing:
        raise ValueError(f"loudnorm_apply_command: measured values missing: "
                         f"{missing}")
    filt = (f"loudnorm=I={target_lufs}:TP={tp}:LRA={lra}:"
            f"measured_I={measured['input_i']}:"
            f"measured_TP={measured['input_tp']}:"
            f"measured_LRA={measured['input_lra']}:"
            f"measured_thresh={measured['input_thresh']}:"
            f"offset={measured['target_offset']}:linear=true")
    return ["ffmpeg", "-y", "-i", str(input_path), "-af", filt,
            "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
            str(output_path)]


def write_wav(path, y, sr=44100):
    """Write a float64 mono array to a 16-bit PCM wav file."""
    sr = int(sr)
    pcm = np.clip(np.asarray(y, dtype=np.float64), -1.0, 1.0)
    pcm16 = (pcm * 32767.0).astype(np.int16)
    wavfile.write(str(path), sr, pcm16)
    return str(path)


def ffmpeg_mux_command(video_path, audio_path, output_path,
                       shortest=True):
    """Build the ffmpeg command that muxes audio over a video.

    H.264 video is copied (no re-encode), audio is AAC; ``-shortest``
    trims the output to the shorter stream. Returns the argv list.
    """
    cmd = ["ffmpeg", "-y", "-i", str(video_path), "-i", str(audio_path),
           "-map", "0:v:0", "-map", "1:a:0",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart"]
    if shortest:
        cmd.append("-shortest")
    cmd.append(str(output_path))
    return cmd


# --- procedural SFX recipes / master (model: code-synthesised SFX) ---
# Every effect is built from noise, sines, filters and envelopes: no
# sample library, no third-party licence, identical on every run for
# a given seed. Stylised work (animation, explainer, UI) is the fit;
# photoreal foley still wants a recording.
SFX_RECIPES = {
    "click": "impact", "clack": "impact", "crash": "impact",
    "thump": "impact", "step": "impact", "creak": "impact",
    "whoosh": "motion", "ding": "ui", "pop": "ui", "beep": "ui",
}


def sfx_recipe_plan(name, variants=3, seed=0):
    """Plan deterministic variants of one procedural SFX recipe.

    Variants differ only by seed (seed, seed+1, ...), so an audition
    set renders identically on every run and the chosen variant can
    be re-rendered exactly. ``checks`` are the by-the-numbers gates
    each rendered variant must pass before it is placed: no clipping,
    a finite duration, and silence at both ends (no click on entry
    or exit). Unknown recipes and empty variant sets raise.
    """
    if name not in SFX_RECIPES:
        raise ValueError(f"sfx_recipe_plan: unknown recipe {name!r}")
    if int(variants) < 1:
        raise ValueError("sfx_recipe_plan: variants must be >= 1")
    return {
        "recipe": name,
        "category": SFX_RECIPES[name],
        "source": "procedural",  # synthesised; no sample licence
        "variants": [{"variant": i, "seed": int(seed) + i}
                     for i in range(int(variants))],
        "checks": ("peak<=1.0", "finite_duration",
                   "silent_head", "silent_tail"),
    }


def sfx_master_plan(events, voice_windows=(), measured_lufs=None,
                    measured_true_peak_db=None, target_lufs=MASTER_LUFS,
                    true_peak_db=-1.0, fps=30, duck_db=-12.0):
    """Place SFX frame-accurately, duck under voice, master by gain.

    Each event ``{name, at_s, level_db}`` is snapped to the frame
    grid (``snap_to_frame``) so sound and picture stay in sync. An
    event overlapping a voice window is ducked by ``duck_db`` and
    flagged ``masking_risk`` when its unducked level would sit above
    the voice (level_db > 0 relative to voice): ducking is planned,
    never silent. Mastering is ONE linear gain -- target minus
    measured loudness, capped so the true peak cannot pass
    ``true_peak_db`` -- never dynamic compression, so transients
    survive. Without measurements the gain is None (measure first).
    """
    if fps <= 0:
        raise ValueError("sfx_master_plan: fps must be positive")
    windows = [(float(a), float(b)) for a, b in voice_windows]
    placed = []
    for ev in events:
        at = snap_to_frame(float(ev["at_s"]), fps=fps)
        level = float(ev.get("level_db", SFX_UNDER_VOICE_DB))
        under_voice = any(a <= at < b for a, b in windows)
        placed.append({
            "name": ev["name"], "at_s": at,
            "frame": int(round(at * fps)),
            "level_db": level + (duck_db if under_voice else 0.0),
            "ducked": under_voice,
            "masking_risk": bool(under_voice and level > 0.0),
        })
    placed.sort(key=lambda e: e["frame"])
    gain = None
    if measured_lufs is not None:
        gain = float(target_lufs) - float(measured_lufs)
        if measured_true_peak_db is not None:
            gain = min(gain, float(true_peak_db)
                       - float(measured_true_peak_db))
    return {"events": placed, "master_gain_db": gain,
            "target_lufs": float(target_lufs),
            "true_peak_db": float(true_peak_db),
            "linear_only": True}


# --- song-as-code (v3, walzer model, MIT — model + numbers only) --------
# A few-line song compiles to a portable JSON score: one loop of
# notes / sounds / effects, no code left, that an agent can read and
# check. Mini-notation, Strudel-style:
#   note "c3 e3 g3" fast 2        — note names, one per 16th step
#   sound "bd*4 sn"              — drum sounds, *n repeats, . = rest
#   chord "<Cm7 Abmaj7>"         — one chord per bar, cycling
#   x(3,8)                       — Euclid rhythm: 3 hits over 8 steps
# Effects: fast N (play the pattern N times faster), lpf HZ (lowpass),
# room 0..1 (a short feedback-delay room), duck (dip under drum hits).
# Intensity layers (0-1) fade tracks in/out over the scene.
SCORE_STEPS_PER_BEAT = 4
SCORE_MAX_BARS = 8
SCORE_MAX_BPM = 240
SCORE_MIN_BPM = 40
SCORE_MAX_FAST = 8
SCORE_SOUNDS = ("bd", "sn", "hh", "cp", "oh")
SCORE_SOUND_VELOCITY = {"bd": 1.0, "sn": 0.9, "hh": 0.6, "cp": 0.8,
                        "oh": 0.7}
SCORE_CHORD_QUALITIES = {
    "": (0, 4, 7), "maj": (0, 4, 7), "m": (0, 3, 7), "min": (0, 3, 7),
    "7": (0, 4, 7, 10), "maj7": (0, 4, 7, 11), "m7": (0, 3, 7, 10),
    "min7": (0, 3, 7, 10), "dim": (0, 3, 6), "dim7": (0, 3, 6, 9),
    "sus4": (0, 5, 7), "aug": (0, 4, 8), "6": (0, 4, 7, 9),
    "m6": (0, 3, 7, 9),
}
_NOTE_SEMITONES = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9,
                   "b": 11}
_NOTE_NAMES_SHARP = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#",
                     "A", "A#", "B")


def parse_note_name(name):
    """Note name (``c4``, ``f#3``, ``bb2``) to a MIDI number.

    C4 (middle C) is 60, A4 is 69. Raises ``ValueError`` naming the
    bad token — the compile step wraps it with the song line number.
    """
    m = re.fullmatch(r"([A-Ga-g])([#b]?)(-?\d+)", str(name).strip())
    if not m:
        raise ValueError(f"parse_note_name: bad note {name!r} "
                         "(want like c4, f#3, bb2)")
    letter, acc, octave = m.group(1).lower(), m.group(2), int(m.group(3))
    semi = _NOTE_SEMITONES[letter]
    semi += 1 if acc == "#" else -1 if acc == "b" else 0
    midi = 12 * (octave + 1) + semi
    if not 0 <= midi <= 127:
        raise ValueError(f"parse_note_name: note {name!r} out of range")
    return midi


def note_freq(midi):
    """MIDI number to Hz (A4 = 440)."""
    return 440.0 * (2.0 ** ((int(midi) - 69) / 12.0))


def _midi_name(midi):
    midi = int(midi)
    return f"{_NOTE_NAMES_SHARP[midi % 12]}{midi // 12 - 1}"


def euclid_pattern(hits, steps):
    """Bjorklund Euclidean rhythm: *hits* ones spread over *steps*.

    ``euclid_pattern(3, 8)`` is ``[1, 0, 0, 1, 0, 0, 1, 0]`` — the
    rotation that starts on a hit. Raises on out-of-range input.
    """
    hits = int(hits)
    steps = int(steps)
    if steps < 1:
        raise ValueError("euclid_pattern: steps must be >= 1")
    if hits < 0 or hits > steps:
        raise ValueError("euclid_pattern: hits must be 0..steps")
    if hits == 0:
        return [0] * steps
    if hits == steps:
        return [1] * steps
    counts = []
    remainders = [hits]
    divisor = steps - hits
    level = 0
    while True:
        counts.append(divisor // remainders[level])
        remainders.append(divisor % remainders[level])
        divisor = remainders[level]
        level += 1
        if remainders[level] <= 1:
            break
    counts.append(divisor)

    def build(lv):
        if lv == -1:
            return [0]
        if lv == -2:
            return [1]
        out = []
        for _ in range(counts[lv]):
            out += build(lv - 1)
        if remainders[lv]:
            out += build(lv - 2)
        return out

    pattern = build(level)
    while pattern and pattern[0] == 0:
        pattern = pattern[1:] + pattern[:1]
    return pattern


def parse_chord_symbol(sym):
    """Chord symbol (``Cm7``, ``Abmaj7``, ``G``) to MIDI note numbers.

    Root in octave 4 (C4 = 60). Raises ``ValueError`` on an unknown
    root or quality.
    """
    m = re.fullmatch(r"([A-Ga-g])([#b]?)(.*)", str(sym).strip())
    if not m:
        raise ValueError(f"parse_chord_symbol: bad chord {sym!r}")
    root = parse_note_name(m.group(1) + m.group(2) + "4")
    quality = m.group(3).lower()
    if quality not in SCORE_CHORD_QUALITIES:
        raise ValueError(f"parse_chord_symbol: unknown quality "
                         f"{quality!r} in chord {sym!r}")
    return [root + iv for iv in SCORE_CHORD_QUALITIES[quality]]


def _expand_pattern_tokens(pattern):
    """Split a pattern string; expand ``tok*n`` and ``x(k,n)``.

    ``x(k,n)`` becomes ``k`` hits (``x``) and ``n-k`` rests (``.``)
    on the Euclid grid; a plain token is one step.
    """
    tokens = []
    for raw in str(pattern).split():
        m = re.fullmatch(r"(.+)\*(\d+)", raw)
        if m:
            tokens.extend([m.group(1)] * int(m.group(2)))
            continue
        m = re.fullmatch(r"x\((\d+),\s*(\d+)\)", raw)
        if m:
            tokens.extend("x" if v else "."
                          for v in euclid_pattern(int(m.group(1)),
                                                  int(m.group(2))))
            continue
        tokens.append(raw)
    return tokens


def parse_song_text(text):
    """Parse a few-line song into a source dict.

    Lines: ``bpm 100``, ``bars 2``, then one track per line —
    ``note "c3 e3 g3" fast 2 layer melody``,
    ``sound "bd*4 sn" layer drums``,
    ``chord "<Cm7 Abmaj7>" layer pad intensity 0.6``.
    Modifiers after the quoted pattern: ``fast N``, ``layer NAME``,
    ``intensity 0..1``, ``lpf HZ``, ``room 0..1``, ``duck`` (a flag).
    ``#`` starts a comment line. Unknown lines or modifiers raise
    ``ValueError`` with the line number — fail fast, plainly.
    """
    source = {"bpm": 100.0, "bars": 1, "tracks": []}
    for ln, raw in enumerate(str(text).splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.fullmatch(r"bpm\s+([\d.]+)", line)
        if m:
            source["bpm"] = float(m.group(1))
            continue
        m = re.fullmatch(r"bars\s+(\d+)", line)
        if m:
            source["bars"] = int(m.group(1))
            continue
        m = re.fullmatch(r"(note|sound|chord)\s+\"([^\"]*)\"(.*)", line)
        if not m:
            raise ValueError(f"song line {ln}: cannot parse {line!r} "
                             "(want bpm N, bars N, or "
                             "note|sound|chord \"pattern\" ...)")
        kind, pattern, rest = m.group(1), m.group(2), m.group(3)
        track = {"kind": kind, "pattern": pattern, "line": ln}
        toks = rest.split()
        i = 0
        while i < len(toks):
            key = toks[i]
            if key == "duck":
                track["duck"] = True
                i += 1
                continue
            if key in ("fast", "layer", "intensity", "lpf", "room"):
                if i + 1 >= len(toks):
                    raise ValueError(f"song line {ln}: modifier {key!r} "
                                     "needs a value")
                val = toks[i + 1]
                if key == "fast":
                    track["fast"] = int(val)
                elif key == "layer":
                    track["layer"] = val
                elif key == "intensity":
                    track["intensity"] = float(val)
                elif key == "lpf":
                    track["lpf"] = float(val)
                elif key == "room":
                    track["room"] = float(val)
                i += 2
                continue
            raise ValueError(f"song line {ln}: unknown modifier "
                             f"{key!r}")
        source["tracks"].append(track)
    return source


def _compile_track_events(kind, pattern, step_s, loop_s, total_steps,
                          fast, line):
    """Compile one track's pattern into timed events.

    The pattern tiles across the loop on the 16th-note grid; ``fast``
    plays it N times faster (each step ``step_s / fast``, the pattern
    still tiling the same loop). Every event carries ``t``, ``dur``,
    ``velocity`` and ``gain`` so the render needs no re-derivation.
    """
    where = f"song line {line}: " if line else ""
    step = float(step_s) / int(fast)
    if kind == "note":
        tokens = _expand_pattern_tokens(pattern)
        if not tokens:
            raise ValueError(where + "empty note pattern")
        events = []
        i = 0
        while True:
            t = round(i * step, 6)
            if t >= loop_s:
                break
            tok = tokens[i % len(tokens)]
            try:
                midi = parse_note_name(tok)
            except ValueError as exc:
                raise ValueError(where + str(exc)) from exc
            events.append({"t": t, "dur": round(step, 6), "note": tok,
                           "midi": midi, "freq": round(note_freq(midi), 4),
                           "velocity": 1.0})
            i += 1
        return events
    if kind == "sound":
        tokens = _expand_pattern_tokens(pattern)
        if not tokens:
            raise ValueError(where + "empty sound pattern")
        events = []
        current = "bd"
        i = 0
        while True:
            t = round(i * step, 6)
            if t >= loop_s:
                break
            tok = tokens[i % len(tokens)]
            if tok == ".":
                i += 1
                continue
            if tok == "x":
                sound = current
            elif tok in SCORE_SOUNDS:
                current = tok
                sound = tok
            else:
                raise ValueError(where + f"unknown sound {tok!r} "
                                 f"(want one of {list(SCORE_SOUNDS)})")
            events.append({"t": t, "dur": round(step, 6), "sound": sound,
                           "velocity": SCORE_SOUND_VELOCITY[sound]})
            i += 1
        return events
    if kind == "chord":
        text = str(pattern).strip()
        if not text:
            raise ValueError(where + "empty chord pattern")
        if text.startswith("<") and text.endswith(">"):
            symbols = text[1:-1].split()
        else:
            symbols = [text]
        if not symbols:
            raise ValueError(where + "empty chord alternation <>")
        chords = []
        for sym in symbols:
            try:
                chords.append(parse_chord_symbol(sym))
            except ValueError as exc:
                raise ValueError(where + str(exc)) from exc
        return chords
    raise ValueError(where + f"unknown track kind {kind!r}")


def song_score_plan(source, seed=0):
    """Compile a song source (dict or text) into a JSON score.

    The score is one loop — ``bpm``, ``bars``, ``loop_seconds`` and
    per-track ``events`` (notes, sounds, chord tones) with effects
    (``fast``, ``lpf``, ``room``, ``duck``) and per-track
    ``intensity``. Deterministic for fixed input; mistakes raise
    ``ValueError`` with the song line number.
    """
    if isinstance(source, str):
        source = parse_song_text(source)
    bpm = float(source.get("bpm", 100.0))
    if not SCORE_MIN_BPM <= bpm <= SCORE_MAX_BPM:
        raise ValueError(f"song_score_plan: bpm {bpm} outside "
                         f"{SCORE_MIN_BPM}..{SCORE_MAX_BPM}")
    bars = int(source.get("bars", 1))
    if not 1 <= bars <= SCORE_MAX_BARS:
        raise ValueError(f"song_score_plan: bars {bars} outside "
                         f"1..{SCORE_MAX_BARS}")
    beats_per_bar = int(source.get("beats_per_bar", 4))
    steps_per_beat = int(source.get("steps_per_beat",
                                    SCORE_STEPS_PER_BEAT))
    if beats_per_bar < 1 or steps_per_beat < 1:
        raise ValueError("song_score_plan: beats/steps per bar must "
                         "be >= 1")
    beat_s = 60.0 / bpm
    bar_s = beat_s * beats_per_bar
    loop_s = round(bar_s * bars, 6)
    step_s = beat_s / steps_per_beat
    total_steps = bars * beats_per_bar * steps_per_beat
    tracks = []
    for tr in source.get("tracks", []):
        kind = tr.get("kind")
        line = tr.get("line")
        where = f"song line {line}: " if line else ""
        if kind not in ("note", "sound", "chord"):
            raise ValueError(where + f"unknown track kind {kind!r}")
        intensity = float(tr.get("intensity", 1.0))
        if not 0.0 <= intensity <= 1.0:
            raise ValueError(where + f"intensity {intensity} "
                             "outside 0..1")
        fast = int(tr.get("fast", 1))
        if not 1 <= fast <= SCORE_MAX_FAST:
            raise ValueError(where + f"fast {fast} outside "
                             f"1..{SCORE_MAX_FAST}")
        room = float(tr.get("room", 0.0))
        if not 0.0 <= room <= 1.0:
            raise ValueError(where + f"room {room} outside 0..1")
        lpf = tr.get("lpf")
        if lpf is not None and float(lpf) <= 0:
            raise ValueError(where + f"lpf {lpf} must be positive")
        if kind == "chord":
            chords = _compile_track_events(kind, tr.get("pattern", ""),
                                           step_s, loop_s, total_steps,
                                           fast, line)
            events = []
            for bar in range(bars):
                tones = chords[bar % len(chords)]
                for midi in tones:
                    events.append({"t": round(bar * bar_s, 6),
                                   "dur": round(bar_s, 6),
                                   "note": _midi_name(midi), "midi": midi,
                                   "freq": round(note_freq(midi), 4),
                                   "velocity": 0.7})
        else:
            events = _compile_track_events(kind, tr.get("pattern", ""),
                                           step_s, loop_s, total_steps,
                                           fast, line)
        for ev in events:
            ev["gain"] = intensity
        tracks.append({
            "kind": kind, "layer": str(tr.get("layer", kind)),
            "intensity": intensity, "line": line,
            "effects": {"fast": fast,
                        "lpf": (float(lpf) if lpf is not None else None),
                        "room": room, "duck": bool(tr.get("duck", False))},
            "events": events,
        })
    return {"schema": "living-pen-song-score/1", "bpm": bpm, "bars": bars,
            "beats_per_bar": beats_per_bar,
            "steps_per_beat": steps_per_beat,
            "loop_seconds": loop_s, "seed": int(seed), "tracks": tracks}


def song_score_check(score):
    """Check a compiled score; returns findings (empty = clean).

    Errors: no tracks, a track with no events, a note outside the
    piano range (MIDI 21-108), an unknown drum sound, an intensity
    outside 0..1. Warnings: a sound track of only rests.
    """
    findings = []
    tracks = score.get("tracks") or []
    if not tracks:
        findings.append({"level": "error",
                         "message": "score has no tracks"})
    for tr in tracks:
        layer = tr.get("layer", tr.get("kind", "?"))
        events = tr.get("events") or []
        if not events:
            findings.append({"level": "error",
                             "message": f"track {layer!r} "
                             f"({tr.get('kind')}): no events"})
        for ev in events:
            if "midi" in ev and not 21 <= int(ev["midi"]) <= 108:
                findings.append({"level": "error",
                                 "message": f"track {layer!r}: note "
                                 f"{ev.get('note')} (MIDI "
                                 f"{ev['midi']}) outside 21..108"})
            if "sound" in ev and ev["sound"] not in SCORE_SOUNDS:
                findings.append({"level": "error",
                                 "message": f"track {layer!r}: unknown "
                                 f"sound {ev['sound']!r}"})
        if not 0.0 <= float(tr.get("intensity", 1.0)) <= 1.0:
            findings.append({"level": "error",
                             "message": f"track {layer!r}: intensity "
                             f"{tr.get('intensity')} outside 0..1"})
        if tr.get("kind") == "sound" and events and all(
                ev.get("sound") is None for ev in events):
            findings.append({"level": "warning",
                             "message": f"track {layer!r}: all rests"})
    return findings


def song_score_report(score):
    """A checkable summary of a score: pass/fail, counts, layers."""
    findings = song_score_check(score)
    return {"passed": not any(f["level"] == "error" for f in findings),
            "findings": findings,
            "bpm": score.get("bpm"),
            "bars": score.get("bars"),
            "loop_seconds": score.get("loop_seconds"),
            "events": sum(len(tr.get("events", []))
                          for tr in score.get("tracks", [])),
            "layers": [tr.get("layer") for tr in score.get("tracks", [])]}


def song_score_text(score):
    """The score as readable text — one line per track."""
    lines = [f"song {score.get('bpm')} BPM, {score.get('bars')} bar(s), "
             f"loop {score.get('loop_seconds')} s"]
    for tr in score.get("tracks", []):
        fx = tr.get("effects", {})
        fx_bits = []
        if fx.get("fast", 1) != 1:
            fx_bits.append(f"fast {fx['fast']}")
        if fx.get("lpf"):
            fx_bits.append(f"lpf {fx['lpf']}")
        if fx.get("room"):
            fx_bits.append(f"room {fx['room']}")
        if fx.get("duck"):
            fx_bits.append("duck")
        fx_s = (" [" + ", ".join(fx_bits) + "]") if fx_bits else ""
        lines.append(f"  {tr.get('kind')} [{tr.get('layer')}] "
                     f"intensity {tr.get('intensity')}: "
                     f"{len(tr.get('events', []))} events{fx_s}")
    return "\n".join(lines)


def song_score_intensity(score, points):
    """Apply an intensity curve: the music follows the scene.

    ``points``: ``[{"t": seconds, "layers": {layer: 0..1}}]`` — at
    each breakpoint the named layers take that intensity; between
    breakpoints the gain interpolates linearly; before the first
    point the first value holds, after the last the last value
    holds; layers a point does not name keep gain 1.0. Returns a
    NEW score (the input is untouched); each event's ``gain`` is
    its track intensity times the curve gain at its start time.
    """
    pts = []
    for p in points:
        layers = {str(k): float(v)
                  for k, v in (p.get("layers") or {}).items()}
        for layer, v in layers.items():
            if not 0.0 <= v <= 1.0:
                raise ValueError("song_score_intensity: layer "
                                 f"{layer!r} intensity {v} outside 0..1")
        pts.append({"t": float(p["t"]), "layers": layers})
    pts.sort(key=lambda p: p["t"])

    def gain_at(layer, t):
        vals = [(p["t"], p["layers"][layer]) for p in pts
                if layer in p["layers"]]
        if not vals:
            return 1.0
        if t <= vals[0][0]:
            return vals[0][1]
        if t >= vals[-1][0]:
            return vals[-1][1]
        for (t0, v0), (t1, v1) in zip(vals, vals[1:]):
            if t0 <= t <= t1:
                f = 0.0 if t1 <= t0 else (t - t0) / (t1 - t0)
                return v0 + f * (v1 - v0)
        return vals[-1][1]

    new = copy.deepcopy(score)
    for tr in new.get("tracks", []):
        for ev in tr.get("events", []):
            ev["gain"] = round(float(ev.get("gain", 1.0))
                               * gain_at(tr.get("layer"), ev["t"]), 6)
    return new


def _drum_hit(sound, n, sr, seed):
    """One procedural drum hit (no samples): kick / snare / hats / clap.

    Every hit starts from silence (a 2 ms attack ramp): the kick's
    phase starts at ``2*pi*f/sr``, not 0, and the noise hits start
    on a random sample, so without the ramp each hit would enter
    with a one-sample step — a click at every hit, and a step at
    the loop seam when a hit lands on the boundary.
    """
    rng = np.random.default_rng(int(seed))
    t = np.arange(n, dtype=np.float64) / sr
    nyq = sr / 2.0
    if sound == "bd":
        freq = 150.0 * np.exp(-t * 30.0) + 50.0
        phase = 2 * np.pi * np.cumsum(freq) / sr
        sig = np.sin(phase) * np.exp(-t * 18.0)
    elif sound == "sn":
        noise = rng.standard_normal(n)
        hi = min(6000.0, 0.45 * sr)
        b, a = butter(2, [1200.0 / nyq, hi / nyq], btype="band")
        noise = lfilter(b, a, noise)
        tone = np.sin(2 * np.pi * 190.0 * t) * np.exp(-t * 25.0)
        sig = noise * np.exp(-t * 22.0) * 0.7 + tone * 0.5
    elif sound in ("hh", "oh"):
        noise = rng.standard_normal(n)
        fc = min(7000.0, 0.45 * sr)
        b, a = butter(2, fc / nyq, btype="high")
        noise = lfilter(b, a, noise)
        decay = 60.0 if sound == "hh" else 12.0
        sig = noise * np.exp(-t * decay) * 0.5
    elif sound == "cp":
        noise = rng.standard_normal(n)
        hi = min(5000.0, 0.45 * sr)
        b, a = butter(2, [1000.0 / nyq, hi / nyq], btype="band")
        noise = lfilter(b, a, noise)
        env = sum(np.exp(-np.maximum(0.0, t - d) * 40.0)
                  for d in (0.0, 0.012, 0.024))
        sig = noise * env * 0.6
    else:
        raise ValueError(f"_drum_hit: unknown sound {sound!r}")
    return sig * np.minimum(1.0, t * 500.0)


def song_score_render(score, sr=44100, seed=0, tail_s=0.3):
    """Render a compiled score to a float64 mono array.

    Notes/chords use the ``_pluck`` synth, drums are procedural
    (``_drum_hit``); per-track effects apply — ``lpf`` lowpass,
    ``room`` feedback-delay room, ``duck`` dips the track -6 dB for
    0.15 s after each drum hit (sidechain). Deterministic for fixed
    (score, sr, seed): the same seed renders the same samples. Every
    voice gets a 5 ms release fade, so no note ends in a step; the
    render runs ``tail_s`` past the loop and folds the tail back
    into the head, so the loop repeats seamlessly, carrying the
    reverb tail across the wrap. Peak-normalised only if it would
    clip (peak > 1.0).
    """
    sr = int(sr)
    loop_s = float(score["loop_seconds"])
    n = int(round(loop_s * sr))
    tail_n = int(round(float(tail_s) * sr))
    total = n + tail_n
    mix = np.zeros(total, dtype=np.float64)
    drum_times = [float(ev["t"]) for tr in score.get("tracks", [])
                  for ev in tr.get("events", [])
                  if tr.get("kind") == "sound"
                  and ev.get("sound") in ("bd", "sn")]
    for ti, tr in enumerate(score.get("tracks", [])):
        track_y = np.zeros(total, dtype=np.float64)
        for ev in tr.get("events", []):
            start = int(round(float(ev["t"]) * sr))
            if start >= total:
                continue
            dur_n = max(1, int(round(float(ev["dur"]) * sr)))
            seg = min(dur_n, total - start)
            gain = float(ev.get("velocity", 1.0)) * float(ev.get("gain", 1.0))
            if "midi" in ev:
                sig = _pluck(note_freq(ev["midi"]), seg, sr)
            else:
                sig = _drum_hit(ev["sound"], seg, sr,
                                seed=int(seed) + ti * 97
                                + int(float(ev["t"]) * 1000))
            # Release fade: every voice ends at zero, so a note cut
            # by its duration (or by the loop boundary) never leaves
            # a step in the waveform — the seam can only carry the
            # smooth room tail, which the fold below handles.
            fade_n = min(int(0.005 * sr), seg)
            if fade_n > 1:
                sig[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)
            track_y[start:start + seg] += sig * gain
        fx = tr.get("effects", {})
        lpf = fx.get("lpf")
        if lpf:
            fc = min(float(lpf), 0.45 * sr)
            b, a = butter(2, fc / (sr / 2.0), btype="low")
            track_y = lfilter(b, a, track_y)
        room = float(fx.get("room", 0.0))
        if room > 0:
            delay = int(0.09 * sr)
            wet = np.zeros_like(track_y)
            wet[delay:] = track_y[:-delay] * 0.35 * room
            wet[delay * 2:] += track_y[:-delay * 2] * 0.12 * room
            track_y = track_y + wet
        if fx.get("duck") and drum_times:
            env = np.ones(total, dtype=np.float64)
            dip = 10.0 ** (-6.0 / 20.0)
            dip_n = int(0.15 * sr)
            for dt in drum_times:
                s0 = int(round(dt * sr))
                s1 = min(total, s0 + dip_n)
                env[s0:s1] *= dip
            track_y = track_y * env
        mix += track_y
    if tail_n:
        mix[:tail_n] += mix[n:n + tail_n]
        mix = mix[:n]
    peak = float(np.max(np.abs(mix))) if n else 0.0
    if peak > 1.0:
        mix = mix / peak
    return mix


# --- v4: picture-derived sound (Austerlitz model, no licence visible --
# record only: ideas + numbers, no code copied) -------------------------
# A gun seen firing 343 m away is heard exactly 1.000 s later: sound
# travels at 343 m/s, so every picture event carries its own delay,
# pan and level at the camera. The plan derives the heard time, the
# pan (lateral offset over distance, clamped to [-1, 1]) and the heard
# level (inverse square: -20*log10(d / ref)) for each event; the check
# holds the placed audio cues to those derived values within one
# frame, so a mix that puts the bang on the flash fails here rather
# than shipping wrong.
SOUND_SPEED_M_S = 343.0
PICTURE_SOUND_REF_DISTANCE_M = 1.0
PICTURE_SOUND_LATE_WARN_S = 2.0
PICTURE_SOUND_INAUDIBLE_DB = -60.0
PICTURE_SOUND_PAN_TOL = 0.05
PICTURE_SOUND_LEVEL_TOL_DB = 1.0


def _picture_sound_event(event):
    """Derive one event's heard time, pan and heard level.

    ``event`` carries ``distance_m``, ``picture_time_s`` and the
    optional ``lateral_m`` (0) and ``level_db`` (0, the level at the
    source). Returns the event dict with the derived fields added.
    """
    distance = float(event["distance_m"])
    delay = distance / SOUND_SPEED_M_S
    lateral = float(event.get("lateral_m", 0.0))
    pan = max(-1.0, min(1.0, lateral / distance))
    ref = float(event.get("_ref_distance_m",
                          PICTURE_SOUND_REF_DISTANCE_M))
    level = float(event.get("level_db", 0.0)) \
        - 20.0 * math.log10(distance / ref)
    out = dict(event)
    out.update({"delay_s": round(delay, 6),
                "heard_time_s": round(float(event["picture_time_s"])
                                      + delay, 6),
                "pan": round(pan, 6),
                "heard_level_db": round(level, 6)})
    return out


def picture_sound_delay_plan(events, fps=30,
                             ref_distance_m=PICTURE_SOUND_REF_DISTANCE_M):
    """Plan picture-derived sound: when each seen event is heard.

    ``events`` is a list of dicts with ``name``, ``distance_m`` (the
    camera-to-event distance, metres, > 0) and ``picture_time_s``
    (when the event is seen, >= 0), plus the optional ``lateral_m``
    (side offset, |lateral| <= distance, 0 = dead ahead) and
    ``level_db`` (the level at the source, 0 = reference). Each event
    gains ``delay_s`` (distance / 343 m/s), ``heard_time_s``,
    ``pan`` and ``heard_level_db``. A plan with ``ok`` False names
    the broken input instead of raising, like
    :func:`film_character.gait_solver_plan`; the check raises on it.
    """
    errors = []
    plan = {"ok": False, "errors": errors,
            "kind": "picture_sound_delay"}
    if not isinstance(fps, (int, float)) or isinstance(fps, bool) \
            or not 0.0 < fps <= 240.0:
        errors.append("fps must be in (0, 240]")
        return plan
    if not isinstance(ref_distance_m, (int, float)) \
            or isinstance(ref_distance_m, bool) \
            or ref_distance_m <= 0:
        errors.append("ref_distance_m must be a positive number")
        return plan
    if not isinstance(events, (list, tuple)) or not events:
        errors.append("events must be a non-empty list of event dicts")
        return plan
    seen = set()
    derived = []
    for i, event in enumerate(events):
        if not isinstance(event, dict):
            errors.append("event %d is not a dict" % i)
            return plan
        name = event.get("name")
        if not isinstance(name, str) or not name:
            errors.append("event %d has no name" % i)
            return plan
        if name in seen:
            errors.append("duplicate event name %r" % name)
            return plan
        seen.add(name)
        distance = event.get("distance_m")
        if not isinstance(distance, (int, float)) \
                or isinstance(distance, bool) or distance <= 0:
            errors.append("event %r: distance_m must be a positive "
                          "number" % name)
            return plan
        when = event.get("picture_time_s")
        if not isinstance(when, (int, float)) \
                or isinstance(when, bool) or when < 0:
            errors.append("event %r: picture_time_s must be a "
                          "non-negative number" % name)
            return plan
        lateral = event.get("lateral_m", 0.0)
        if not isinstance(lateral, (int, float)) \
                or isinstance(lateral, bool) \
                or abs(lateral) > distance:
            errors.append("event %r: |lateral_m| must not exceed "
                          "distance_m" % name)
            return plan
        level = event.get("level_db", 0.0)
        if not isinstance(level, (int, float)) \
                or isinstance(level, bool):
            errors.append("event %r: level_db must be a number" % name)
            return plan
        work = dict(event)
        work["_ref_distance_m"] = float(ref_distance_m)
        derived.append(_picture_sound_event(work))
    for event in derived:
        event.pop("_ref_distance_m", None)
    plan.update({"ok": True, "fps": float(fps),
                 "ref_distance_m": float(ref_distance_m),
                 "speed_of_sound_m_s": SOUND_SPEED_M_S,
                 "events": derived,
                 "local_only": True, "paid_routes": False})
    return plan


def _picture_sound_validate_plan(plan):
    """Raise ValueError unless ``plan`` is a usable picture-sound plan."""
    if not isinstance(plan, dict) or plan.get("kind") != \
            "picture_sound_delay":
        raise ValueError("not a picture_sound_delay_plan dict")
    if not plan.get("ok"):
        raise ValueError("picture sound plan is not ok: %s"
                         % "; ".join(plan.get("errors") or ["?"]))
    if not isinstance(plan.get("events"), list) or not plan["events"]:
        raise ValueError("picture sound plan has no events")
    for i, event in enumerate(plan["events"]):
        if not isinstance(event, dict) \
                or not all(k in event for k in (
                    "name", "distance_m", "picture_time_s", "delay_s",
                    "heard_time_s", "pan", "heard_level_db")):
            raise ValueError("plan event %d is not a derived event" % i)


def picture_sound_delay_check(plan, cues=None):
    """Check picture-derived sound against the placed audio cues.

    With no ``cues`` the plan's own derived values are re-checked
    (delay = distance / 343, heard = seen + delay, pan and level
    recomputed) and the late-arrival / inaudible warnings are
    reported. With ``cues`` -- a list of ``{name, heard_time_s,
    pan?, level_db?}`` dicts, e.g. from the mix -- every placed cue
    is held to its event: heard time within one frame (1/fps), pan
    within 0.05, level within 1.0 dB. Errors: a cue for an unknown
    event (``picture-sound-unknown-cue``), a planned event with no
    cue (``picture-sound-missing-cue``), a heard time / pan / level
    off its derived value. Warnings: a delay over 2 s
    (``picture-sound-late-arrival`` -- confirm the director wants
    the sound that late) and a heard level under -60 dB
    (``picture-sound-inaudible``). Returns ``ok``, counts, findings
    (one per code), cue/event counts and the longest delay.
    Structural problems (a plan that is not ok, a malformed cue)
    raise ValueError.
    """
    _picture_sound_validate_plan(plan)
    if cues is not None:
        if not isinstance(cues, (list, tuple)):
            raise ValueError("cues must be a list of cue dicts")
        for i, cue in enumerate(cues):
            if not isinstance(cue, dict) \
                    or not isinstance(cue.get("name"), str) \
                    or not isinstance(cue.get("heard_time_s"),
                                      (int, float)) \
                    or isinstance(cue.get("heard_time_s"), bool):
                raise ValueError("cue %d is not a {name, heard_time_s} "
                                 "dict" % i)
            for key in ("pan", "level_db"):
                if key in cue and (not isinstance(cue[key],
                                                  (int, float))
                                   or isinstance(cue[key], bool)):
                    raise ValueError("cue %d: %s must be a number"
                                     % (i, key))
    findings = {}

    def _add(severity, code, message, hint):
        findings[code] = {"severity": severity, "code": code,
                          "message": message, "hint": hint}

    frame_s = 1.0 / float(plan["fps"])
    events = plan["events"]
    by_name = {}
    for event in events:
        by_name[event["name"]] = event
        again = _picture_sound_event(
            dict(event, _ref_distance_m=float(plan["ref_distance_m"])))
        for key in ("delay_s", "heard_time_s", "pan",
                    "heard_level_db"):
            if abs(again[key] - event[key]) > 1e-6:
                _add("error", "picture-sound-plan",
                     "event %r: stored %s %.6f != derived %.6f"
                     % (event["name"], key, event[key], again[key]),
                     "Rebuild the plan with "
                     "picture_sound_delay_plan; do not hand-edit it.")
                break
        if event["delay_s"] > PICTURE_SOUND_LATE_WARN_S:
            _add("warning", "picture-sound-late-arrival",
                 "event %r is %.1f m away, so its sound arrives "
                 "%.2f s after the picture"
                 % (event["name"], event["distance_m"],
                    event["delay_s"]),
                 "Confirm the director wants the sound that late; "
                 "a close-up sound under a wide shot reads as a "
                 "mistake.")
        if event["heard_level_db"] < PICTURE_SOUND_INAUDIBLE_DB:
            _add("warning", "picture-sound-inaudible",
                 "event %r arrives at %.1f dB, under the %.0f dB "
                 "audibility floor"
                 % (event["name"], event["heard_level_db"],
                    PICTURE_SOUND_INAUDIBLE_DB),
                 "Raise the source level or move the camera closer; "
                 "at this distance the event is felt, not heard.")
    if cues is not None:
        placed = {}
        unknown = []
        for cue in cues:
            if cue["name"] not in by_name:
                unknown.append(cue["name"])
            elif cue["name"] in placed:
                raise ValueError("duplicate cue for event %r"
                                 % cue["name"])
            else:
                placed[cue["name"]] = cue
        if unknown:
            _add("error", "picture-sound-unknown-cue",
                 "cues for unknown events: %s"
                 % ", ".join(sorted(set(unknown))),
                 "Drop the stray cues or add the events to the plan.")
        missing = [name for name in by_name if name not in placed]
        if missing:
            _add("error", "picture-sound-missing-cue",
                 "no cue placed for: %s" % ", ".join(missing),
                 "Place one cue per planned event, at its derived "
                 "heard time.")
        bad_time = []
        bad_pan = []
        bad_level = []
        for name, cue in placed.items():
            event = by_name[name]
            if abs(float(cue["heard_time_s"])
                   - event["heard_time_s"]) > frame_s:
                bad_time.append(
                    "%s heard %.3f s, picture says %.3f s"
                    % (name, cue["heard_time_s"],
                       event["heard_time_s"]))
            if "pan" in cue and abs(float(cue["pan"])
                                    - event["pan"]) > PICTURE_SOUND_PAN_TOL:
                bad_pan.append(
                    "%s pan %.2f, picture says %.2f"
                    % (name, cue["pan"], event["pan"]))
            if "level_db" in cue and abs(
                    float(cue["level_db"])
                    - event["heard_level_db"]) > PICTURE_SOUND_LEVEL_TOL_DB:
                bad_level.append(
                    "%s level %.1f dB, picture says %.1f dB"
                    % (name, cue["level_db"], event["heard_level_db"]))
        if bad_time:
            _add("error", "picture-sound-heard-time",
                 "; ".join(bad_time),
                 "Heard time is picture time + distance / 343 m/s; "
                 "a bang on the flash is wrong by the whole delay.")
        if bad_pan:
            _add("error", "picture-sound-pan",
                 "; ".join(bad_pan),
                 "Pan is the lateral offset over the distance, "
                 "clamped to [-1, 1].")
        if bad_level:
            _add("error", "picture-sound-level",
                 "; ".join(bad_level),
                 "Heard level falls 6 dB per doubling of distance "
                 "from the reference.")
    found = list(findings.values())
    errors = sum(1 for f in found if f["severity"] == "error")
    warnings = sum(1 for f in found if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors, "warnings": warnings,
            "cues": len(cues) if cues is not None else 0,
            "events": len(events), "findings": found,
            "max_delay_s": round(max(e["delay_s"] for e in events), 6),
            "max_heard_time_s": round(
                max(e["heard_time_s"] for e in events), 6)}


def picture_sound_delay_report(plan, cues=None):
    """Report for picture-derived sound: findings, pass/fail, counts
    and the longest delay."""
    result = picture_sound_delay_check(plan, cues)
    return {"plan": plan, "issues": result["findings"],
            "passes": result["ok"], "errors": result["errors"],
            "warnings": result["warnings"],
            "cues": result["cues"], "events": result["events"],
            "max_delay_s": result["max_delay_s"],
            "max_heard_time_s": result["max_heard_time_s"]}


def picture_sound_delay_text(plan, cues=None):
    """Picture-derived sound as readable text — one line per event."""
    rep = picture_sound_delay_report(plan, cues)
    lines = ["picture sound: %d event(s), %.0f m/s, max delay %.3f s"
             % (rep["events"], plan["speed_of_sound_m_s"],
                rep["max_delay_s"])]
    for event in plan["events"]:
        lines.append("  %(name)s: %(distance_m).1f m, seen "
                     "%(picture_time_s).2f s, heard "
                     "%(heard_time_s).2f s (+%(delay_s).3f s), "
                     "pan %(pan)+.2f, %(heard_level_db).1f dB" % event)
    if rep["issues"]:
        lines.append("fails: " + "; ".join(f["message"]
                                           for f in rep["issues"]))
    else:
        lines.append("No findings: every cue is heard when the "
                     "picture says it should be.")
    return "\n".join(lines)
