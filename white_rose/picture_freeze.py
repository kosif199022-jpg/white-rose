"""Frame-accurate in-place picture holds. The edit clock keeps running."""


def window(clip, frames, *, hold=0, backwards=False):
    if "picture_freeze" not in clip:
        return None
    spec = clip["picture_freeze"]
    if not isinstance(spec, dict) or spec.keys() != {"at_frame", "frames"}:
        raise ValueError("picture_freeze needs at_frame and frames")
    at, count = spec["at_frame"], spec["frames"]
    if (type(at) is not int or type(count) is not int or at < 0
            or not 2 <= count <= 90 or at + count > frames):
        raise ValueError("picture_freeze needs 2–90 frames inside its shot")
    if hold or backwards:
        raise ValueError("picture_freeze cannot combine with a reading hold or reversal")
    return at, at+count


def filter_suffix(placement):
    if placement is None:
        return ""
    lo, hi = placement
    return (",format=yuv420p,split=2[frmain][frref];[frmain][frref]"
            f"freezeframes=first={lo}:last={hi-1}:replace={lo}")
