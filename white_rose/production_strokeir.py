"""Paint the compiled pressure and local timestamps of a StrokeIR shot."""
from bisect import bisect_left, bisect_right
import hashlib
import math
from pathlib import Path
import re
import tempfile

from . import local_edit, strokeir


def prepare(spec, width, height, last_time):
    if (not isinstance(spec, dict) or set(spec)-{"strokes", "source", "params", "paper", "ink"}
            or not isinstance(spec.get("source"), dict) or not spec["source"].get("engine")):
        raise ValueError("stroke_ir requires strokes and declared source")
    params = spec.get("params", {})
    if not isinstance(params, dict) or set(params)-{
            "smoothing_window", "baseline_y", "base_width", "min_width", "max_width"}:
        raise ValueError("unknown stroke_ir parameter")
    try:
        ir = strokeir.stroke_ir_compile(spec.get("strokes"), source=spec["source"], **params)
    except (TypeError, OverflowError) as exc:
        raise ValueError("invalid stroke_ir input") from exc
    if ir["licence_flags"]:
        raise ValueError("stroke_ir engine and weights licences must be declared and accepted")
    if ir["stroke_count"] > 64:
        raise ValueError("stroke_ir exceeds 64 pen-down spans")
    for stroke in ir["strokes"]:
        for p in stroke["points"]:
            if not (0 <= p["t"] <= last_time):
                raise ValueError("stroke_ir time must fit the moving frames of the shot")
            if not (0 <= p["x"] < width and 0 <= p["y"] < height):
                raise ValueError("stroke_ir points must fit the shot canvas")
    colors = [spec.get("paper", "#142136"), spec.get("ink", "#f4cca5")]
    if (any(not isinstance(x, str) or re.fullmatch(r"#[0-9a-fA-F]{6}", x) is None
            for x in colors) or colors[0].lower() == colors[1].lower()):
        raise ValueError("stroke_ir needs distinct RGB hex paper and ink")
    return ir, colors


def masks(ir, width, height, fps, frames):
    return sampled_masks(ir,width,height,(frame/fps for frame in range(frames)))


def sampled_masks(ir, width, height, instants):
    """Sample precompiled strokes on a non-decreasing, shot-local clock."""
    from PIL import Image, ImageDraw

    # One persistent mask for completed segments; only moving tips are redrawn.
    scale = 2
    size = (width*scale, height*scale)
    base = Image.new("L", size)
    brush = ImageDraw.Draw(base)
    paths = [s["points"] for s in ir["strokes"]]
    times = [[p["t"] for p in s] for s in paths]
    committed = [0]*len(paths)

    def disc(draw, x, y, width):
        r = width/2
        draw.ellipse(tuple(round(v*scale) for v in (x-r, y-r, x+r, y+r)), fill=255)

    def segment(draw, a, b, portion=1):
        x, y, w = (a[k]+(b[k]-a[k])*portion for k in ("x", "y", "width"))
        dx, dy = x-a["x"], y-a["y"]
        length = math.hypot(dx, dy)
        if length > 0:
            nx, ny = -dy/(2*length), dx/(2*length)
            draw.polygon([(round(scale*(px+sign*nx*pw)), round(scale*(py+sign*ny*pw)))
                          for px, py, pw, sign in ((a["x"],a["y"],a["width"],1),
                                               (x,y,w,1), (x,y,w,-1),
                                               (a["x"],a["y"],a["width"],-1))], fill=255)
        disc(draw, x, y, w)

    for instant in instants:
        tips=[]
        for i, path in enumerate(paths):
            ready=bisect_right(times[i], instant)
            while committed[i] < ready:
                j=committed[i]
                p=path[j]
                if j==0:
                    disc(brush,p["x"],p["y"],p["width"])
                else:
                    segment(brush,path[j-1],p)
                committed[i]+=1
            if 0 < ready < len(path) and instant > times[i][ready-1]:
                portion=(instant-times[i][ready-1])/(times[i][ready]-times[i][ready-1])
                tips.append((path[ready-1],path[ready],portion))
        mask=base.copy() if tips else base
        if tips:
            tip_brush=ImageDraw.Draw(mask)
            for a,b,fraction in tips:
                segment(tip_brush,a,b,fraction)
        yield mask.resize((width,height),Image.Resampling.BOX)


def canvases(ir, colors, width, height, fps, frames):
    from PIL import Image

    paper, ink = [Image.new("RGB", (width, height), x) for x in colors]
    for mask in masks(ir, width, height, fps, frames):
        yield Image.composite(ink,paper,mask)


def render(spec, output, *, width, height, fps, frames, ff):
    if (any(type(x) is not int for x in (width, height, fps, frames))
            or not (64<=width<=1080 and 64<=height<=1920 and 12<=fps<=30 and 12<=frames<=96)
            or width%2 or height%2 or width*height*frames>160_000_000):
        raise ValueError("stroke_ir shot exceeds raster or frame budget")
    ir,colors=prepare(spec,width,height,(frames-1)/fps)
    hashes=[]
    output=Path(output)
    with tempfile.TemporaryDirectory(prefix="stroke-ir-",dir=output.parent) as folder:
        for i,frame in enumerate(canvases(ir,colors,width,height,fps,frames)):
            hashes.append(hashlib.sha256(frame.tobytes()).hexdigest())
            frame.save(Path(folder)/f"frame-{i:03}.png",compress_level=1)
        if len(set(hashes))<2:
            raise ValueError("stroke_ir needs visually changing ink")
        local_edit.run_tool(ff,["-v","error","-nostdin","-protocol_whitelist","file",
            "-framerate",str(fps),"-i",str(Path(folder)/"frame-%03d.png"),
            "-frames:v",str(frames),"-an","-c:v","libx264","-preset","veryfast","-crf","17",
            "-pix_fmt","yuv420p","-threads","2",str(output)],timeout=120)
    return {"ir_sha256":ir["sha256"],"stroke_count":ir["stroke_count"],"width_mode":ir["width_mode"],
            "pen_up_points":ir["pen_up_points"],"unique_source_canvases":len(set(hashes)),
            "first_contact_frame": bisect_left([i/fps for i in range(frames)], min(s["start_s"] for s in ir["strokes"])),
            "last_contact_frame": bisect_left([i/fps for i in range(frames)], max(s["end_s"] for s in ir["strokes"])),
            "final_canvas_sha256":hashes[-1]}
