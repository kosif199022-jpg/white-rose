"""Sequence-local color dips that do not overlap, remove, or retime frames."""
import re

from .production import integer

_RGB = re.compile(r"#[0-9a-fA-F]{6}")
_EMPTY = (0, "black")


def compile_dips(spec, clip_frames):
    """Return incoming/outgoing (length, color) pairs and evidence in cut order."""
    if not isinstance(spec,list) or len(spec)>len(clip_frames)-1:
        raise ValueError("transitions must be a list with at most one dip per cut")
    by_cut={}
    for item in spec:
        if not isinstance(item,dict) or not {"after_shot","type","frames"} <= item.keys():
            raise ValueError("transition needs after_shot, type and frames")
        cut=integer(item["after_shot"],1,len(clip_frames)-1)
        if cut in by_cut:
            raise ValueError("expected unique transitions")
        kind=item["type"]
        fields={"after_shot","type","frames"}
        if kind=="dip_black" and set(item)==fields:
            color="black"
        elif kind=="dip_color" and set(item)==fields|{"color"}:
            raw=item["color"]
            if not isinstance(raw,str) or not _RGB.fullmatch(raw):
                raise ValueError("dip_color expects #RRGGBB")
            color="0x"+raw[1:].lower()
        else:
            raise ValueError("expected dip_black or dip_color with a color")
        by_cut[cut]=(integer(item["frames"],2,30),color)
    windows=[]
    at=0
    reports=[]
    for i,count in enumerate(clip_frames):
        incoming,outgoing=by_cut.get(i,_EMPTY),by_cut.get(i+1,_EMPTY)
        if incoming[0]+outgoing[0]>=count:
            raise ValueError("transition would consume the entire shot")
        windows.append((incoming,outgoing))
        at+=count
        length,color=outgoing
        if length:
            proof={"type":"dip_black" if color=="black" else "dip_color","after_shot":i+1,
                   "cut_frame":at,"start_frame":at-length,"end_frame_exclusive":at+length,
                   "frames_per_side":length,"duration_preserved":True}
            if color!="black":
                proof["color"]="#"+color[2:]
            reports.append(proof)
    return windows,reports


def filter_suffix(frame_count,incoming,outgoing):
    """Filter args come only from bounded integers and normalized color tokens."""
    filters=[]
    length,color=incoming
    if length:
        filters.append(f"fade=t=in:s=0:n={length-1}:color={color}")
    length,color=outgoing
    if length:
        filters.append(f"fade=t=out:s={frame_count-length}:n={length-1}:color={color}")
    return "".join(","+f for f in filters)
