"""Executable reading pause from Living Pen's Video Shotcraft rule 7."""
from .production import integer

RULE = "video-shotcraft:7"
LESSON = "https://github.com/kosif199022-jpg/living-pen/blob/715b1cc20ac8b69e0d5b54ecbd67f4d5ed856bf0/teach/repos/video-shotcraft.md"


def frame_count(value, frames, fps):
    """Allow a bounded hold, keeping at least one live frame."""
    return integer(value, 0, min(frames - 1, 2 * fps))


def filter_suffix(active, hold):
    if not hold:
        return ""
    return f",trim=end_frame={active},tpad=stop_mode=clone:stop={hold}"


def evidence(shot, start, frames, hold, fps):
    return {"shot": shot, "rule": RULE, "lesson": LESSON,
            "hold_frames": hold, "hold_seconds": hold / fps,
            "source_anchor_frame": start + frames - hold - 1,
            "start_frame": start + frames - hold, "end_frame_exclusive": start + frames,
            "meets_one_second_reading_pause": hold >= fps}
