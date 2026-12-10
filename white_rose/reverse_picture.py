"""Clip-local frame reversal after normalization, without editing the sound."""
MAX_FRAME_PIXELS = 64_000_000


def enabled(spec, width, height, frames, hold):
    value = spec.get("reverse_picture", False)
    if type(value) is not bool:
        raise ValueError("reverse_picture must be boolean")
    if value and hold:
        raise ValueError("reverse_picture cannot combine with a reading hold on the same clip")
    if value and (frames < 2 or frames*width*height > MAX_FRAME_PIXELS):
        raise ValueError("reverse_picture needs at least two frames and a smaller window or output")
    return value


def filter_suffix(frames):
    """Buffer only the requested, already resized yuv420p segment."""
    return f",trim=end_frame={frames},format=yuv420p,reverse,setpts=PTS-STARTPTS"
