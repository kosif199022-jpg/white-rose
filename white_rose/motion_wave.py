"""Frame-addressable motion-graphics ribbons in local scene coordinates."""
import math
import re


def _number(value, low, high):
    if type(value) not in (int, float) or not low <= value <= high:
        raise ValueError("motion_wave number out of range")
    return float(value)


def prepare(spec, width, height, frames):
    required = {"center_y","amplitude","wavelength","cycles","spacing","colors"}
    optional = {"opacity","thickness"}
    if not isinstance(spec,dict) or not required <= spec.keys() <= required | optional:
        raise ValueError("motion_wave needs center_y, amplitude, wavelength, cycles, spacing and colors")
    colors = spec["colors"]
    if (not isinstance(colors,list) or not 1 <= len(colors) <= 6
            or any(not isinstance(c,str) or not re.fullmatch(r"#[0-9a-fA-F]{6}",c) for c in colors)):
        raise ValueError("motion_wave needs one to six hex colors")
    cycles = spec["cycles"]
    thickness = spec.get("thickness",2)
    if (type(cycles) is not int or not 1 <= cycles <= min(4,frames//4)
            or type(thickness) is not int or not 1 <= thickness <= min(12,height//4)):
        raise ValueError("motion_wave cycle count or thickness out of range")
    center = _number(spec["center_y"],0,height-1)
    amp = _number(spec["amplitude"],0,height/3)
    wave = _number(spec["wavelength"],8,2*width)
    space = _number(spec["spacing"],0,height-1)
    opacity = _number(spec.get("opacity",.75),.05,1)
    margin = amp + thickness + (len(colors)-1)*space/2
    if center-margin < 0 or center+margin > height-1:
        raise ValueError("motion_wave would extend outside its scene")
    try:
        from PIL import Image, ImageDraw
    except ImportError as exc:
        raise ValueError("motion_wave requires Pillow") from exc
    info = {"center_y":center,"amplitude":amp,"wavelength":wave,"cycles":cycles,
            "spacing":space,"colors":[c.lower() for c in colors],"opacity":opacity,
            "thickness":thickness,"video_frames":frames}
    return info, Image, ImageDraw


def apply(pixels, width, height, frame, prepared):
    info, image, draw = prepared
    rgb = image.frombytes("RGB",(width,height),bytes(pixels))
    canvas = draw.Draw(rgb,"RGBA")
    theta = -math.tau * ((info["cycles"]*frame) % info["video_frames"]) / info["video_frames"]
    half = (len(info["colors"])-1)/2
    for i,color in enumerate(info["colors"]):
        base = info["center_y"] + (i-half)*info["spacing"]
        points = [(x,round(base+info["amplitude"]*math.sin(math.tau*x/info["wavelength"]+theta+i*0.7)))
                  for x in range(width)]
        ink = tuple(bytes.fromhex(color[1:])) + (round(info["opacity"]*255),)
        canvas.line(points,fill=ink,width=info["thickness"])
    return rgb.tobytes()
