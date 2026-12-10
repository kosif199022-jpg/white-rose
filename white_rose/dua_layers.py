"""Place approved alpha artwork over a vertical dua background without retiming audio."""
from __future__ import annotations

import argparse
from fractions import Fraction
import json
import os
from pathlib import Path
import struct
import tempfile

from .dua_background import _fingerprint, _video
from .dua_delivery import GateError, _frame_proof, _input, _sound, _tool


def _png(path):
    path = Path(path).resolve(strict=True)
    if path.suffix.lower() != ".png" or not path.is_file() or not 33 <= path.stat().st_size <= 16*1024**2:
        raise GateError("layer must be a local PNG under 16 MiB")
    with path.open("rb") as f:
        head = f.read(33)
    if (head[:16] != bytes.fromhex("89504e470d0a1a0a0000000d") + b"IHDR"
        or struct.unpack(">IIBBBBB", head[16:29]) != (1080,1920,8,6,0,0,0)):
        raise GateError("layer must be 1080x1920 with 8-bit RGBA pixels")
    return str(path)


def _motion(values,start,end,fps):
    if not isinstance(values,list) or not 1 <= len(values) <= 72:
        raise GateError("motion requires 1 to 72 measured keyframes")
    result=[]
    previous=start-1
    for row in values:
        if not isinstance(row,dict) or set(row)!={"frame","x","y"}:
            raise GateError("each keyframe requires frame, x and y")
        n,x,y=(row[k] for k in ("frame","x","y"))
        if any(type(v) is not int for v in (n,x,y)) or not previous < n < end:
            raise GateError("keyframe frame numbers must increase inside the layer")
        if not -1080 <= x <= 1080 or not -1920 <= y <= 1920:
            raise GateError("motion offset exceeds the canvas")
        result.append((n,x,y))
        previous=n
    if result[0][0]!=start:
        raise GateError("first keyframe must be at the entrance frame")
    clock=f"floor(t*{int(fps)}+0.5)"
    def axis(i):
        expr=str(result[-1][i])
        for a,b in reversed(list(zip(result,result[1:]))):
            n0,n1=a[0],b[0]
            x0,x1=a[i],b[i]
            segment=f"floor({x0}+({x1-x0})*({clock}-{n0})/{n1-n0}+0.5)"
            expr=f"if(lt({clock},{n1}),{segment},{expr})"
        return expr
    return f"x='{axis(1)}':y='{axis(2)}':eval=frame:format=yuv444:", [
        {"frame":n,"x":x,"y":y} for n,x,y in result
    ]


def render(background, layers, output):
    """Apply ordered 0-based, half-open frame windows; later layers appear above earlier ones."""
    if not isinstance(layers,list) or not 1 <= len(layers) <= 12:
        raise GateError("expected 1 to 12 approved layers")
    dst = Path(output)
    if dst.suffix.lower() != ".mp4" or dst.exists() or dst.is_symlink():
        raise GateError("choose a new .mp4 destination")
    background = _input(background)
    info = _video(background)
    fps = Fraction(info["avg_frame_rate"])
    if (info["width"],info["height"]) != (1080,1920) or fps not in (24,25,30):
        raise GateError("background must be 1080x1920 at 24, 25 or 30 fps")
    if not 0 < Fraction(str(info["duration"])) <= 90:
        raise GateError("background must be at most 90 seconds")
    frames, black = _frame_proof(background, detect_black=True)
    if black:
        raise GateError("background contains black frames")
    if any(f[0] != i/fps for i,f in enumerate(frames)):
        raise GateError("background needs a constant frame rate starting at zero")
    sound = _sound(background)
    if abs(sound[1][-1][0]+sound[1][-1][1]-len(frames)/fps) > 1/fps:
        raise GateError("background duration does not match original audio")
    inputs, graph, report, files = [], [], [], []
    current = "0:v:0"
    for i,item in enumerate(layers,1):
        if not isinstance(item,dict) or set(item)-{"motion"} != {"path","start_frame","end_frame"}:
            raise GateError("every layer needs path, start_frame, end_frame")
        start,end = item["start_frame"],item["end_frame"]
        if type(start) is not int or type(end) is not int or not 0 <= start < end <= len(frames):
            raise GateError("layer frame window lies outside the background")
        motion, keyframes = _motion(item["motion"],start,end,fps) if "motion" in item else ("",None)
        src = _png(item["path"])
        digest = _fingerprint(src)
        files.append((src,digest))
        inputs.extend(["-threads","1","-f","image2","-pattern_type","none","-i",src])
        graph.append(f"[{current}][{i}:v:0]overlay=eof_action=repeat:alpha=straight:{motion}"
                     f"enable='between(n,{start},{end-1})',"
                     f"format=yuv420p[layer{i}]")
        current = f"layer{i}"
        record = {"sha256":digest,"start_frame":start,"end_frame_exclusive":end}
        if keyframes is not None:
            record["motion"] = keyframes
        report.append(record)
    with tempfile.TemporaryDirectory(dir=dst.parent,prefix=".dua-layer-") as temp:
        tmp = Path(temp)/"output.mp4"
        _tool("ffmpeg", ["-v","error","-nostdin","-xerror","-protocol_whitelist","file",
              "-filter_complex_threads","2","-noautorotate","-threads","2","-f","mov","-i",background,
              *inputs,"-filter_complex",";".join(graph),"-map",f"[{current}]","-map","0:a:0",
              "-map_metadata","-1","-map_chapters","-1","-fps_mode","passthrough",
              "-c:v","libx264","-threads","2","-preset","fast","-crf","16","-c:a","copy",
              "-movflags","+faststart",str(tmp)],timeout=360)
        after, rejected = _frame_proof(str(tmp),detect_black=True)
        if [v[0] for v in frames] != [v[0] for v in after] or rejected:
            raise GateError("frame timestamps shifted or the export contains black")
        if _sound(str(tmp)) != sound:
            raise GateError("original audio changed")
        if any(_fingerprint(src)!=digest for src,digest in files):
            raise GateError("layer changed during rendering")
        os.link(tmp,dst)
    return {"ok":True,"frames":len(after),"fps":int(fps),"audio_packets":len(sound[1]),
            "audio_unchanged":True,"layers":report}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("background",type=Path)
    parser.add_argument("manifest",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args(argv)
    try:
        with args.manifest.open("rb") as f:
            raw = f.read(1048577)
        if len(raw)>1048576:
            raise GateError("manifest exceeds 1 MiB")
        data = json.loads(raw)
        r = render(args.background,data,args.output)
    except (OSError,ValueError,TypeError,KeyError,ZeroDivisionError) as exc:
        print(json.dumps({"ok":False,"unverified":str(exc)},ensure_ascii=False))
        return 2
    print(json.dumps(r,indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
