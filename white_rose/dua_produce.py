"""Build and verify a local dua reel from authorized audio, backgrounds and artwork."""
from __future__ import annotations

import argparse
from fractions import Fraction
import json
import os
from pathlib import Path
import tempfile

from .dua_background import render as backgrounds, _video
from .dua_delivery import GateError, _frame_proof, _input, _probe, _sound, _tool, verify
from .dua_layers import render as overlays


def _compatible(path, count, fps):
    videos = [s for s in _probe(path).get("streams", []) if s["codec_type"]=="video"]
    if len(videos)!=1:
        raise GateError("body and end card each need a single video track")
    info = videos[0]
    if ((info.get("codec_name"),info.get("pix_fmt"),info.get("width"),info.get("height"))
            != ("h264","yuv420p",1080,1920)
        or info.get("sample_aspect_ratio") not in (None,"N/A","1:1")
        or any(x.get("rotation",0)!=0 for x in info.get("side_data_list",[]))):
        raise GateError("body and end card need unrotated 1080x1920 H.264 yuv420p")
    if not 0 < Fraction(str(_video(path)["duration"])) <= count/fps:
        raise GateError("body or end card duration falls outside its production limit")
    frames, black = _frame_proof(path,detect_black=True)
    if black or not frames or any(f[0] != Fraction(i,fps) for i,f in enumerate(frames)):
        raise GateError("body and end card require a common constant frame clock and no black")
    return len(frames)


def _join(source, body, outro, output, work, fps):
    _compatible(str(body),90*fps,fps)
    _compatible(outro,10*fps,fps)
    for name,path in (("body",str(body)),("outro",outro)):
        _tool("ffmpeg", ["-v","error","-nostdin","-xerror","-protocol_whitelist","file",
              "-f","mov","-i",path,"-map","0:v:0","-map_metadata","-1","-map_chapters","-1",
              "-c:v","copy","-video_track_timescale","90000",str(work/(name+"-video.mp4"))],
              timeout=120)
    script = work/"concat.ffconcat"
    script.write_text("ffconcat version 1.0\nfile body-video.mp4\nfile outro-video.mp4\n",encoding="ascii")
    _tool("ffmpeg", ["-v","error","-nostdin","-xerror","-protocol_whitelist","file",
          "-f","concat","-safe","1","-i",str(script),"-f","mov","-i",source,
          "-map","0:v:0","-map","1:a:0","-map_metadata","-1","-map_chapters","-1",
          "-c","copy","-video_track_timescale","90000","-movflags","+faststart",str(output)],
          timeout=120)


def produce(source, clips, frame_counts, layers, approved_outro, output, *,
            fps=25, used=(), used_video=(), page_copy=False):
    """Publish a new local MP4 only after the complete measured gate passes."""
    if type(fps) is not int or fps not in (24,25,30):
        raise GateError("fps must be 24, 25 or 30")
    dst = Path(output)
    if dst.suffix.lower()!=".mp4" or dst.exists() or dst.is_symlink():
        raise GateError("choose a new .mp4 destination")
    source, approved_outro = map(_input,(source,approved_outro))
    with tempfile.TemporaryDirectory(dir=dst.parent,prefix=".dua-reel-") as directory:
        work = Path(directory)
        bg,body,final = [work/p for p in ("background.mp4","body.mp4","final.mp4")]
        plate = backgrounds(source,clips,frame_counts,bg,fps=fps,used=used,used_video=used_video)
        artwork = overlays(bg,layers,body)
        _join(source,body,approved_outro,final,work,fps)
        audit = verify(source,body,final,approved_outro,page_copy=page_copy)
        if not audit["ok"]:
            failed = ", ".join(k for k,v in audit["checks"].items() if v is False)
            raise GateError("final proof rejected: "+failed)
        if _sound(str(final)) != _sound(source):
            raise GateError("final has audio beyond or different from the authorized source")
        os.link(final,dst)
    return {"ok":True,"background":plate,"artwork":artwork,"delivery":audit}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path)
    p.add_argument("output",type=Path)
    args = p.parse_args(argv)
    try:
        with args.manifest.open("rb") as f:
            raw=f.read(1048577)
        if len(raw)>1048576:
            raise GateError("manifest exceeds 1 MiB")
        job=json.loads(raw)
        if not isinstance(job,dict):
            raise GateError("the manifest must be a JSON object")
        job["output"]=args.output
        proof=produce(**job)
    except (OSError,ValueError,KeyError,TypeError,ZeroDivisionError) as exc:
        print(json.dumps({"ok":False,"unverified":str(exc)},ensure_ascii=False))
        return 2
    print(json.dumps(proof,indent=2))
    return 0


if __name__=="__main__":
    raise SystemExit(main())

