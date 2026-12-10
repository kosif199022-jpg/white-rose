"""Composited camera apertures for an already normalized picture track."""

from hashlib import sha256

MASK_NAME = "pov-overlay.png"
FILTER = "overlay=eof_action=repeat:repeatlast=1:format=yuv420:alpha=straight"


def _fraction(value, low, high):
    if type(value) not in (int, float) or not low <= value <= high:
        raise ValueError("picture_pov uses bounded numeric fractions")
    return float(value)


def plan(shot, width, height):
    if "picture_pov" not in shot:
        return None
    spec = shot["picture_pov"]
    if not isinstance(spec, dict) or spec.keys()-{"center","feather_px"}!={"shape","radius"}:
        raise ValueError("picture_pov needs shape and radius")
    shape = spec["shape"]
    if shape not in ("round","binocular"):
        raise ValueError("picture_pov shape must be round or binocular")
    rad = _fraction(spec["radius"],.08,.41)*min(width,height)
    pos = spec.get("center",[.5,.5])
    if not isinstance(pos,list) or len(pos)!=2:
        raise ValueError("picture_pov center must be a two-number list")
    cx = _fraction(pos[0],0,1)*width
    cy = _fraction(pos[1],0,1)*height
    feather = spec.get("feather_px",0)
    if type(feather) is not int or not 0 <= feather <= min(32,rad/4):
        raise ValueError("picture_pov feather_px must be bounded by aperture size")
    dx = .65*rad if shape=="binocular" else 0
    x0,x1 = cx-dx-rad,cx+dx+rad
    if min(x0,cy-rad,width-x1,height-cy-rad)<2+2*feather:
        raise ValueError("picture_pov aperture and feather must stay inside the picture")
    centers=[[cx-dx,cy],[cx+dx,cy]] if dx else [[cx,cy]]
    return {"shape":shape,"width":width,"height":height,
            "centers_px":[[round(x,6),round(y,6)] for x,y in centers],
            "radius_px":round(rad,6),"feather_px":feather}


def render(spec, destination):
    """Create an RGBA mask; transparent where the normalized picture shows."""
    from PIL import Image, ImageDraw, ImageFilter

    width,height=spec["width"],spec["height"]
    ss=2
    alpha=Image.new("L",(ss*width,ss*height),255)
    d=ImageDraw.Draw(alpha)
    r=spec["radius_px"]
    for x,y in spec["centers_px"]:
        d.ellipse((ss*(x-r),ss*(y-r),ss*(x+r),ss*(y+r)),fill=0)
    if spec["feather_px"]:
        alpha=alpha.filter(ImageFilter.GaussianBlur(ss*spec["feather_px"]))
    rgba=Image.new("RGBA",(width,height),(0,0,0,255))
    rgba.putalpha(alpha.resize((width,height),Image.Resampling.LANCZOS))
    rgba.save(destination,format="PNG")
    return sha256(destination.read_bytes()).hexdigest()
