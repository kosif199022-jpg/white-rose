"""Picture-only transitions that never remove or retime the edit."""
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

_DIRECTIONS = {"from_left":"X/(W-1)", "from_right":"1-X/(W-1)",
               "from_top":"Y/(H-1)", "from_bottom":"1-Y/(H-1)"}


def compile_picture(spec, clip_frames):
    """Split dips and opening blends; the blend occupies only the incoming shot."""
    if not isinstance(spec,list) or len(spec)>len(clip_frames)-1:
        raise ValueError("transitions must be a list with at most one transition per cut")
    ordinary=[]
    blends={}
    seen=set()
    for item in spec:
        if not isinstance(item,dict) or not {"after_shot","type","frames"} <= item.keys():
            raise ValueError("transition needs after_shot, type and frames")
        cut=integer(item["after_shot"],1,len(clip_frames)-1)
        if cut in seen:
            raise ValueError("expected unique transitions")
        seen.add(cut)
        kind=item["type"]
        fields={"type","after_shot","frames"}
        if kind=="wipe":
            if (set(item)!=fields|{"direction"} or not isinstance(item["direction"],str)
                    or item["direction"] not in _DIRECTIONS):
                raise ValueError("wipe direction must be from_left, from_right, from_top or from_bottom")
        elif kind=="dissolve":
            if set(item)!=fields:
                raise ValueError("dissolve expects only after_shot and frames")
        else:
            ordinary.append(item)
            continue
        blends[cut]={"type":kind,"frames":integer(item["frames"],3,30)}
        if kind=="wipe":
            blends[cut]["direction"]=item["direction"]
    dips, proofs=compile_dips(ordinary,clip_frames)
    for cut,blend in blends.items():
        n=blend["frames"]
        if n+dips[cut][1][0]>=clip_frames[cut]:
            raise ValueError("opening blend and outgoing transition would consume the entire shot")
        start=sum(clip_frames[:cut])
        proofs.append({**blend,"after_shot":cut,"cut_frame":start,
                       "start_frame":start,"end_frame_exclusive":start+n,
                       "outgoing_plate_frame":start-1,"duration_preserved":True})
    return dips,blends,sorted(proofs,key=lambda r:r["cut_frame"])


def opening_blend_filter(prior_count, fps, blend):
    last=(blend["frames"]-1)/fps
    if blend["type"]=="dissolve":
        t=f"(T/{last:.12f})"
        # The easing begins and ends with zero slope; endpoint guards keep the
        # expression bounded and choose a single source after the transition.
        q=f"({t}*{t}*(3-2*{t}))"
    else:
        x=_DIRECTIONS[blend["direction"]]
        # A 2.5%-wide feather travels from offscreen to offscreen.
        q=f"clip((T/{last:.12f}*1.025-({x}))/0.025,0,1)"
    mix=f"if(lte(T,0.000000001),B,if(gte(T,{last-1e-8:.12f}),A,A*{q}+B*(1-{q})))"
    return (f"[1:v]trim=start_frame={prior_count-1}:end_frame={prior_count},setpts=PTS-STARTPTS[plate];"
            f"[0:v][plate]blend=all_expr='{mix}':eof_action=repeat:repeatlast=1[video]")
