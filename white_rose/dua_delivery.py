"""White Rose dua delivery: verify local reel, original sound and approved outro."""
from __future__ import annotations

import argparse
from fractions import Fraction
import json
import os
from pathlib import Path
import re
import shutil
import subprocess


class GateError(ValueError):
    """A check could not be run; the reel cannot be approved."""


def _tool(name, args, *, timeout):
    exe = shutil.which(name)
    if not exe:
        raise GateError(f"{name} is required")
    env = dict(os.environ, LC_ALL="C")
    env.pop("FFREPORT", None)
    try:
        p = subprocess.run([exe, *args], stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout, env=env)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise GateError(f"{name} failed or exceeded its time limit") from exc
    if p.returncode:
        raise GateError(f"{name} could not fully read or decode the media")
    return p.stdout, p.stderr


def _input(path):
    f = Path(path).resolve(strict=True)
    if f.suffix.lower() not in {".mp4", ".mov", ".m4a", ".m4v"} or not f.is_file():
        raise GateError("use a local MP4, MOV, M4V or M4A file")
    if not 0 < f.stat().st_size <= 1_000*1024*1024:
        raise GateError("media must be nonempty and at most 1000 MiB")
    return str(f)


def _probe(path, *, packets=False):
    opts = ["-show_entries",
            "stream=codec_type,codec_name,width,height,pix_fmt,time_base,sample_aspect_ratio:"
            "stream_side_data=rotation:format=duration:packet=pts,duration,data_hash:stream_disposition=attached_pic,default:stream=extradata_hash"]
    if packets:
        opts += ["-select_streams","a:0","-show_packets","-show_data_hash","sha256"]
    out,_ = _tool("ffprobe", ["-v","error","-protocol_whitelist","file","-f","mov",
                              *opts,"-of","json",path], timeout=45)
    return json.loads(out)


def _number(x):
    return Fraction(str(x))


def _sound(path):
    d = _probe(path, packets=True)
    audio = [s for s in d.get("streams", []) if s.get("codec_type")=="audio"]
    if len(audio)!=1 or not d.get("packets"):
        raise GateError("every file needs a readable first audio track")
    tb = _number(audio[0]["time_base"])
    marks = [(_number(p["pts"])*tb, _number(p["duration"])*tb,p["data_hash"])
             for p in d["packets"]]
    if any(not re.fullmatch("SHA256:[0-9a-fA-F]{64}",a[2]) or a[1]<=0 for a in marks):
        raise GateError("audio packet proof is incomplete")
    meta = audio[0]
    config = (meta["codec_name"], meta.get("extradata_hash"))
    if config[0] != "aac" or not config[1]:
        raise GateError("expected AAC with verifiable codec configuration")
    _tool("ffmpeg", ["-v","error","-nostdin","-xerror","-protocol_whitelist","file",
                     "-f","mov","-i",path,"-map","0:a:0","-vn","-f","null","-"],timeout=90)
    return config, marks


def _frame_proof(path, *, detect_black):
    f = ["-vf","blackframe=amount=98:threshold=24"] if detect_black else []
    out, log = _tool("ffmpeg", ["-hide_banner","-nostdin","-v","info" if detect_black else "error",
        "-xerror","-protocol_whitelist","file","-noautorotate","-threads","2","-f","mov","-i",path,
        "-map","0:v:0",*f,"-an","-sn","-dn","-fps_mode","passthrough","-threads","2",
        "-f","framemd5","-"],timeout=180)
    match=re.search(r"^#tb 0:\s*(\d+/\d+)$",out,re.M)
    if not match:
        raise GateError("missing decoded frame time base")
    tb=_number(match[1])
    frames=[]
    for row in out.splitlines():
        if row and not row.startswith("#"):
            cols=[s.strip() for s in row.split(",")]
            if len(cols)!=6 or not re.fullmatch("[a-fA-F0-9]{32}",cols[-1]):
                raise GateError("incomplete video frame proof")
            frames.append((_number(cols[2])*tb,int(cols[4]),cols[-1]))
    if not frames:
        raise GateError("missing decoded frames")
    timeline, _ = _tool("ffprobe", ["-v","error","-protocol_whitelist","file","-f","mov",
                               "-select_streams","v:0","-show_frames","-show_entries",
                               "stream=time_base:frame=pts,best_effort_timestamp",
                               "-of","json",path], timeout=90)
    timeline = json.loads(timeline)
    timestamp_base = _number(timeline["streams"][0]["time_base"])
    times = [_number(frame["pts"] if "pts" in frame else frame["best_effort_timestamp"])
             * timestamp_base for frame in timeline["frames"]]
    if len(times) != len(frames) or any(b <= a for a,b in zip(times,times[1:])):
        raise GateError("video has missing or nonmonotonic presentation times")
    frames = [(pts,size,digest) for pts,(_,size,digest) in zip(times,frames)]
    black=[int(n) for n in re.findall(r"frame:(\d+)\s+pblack:\d+",log)]
    return frames,black


