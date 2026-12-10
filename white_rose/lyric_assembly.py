"""Assemble independently reviewed chapters into one exact-lyrics export."""
import argparse
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

from . import aac_preserve, caption_import, local_edit, media
from .lyric_review import _sha

MOV=["-protocol_whitelist","file","-f","mov"]
PROBE_KEYS=("codec_name","width","height","pix_fmt","sample_aspect_ratio","avg_frame_rate",
            "time_base","extradata_hash")


def _json(path,limit):
    with Path(path).open("rb") as f:
        raw=f.read(limit+1)
    if len(raw)>limit:
        raise ValueError("lyric assembly JSON exceeds its size limit")
    return json.loads(raw)


def _picture(ffprobe,path):
    args=["-v","error",*MOV,"-select_streams","v:0","-show_streams","-show_packets",
          "-show_data_hash","sha256","-show_entries",
          "stream="+",".join(PROBE_KEYS+("duration_ts","nb_frames"))+":packet=pts,duration,data_hash",
          "-of","json",str(path)]
    doc=json.loads(local_edit.run_tool(ffprobe,args,stdout=True,timeout=35))
    streams=doc.get("streams",[])
    if len(streams)!=1 or any(k not in streams[0] for k in PROBE_KEYS):
        raise ValueError("chapter picture requires an inspectable H.264 track")
    s=streams[0]
    if s["codec_name"]!="h264" or s["pix_fmt"]!="yuv420p" or s["sample_aspect_ratio"]!="1:1":
        raise ValueError("chapter picture requires square-pixel H.264 yuv420p")
    fps=Fraction(s["avg_frame_rate"])
    tb=Fraction(s["time_base"])
    if fps.denominator!=1 or not 12<=fps<=30 or tb<=0:
        raise ValueError("chapter picture requires a fixed integer frame rate")
    rows=doc.get("packets",[])
    if not 1<=len(rows)<=2400 or str(len(rows))!=str(s.get("nb_frames",0)):
        raise ValueError("chapter picture packet count is invalid")
    if any(type(x.get("pts")) is not int or type(x.get("duration")) is not int
           or not isinstance(x.get("data_hash"),str) for x in rows):
        raise ValueError("chapter picture packets need timestamps and hashes")
    pairs=[(r["pts"]*tb,r["data_hash"]) for r in rows]
    f=int(fps)
    if (any(r["duration"]*tb!=Fraction(1,f) for r in rows)
            or sorted(x[0] for x in pairs)!=[Fraction(i,f) for i in range(len(rows))]
            or s.get("duration_ts",0)*tb!=Fraction(len(rows),f)):
        raise ValueError("chapter picture timestamps do not match the constant frame grid")
    return s,f,pairs


def _chapter(root,name,ffprobe):
    path=Path(local_edit.input_file(name,root,{".mp4"}))
    srt=Path(local_edit.input_file(path.relative_to(root).with_suffix(".srt").as_posix(),root,{".srt"}))
    receipt=Path(local_edit.input_file(path.relative_to(root).with_suffix(".receipt.json").as_posix(),root,{".json"}))
    proof=_json(receipt,1_000_000)
    if not isinstance(proof,dict):
        raise ValueError("chapter needs a production receipt")
    r=proof.get("lyric_review")
    if not isinstance(r,dict) or r.get("exact_words_and_times") is not True or proof.get("decode_verified") is not True:
        raise ValueError("chapter needs an exact lyrics review and a decoded export")
    vhash,shash=_sha(path),_sha(srt)
    if r.get("video_sha256")!=vhash or r.get("subtitle_sha256")!=shash:
        raise ValueError("chapter video or SRT does not match its reviewed receipt")
    cues=caption_import.load_srt(srt)["cues"]
    if not 1<=len(cues)<=48 or r.get("cue_count")!=len(cues) or len(r.get("visible_samples",[]))!=len(cues):
        raise ValueError("chapter cue count does not match reviewed visibility")
    if any(any(ch.isspace() for ch in c["text"]) or not 1<=len(c["text"])<=28 for c in cues):
        raise ValueError("chapter needs exact single-word cues")
    meta,fps,packets=_picture(ffprobe,path)
    frames=len(packets)
    if frames>20*fps or frames*1000%fps or proof.get("frames")!=frames or proof.get("fps")!=fps:
        raise ValueError("chapter must be 20 seconds or less with an exact millisecond boundary")
    duration=frames*1000//fps
    if cues[-1]["end_ms"]>duration:
        raise ValueError("chapter cue extends past the picture boundary")
    has_audio=any(s.get("codec_type")=="audio" for s in local_edit.receipt(ffprobe,path)["streams"])
    return {"name":name,"path":path,"cues":cues,"frames":frames,"fps":fps,"duration_ms":duration,
            "meta":meta,"packets":packets,"video_sha256":vhash,"subtitle_sha256":shash,
            "input_receipt_sha256":_sha(receipt),"has_audio":has_audio}


