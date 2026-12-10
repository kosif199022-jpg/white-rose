"""Move a virtual camera over an opaque still without stretching the source."""
import hashlib
from io import BytesIO
from pathlib import Path
import struct
import tempfile

from PIL import Image, ImageOps
from . import camera_2d
from .local_edit import input_file, run_tool


def _decode(path):
    try:
        with path.open("rb") as src:
            data = src.read(24_000_001)
        if len(data)>24_000_000:
            raise ValueError("photo image exceeds 24 MB")
        with Image.open(BytesIO(data), formats=["PNG", "JPEG"]) as im:
            if (im.format != ("PNG" if path.suffix.lower()==".png" else "JPEG")
                    or min(im.size)<32 or max(im.size)>6000 or im.width*im.height>20_000_000
                    or getattr(im,"n_frames",1)!=1 or im.mode not in ("RGB","L")
                    or "transparency" in im.info):
                raise ValueError("photo needs a bounded single opaque RGB or grayscale PNG/JPEG")
            return ImageOps.exif_transpose(im).convert("RGB"),hashlib.sha256(data).hexdigest()
    except (OSError, Image.DecompressionBombError) as e:
        raise ValueError("photo image could not be decoded") from e


def render(spec, dest, *, root, width, height, frames, fps, ff):
    if not isinstance(spec,dict) or set(spec)!={"image","camera"}:
        raise ValueError("photo needs image and camera")
    if type(spec["image"]) is not str:
        raise ValueError("photo needs a project-local PNG or JPEG")
    try:
        source=Path(input_file(spec["image"],root,{".png",".jpg",".jpeg"}))
    except (OSError,ValueError) as e:
        raise ValueError("photo needs a project-local PNG or JPEG") from e
    if width*height*frames>200_000_000:
        raise ValueError("photo exceeds shot raster budget")
    track,proof=camera_2d.track(spec["camera"],frames,1,1)
    image,source_sha256=_decode(source)
    cover_scale=min(image.width/width,image.height/height)
    w,h=width*cover_scale,height*cover_scale
    x,y=max(0.,(image.width-w)/2),max(0.,(image.height-h)/2)
    cover=[x,y,min(float(image.width),x+w),min(float(image.height),y+h)]
    boxes=[(max(0.,x+a*w),max(0.,y+b*h),min(float(image.width),x+c*w),min(float(image.height),y+d*h))
           for a,b,c,d in track]
    motion=hashlib.sha256()
    with tempfile.TemporaryDirectory(prefix="photo-camera-",dir=Path(dest).parent) as folder:
        raw=Path(folder)/"frames.rgb"
        with raw.open("wb") as out:
            for box in boxes:
                motion.update(struct.pack(">4d",*box))
                out.write(image.resize((width,height),Image.Resampling.LANCZOS,box=box).tobytes())
        run_tool(ff,["-v","error","-nostdin","-f","rawvideo","-pix_fmt","rgb24",
                     "-video_size",f"{width}x{height}","-framerate",str(fps),"-i",str(raw),
                     "-frames:v",str(frames),"-c:v","libx264","-threads","2","-pix_fmt","yuv420p",
                     "-crf","17","-an",str(dest)],timeout=70)
    return {"renderer":"Pillow Lanczos / FFmpeg","source_size":list(image.size),
            "source_sha256":source_sha256,"cover_window":cover,"first_window":list(boxes[0]),
            "last_window":list(boxes[-1]),"trajectory_sha256":motion.hexdigest(),"camera":proof}
