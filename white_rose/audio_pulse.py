"""Bounded transient cues from project audio for an opt-in exposure accent."""
from array import array
from math import ceil, sqrt
from pathlib import Path
from statistics import median
import sys

from . import beat_map
from .visual import _number

RATE=16000


def read_options(spec):
    if not isinstance(spec,dict) or set(spec)-{"strength","mode","bpm"}:
        raise ValueError("audio_pulse accepts strength, mode and optional bpm")
    mode=spec.get("mode","transient")
    if mode not in ("transient","beat_grid"):
        raise ValueError("audio_pulse mode must be transient or beat_grid")
    if "bpm" in spec and mode!="beat_grid":
        raise ValueError("bpm is only valid in beat_grid mode")
    bpm=_number(spec["bpm"],beat_map.MIN_BPM,beat_map.MAX_BPM) if "bpm" in spec else None
    return _number(spec.get("strength",.08),.01,.10 if mode=="beat_grid" else .16),mode,bpm


def beat_pulses(samples, fps, frames, strength, bpm):
    """Apply accents only where the local rhythm grid has audible onset support."""
    beats, tempo, observed=beat_map.track_beats(samples,RATE,bpm=bpm)
    # A shuffled or isolated knock is not enough evidence for repeated lighting.
    supported=[t for t in beats if any(abs(t-o)<=.048 for o in observed)]
    confidence=len(supported)/len(beats) if beats else 0.
    limit=max(1,ceil(fps*.42))
    marks=[]
    if len(supported)>=3 and confidence>=.6:
        for t in supported:
            f=round(t*fps)
            if 0<=f<frames and (not marks or f-marks[-1]>=limit):
                marks.append(f)
    return {"onset_frames":marks,"frames_per_pulse":max(2,ceil(fps*.15)),
            "strength":strength,"pixels_adjusted":bool(marks),"method":"beat_grid",
            "beat_bpm":tempo if marks else None,"bpm_source":"provided" if bpm is not None else "estimated",
            "grid_frames":sorted({round(t*fps) for t in beats if 0<=round(t*fps)<frames}),
            "supported_grid_frames":sorted({round(t*fps) for t in supported if 0<=round(t*fps)<frames}),
            "grid_bpm":tempo,
            "onset_support":round(confidence,3)}


def analyze(run, ff, source, fps, frames, options):
    """Read bounded mono PCM, then apply only the requested accent method."""
    strength,mode,bpm=options
    demuxer="wav" if Path(source).suffix.lower()==".wav" else "mov"
    raw=run(ff,["-v","error","-nostdin","-protocol_whitelist","file","-f",demuxer,
                "-i",str(source),"-map","0:a:0","-vn","-sn","-dn","-t",f"{frames/fps:.9f}",
                "-ac","1","-ar",str(RATE),"-f","s16le","-"],stdout=True,timeout=25)
    samples=array("h")
    samples.frombytes(raw)
    if sys.byteorder!="little": samples.byteswap()
    if not samples: raise ValueError("audio_pulse requires decodable audio samples")
    if mode=="beat_grid":
        return beat_pulses([sample/32768 for sample in samples],fps,frames,strength,bpm)
    levels=[]
    for f in range(frames):
        chunk=samples[f*RATE//fps:(f+1)*RATE//fps]
        levels.append(sqrt(sum(n*n for n in chunk)/len(chunk))/32768 if chunk else 0.)
    hold=max(2,ceil(fps*.15))
    spacing=max(hold+1,ceil(fps*.45))
    marks=[]
    for f,level in enumerate(levels):
        prior=levels[max(0,f-round(.3*fps)):f]
        floor=median(prior) if prior else 0.
        previous=levels[f-1] if f else 0.
        if ((not marks or f-marks[-1]>=spacing) and level>=.045
                and level>=2.3*floor and level-previous>=.04):
            marks.append(f)
    return {"onset_frames":marks,"frames_per_pulse":hold,"strength":strength,
            "pixels_adjusted":bool(marks),"method":"mono_rms_rise"}


def filter_suffix(proof, start, frames):
    """Only fixed grammar and checked, numeric values enter the FFmpeg expression."""
    if proof is None: return ""
    hold=proof["frames_per_pulse"]
    parts=[]
    for f in proof["onset_frames"]:
        n=f-start
        if n<frames and n+hold>0:
            parts.append(f"if(between(n,{n},{n+hold-1}),1-(n-({n}))/{hold},0)")
    if not parts: return ""
    expr=f"{proof['strength']:.6f}*("+"+".join(parts)+")"
    return f",eq=brightness='{expr}':eval=frame"