def assemble(project,output):
    project=Path(project).resolve(strict=True)
    output=Path(output).absolute()
    names=(output,output.with_suffix(".srt"),output.with_suffix(".receipt.json"))
    if output.suffix.lower()!=".mp4" or any(p.exists() or p.is_symlink() for p in names):
        raise ValueError("choose a new assembly MP4 and companion file paths")
    opts=_json(project,120000)
    if (not isinstance(opts,dict) or set(opts)-{"chapters","approved_words","master_aac"} or
            not {"chapters","approved_words"}<=set(opts) or not isinstance(opts["chapters"],list)
            or not 2<=len(opts["chapters"])<=4):
        raise ValueError("lyric assembly requires two to four reviewed chapters and approved_words")
    ff,fp=shutil.which("ffmpeg"),shutil.which("ffprobe")
    if not ff or not fp:
        raise ValueError("FFmpeg and ffprobe required")
    root=project.parent
    master=(Path(local_edit.input_file(opts["master_aac"],root,{".m4a"})) if "master_aac" in opts else None)
    chapters=[_chapter(root,name,fp) for name in opts["chapters"]]
    if len({c["path"] for c in chapters})!=len(chapters):
        raise ValueError("each chapter needs a distinct video file")
    first=chapters[0]["meta"]
    if any(any(ch["meta"][k]!=first[k] for k in PROBE_KEYS) for ch in chapters[1:]):
        raise ValueError("chapter H.264 configuration, frame grid or dimensions differ")
    if master is None and any(ch["has_audio"] for ch in chapters):
        raise ValueError("provide the approved master AAC before replacing chapter sound")
    expected=[]
    packets=[]
    offsets=[]
    offset=0
    for ch in chapters:
        shifted=[{**cue,"start_ms":cue["start_ms"]+offset,"end_ms":cue["end_ms"]+offset} for cue in ch["cues"]]
        offsets.append({k:ch[k] for k in ("name","frames","duration_ms","video_sha256",
                                        "subtitle_sha256","input_receipt_sha256")})
        offsets[-1].update(start_ms=offset,first_cue=len(expected)+1,cue_count=len(shifted))
        expected.extend(shifted)
        packets.extend((pts+Fraction(offset,1000),digest) for pts,digest in ch["packets"])
        offset+=ch["duration_ms"]
    approved=opts["approved_words"]
    if (not isinstance(approved,list) or any(not isinstance(c,dict) or type(c.get("start_ms")) is not int
            or type(c.get("end_ms")) is not int for c in approved) or approved!=expected):
        raise ValueError("assembled chapter words or absolute times differ from the full approved transcript")
    pth=output.parent
    with tempfile.TemporaryDirectory(dir=pth,prefix=".white-rose-lyric-assembly-") as temp:
        t=Path(temp)
        cmd=["-v","error","-nostdin"]
        for i,ch in enumerate(chapters):
            local_edit.run_tool(ff,cmd+MOV+["-i",str(ch["path"]),"-map","0:v:0",
                "-c:v","copy","-map_metadata","-1","-map_chapters","-1",str(t/f"p{i}.mp4")],timeout=40)
        (t/"chapters.txt").write_text("".join(f"file p{i}.mp4\nduration {c['duration_ms']/1000:.3f}\n"
                                      for i,c in enumerate(chapters)),encoding="ascii")
        stitched=t/"joined.mp4"
        local_edit.run_tool(ff,cmd+["-protocol_whitelist","file","-f","concat","-auto_convert","0","-safe","1",
            "-i",str(t/"chapters.txt"),"-map","0:v:0","-c:v","copy","-movflags","+faststart",str(stitched)],timeout=45)
        final=stitched
        sound=None
        if master:
            final=t/"with-master.mp4"
            sound=aac_preserve.copy_into(stitched,master,final,assembly=True)
        _,fps,actual=_picture(fp,final)
        if packets!=actual:
            raise ValueError("assembled picture packets or exact timestamps changed")
        local_edit.run_tool(ff,cmd+["-xerror",*MOV,"-i",str(final),"-f","null","-"],timeout=100)
        side=t/"joined.srt"
        side.write_text(media.captions({"words":expected})["srt"],encoding="utf8")
        if caption_import.load_srt(side)["cues"]!=approved:
            raise ValueError("assembled SRT does not match the approved transcript")
        report={"type":"reviewed_lyric_assembly","duration_ms":offset,"fps":fps,"frames":len(actual),
            "chapters":offsets,"cue_count":len(expected),"full_transcript_match":True,"picture_packets_verified":len(actual),
            "decode_verified":True,"video_sha256":_sha(final),"subtitle_sha256":_sha(side),
            "master_audio":sound,"master_input_sha256":_sha(master) if master is not None else None,
            "scope":"binds previously reviewed chapter artifacts and verifies assembled timing; does not transcribe the soundtrack"}
        proof=t/"joined.receipt.json"
        proof.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
        linked=[]
        try:
            for a,b in zip((final,side,proof),names,strict=True):
                os.link(a,b);linked.append(b)
        except OSError:
            for p in linked:p.unlink()
            raise
    return report


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("project")
    cli.add_argument("output")
    opts=cli.parse_args()
    print(json.dumps(assemble(opts.project,opts.output),ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
