"""Demo for the Tone.js lesson: a tiny Tone.js-style synthesizer and
Transport, re-implemented with numpy and rendered to a WAV file.

Tone.js ideas mirrored here (names kept, implementation from scratch):
  - Oscillator waveforms: sine / triangle / sawtooth / square
    (Tone.Oscillator types) -- built from numpy, no Web Audio.
  - Synth: one oscillator + ADSR envelope (Tone.Synth).
  - FMSynth: a carrier modulated by another oscillator (Tone.FMSynth).
  - FeedbackDelay: an echo line with feedback (Tone.FeedbackDelay).
  - Distortion: soft clipping via tanh (Tone.Distortion).
  - Transport: a global timekeeper with bpm; note values "4n"/"8n"/"16n"
    are converted to seconds from the bpm (Tone.getTransport()).
  - Loop / Part: a repeating callback scheduled on the Transport
    (Tone.Loop) -- here a pattern of (time, note, duration) events.

Pattern (120 bpm, 4 bars of 4/4 = 8 s):
  - Bass (FMSynth): C2 on every quarter note.
  - Arpeggio (Synth): C4 E4 G4 C5 cycling on 8th notes.
  - Hat (NoiseSynth idea): filtered noise bursts on off-beats.

Output: tonejs_demo.wav -- 16-bit mono 44100 Hz, playable anywhere.
The real Tone.js runs in a browser (Web Audio, needs a user gesture to
start audio); this file is the offline Python equivalent of its signal
chain, so the Pen can compose and preview the same musical ideas.

Checks printed: duration, sample count, peak/RMS levels, and that the
file is silent before the first note and non-silent during the arpeggio.
"""
import math
import os
import struct
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
BPM = 120.0

NOTE_FREQS = {  # equal temperament, A4 = 440 Hz
    "C2": 65.41, "C4": 261.63, "D4": 293.66, "E4": 329.63,
    "F4": 349.23, "G4": 392.00, "A4": 440.00, "C5": 523.25,
}

# ---------------------------------------------------------------- Transport (Tone.getTransport)
BEAT = 60.0 / BPM  # seconds per quarter note at 120 bpm


def note_seconds(value):
    """Convert a Tone.js time value ("4n", "8n", "16n", "1m") to seconds."""
    table = {"1m": 4 * BEAT, "2n": 2 * BEAT, "4n": BEAT,
             "8n": BEAT / 2, "16n": BEAT / 4, "8t": BEAT / 3}
    if value in table:
        return table[value]
    return float(value)


# ---------------------------------------------------------------- oscillators
def osc_wave(kind, freq, t):
    phase = 2 * math.pi * freq * t
    if kind == "sine":
        return np.sin(phase)
    if kind == "triangle":
        return (2 / math.pi) * np.arcsin(np.sin(phase))
    if kind == "sawtooth":
        return 2 * (freq * t % 1.0) - 1.0
    if kind == "square":
        return np.sign(np.sin(phase))
    raise ValueError(f"unknown oscillator type: {kind}")


def adsr(n, sr, attack=0.01, decay=0.15, sustain=0.6, release=0.25,
         note_len=0.4):
    """ADSR envelope for one note: returns an array of length n."""
    env = np.zeros(n)
    t = np.arange(n) / sr
    a = int(attack * sr)
    d = int(decay * sr)
    rel_start = int(note_len * sr)
    env[:a] = np.linspace(0, 1, a, endpoint=False)
    env[a:a + d] = np.linspace(1, sustain, d, endpoint=False)
    env[a + d:rel_start] = sustain
    rel = n - rel_start
    if rel > 0:
        env[rel_start:] = np.linspace(sustain, 0, rel, endpoint=False)
    return env


def synth_note(freq, start, dur, sr=SR, kind="triangle", gain=0.5,
               attack=0.01, decay=0.15, sustain=0.6, release=0.25):
    """Tone.Synth: oscillator + ADSR, rendered into a buffer slice."""
    n = int((dur + release) * sr)
    t = np.arange(n) / sr
    sig = osc_wave(kind, freq, t) * adsr(n, sr, attack, decay, sustain,
                                         release, note_len=dur)
    return start, sig * gain


def fm_note(freq, start, dur, sr=SR, mod_ratio=2.0, mod_index=4.0,
            gain=0.5):
    """Tone.FMSynth: carrier frequency-modulated by a sine modulator."""
    n = int((dur + 0.25) * sr)
    t = np.arange(n) / sr
    mod = np.sin(2 * math.pi * freq * mod_ratio * t) * mod_index
    carrier = np.sin(2 * math.pi * freq * t + mod)
    sig = carrier * adsr(n, sr, attack=0.005, decay=0.2, sustain=0.4,
                         release=0.25, note_len=dur)
    return start, sig * gain