def _zero_based(frames):
    if not frames:
        return []
    first = frames[0][0]
    return [(pts-first, size, digest) for pts,size,digest in frames]


def verify(source_audio, body, final, approved_outro, *, page_copy=False):
    """Compare compressed audio packets and decoded video; no network or writes."""
    source_audio,body,final,approved_outro=map(_input,(source_audio,body,final,approved_outro))
    probes=[_probe(x) for x in (source_audio,body,final,approved_outro)]
    for d in probes:
        if not 0<_number(d["format"]["duration"])<=600:
            raise GateError("this gate supports clips up to 10 minutes")
    vs=[]
    for d in probes[1:]:
        tracks=[s for s in d.get("streams",[]) if s.get("codec_type")=="video"]
        if len(tracks)!=1 or tracks[0].get("disposition", {}).get("attached_pic", 0):
            raise GateError("body and final need exactly one video track")
        vs.append(tracks[0])
    body_video,final_video,outro_video=vs
    dimensions_ok=all((s.get("width"),s.get("height"))==(1080,1920)
        and s.get("sample_aspect_ratio") in ("1:1","N/A",None)
        and all(x.get("rotation",0)==0 for x in s.get("side_data_list",[])) for s in vs)
    before,black=_frame_proof(body,detect_black=True)
    after,final_black=_frame_proof(final,detect_black=True)
    reference,_=_frame_proof(approved_outro,detect_black=False)
    tail=after[len(before):]
    sc,src=_sound(source_audio)
    bc,bd=_sound(body)
    fc,fn=_sound(final)
    checks={
        "resolution_1080x1920":dimensions_ok,
        "no_black_frames_in_body":not black,
        "no_black_frames_in_final":not final_black,
        "audio_source_equals_body":sc==bc and src==bd,
        "audio_body_equals_final_prefix":bc==fc and bd==fn[:len(bd)],
        "picture_body_equals_final_prefix":body_video.get("pix_fmt")==final_video.get("pix_fmt")
                                             and before==after[:len(before)],
        "approved_outro_matches_final_tail":outro_video.get("pix_fmt")==final_video.get("pix_fmt")
                                              and _zero_based(reference)==_zero_based(tail),
        "outro_follows_without_gap":len(before)>1 and bool(tail)
                                    and tail[0][0]-before[-1][0]==before[-1][0]-before[-2][0],
        "page_copy_under_200_mib":None if not page_copy else Path(final).stat().st_size<200*1024*1024,
    }
    return {"ok":all(v is not False for v in checks.values()),"checks":checks,
            "body_frames":len(before),"final_frames":len(after),"body_audio_packets":len(bd),
            "final_black_frame_count":len(final_black),"outro_frames":len(reference),
            "black_frame_count":len(black),"first_black_frames":black[:50],
            "requires_human_review":["outro identity","typography","cut style","rights","page download"]}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source_audio",type=Path,help="the authorized reference containing the original audio")
    p.add_argument("body",type=Path,help="export before the outro")
    p.add_argument("final",type=Path,help="export with the outro")
    p.add_argument("approved_outro",type=Path,help="approved outro clip, in the final export format")
    p.add_argument("--page-copy",action="store_true",help="apply the page's 200 MiB upload limit")
    args=p.parse_args(argv)
    try:
        result=verify(args.source_audio,args.body,args.final,args.approved_outro,page_copy=args.page_copy)
    except (OSError,ValueError,KeyError,TypeError,ZeroDivisionError) as exc:
        print(json.dumps({"ok":False,"unverified":str(exc)},ensure_ascii=False))
        return 2
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0 if result["ok"] else 1


if __name__=="__main__":
    raise SystemExit(main())
