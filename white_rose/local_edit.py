"""Explicit local-only FFmpeg runner, intentionally not exposed by MCP."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from . import media, production as p, transitions, audio_pulse, production_look, reading_hold, clip_reframe, reverse_picture, picture_freeze, picture_retime, picture_pov, picture_handheld, loudness_master

def input_file(path, root, suffix):
    if not isinstance(path,str) or not path or len(path)>240 or Path(path).is_absolute():
        raise ValueError("expected path relative to the project JSON")
    resolved=(root / path).resolve(strict=True)
    if not resolved.is_relative_to(root) or not resolved.is_file() or resolved.suffix.lower() not in suffix:
        raise ValueError("only project-local files of the supported type are allowed")
    if not 0<resolved.stat().st_size<=150_000_000:
        raise ValueError("input files must be between 1 byte and 150 MB")
    return str(resolved)

def run_tool(program, args, *, stdout=False, timeout=30, cwd=None):
    e=dict(os.environ,LC_ALL="C")
    e.pop("FFREPORT",None)
    with tempfile.TemporaryFile() as log:
        result=subprocess.run([program,*args], stdin=subprocess.DEVNULL,
                              stderr=log,stdout=subprocess.PIPE if stdout else subprocess.DEVNULL,
                              timeout=timeout,check=False,env=e,cwd=cwd)
        if result.returncode:
            log.seek(max(0,log.tell()-1200))
            raise ValueError(f"{Path(program).name} failed: "+log.read(1200).decode(errors="replace").strip())
    return result.stdout

def receipt(ffprobe, path):
    return json.loads(run_tool(ffprobe,["-v","error","-protocol_whitelist","file","-f","mov",
                       "-show_entries","stream=codec_name,codec_type,width,height,nb_frames,avg_frame_rate,sample_aspect_ratio:format=duration",
                       "-of","json",str(path)],stdout=True))

def edit(project_path, output, *, pulse=None):
    ff=shutil.which("ffmpeg"); fp=shutil.which("ffprobe")
    if not ff or not fp: raise ValueError("FFmpeg and ffprobe must already be installed")
    project_path=project_path.resolve(strict=True); root=project_path.parent
    with project_path.open("rb") as f: raw=f.read(1_000_001)
    if len(raw)>1_000_000: raise ValueError("project JSON exceeds 1 MB")
    opts=json.loads(raw)
    if not isinstance(opts,dict): raise ValueError("project JSON must be an object")
    output=output.absolute()
    if output.exists() or output.is_symlink() or output.suffix.lower()!=".mp4":
        raise ValueError("output must be a new .mp4 file")
    width=p.integer(opts.get("width",720),64,1080)
    height=p.integer(opts.get("height",1280),64,1920)
    if width%2 or height%2: raise ValueError("even dimensions required")
    fps=p.integer(opts.get("fps",24),12,30)
    clips=p.seq(opts.get("clips"),1,12)
    timeline=[]; cuts=[]; looks=[]; look_proofs=[]; hold_proofs=[]; n_frames=0
    reframes=[]; reframe_proofs=[]; reverses=[]; reverse_proofs=[]; auto_looks=[]; freezes=[]; freeze_proofs=[]; retimes=[]; retime_proofs=[]; povs=[]; pov_proofs=[]; handheld=[]; handheld_proofs=[]
    for c in clips:
        if not isinstance(c,dict): raise ValueError("clip must be an object")
        f=input_file(c["file"],root,{".mp4",".mov",".m4v"})
        start=p.integer(c.get("start_ms",0),0,300000)
        frames=p.integer(c["frames"],1,30*30)
        hold=reading_hold.frame_count(c.get("reading_hold_frames",0),frames,fps)
        backwards=reverse_picture.enabled(c,width,height,frames,hold)
        reverses.append(backwards)
        freezes.append(picture_freeze.window(c,frames,hold=hold,backwards=backwards))
        if backwards:
            reverse_proofs.append({"shot":len(cuts)+1,"source_start_ms":start,
                 "start_frame":n_frames,"end_frame_exclusive":n_frames+frames,"direction":"reverse"})
        retime=picture_retime.plan(c,frames,width,height)
        retimes.append(retime)
        povs.append(picture_pov.plan(c,width,height))
        handheld.append(picture_handheld.plan(c,width,height,fps))
        if handheld[-1] is not None:
            handheld_proofs.append({"shot":len(cuts)+1,"start_frame":n_frames,
                                    "end_frame_exclusive":n_frames+frames,**handheld[-1]})
        if retime:
            retime_proofs.append({"shot":len(cuts)+1,"source_start_ms":start,
                                  "start_frame":n_frames,"segments":list(retime)})
        active=retime[-1]["source_end_frame_exclusive"] if retime else frames-hold
        src_meta=receipt(fp,f)
        video=next((s for s in src_meta.get("streams",[]) if s.get("codec_type")=="video"),None)
        if not video or not 1<=video.get("width",0)<=3840 or not 1<=video.get("height",0)<=2160:
            raise ValueError("unsupported source video dimensions")
        if start/1000+active/fps>float(src_meta["format"]["duration"])+.002:
            raise ValueError("clip trim exceeds source duration")
        reframe=None
        if "reframe_9_16" in c:
            if video.get("sample_aspect_ratio") not in (None,"1:1","N/A") or min(video["width"],video["height"])<32:
                raise ValueError("reframe_9_16 needs square pixels and at least 32 pixels on each source side")
            reframe=clip_reframe.prepare(c["reframe_9_16"],width,height,active)
            reframe_proofs.append({"shot":len(cuts),"start_frame":n_frames,
                                   "end_frame_exclusive":n_frames+frames,**reframe})
        cuts.append((f,start,frames,hold))
        reframes.append(reframe)
        grade=c.get("grade")
        auto=isinstance(grade,dict) and "auto" in grade
        auto_looks.append(production_look.read_auto(grade,frames=active) if auto else None)
        looks.append(production_look.compile_grade(grade) if "grade" in c and not auto else None)
        timeline.append({"start_frame":n_frames,"end_frame_exclusive":n_frames+frames})
        n_frames+=frames
    dips, opening_blends, transition_receipts=transitions.compile_picture(opts.get("transitions",[]), [cut[2] for cut in cuts])
    for i, (_, _, frames, hold) in enumerate(cuts):
        (incoming, _), (outgoing, _) = dips[i]
        incoming=max(incoming,opening_blends.get(i,{}).get("frames",0))
        if hold and (outgoing or pulse is not None or incoming >= frames - hold):
            raise ValueError("reading hold cannot overlap a picture transition or changing video pulse")
        if freezes[i] is not None:
            lo, hi = freezes[i]
            if pulse is not None or lo < incoming or hi > frames-outgoing:
                raise ValueError("picture_freeze cannot overlap a picture transition or pulse")
            base = timeline[i]["start_frame"]
            freeze_proofs.append({"shot":i+1, "source_start_ms":cuts[i][1],
                                  "anchor_frame":base+lo, "start_frame":base+lo,
                                  "end_frame_exclusive":base+hi})
        if hold:
            hold_proofs.append(reading_hold.evidence(i,timeline[i]["start_frame"],frames,hold,fps))
    if n_frames>fps*90: raise ValueError("output duration exceeds 90 seconds")
    audio=input_file(opts["music"],root,{".wav"}) if opts.get("music") else None
    master=loudness_master.options(opts["audio_master"]) if "audio_master" in opts else None
    if master is not None and not audio:
        raise ValueError("audio_master needs a WAV soundtrack")
    master_proof=None
    subtitles=None
    if "words" in opts:
        word_data=opts["words"]
        if any(not isinstance(w,dict) or type(w.get("end_ms")) is not int or w["end_ms"]*fps>n_frames*1000
               for w in p.seq(word_data,1,2000)):
            raise ValueError("cue timing exceeds output")
        subtitles=media.HANDLERS["edit.srt"]({"words":word_data})["srt"]
    sidecar=output.with_suffix(".srt")
    if subtitles is not None and (sidecar.exists() or sidecar.is_symlink()):
        raise ValueError("SRT output already exists")
    with tempfile.TemporaryDirectory(prefix=".white-rose-",dir=output.parent) as temp:
        temp=Path(temp)
        common=["-hide_banner","-loglevel","error","-nostdin","-nostats","-filter_threads","1","-filter_complex_threads","1"]
        # Single-threaded encode: multi-threaded x264 produced differing
        # bitstreams for identical input under load, breaking the
        # video-preservation guarantee audio mastering relies on.
        encoding=["-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-threads","1"]
        for i,(src,start,frames,hold) in enumerate(cuts):
            target=temp/f"piece{i:03}.mp4"
            look_filter=""
            reframe=reframes[i]
            crop=clip_reframe.crop_filter(reframe) if reframe else ""
            source_args=["-protocol_whitelist","file","-f","mov","-ss",f"{start/1000:.3f}",
                        "-threads","2","-i",src]
            input_args=source_args+["-map","0:v:0","-an","-sn","-dn"]
            if auto_looks[i] is not None:
                sample=run_tool(ff,common+input_args+["-vf",f"fps={fps}"+crop
                          +production_look.sample_filter(auto_looks[i][0]),
                          "-frames:v","1","-c:v","rawvideo","-threads","1","-f","rawvideo","pipe:1"],
                          stdout=True)
                looks[i]=production_look.compile_auto(sample,auto_looks[i])
            if looks[i] is not None:
                cube, look_proof=looks[i]
                (temp/production_look.LUT_NAME).write_bytes(cube.encode("ascii"))
                look_filter=production_look.FILTER
                look_proofs.append({"shot":i,"start_frame":timeline[i]["start_frame"],
                                    "end_frame_exclusive":timeline[i]["end_frame_exclusive"],
                                    **look_proof})
            size=(f",scale={width}:{height}" if reframe
                  else f",scale={width}:{height}:force_original_aspect_ratio=decrease")
            pad="" if reframe else f",pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black"
            base_filter=(f"fps={fps}" + crop
                         + (reading_hold.filter_suffix(frames-hold,hold) if not retimes[i] else "")
                         +size+look_filter+pad+",setsar=1"+picture_handheld.filter_suffix(handheld[i]))
            post=((reverse_picture.filter_suffix(frames) if reverses[i] else "")
                  +picture_freeze.filter_suffix(freezes[i])
                  +picture_retime.filter_suffix(retimes[i],fps)
                  +audio_pulse.filter_suffix(pulse,timeline[i]["start_frame"],frames)
                  +transitions.filter_suffix(frames,*dips[i]))
            if povs[i] is not None:
                mask=temp/picture_pov.MASK_NAME
                digest=picture_pov.render(povs[i],mask)
                pov_proofs.append({"shot":i+1,"mask_sha256":digest,**povs[i]})
                graph=f"[0:v]{base_filter}[povbase];[povbase][1:v]{picture_pov.FILTER}{post}[povout]"
                ff_input=source_args+["-protocol_whitelist","file","-f","png_pipe",
                             "-i",str(mask),"-filter_complex",graph,"-map","[povout]","-an","-sn","-dn"]
            else:
                ff_input=input_args+["-vf",base_filter+post]
            run_tool(ff,common+ff_input+
                     ["-frames:v",str(frames)]+(["-r",str(fps)] if retimes[i] else [])
                     +encoding+[str(target)],cwd=temp if look_filter else None)
            if i in opening_blends:
                blended=temp/f"blend{i:03}.mp4"
                input_flags=["-protocol_whitelist","file","-f","mov","-threads","2","-i"]
                run_tool(ff,common+input_flags+[str(target)]+input_flags+[str(temp/f"piece{i-1:03}.mp4")]
                         +["-filter_complex",transitions.opening_blend_filter(cuts[i-1][2],fps,opening_blends[i]),
                           "-map","[video]","-frames:v",str(frames),"-an"]+encoding+[str(blended)],
                         timeout=70)
                os.replace(blended,target)
            streams=receipt(fp,target)["streams"]
            if int(streams[0].get("nb_frames",0))!=frames:
                raise ValueError("decoded clip timing did not yield requested frame count")
        lst=temp/"list.txt"
        lst.write_text("".join(f"file piece{i:03}.mp4\n" for i in range(len(cuts))),encoding="ascii")
        merged=temp/"output.mp4"
        cmd=common+["-protocol_whitelist","file","-f","concat","-safe","1","-i",str(lst)]
        if audio:
            af="apad"
            if master is not None:
                before=loudness_master.measure(ff,audio,duration=n_frames/fps)
                action=loudness_master.decision(master,before)
                af+=f",volume={action['applied_gain_db']:.3f}dB"
            cmd+=["-protocol_whitelist","file","-f","wav","-i",audio,"-map","0:v:0","-map","1:a:0",
                  "-c:a","aac","-b:a","192k","-af",af,"-t",f"{n_frames/fps:.9f}"]
        else: cmd+=["-map","0:v:0","-an"]
        run_tool(ff,cmd+["-c:v","copy","-movflags","+faststart",str(merged)])
        if master is not None:
            master_proof=loudness_master.finish(master,before,action,loudness_master.measure(ff,merged))
        verified=receipt(fp,merged)
        v=next(s for s in verified["streams"] if s["codec_type"]=="video")
        if (v["width"],v["height"],int(v["nb_frames"]))!=(width,height,n_frames):
            raise ValueError("combined output failed verification")
        if bool(audio)!=any(s["codec_type"]=="audio" for s in verified["streams"]):
            raise ValueError("unexpected audio stream")
        digest=hashlib.sha256()
        with merged.open("rb") as f:
            for chunk in iter(lambda:f.read(1024*1024),b""): digest.update(chunk)
        # Hard links publish new files atomically without overwriting existing files.
        if subtitles is not None:
            cue=temp/"output.srt"; cue.write_text(subtitles,encoding="utf-8")
            os.link(cue,sidecar)
        try:
            os.link(merged,output)
        except OSError:
            if subtitles is not None: sidecar.unlink()
            raise
    return {"file":output.name,"frames":n_frames,"fps":fps,"width":width,"height":height,
            "subtitles":sidecar.name if subtitles is not None else None,
            "source_audio_preserved":False,"audio":"aac_from_supplied_wav" if audio else "none",
            "sha256":digest.hexdigest(),"cut_ranges":timeline,
            **({"transitions":transition_receipts} if transition_receipts else {}),
            **({"shot_looks":look_proofs} if look_proofs else {}),
            **({"reading_holds":hold_proofs} if hold_proofs else {}),
            **({"picture_povs":pov_proofs} if pov_proofs else {}),
            **({"picture_handheld":handheld_proofs} if handheld_proofs else {}),
            **({"audio_master":master_proof} if master_proof is not None else {}),
            **({"picture_retimes":retime_proofs} if retime_proofs else {}),
            **({"picture_freezes":freeze_proofs} if freeze_proofs else {}),
            **({"picture_reversals":reverse_proofs} if reverse_proofs else {}),
            **({"clip_reframes":reframe_proofs} if reframe_proofs else {})}

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("project",type=Path);cli.add_argument("output",type=Path)
    args=cli.parse_args()
    try: print(json.dumps(edit(args.project,args.output),ensure_ascii=False,indent=2))
    except (OSError,ValueError,KeyError,TypeError,subprocess.TimeoutExpired,StopIteration) as e:
        cli.exit(2,f"white-rose local edit: {e}\n")

if __name__=="__main__":main()
