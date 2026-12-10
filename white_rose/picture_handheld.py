"""Bounded handheld crop derived from a two-frequency motion model."""
import math


def plan(shot, width, height, fps):
    if "picture_handheld" not in shot:
        return None
    spec = shot["picture_handheld"]
    if not isinstance(spec, dict) or set(spec) - {"strength", "pace"} or "strength" not in spec:
        raise ValueError("picture_handheld needs strength and optionally pace")
    strength, pace = spec["strength"], spec.get("pace", "calm")
    if type(strength) not in (int, float) or not .005 <= strength <= .045:
        raise ValueError("picture_handheld strength must be .005–.045")
    if pace not in ("calm", "active"):
        raise ValueError("picture_handheld pace must be calm or active")
    if shot.get("reading_hold_frames", 0) or any(
        k in shot for k in ("reverse_picture", "picture_freeze", "picture_retime")
    ):
        raise ValueError("picture_handheld cannot be combined with picture timing effects")
    # A shared crop fraction keeps the displayed aspect ratio effectively intact.
    mx = max(2, math.ceil(width * strength))
    my = max(2, math.ceil(height * strength))
    return {"pace": pace, "fps": fps, "width": width, "height": height,
            "margin_px": [mx, my], "strength": strength}


def filter_suffix(spec):
    if spec is None:
        return ""
    w,h = spec["width"], spec["height"]
    mx,my = spec["margin_px"]
    t = f"(n/{spec['fps']})"
    # Cap the secondary frequencies below Nyquist even at 12 fps.
    fx,fy = (1.05,1.29) if spec["pace"] == "calm" else (1.55,1.76)

    def axis(m, f, mult, phase, extra):
        a,b = 2*math.pi*f,2*math.pi*f*mult
        return f"{m}+{m}*(0.6*sin({a:.10f}*{t}+{phase})+0.4*sin({b:.10f}*{t}+{extra}))"

    return (f",crop={w-2*mx}:{h-2*my}:x='{axis(mx,fx,2.7,0,1.3)}'"
            f":y='{axis(my,fy,3.1,.7,2.1)}':exact=1,scale={w}:{h}:flags=bicubic,setsar=1")
