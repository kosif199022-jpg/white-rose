"""Compare authored cuts to onset-supported beats in the delivered soundtrack."""
from . import audio_pulse, beat_map
from .production import integer
from .visual import _number

RULE = "video-shotcraft:11"
LESSON = "https://github.com/kosif199022-jpg/living-pen/blob/715b1cc20ac8b69e0d5b54ecbd67f4d5ed856bf0/teach/repos/video-shotcraft.md"


def options(spec):
    if not isinstance(spec, dict) or set(spec) - {"bpm", "tolerance_frames"}:
        raise ValueError("beat_cut_review accepts bpm and tolerance_frames")
    bpm = _number(spec["bpm"], beat_map.MIN_BPM, beat_map.MAX_BPM) if "bpm" in spec else None
    return bpm, integer(spec.get("tolerance_frames",1), 0, 3)


def report(run, ff, video, fps, frames, ranges, sound, review):
    bpm, tolerance = review
    base = {"rule":RULE,"lesson":LESSON,"tolerance_frames":tolerance,
            "analysis_source":"exported_soundtrack","retimed":False,"cuts":[]}
    cuts = [r["start_frame"] for r in ranges[1:]]
    if not cuts:
        return {**base,"status":"no_cuts"}
    if not sound:
        return {**base,"status":"no_soundtrack"}
    measured = audio_pulse.analyze(run,ff,video,fps,frames,(.05,"beat_grid",bpm))
    support = measured["supported_grid_frames"]
    if len(support) < 3 or measured["onset_support"] < .6:
        return {**base,"status":"no_supported_beat_grid",
                "onset_support":measured["onset_support"]}
    results = []
    for cut in cuts:
        nearest = min(support,key=lambda b:(abs(cut-b),b))
        delta = cut-nearest
        results.append({"cut_frame":cut,"nearest_supported_beat_frame":nearest,
                        "delta_frames":delta,"aligned":abs(delta)<=tolerance})
    return {**base,"status":"measured","cuts":results,"beat_bpm":measured["grid_bpm"],
            "bpm_source":"provided" if bpm is not None else "estimated",
            "onset_support":measured["onset_support"],"supported_beat_frames":support,
            "aligned_count":sum(r["aligned"] for r in results)}
