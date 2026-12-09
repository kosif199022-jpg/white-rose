"""Sequence-local dips that do not overlap, remove, or retime frames."""
from .production import integer


def compile_dips(spec, clip_frames):
    """Return incoming/outgoing lengths and evidence in cut order."""
    if not isinstance(spec,list) or len(spec)>len(clip_frames)-1:
        raise ValueError("transitions must be a list with at most one dip per cut")
    by_cut={}
    for item in spec:
        if not isinstance(item,dict) or set(item)!={"after_shot","type","frames"}:
            raise ValueError("transition needs after_shot, type and frames")
        cut=integer(item["after_shot"],1,len(clip_frames)-1)
        if item["type"]!="dip_black" or cut in by_cut:
            raise ValueError("expected unique dip_black transitions")
        by_cut[cut]=integer(item["frames"],2,30)
    windows=[]
    at=0
    reports=[]
    for i,count in enumerate(clip_frames):
        incoming,outgoing=by_cut.get(i,0),by_cut.get(i+1,0)
        if incoming+outgoing>=count:
            raise ValueError("transition would consume the entire shot")
        windows.append((incoming,outgoing))
        at+=count
        if outgoing:
            reports.append({"type":"dip_black","after_shot":i+1,"cut_frame":at,
                            "start_frame":at-outgoing,"end_frame_exclusive":at+outgoing,
                            "frames_per_side":outgoing,"duration_preserved":True})
    return windows,reports


def filter_suffix(frame_count,incoming,outgoing):
    """All filter arguments come from bounded integers and a fixed color."""
    filters=[]
    if incoming:
        filters.append(f"fade=t=in:s=0:n={incoming-1}:color=black")
    if outgoing:
        filters.append(f"fade=t=out:s={frame_count-outgoing}:n={outgoing-1}:color=black")
    return "".join(","+f for f in filters)
