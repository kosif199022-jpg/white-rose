"""Copy one project-local AAC track without changing its packets."""
import json
import os
from pathlib import Path
import shutil
import tempfile
from .local_edit import run_tool, receipt

def _probe(ffprobe, path, *, packets=False):
    args=["-v","error","-protocol_whitelist","file","-f","mov"]
    if packets:
        args.extend(["-select_streams","a:0","-show_packets","-show_data_hash","sha256",
                     "-show_entries","packet=pts_time,duration_time,data_hash"])
    else:
        args.extend(["-show_entries","stream=codec_type,codec_name,start_time,duration"])
    return json.loads(run_tool(ffprobe,args+["-of","json",str(path)],stdout=True,timeout=25))

def _packet_values(doc):
    rows=doc.get("packets",[])
    if not 1<=len(rows)<=10000 or any(not isinstance(x.get("data_hash"),str) for x in rows):
        raise ValueError("AAC packet proof unavailable")
    return [(x["data_hash"],x.get("pts_time"),x.get("duration_time")) for x in rows]

def copy_into(video, audio, out, *, assembly=False):
    ff,fp=shutil.which("ffmpeg"),shutil.which("ffprobe")
    if not ff or not fp:raise ValueError("FFmpeg and ffprobe required")
    video,audio=[Path(x).resolve(strict=True) for x in (video,audio)]
    out=Path(out).absolute()
    if video.suffix.lower()!=".mp4" or audio.suffix.lower()!=".m4a":
        raise ValueError("need a silent MP4 and an AAC M4A")
    if out.suffix.lower()!=".mp4" or out.exists() or out.is_symlink():
        raise ValueError("choose a new MP4 output")
    vs,ats=[_probe(fp,x).get("streams",[]) for x in (video,audio)]
    if len(vs)!=1 or vs[0].get("codec_type")!="video" or vs[0].get("codec_name")!="h264":
        raise ValueError("expected one H.264 video stream only")
    if len(ats)!=1 or ats[0].get("codec_type")!="audio" or ats[0].get("codec_name")!="aac":
        raise ValueError("expected one AAC audio stream only")
    a,v=[float(s.get("duration",0)) for s in (ats[0],vs[0])]
    max_duration=82 if assembly else 22
    if not 0<a<=max_duration or not 0<v<=max_duration or abs(a-v)>.055:
        raise ValueError("source audio must match the video duration within 55 ms; will not trim it")
    before=_packet_values(_probe(fp,audio,packets=True))
    with tempfile.TemporaryDirectory(dir=out.parent,prefix=".white-rose-aac-") as d:
        dst=Path(d)/"copy.mp4"
        run_tool(ff,["-v","error","-nostdin","-protocol_whitelist","file","-f","mov","-i",str(video),
                     "-protocol_whitelist","file","-f","mov","-i",str(audio),"-map","0:v:0","-map","1:a:0",
                     "-c","copy","-movflags","+faststart",str(dst)],timeout=40)
        after=_packet_values(_probe(fp,dst,packets=True))
        original,final=[receipt(fp,x)["streams"][0] for x in (video,dst)]
        if any(original.get(k)!=final.get(k) for k in ("width","height","nb_frames","avg_frame_rate")):
            raise ValueError("video geometry or timing changed while muxing")
        if before!=after:raise ValueError("AAC packets or their timestamps changed")
        os.link(dst,out)
    return {"type":"aac_packet_copy","packets_verified":len(before),"packet_payload_and_timing_match":True}

