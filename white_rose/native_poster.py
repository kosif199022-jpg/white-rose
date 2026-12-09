"""Render still art through explicit, shot-timed ImageMagick color palettes."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import tempfile

from PIL import Image
from .local_edit import input_file, run_tool


def _plan(spec,root,frames):
    if not isinstance(spec,dict) or set(spec)!={"image","stages"}:
        raise ValueError("poster needs image and stages")
    try:
        source=Path(input_file(spec["image"],root,{".png"}))
    except (OSError,ValueError) as e:
        raise ValueError("poster needs a project-local PNG image") from e
    if source.stat().st_size>24_000_000:
        raise ValueError("poster image exceeds 24 MB")
    stages=spec["stages"]
    if not isinstance(stages,list) or not 2<=len(stages)<=min(frames,8):
        raise ValueError("poster needs two to eight stages")
    plan=[]
    for row in stages:
        if not isinstance(row,dict) or set(row)!={"frame","palette"}:
            raise ValueError("poster stage needs frame and palette")
        frame,palette=row["frame"],row["palette"]
        if (type(frame) is not int or not 0<=frame<frames or
                (not plan and frame!=0) or (plan and frame<=plan[-1][0])):
            raise ValueError("poster stages must start at zero and increase inside the shot")
        if palette is not None:
            if (not isinstance(palette,list) or not 2<=len(palette)<=16 or
                    not all(isinstance(x,str) and re.fullmatch(r"#[0-9a-fA-F]{6}",x) for x in palette)):
                raise ValueError("poster palette needs two to sixteen hex colors")
            palette=tuple(x.lower() for x in palette)
            if len(set(palette))!=len(palette):
                raise ValueError("poster palette needs distinct colors")
        if plan and palette==plan[-1][1]:
            raise ValueError("poster adjacent stages must change palette")
        plan.append((frame,palette))
    if not any(p is not None for _,p in plan):
        raise ValueError("poster needs at least one mapped palette")
    return source,plan


def _source(source,width,height):
    try:
        with Image.open(source,formats=["PNG"]) as im:
            if im.size!=(width,height) or im.mode!="RGB" or im.n_frames!=1 or "transparency" in im.info:
                raise ValueError("poster needs a single opaque RGB PNG matching the project canvas")
            # Copy data into a clean image without passing project PNG metadata to the native tool.
            return Image.frombytes("RGB",im.size,im.tobytes())
    except (OSError, Image.DecompressionBombError) as e:
        raise ValueError("poster source is not a bounded RGB PNG") from e


def render(spec, dest, *, root,width,height,frames,fps,ff):
    source,plan=_plan(spec,root,frames)
    if len(plan)*width*height>13_000_000:
        raise ValueError("poster exceeds stage raster budget")
    image=_source(source,width,height)
    magick=shutil.which("magick")
    if not magick:
        raise ValueError("poster needs local ImageMagick 7")
    version=run_tool(magick,["-version"],stdout=True,timeout=8).decode().splitlines()[0].strip()
    if not version.startswith("Version: ImageMagick 7."):
        raise ValueError("poster could not identify ImageMagick 7")
    stages=[]
    with tempfile.TemporaryDirectory(prefix="poster-",dir=Path(dest).parent) as folder:
        work=Path(folder)
        original=work/"clean-source.png"
        image.save(original)
        for i,(start,colors) in enumerate(plan):
            end=plan[i+1][0] if i+1<len(plan) else frames
            png=original
            if colors is not None:
                rgb=[tuple(bytes.fromhex(s[1:])) for s in colors]
                palette=Image.new("RGB",(len(colors),1))
                palette.putdata(rgb)
                palette.save(work/"swatches.png")
                png=work/f"stage-{i}.png"
                run_tool(magick,["-limit","thread","2","-limit","memory","128MiB","-limit","map","128MiB",
                    "-limit","disk","0","png:"+str(original),"+dither","-remap",
                    "png:"+str(work/"swatches.png"),"png24:"+str(png)],timeout=25)
            with Image.open(png,formats=["PNG"]) as im:
                if im.size!=(width,height) or im.mode!="RGB":
                    raise ValueError("poster native result changed canvas format")
                actual=im.getcolors(width*height)
                if colors is not None and (not actual or set(c for _,c in actual)-set(rgb)):
                    raise ValueError("poster native output contains colors outside the authored palette")
            stages.append({"start_frame":start,"end_frame_exclusive":end,
                           "palette":list(colors) if colors is not None else None,
                           "colors_used":len(actual),"png_sha256":hashlib.sha256(png.read_bytes()).hexdigest()})
            for f in range(start,end):
                os.link(png,work/f"frame{f:03d}.png")
        run_tool(ff,["-v","error","-nostdin","-framerate",str(fps),"-f","image2","-start_number","0",
                  "-i",str(work/"frame%03d.png"),"-frames:v",str(frames),"-an",
                  "-c:v","libx264","-threads","2","-pix_fmt","yuv420p","-crf","17",str(dest)],timeout=55)
    return {"renderer":version.split(" https://")[0],"frames":frames,
            "source_png_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),"stages":stages}
