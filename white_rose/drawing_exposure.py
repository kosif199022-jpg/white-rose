"""Hold authored drawing poses for an integer number of output frames."""


def compile_exposure(spec, frames):
    message = ("drawing_exposure requires 1–16 increasing, zero-based frame keys "
               "starting at 0, with an integer step from 1 to 8")
    if not isinstance(spec, list) or not 1 <= len(spec) <= 16:
        raise ValueError(message)
    segments = []
    for entry in spec:
        if not isinstance(entry, dict) or set(entry) != {"frame", "step"}:
            raise ValueError(message)
        start, step = entry["frame"], entry["step"]
        if (type(start) is not int or not 0 <= start < frames
                or type(step) is not int or not 1 <= step <= 8
                or (segments and start <= segments[-1]["frame"])
                or (not segments and start != 0)):
            raise ValueError(message)
        segments.append({"frame": start, "step": step})

    anchors = []
    for i, segment in enumerate(segments):
        start, step = segment["frame"], segment["step"]
        end = segments[i + 1]["frame"] if i + 1 < len(segments) else frames
        anchors.extend(start + (frame - start) // step * step for frame in range(start, end))
    return anchors, {"segments": segments, "drawing_updates": len(set(anchors)),
                     "video_frames": frames}
