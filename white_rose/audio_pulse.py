"""Bounded transient cues from project audio for an opt-in exposure accent."""
from array import array
from math import ceil, sqrt
from pathlib import Path
from statistics import median
import sys

from .visual import _number

RATE=16000


def read_options(spec):
    if not isinstance(spec,dict) or set(spec)-{"strength"}:
        raise ValueError("audio_pulse accepts only strength")
    return _number(spec.get("strength",.08),.01,.16)


def analyze(run, ff, source, fps, frames, strength):
    """Read mono PCM in video-frame buckets; identify energy rises, not BPM."""
    demuxer="wav" if Path(source).suffix.lower()==".wav" else "mov"
    raw=run(ff,["-v","error","-nostdin","-protocol_whitelist","file","-f",demuxer,
                "-i",str(source),"-map","0:a:0","-vn","-sn","-dn","-t",f"{frames/fps:.9f}",
                "-ac","1","-ar",str(RATE),"-f","s16le","-"],stdout=True,timeout=25)
    samples=array("h")
    samples.frombytes(raw)
    if sys.byteorder!="little": samples.byteswap()
    if not samples: raise ValueError("audio_pulse requires decodable audio samples")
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
