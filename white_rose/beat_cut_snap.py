"""Opt-in movement of eligible clip boundaries to measured source beats."""
from fractions import Fraction
from itertools import accumulate

from . import audio_pulse, beat_map
from .beat_cut_review import LESSON, RULE
from .production import integer
from .visual import _number


def options(spec):
    if not isinstance(spec, dict) or set(spec)-{"bpm","max_shift_frames"}:
        raise ValueError("beat_cut_snap accepts bpm and max_shift_frames")
    bpm = _number(spec["bpm"], beat_map.MIN_BPM, beat_map.MAX_BPM) if "bpm" in spec else None
    return bpm, integer(spec.get("max_shift_frames",3),1,6)


def capacity(meta, fps):
    """A local clip must have an explicit single video stream at project FPS."""
    video = [s for s in meta.get("streams",[]) if s.get("codec_type") == "video"]
    try:
        if len(video) != 1 or Fraction(video[0]["avg_frame_rate"]) != fps:
            raise ValueError
        return min(96, int(video[0]["nb_frames"]))
    except (TypeError, ValueError, ZeroDivisionError, KeyError) as error:
        raise ValueError("beat cut snap needs source clips with frame counts at project FPS") from error


def choose(lengths, capacities, beats, limit):
    """Maximize aligned cuts, then minimize moved frames across the whole edit."""
    if len(lengths) != len(capacities) or not all(12 <= n <= c <= 96
                                                 for n,c in zip(lengths,capacities)):
        raise ValueError("source clips are too short for the authored cuts")
    cuts = list(accumulate(lengths))
    beat_set = set(beats)
    states = {0:(0,0,())}
    for index, target in enumerate(cuts):
        choices = [target] if index == len(cuts)-1 else sorted(
            {target} | {b for b in beat_set if abs(b-target) <= limit})
        upcoming = {}
        for b in choices:
            valid = []
            for previous,(neg_aligned,movement,path) in states.items():
                if 12 <= b-previous <= capacities[index]:
                    aligned = index < len(cuts)-1 and b in beat_set
                    valid.append((neg_aligned-int(aligned),movement+abs(b-target),path+(b,)))
            if valid:
                upcoming[b] = min(valid)
        states = upcoming
    if cuts[-1] not in states:
        raise ValueError("no playable cut timeline")
    return states[cuts[-1]][2]


def snap(run, ff, source, fps, shots, capacities, settings):
    bpm, limit = settings
    lengths = [s["frames"] for s in shots]
    original = list(accumulate(lengths))
    proof = audio_pulse.analyze(run,ff,source,fps,original[-1],(.05,"beat_grid",bpm))
    beats = proof["supported_grid_frames"]
    supported = len(beats) >= 3 and proof["onset_support"] >= .6
    cuts = choose(lengths,capacities,beats if supported else [],limit)
    starts = (0,)+cuts[:-1]
    result = [{**s,"frames":b-a} for s,a,b in zip(shots,starts,cuts)]
    return result, {"rule":RULE,"lesson":LESSON,"status":"measured" if supported else "no_supported_beat_grid",
                    "max_shift_frames":limit,"duration_frames":original[-1],
                    "cuts":[{"original_frame":a,"new_frame":b,"delta_frames":b-a}
                            for a,b in zip(original[:-1],cuts[:-1])]}
