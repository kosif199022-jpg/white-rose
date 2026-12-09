"""Author a moving square-pixel crop for 9:16 imported clips."""


def _pair(point):
    if (not isinstance(point,list) or len(point)!=2
            or any(type(v) not in (int,float) or not 0 <= v <= 1 for v in point)):
        raise ValueError("reframe_9_16 requires [x,y] anchors between 0 and 1")
    return [float(v) for v in point]


def prepare(options, width, height, active_frames):
    if width*16!=height*9:
        raise ValueError("reframe_9_16 requires an exact 9:16 output")
    if not isinstance(options,dict) or set(options) not in ({"from"},{"from","to"}):
        raise ValueError("reframe_9_16 needs from and optional to anchors")
    start=_pair(options["from"])
    end=_pair(options["to"]) if "to" in options else start.copy()
    if start!=end and active_frames<2:
        raise ValueError("reframe_9_16 pan needs at least two active frames")
    return {"mode":"vertical_fill","from":start,"to":end,"active_frames":active_frames,
            "easing":"smoothstep","space":"fraction_of_crop_travel"}


def crop_filter(plan):
    # 18x32 units keep the exact portrait ratio on even, chroma-safe boundaries.
    # Coordinates are fractions of remaining travel, not guessed subject positions.
    units="floor(min(iw/18,ih/32))"
    def axis(start,end,remaining):
        start_txt=format(start,'.9f')
        if start==end:
            expr=start_txt
        else:
            t=f"min(n/{plan['active_frames']-1},1)"
            expr=f"({start_txt}+({end-start:.9f})*{t}*{t}*(3-2*{t}))"
        return f"2*floor({remaining}*{expr}/2)"
    x=axis(plan["from"][0],plan["to"][0],"(iw-ow)")
    y=axis(plan["from"][1],plan["to"][1],"(ih-oh)")
    return f",crop=w='18*{units}':h='32*{units}':x='{x}':y='{y}'"
