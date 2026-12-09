"""Optional screen-space glow from bright drawing pixels, after camera/focus."""
from .production import integer
from .visual import _number


def prepare(spec):
    if not isinstance(spec,dict) or set(spec)!={"threshold","strength","radius_px"}:
        raise ValueError("highlight_glow requires threshold, strength and radius_px")
    try:
        t=_number(spec["threshold"],.25,.95)
        strength=_number(spec["strength"],0,1)
        radius=integer(spec["radius_px"],1,32)
    except ValueError as exc:
        raise ValueError(f"highlight_glow: {exc}") from exc
    try:
        from PIL import Image, ImageChops, ImageFilter
    except ImportError as exc:
        raise ValueError("highlight_glow requires Pillow") from exc
    # Fold the gain into the mask; below-threshold pixels emit no light.
    lut=[]
    for value in range(256):
        x=max(0,(value/255-t)/(1-t))
        lut.append(round(255*strength*x*x*(3-2*x)))
    return (Image,ImageChops,ImageFilter.GaussianBlur(radius),lut),dict(
        threshold=t,strength=strength,radius_px=radius,stage="after_camera_and_focus")


def apply(pixels,w,h,prepared):
    (image,chops,blur,lut),proof=prepared
    if proof["strength"]==0:
        return pixels
    frame=image.frombytes("RGB",(w,h),bytes(pixels))
    luma=frame.convert("L").point(lut)
    if not luma.getbbox():
        return pixels
    glow=image.composite(frame,image.new("RGB",(w,h)),luma).filter(blur)
    return chops.screen(frame,glow).tobytes()
