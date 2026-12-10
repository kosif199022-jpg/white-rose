"""Move a virtual camera over still plates without stretching the source."""
import hashlib
from io import BytesIO
from pathlib import Path
import struct
import tempfile

from PIL import Image, ImageOps
from . import camera_2d, photo_risograph
from .local_edit import input_file, run_tool


def _decode(path, *, layer=False):
    try:
        with path.open("rb") as src:
            data = src.read(24_000_001)
        if len(data)>24_000_000:
            raise ValueError("photo image exceeds 24 MB")
        with Image.open(BytesIO(data), formats=["PNG", "JPEG"]) as im:
            if (im.format != ("PNG" if path.suffix.lower()==".png" else "JPEG")
                    or min(im.size)<32 or max(im.size)>6000 or im.width*im.height>20_000_000
                    or getattr(im,"n_frames",1)!=1
                    or im.mode not in (("RGBA",) if layer else ("RGB","L"))
                    or "transparency" in im.info):
                if layer:
                    raise ValueError("photo layer needs a bounded single RGBA PNG")
                raise ValueError("photo needs a bounded single opaque RGB or grayscale PNG/JPEG")
            return ImageOps.exif_transpose(im).convert("RGBa" if layer else "RGB"),hashlib.sha256(data).hexdigest()
    except (OSError, Image.DecompressionBombError) as e:
        raise ValueError("photo image could not be decoded") from e


def _file(value, root, *, layer=False):
    try:
        return Path(input_file(value,root,{".png"} if layer else {".png",".jpg",".jpeg"}))
    except (OSError,ValueError) as e:
        raise ValueError("photo needs a project-local RGBA PNG layer" if layer else
                         "photo needs a project-local PNG or JPEG") from e


def _cover(image,width,height):
    scale=min(image.width/width,image.height/height)
    w,h=width*scale,height*scale
    x,y=max(0.,(image.width-w)/2),max(0.,(image.height-h)/2)
    return x,y,w,h


def _boxes(track,image,cover,depth):
    x,y,w,h=cover
    windows=[]
    motion=hashlib.sha256()
    for idx,(a,b,c,d) in enumerate(track):
        if depth!=1:
            a,b,c,d=a*depth,b*depth,1-(1-c)*depth,1-(1-d)*depth
        if (min(a,b)<-1e-12 or max(c,d)>1+1e-12 or
                min(c-a,d-b)<.25-1e-12):
            raise ValueError(f"photo depth camera window exceeds source or zoom limits at frame {idx}")
        box=(max(0.,x+a*w),max(0.,y+b*h),
             min(float(image.width),x+c*w),min(float(image.height),y+d*h))
        motion.update(struct.pack(">4d",*box))
        windows.append(box)
    return windows, {"first_window":list(windows[0]),"last_window":list(windows[-1]),
                     "trajectory_sha256":motion.hexdigest()}


def render(spec, dest, *, root, width, height, frames, fps, ff):
    if (not isinstance(spec,dict) or not {"image","camera"}<=set(spec) or
            set(spec)-{"image","camera","layers","risograph"}):
        raise ValueError("photo needs image and camera")
    source=_file(spec["image"],root)
    layers=spec.get("layers",[])
    if not isinstance(layers,list) or ("layers" in spec and not 1<=len(layers)<=2):
        raise ValueError("photo needs one or two optional depth layers")
    pixels=width*height*frames
    if pixels>200_000_000 or pixels*(len(layers)+1)>420_000_000:
        raise ValueError("photo exceeds shot raster budget")
    track,proof=camera_2d.track(spec["camera"],frames,1,1)
    image,source_sha256=_decode(source)
    print_proof=None
    if "risograph" in spec:
        if layers:
            raise ValueError("risograph requires a single photo plate")
        image,print_proof=photo_risograph.render(image,spec["risograph"])
    cover=_cover(image,width,height)
    x,y,w,h=cover
    boxes,base_evidence=_boxes(track,image,cover,1.)
    plans=[]
    seen={source}
    for layer in layers:
        if not isinstance(layer,dict) or set(layer)!={"image","depth"}:
            raise ValueError("photo layer needs image and depth")
        depth=layer["depth"]
        if type(depth) not in (int,float) or not 0<=depth<=2:
            raise ValueError("photo layer depth must be a number from 0 to 2")
        path=_file(layer["image"],root,layer=True)
        if path in seen:
            raise ValueError("photo layers require distinct files")
        seen.add(path)
        front,sha=_decode(path,layer=True)
        if front.size!=image.size:
            raise ValueError("photo layer dimensions must match the oriented background")
        layer_boxes,layer_evidence=_boxes(track,image,cover,float(depth))
        plans.append((front,layer_boxes,{"depth":depth,"source_sha256":sha,**layer_evidence}))
    with tempfile.TemporaryDirectory(prefix="photo-camera-",dir=Path(dest).parent) as folder:
        raw=Path(folder)/"frames.rgb"
        with raw.open("wb") as out:
            for idx,box in enumerate(boxes):
                size=(width,height)
                frame=image.resize(size,Image.Resampling.LANCZOS,box=box)
                if plans:
                    frame=frame.convert("RGBA")
                    for front,windows,_ in plans:
                        piece=front.resize(size,Image.Resampling.LANCZOS,box=windows[idx]).convert("RGBA")
                        frame.alpha_composite(piece)
                    frame=frame.convert("RGB")
                out.write(frame.tobytes())
        run_tool(ff,["-v","error","-nostdin","-f","rawvideo","-pix_fmt","rgb24",
                     "-video_size",f"{width}x{height}","-framerate",str(fps),"-i",str(raw),
                     "-frames:v",str(frames),"-c:v","libx264","-threads","2","-pix_fmt","yuv420p",
                     "-crf","17","-an",str(dest)],timeout=70)
    result={"renderer":"Pillow Lanczos / FFmpeg","source_size":list(image.size),
            "source_sha256":source_sha256,"cover_window":[x,y,min(float(image.width),x+w),min(float(image.height),y+h)],
            **base_evidence,"camera":proof}
    if print_proof is not None:
        result["risograph"]=print_proof
    if plans:
        result["layers"]=[evidence for _,_,evidence in plans]
    return result
