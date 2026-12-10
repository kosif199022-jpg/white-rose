"""Render a verified compiled White Rose camera crop schedule on a still PNG."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from PIL import Image


def _integer(value, label, low, high):
    if type(value) not in (float, int) or not (low <= value <= high) or int(value) != value:
        raise ValueError(f"invalid {label}: expected integer from {low} to {high}")
    return int(value)


def camera_crops(plan):
    """Validate the schedule frame clock and pixel bounds before using the plan."""
    if not isinstance(plan, dict):
        raise ValueError("camera plan must be an object")
    payload = {k: v for k, v in plan.items() if k != "sha256"}
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"),
                                       allow_nan=False).encode()).hexdigest()
    if plan.get("sha256") != digest:
        raise ValueError("camera plan does not match its compiled hash")
    W = _integer(plan.get("width"), "width", 16, 1920)
    H = _integer(plan.get("height"), "height", 16, 1920)
    fps = _integer(plan.get("fps"), "fps", 12, 60)
    frames = _integer(plan.get("frames"), "frames", 1, 450)
    rows = plan.get("samples")
    if not isinstance(rows, list) or len(rows) not in (frames, frames + 1):
        raise ValueError("camera samples do not cover exactly the frame count")
    if W % 2 or H % 2 or frames * W * H > 192_000_000:
        raise ValueError("use even dimensions and a smaller camera render")
    crops = []
    for i, row in enumerate(rows):
        if not isinstance(row, dict) or type(row.get("frame")) is not int or row["frame"] != i:
            raise ValueError(f"missing or misordered camera sample {i}")
        stamp = row.get("t")
        if type(stamp) not in (int, float) or not math.isclose(stamp, i / fps, abs_tol=0.000002):
            raise ValueError(f"incorrect camera sample clock at {i}")
        crop = row.get("crop")
        if not isinstance(crop, list) or len(crop) != 4 or not all(
            type(v) in (int, float) and math.isfinite(v) for v in crop
        ):
            raise ValueError(f"invalid crop at frame {i}")
        x,y,w,h = crop
        if min(x,y) < -0.0011 or min(w,h) < 8 or x+w>W+0.0011 or y+h>H+0.0011:
            raise ValueError(f"camera crop outside the image at frame {i}")
        if abs(w*H-h*W) > .0021*max(W,H):
            raise ValueError(f"camera crop aspect ratio changed at frame {i}")
        crops.append((max(0,x),max(0,y),min(W,x+w),min(H,y+h)))
    return W,H,fps,crops[:frames]


def render(still, plan, output):
    W,H,fps,crops = camera_crops(plan)
    still,output = Path(still),Path(output)
    if output.suffix.lower() != ".mp4" or output.exists() or output.is_symlink():
        raise ValueError("choose a new MP4 output path")
    if not still.is_file() or not 32 <= still.stat().st_size <= 16*1024*1024:
        raise ValueError("expected an existing PNG up to 16 MiB")
    with Image.open(io.BytesIO(still.read_bytes())) as image:
        if image.format!="PNG" or image.size!=(W,H) or getattr(image,"n_frames",1)!=1:
            raise ValueError("still must be a single PNG matching camera dimensions")
        if "A" in image.getbands() or "transparency" in image.info:
            if image.convert("RGBA").getchannel("A").getextrema()[0] != 255:
                raise ValueError("flatten transparent artwork before camera export")
        source = image.convert("RGB")
    ffmpeg=shutil.which("ffmpeg")
    if not ffmpeg:
        raise ValueError("FFmpeg is required")
    env=dict(os.environ,LC_ALL="C")
    env.pop("FFREPORT",None)
    with tempfile.TemporaryDirectory(prefix=".wr-screen-",dir=output.parent) as folder:
        frames=Path(folder)/"frames.rgb"
        tmp=Path(folder)/"output.mp4"
        with frames.open("wb") as stream:
            for crop in crops:
                frame=source.transform((W,H),Image.Transform.EXTENT,crop,Image.Resampling.BICUBIC)
                stream.write(frame.tobytes())
        subprocess.run([ffmpeg,"-nostdin","-v","error","-xerror","-f","rawvideo",
                        "-pixel_format","rgb24","-video_size",f"{W}x{H}","-framerate",str(fps),
                        "-i",str(frames),"-an","-c:v","libx264","-threads","2",
                        "-pix_fmt","yuv420p","-movflags","+faststart",str(tmp)],
                       env=env,stdin=subprocess.DEVNULL,capture_output=True,check=True,timeout=90)
        # The staged MP4 and output have the same filesystem; do not overwrite.
        os.link(tmp,output)
    return {"frames":len(crops),"width":W,"height":H,"fps":fps,"plan_sha256":plan["sha256"]}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("still",type=Path)
    p.add_argument("plan",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    if not 2 <= args.plan.stat().st_size <= 8*1024*1024:
        p.error("camera plan must be 2 bytes to 8 MiB")
    print(json.dumps(render(args.still,json.loads(args.plan.read_text(encoding="utf-8")),args.output)))


if __name__ == "__main__":
    main()
