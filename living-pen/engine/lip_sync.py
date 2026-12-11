"""Opt-in voice-energy lip animation for stylized rig characters.

Uses FFmpeg to decode mono PCM; this approximates speaking activity and does
NOT do word/phoneme alignment. Never infers transcript/identity from the audio.
"""
from __future__ import annotations
from array import array
import copy
import math
from pathlib import Path
import shutil
import subprocess
import sys

SAMPLE_RATE = 16000
HOP_HZ = 20


def levels_from_audio(path, max_seconds=600):
    src = Path(path).expanduser().resolve()
    if not src.is_file() or not 0 < src.stat().st_size <= 250_000_000:
        raise ValueError('audio file missing or too large')
    if not shutil.which('ffmpeg'):
        raise RuntimeError('FFmpeg required for voice envelope analysis')
    command = ['ffmpeg','-hide_banner','-nostdin','-v','error','-i',str(src),
               '-vn','-ac','1','-ar',str(SAMPLE_RATE),'-t',str(max_seconds),
               '-f','s16le','-acodec','pcm_s16le','pipe:1']
    try:
        raw = subprocess.run(command, capture_output=True, check=True, timeout=120).stdout
    except subprocess.CalledProcessError as e:
        raise ValueError('audio decode failed') from e
    if not raw:
        raise ValueError('audio has no decoded samples')
    samples = array('h')
    samples.frombytes(raw[:len(raw)//2*2])
    if sys.byteorder != 'little':
        samples.byteswap()
    hop = SAMPLE_RATE // HOP_HZ
    powers = []
    for start in range(0, len(samples), hop):
        seg = samples[start:start+hop]
        rms = math.sqrt(sum(int(x)*int(x) for x in seg)/len(seg))/32768
        powers.append(rms)
    # A robust speech-like peak avoids a rare spike dominating all animation.
    sorted_levels = sorted(powers)
    peak = sorted_levels[min(len(sorted_levels)-1, int(.96*(len(sorted_levels)-1)))]
    if peak < .0025:
        return [0.0]*len(powers)
    floor = max(.003, peak*.09)
    normalized = [min(1., max(0., (p-floor)/(peak-floor))**.65) for p in powers]
    # Two-sided smoothing prevents distracting lip flicker.
    smooth=[]
    for i, level in enumerate(normalized):
        prev = normalized[i-1] if i else 0
        nxt = normalized[i+1] if i+1 < len(normalized) else 0
        smooth.append(round(.20*prev + .60*level + .20*nxt, 5))
    return smooth


def value_at(levels, seconds):
    if seconds < 0 or not math.isfinite(seconds):
        raise ValueError('invalid voice timeline')
    index = int(seconds*HOP_HZ)
    return levels[index] if index < len(levels) else 0.0


def apply_lipsync(shots, levels, max_keys=64):
    """Map global voice intensity to per-shot normalized Keyframes.

    Only director2d/ik2d shots are modified; existing mouth keys are preserved
    by rejecting conflicts (caller can opt out of automatic synchronization).
    """
    if not isinstance(levels,list) or not levels or not 2 <= max_keys <= 64:
        raise ValueError('invalid voice levels or keyframe limit')
    if not all(isinstance(v,(float,int)) and math.isfinite(v) and 0 <= v <= 1 for v in levels):
        raise ValueError('invalid voice energy value')
    updated = copy.deepcopy(shots)
    cursor = 0.0
    processed=0
    for shot in updated:
        dur = float(shot['duration'])
        recipe = shot.get('recipe', {})
        actor = recipe.get('actor', {})
        if recipe.get('mode') == 'director2d' and actor.get('rig') == 'ik2d':
            if actor.get('mouth_keys') is not None:
                raise ValueError('automatic lip sync conflicts with existing manual mouth keys')
            count = min(max_keys, max(2, math.ceil(dur*HOP_HZ)+1))
            actor['mouth_keys'] = [
                {'t': round(i/(count-1),7),
                 'value': round(value_at(levels,cursor+dur*i/(count-1)),5),
                 'ease': 'linear'}
                for i in range(count)]
            processed+=1
        cursor += dur
    return updated, {'method':'voice_rms_envelope','timeline_hz':HOP_HZ,
                     'processed_shots':processed,'phoneme_alignment':False}


# --- Energy-tier + phoneme-hint mouth shapes (from-scratch model) ---
# Nine generic mouth shapes; audio energy picks how open, an optional
# phoneme hint picks the family. No transcript is inferred here: the
# caller supplies hints only when it already has aligned text.
MOUTH_SHAPES = ("rest", "closed", "teeth", "tongue", "wide",
                "open", "wide_open", "round", "pucker")
_PHONEME_FAMILY = {}
for _fam, _sounds in {
    "closed": "mbp", "teeth": "fv", "tongue": "l",
    "wide": "eisztdnkg", "round": "o", "pucker": "uw",
}.items():
    for _s in _sounds:
        _PHONEME_FAMILY[_s] = _fam
_PHONEME_FAMILY["a"] = "open"


def energy_tier(energy):
    """0 silent, 1 low, 2 mid, 3 high for a normalized 0..1 level."""
    if not isinstance(energy, (int, float)) or not math.isfinite(energy) \
            or not 0 <= energy <= 1:
        raise ValueError('energy must be a finite number in 0..1')
    if energy < 0.08:
        return 0
    if energy < 0.40:
        return 1
    if energy < 0.75:
        return 2
    return 3


def mouth_shape_for(energy, phoneme=None):
    """Pick one of MOUTH_SHAPES from energy tier + optional phoneme hint.

    Silence always rests; bilabial closures (m/b/p) stay closed at any
    audible tier; open vowels widen with tier; other families hold.
    Unknown phoneme hints are an error, never silently guessed.
    """
    tier = energy_tier(energy)
    if tier == 0:
        return "rest"
    if phoneme is None:
        return ("wide", "open", "wide_open")[tier - 1]
    if not isinstance(phoneme, str) or len(phoneme) != 1 \
            or phoneme.lower() not in _PHONEME_FAMILY:
        raise ValueError(f'unknown phoneme hint: {phoneme!r}')
    family = _PHONEME_FAMILY[phoneme.lower()]
    if family == "open":
        return ("open", "open", "wide_open")[tier - 1]
    return family


def mouth_crossfade_plan(cues, fps=24, fade_frames=2):
    """Dual-layer crossfade weights for timed mouth-shape cues.

    cues: [(start_seconds, shape), ...] sorted, first at 0. Returns one
    entry per frame up to the last cue's frame (inclusive): a dict of
    shape -> weight summing to 1, blending over fade_frames after each
    cue change so sprites never pop.
    """
    if not cues or not isinstance(fps, (int, float)) or fps <= 0 \
            or not isinstance(fade_frames, int) or fade_frames < 0:
        raise ValueError('need cues, positive fps, fade_frames >= 0')
    starts = []
    for start, shape in cues:
        if shape not in MOUTH_SHAPES or not math.isfinite(start) or start < 0:
            raise ValueError(f'bad cue: {(start, shape)!r}')
        starts.append((round(start * fps), shape))
    if starts[0][0] != 0 or any(b[0] <= a[0] for a, b in zip(starts, starts[1:])):
        raise ValueError('cues must start at 0 and strictly increase')
    plan = []
    for frame in range(starts[-1][0] + 1):
        idx = max(i for i, (f, _) in enumerate(starts) if f <= frame)
        shape = starts[idx][1]
        since = frame - starts[idx][0]
        if idx and fade_frames and since < fade_frames:
            w = (since + 1) / (fade_frames + 1)
            prev = starts[idx - 1][1]
            entry = {prev: round(1 - w, 6), shape: round(w, 6)} \
                if prev != shape else {shape: 1.0}
        else:
            entry = {shape: 1.0}
        plan.append(entry)
    return plan
