"""Cadence changes for a picture track without moving the edit clock."""

MAX_WINDOW_PIXELS = 180_000_000
_RATES = {"half": (1, 2), "normal": (1, 1), "double": (2, 1)}


def plan(clip, frames, width, height):
    if "picture_retime" not in clip:
        return ()
    rows = clip["picture_retime"]
    if type(rows) is not list or not 1 <= len(rows) <= 4:
        raise ValueError("picture_retime needs 1–4 segments")
    if (clip.get("reading_hold_frames") or clip.get("reverse_picture")
            or {"picture_freeze", "reframe_9_16", "vector_overlay"} & clip.keys()
            or isinstance(clip.get("grade"), dict) and "auto" in clip["grade"]):
        raise ValueError("picture_retime conflicts with hold, reversal, freeze, reframe, overlay or automatic grade")
    in_at = out_at = 0
    segments = []
    for row in rows:
        if type(row) is not dict or row.keys() != {"frames", "speed"}:
            raise ValueError("picture_retime segments need frames and speed")
        count, mode = row["frames"], row["speed"]
        if (type(mode) is not str or mode not in _RATES
                or type(count) is not int or not 1 <= count <= frames-out_at):
            raise ValueError("picture_retime needs positive frames and half, normal or double speed")
        num, den = _RATES[mode]
        used = (count*num+den-1)//den
        segments.append({"speed": mode,"source_start_frame":in_at,
                         "source_end_frame_exclusive":in_at+used,
                         "start_frame":out_at,"end_frame_exclusive":out_at+count})
        in_at += used
        out_at += count
    if out_at != frames or all(s["speed"] == "normal" for s in segments):
        raise ValueError("picture_retime segments must total the shot and change speed")
    if in_at*width*height > MAX_WINDOW_PIXELS:
        raise ValueError("picture_retime needs a smaller shot or output size")
    return tuple(segments)


def filter_suffix(segments, fps):
    if not segments:
        return ""
    steps = [f",format=yuv420p,split={len(segments)}"
             +"".join(f"[rtin{i}]" for i in range(len(segments)))+";"] if len(segments)>1 else [","]
    clock = f"settb=1/{fps},setpts=N"
    for i, segment in enumerate(segments):
        a,b=segment["source_start_frame"],segment["source_end_frame_exclusive"]
        count=segment["end_frame_exclusive"]-segment["start_frame"]
        prefix=f"[rtin{i}]" if len(segments)>1 else ""
        chain=f"{prefix}trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS"
        if segment["speed"] == "half":
            chain+=(f",settb=1/{fps},setpts=2*N,tpad=stop=1:stop_mode=clone,"
                    f"fps={fps},trim=end_frame={count},{clock}")
        elif segment["speed"] == "double":
            chain+=f",select='not(mod(n,2))',{clock}"
        else:
            chain+=f",{clock}"
        if len(segments)>1:
            chain+=f"[rtout{i}];"
        steps.append(chain)
    if len(segments)>1:
        steps.append("".join(f"[rtout{i}]" for i in range(len(segments)))
                     +f"concat=n={len(segments)}:v=1:a=0,{clock}")
    return "".join(steps)