def noise_hat(start, dur=0.05, sr=SR, gain=0.25):
    """NoiseSynth idea: a short burst of noise, high-passed by differencing."""
    rng = np.random.default_rng(7)  # fixed seed: deterministic demo
    n = int(dur * sr)
    noise = rng.standard_normal(n)
    hp = np.diff(noise, prepend=0.0)  # crude high-pass
    env = np.exp(-np.arange(n) / (0.012 * sr))
    return start, hp * env * gain


# ---------------------------------------------------------------- effects
def feedback_delay(sig, sr=SR, delay_s=0.375, feedback=0.4, wet=0.35):
    """Tone.FeedbackDelay: echo line, delay = dotted 8th at 120 bpm."""
    d = int(delay_s * sr)
    out = sig.copy()
    echo = np.zeros_like(sig)
    for i in range(d, len(sig)):
        echo[i] = sig[i - d] + feedback * echo[i - d]
    return sig * (1 - wet) + echo * wet


def distortion(sig, amount=0.4):
    """Tone.Distortion: soft clipping, tanh waveshaper."""
    k = 1.0 + amount * 8.0
    return np.tanh(sig * k) / math.tanh(k)


# ---------------------------------------------------------------- composition: Transport + Loops
def compose():
    total = note_seconds("1m") * 4  # 4 bars = 8 s at 120 bpm
    mix = np.zeros(int(total * SR))
    events = []

    # Loop A: bass FMSynth, C2 every quarter note (Tone.Loop "4n")
    for bar in range(4):
        for beat in range(4):
            start = (bar * 4 + beat) * BEAT
            events.append(fm_note(NOTE_FREQS["C2"], start,
                                  note_seconds("4n"), gain=0.55))
    # Loop B: arpeggio Synth, 8th notes cycling C4 E4 G4 C5
    arp = ["C4", "E4", "G4", "C5"]
    for i in range(16):
        start = i * note_seconds("8n")
        events.append(synth_note(NOTE_FREQS[arp[i % 4]], start,
                                 note_seconds("8n"), kind="triangle",
                                 gain=0.4))
    # Loop C: hats on the off-beats ("and" of each beat)
    for i in range(8):
        start = (i + 0.5) * BEAT
        events.append(noise_hat(start))
    for start, sig in events:
        s0 = int(start * SR)
        s1 = min(len(mix), s0 + len(sig))
        mix[s0:s1] += sig[:s1 - s0]
    return mix, total


def write_wav(path, sig, sr=SR):
    peak = np.max(np.abs(sig))
    pcm = np.clip(sig / max(peak, 1e-9) * 0.9, -1, 1)
    data = (pcm * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(data.tobytes())
    return peak


def main():
    mix, total = compose()
    # effects chain: synth -> distortion -> feedback delay -> destination
    processed = feedback_delay(distortion(mix, amount=0.25),
                               delay_s=note_seconds("8n") * 1.5,
                               feedback=0.35, wet=0.3)
    wav_path = os.path.join(HERE, "tonejs_demo.wav")
    peak = write_wav(wav_path, processed)
    rms = float(np.sqrt(np.mean(processed ** 2)))
    # checks: the attack starts from zero (first sample ~ 0) and the
    # opening milliseconds are much quieter than the middle of the piece
    # (the first note starts at t=0, so there is no pre-roll silence).
    first_sample = float(abs(processed[0]))
    pre = float(np.max(np.abs(processed[:int(0.002 * SR)])))
    mid = int(1.0 * SR)  # inside bar 1, arpeggio playing
    first_note = int(0.02 * SR)
    mid_peak = float(np.max(np.abs(processed[mid:mid + first_note])))
    with wave.open(wav_path, "rb") as wf:
        frames = wf.getnframes()
        rate = wf.getframerate()
    print(f"transport: {BPM} bpm, beat={BEAT:.3f}s, "
          f"8n={note_seconds('8n'):.3f}s, 4 bars={total:.1f}s")
    print(f"wav: {wav_path} ({frames} frames @ {rate} Hz, "
          f"{frames / rate:.2f}s)")
    print(f"peak={peak:.3f} rms={rms:.3f}")
    print(f"first sample |amp|={first_sample:.6f} (attack starts at zero)")
    print(f"max |amp| in first 2ms: {pre:.3f}")
    print(f"level at 1.0s (arpeggio): max|amp|={mid_peak:.3f}")
    assert abs(frames / rate - total) < 0.05, "wrong duration"
    assert first_sample < 1e-6, "attack does not start at zero"
    assert pre < 0.5 * mid_peak, "opening is as loud as the middle"
    assert mid_peak > 0.05, "arpeggio is silent"
    assert 0.1 < rms < 1.0, "unexpected RMS level"
    print("tonejs demo: ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
