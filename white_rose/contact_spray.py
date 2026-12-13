"""Render synchronized transparent water effects from explicit contact cues."""
import argparse
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops, ImageDraw

from .splash_sheet import crown, project_spray


@dataclass(frozen=True)
class Plan:
    size: tuple
    fps: int
    contacts: tuple


def _int(v, low, high):
    return type(v) is int and low <= v <= high


def make_plan(size, fps, events):
    if (not isinstance(size, (tuple,list)) or len(size) != 2 or
            not all(_int(n, 1, 4096) for n in size) or not _int(fps, 1, 120)):
        raise ValueError("invalid canvas or fps")
    if not isinstance(events, list) or not 1 <= len(events) <= 40:
        raise ValueError("expected 1–40 contact events")
    parsed = []
    for e in events:
        if (not isinstance(e, dict) or set(e) != {"frame","x","y","speed","seed"} or
                not _int(e["frame"], 0, 14400) or not _int(e["x"], 0, size[0]-1) or
                not _int(e["y"], 0, size[1]-1) or not _int(e["seed"], 0, 2**32-1) or
                type(e["speed"]) not in (int,float) or not .1 <= e["speed"] <= 8):
            raise ValueError("invalid contact cue")
        speed = e["speed"]
        count = round(24+20*speed)
        parsed.append((e["frame"], e["x"], e["y"], speed, crown(e["seed"], speed, count)))
    if len({p[:3] for p in parsed}) != len(parsed):
        raise ValueError("duplicate contact cue")
    return Plan(tuple(size), fps, tuple(sorted(parsed,key=lambda e:e[:3])))


def render_frame(plan, frame, occluder=None):
    """Draw a water plate behind a per-frame silhouette. White alpha occludes."""
    if not _int(frame, 0, 14400):
        raise ValueError("invalid frame")
    if occluder is not None and (occluder.mode not in {"L","RGBA"} or occluder.size != plan.size):
        raise ValueError("occluder must be L or RGBA at the canvas size")
    out = Image.new("RGBA", plan.size)
    scale = min(plan.size)*.42
    for event, x, y, speed, drops in plan.contacts:
        t = (frame-event)/plan.fps
        if not 0 <= t <= 1.65:
            continue
        layer = Image.new("RGBA", plan.size)
        draw = ImageDraw.Draw(layer)
        if t == 0:
            draw.ellipse((x-2,y-2,x+2,y+2), fill=(187,239,251,215))
        else:
            if t < .8:
                rx = max(3, round(scale*t*(.32+.125*speed)))
                ry = max(1, round(rx*.23))
                a = round(172*(1-t/.8)**1.7)
                draw.ellipse((x-rx,y-ry,x+rx,y+ry), outline=(116,206,231,a), width=max(1,round(scale*.021)))
            for x0,y0,x1,y1,r in project_spray(drops,t,(x,y),scale,exposure=1/96):
                opacity = max(25, min(235, round((197-110*t) + r*48)))
                draw.line((x0,y0,x1,y1),fill=(190,239,249,opacity),width=max(1,round(r*2)))
        out = Image.alpha_composite(out,layer)
    if occluder is not None:
        opacity = occluder if occluder.mode == "L" else occluder.getchannel("A")
        out.putalpha(ImageChops.multiply(out.getchannel("A"),ImageChops.invert(opacity)))
    return out


def export(project, target, masks=None):
    if not isinstance(project, dict) or set(project) != {"size","fps","frames","contacts"}:
        raise ValueError("expected size, fps, frames and contacts")
    plan = make_plan(project["size"],project["fps"],project["contacts"])
    n = project["frames"]
    if (not _int(n,1,600) or n*math.prod(plan.size)>650_000_000 or
            any(c[0]>=n for c in plan.contacts)):
        raise ValueError("invalid duration, contact frame or render size")
    mask_root = Path(masks).resolve() if masks else None
    target = Path(target).resolve()
    if mask_root:
        if target.is_relative_to(mask_root):
            raise ValueError("output must be separate from masks")
        if any(not (mask_root/f"frame_{i:06}.png").is_file() for i in range(n)):
            raise ValueError("missing expected mask frame")
    if target.exists():
        raise FileExistsError("output directory already exists")
    with TemporaryDirectory(prefix=".spray-",dir=target.parent) as tmp:
        staging = Path(tmp)/"result"
        staging.mkdir()
        samples = []
        for i in range(n):
            mask = None
            if mask_root:
                with Image.open(mask_root/f"frame_{i:06}.png",formats=["PNG"]) as source:
                    if source.size != plan.size or source.mode not in {"L","RGBA"}:
                        raise ValueError(f"invalid mask for frame {i}")
                    mask = source.copy()
            image = render_frame(plan,i,mask)
            out = staging/f"frame_{i:06}.png"
            image.save(out)
            samples.append({"frame":i,"visible":image.getbbox() is not None,
                            "sha256":hashlib.sha256(out.read_bytes()).hexdigest()})
        report = {"fps":plan.fps,"frames":n,"size":plan.size,"contacts":[list(c[:4]) for c in plan.contacts],
                  "masks":mask_root is not None,"samples":samples}
        (staging/"receipt.json").write_text(json.dumps(report,indent=2)+"\n")
        if target.exists():
            raise FileExistsError("output directory already exists")
        staging.rename(target)
    return report


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("project",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--masks",type=Path)
    a = p.parse_args(argv)
    try:
        if not 0 < a.project.stat().st_size <= 65536:
            raise ValueError("invalid project file size")
        export(json.loads(a.project.read_text(encoding="utf-8")),a.output,a.masks)
    except (OSError,ValueError,Image.DecompressionBombError) as e:
        p.error(str(e))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
