"""Sample-aligned two-WAV music transition at an authored picture cut."""
from array import array
import hashlib
from math import cos, pi, sin
from pathlib import Path
import sys
import wave

from . import local_edit
from .production import integer

RATE = 48_000


def _wav(path, count, *, read=False):
    try:
        with wave.open(path, "rb") as w:
            channels, width, rate, size, kind, _ = w.getparams()
            if channels not in (1,2) or width != 2 or rate != RATE or kind != "NONE":
                raise ValueError("sound_crossfade needs mono/stereo 48 kHz PCM16 WAV")
            if size != count:
                raise ValueError(f"sound_crossfade source lengths must match the cut; expected {count} samples, found {size}")
            if not read:
                return channels
            raw = w.readframes(count)
    except (EOFError, wave.Error) as exc:
        raise ValueError("sound_crossfade received an invalid WAV") from exc
    if len(raw) != channels*count*2:
        raise ValueError("truncated sound_crossfade WAV")
    pcm = array("h")
    pcm.frombytes(raw)
    if sys.byteorder != "little":
        pcm.byteswap()
    return channels, pcm, hashlib.sha256(raw).hexdigest()


def prepare(spec, root, shot_frames, fps):
    if not isinstance(spec, dict) or set(spec) != {"first", "second", "after_shot", "overlap_ms"}:
        raise ValueError("sound_crossfade needs first, second, after_shot and overlap_ms")
    try:
        after = integer(spec["after_shot"], 0, len(shot_frames)-2)
        overlap = integer(spec["overlap_ms"], 10, 500) * 48
    except ValueError as exc:
        raise ValueError(f"sound_crossfade: {exc}") from exc
    cut_frame = sum(shot_frames[:after+1])
    cut = round(cut_frame*RATE/fps)
    total = round(sum(shot_frames)*RATE/fps)
    start, end = cut-overlap//2, cut+overlap//2
    if start < 0 or end > total:
        raise ValueError("sound_crossfade overlap extends beyond picture")
    sources = [local_edit.input_file(spec[k], root, {".wav"}) for k in ("first", "second")]
    channels = [_wav(sources[0], end), _wav(sources[1], total-start)]
    if sources[0] == sources[1] or channels[0] != channels[1]:
        raise ValueError("sound_crossfade needs two distinct WAVs with matching channel counts")
    return {"sources": sources, "channels": channels[0], "cut_frame": cut_frame,
            "cut_sample":cut, "start":start, "end":end, "total":total}


def mix(plan, target):
    ch,start,end,total = (plan[k] for k in ("channels","start","end","total"))
    a_ch,a,a_sha = _wav(plan["sources"][0], end, read=True)
    b_ch,b,b_sha = _wav(plan["sources"][1], total-start, read=True)
    if a_ch != ch or b_ch != ch:
        raise ValueError("sound_crossfade channel count changed")
    overlap = end-start
    previous = a[(start-1)*ch:start*ch] if start else None
    max_step = 0
    for i in range(overlap):
        theta = (pi/2)*i/(overlap-1)
        wa, wb = cos(theta), sin(theta)
        base = (start+i)*ch
        for c in range(ch):
            value = round(a[base+c]*wa + b[i*ch+c]*wb)
            if not -32768 <= value <= 32767:
                raise ValueError("sound_crossfade would clip during overlap; lower input gain")
            a[base+c] = value
            if previous is not None:
                max_step = max(max_step, abs(value-previous[c]))
        previous = a[base:base+ch]
    tail = b[overlap*ch:]
    if tail:
        max_step = max(max_step, *(abs(tail[c]-previous[c]) for c in range(ch)))
    a.extend(tail)
    if sys.byteorder != "little":
        a.byteswap()
    pcm = a.tobytes()
    with Path(target).open("xb") as f, wave.open(f,"wb") as w:
        w.setparams((ch,2,RATE,0,"NONE","not compressed"))
        w.writeframes(pcm)
    return {"type":"equal_power_crossfade","channels":ch,"sample_rate":RATE,"sample_count":total,
            "cut_frame":plan["cut_frame"],"cut_sample":plan["cut_sample"],
            "overlap_samples":[start,end],"curve":"quarter_sine",
            "mix_pcm_sha256":hashlib.sha256(pcm).hexdigest(),"input_pcm_sha256":[a_sha,b_sha],
            "max_step_in_join_pcm":max_step,"preserves_original_audio_packets":False}
