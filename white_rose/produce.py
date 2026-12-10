"""Run an authored White Rose timeline through local render, sound and editing."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import wave
from . import cinema, local_draw, local_edit, rig_motion, japan_pixel, caption_import, aac_preserve, transitions, audio_pulse, burn_captions, language_layers, production_captions, production_look, reference_reveal, production_storyboard, production_ink, reading_hold, beat_cut_review, beat_cut_snap, duck_audio, clip_reframe, drawing_palette, lyric_review, wave_exact, audio_crossfade, native_vector, native_shader, native_graph, native_poster, photo_camera, native_cad, native_cad_orbit, sound_stage, document_shot, production_chapters, reverse_picture, production_hatch, picture_freeze, picture_retime, picture_pov, picture_handheld, loudness_master, lyric_timing_review, production_strokeir, stroke_overlay
from .production import integer

def _score(path, frames, fps, accents):
    """Original quiet test score, accented at the exact intended cut samples."""
    sr=24000
    count=round(frames*sr/fps)
    marks=[round(f*sr/fps) for f in accents]
    with wave.open(str(path),"wb") as w:
        w.setparams((1,2,sr,0,"NONE","not compressed"))
        b=bytearray(count*2)
        j=-1
        for i in range(count):
            if j+1<len(marks) and i>=marks[j+1]:j+=1
            seconds=i/sr
            bed=(math.sin(seconds*2*math.pi*146.83)+.46*math.sin(seconds*2*math.pi*220))*.025
            bed*=min(1,i/(sr*.25),(count-i)/(sr*.3))
            note=0
            if j>=0 and i-marks[j]<sr*.33:
                t=(i-marks[j])/sr
                f=(440,554.365,659.255)[j%3]
                note=.23*min(1,t/.006)*math.exp(-13*t)*(math.sin(2*math.pi*f*t)+.3*math.sin(4*math.pi*f*t))
            struct.pack_into("<h",b,i*2,round((bed+note)*32767))
        w.writeframes(b)
    return {"type":"original_synthetic_score","sample_rate":sr,"accent_samples":marks}

def read_obj(path, cap):
    with Path(path).open("rb") as f: raw=f.read(cap+1)
    if len(raw)>cap: raise ValueError("oversized JSON")
    obj=json.loads(raw)
    if not isinstance(obj,dict):raise ValueError("expected JSON object")
    return obj

def produce(project, output):
    project=Path(project).resolve(strict=True)
    d=read_obj(project,500000)
    if d.keys()-{"mode","fps","width","height","shots","sound","sound_mix","words","srt_file","lrc_file","lrc_unit","transitions","audio_pulse","burn_captions","storyboard_file","scene_sources","beat_cut_review","beat_cut_snap","drawing_palette","lyric_reference","sound_align_reference","sound_crossfade","sound_stage","chapters","audio_master","lyric_timing_review"} or d.get("mode")!="pro":
        raise ValueError("production needs a pro project with explicit timeline")
    fps=integer(d.get("fps",24),12,30)
    width=integer(d.get("width",216),64,1080)
    height=integer(d.get("height",384),64,1920)
    if width%2 or height%2:raise ValueError("use even dimensions")
    storyboard = None
    if "storyboard_file" in d:
        if "shots" in d:
            raise ValueError("use shots or storyboard_file, not both")
        plan_file = local_edit.input_file(d["storyboard_file"], project.parent, {".json"})
        shots, storyboard = production_storyboard.compile_storyboard(
            read_obj(plan_file, 300000), d.get("scene_sources"), fps, width, height)
    else:
        if "scene_sources" in d:
            raise ValueError("scene_sources requires storyboard_file")
        shots=d["shots"]
    if not isinstance(shots,list) or not 1<=len(shots)<=6:raise ValueError("1–6 shots required")
    chapters=production_chapters.titles(d["chapters"],len(shots)) if "chapters" in d else None
    for s in shots:
        if not isinstance(s,dict) or set(s)-{"grade","reading_hold_frames","reframe_9_16","vector_stages","vector_overlay","stroke_overlay","reverse_picture","picture_freeze","picture_retime","picture_pov","picture_handheld"}!={"kind","source","frames"} or s["kind"] not in ("draw","language","cinema","pixel","clip","reveal","ink","hatch","vector","shader","diagram","poster","photo","cad","cad3d","document","stroke_ir"):
            raise ValueError("each shot needs kind, source and frames")
        integer(s["frames"],12,fps*10 if s["kind"]=="clip" else 96)
        hold = reading_hold.frame_count(s.get("reading_hold_frames",0),s["frames"],fps)
        backwards=reverse_picture.enabled(s,width,height,s["frames"],hold)
        if picture_freeze.window(s,s["frames"],hold=hold,backwards=backwards) is not None:
            if s["kind"] != "clip" or "beat_cut_snap" in d:
                raise ValueError("picture_freeze needs a fixed imported clip")
        picture_pov.plan(s,width,height)
        picture_handheld.plan(s,width,height,fps)
        if picture_retime.plan(s,s["frames"],width,height):
            if s["kind"] != "clip" or "beat_cut_snap" in d:
                raise ValueError("picture_retime needs a fixed imported clip")
        if hold and s["kind"] != "clip" and s["frames"]-hold < 12:
            raise ValueError("generated shots need at least 12 moving frames before a reading hold")
        if "vector_stages" in s and (s["kind"]!="vector" or not isinstance(s["vector_stages"],list)):
            raise ValueError("vector_stages needs a list on a vector shot")
        if "vector_overlay" in s and (
                s["kind"] not in ("clip", "shader") or hold or "reframe_9_16" in s or "beat_cut_snap" in d):
            raise ValueError("vector_overlay needs a shader or canvas-ready clip without reframing, holds or beat cut snap")
        if "stroke_overlay" in s and (
                s["kind"]!="clip" or hold or backwards or s["frames"]>96
                or {"vector_overlay","reframe_9_16","picture_freeze","picture_retime",
                    "picture_pov","picture_handheld"} & s.keys() or "beat_cut_snap" in d):
            raise ValueError("stroke_overlay needs a fixed canvas-ready clip up to 96 frames")
        if "grade" in s: production_look.read_grade(s["grade"],frames=s["frames"]-hold)
        if "reframe_9_16" in s:
            if s["kind"] != "clip":
                raise ValueError("reframe_9_16 is for imported clips only")
            clip_reframe.prepare(s["reframe_9_16"],width,height,s["frames"]-hold)
    palette = drawing_palette.read_palette(d.get("drawing_palette", {}))
    dips=d.get("transitions",[])
    dip_windows,opening_blends,_ = transitions.compile_picture(dips,[s["frames"] for s in shots])
    total=sum(s["frames"] for s in shots)
    if total>fps*20:raise ValueError("maximum production length: 20s")
    spatial = "sound_stage" in d
    if len({"sound_mix", "sound", "sound_crossfade", "sound_stage"} & d.keys()) > 1:
        raise ValueError("use only one of sound_mix, sound, sound_crossfade or sound_stage")
    if "sound_crossfade" in d and {"sound_align_reference", "beat_cut_snap", "audio_pulse"} & d.keys():
        raise ValueError("sound_crossfade does not combine with audio_pulse, sound alignment or beat_cut_snap")
    if spatial and {"sound_align_reference", "beat_cut_snap", "audio_pulse"} & d.keys():
        raise ValueError("sound_stage does not combine with audio_pulse, sound alignment or beat_cut_snap")
    cross_plan = (audio_crossfade.prepare(d["sound_crossfade"], project.parent,
                                          [s["frames"] for s in shots], fps)
                  if "sound_crossfade" in d else None)
    mix_plan=duck_audio.prepare(d["sound_mix"],project.parent,total,fps) if "sound_mix" in d else None
    sound=d.get("sound",None if mix_plan or cross_plan or spatial else "synthetic")
    if sound is not None and not isinstance(sound,str):raise ValueError("expected synthetic, a WAV or AAC M4A filename, or null")
    cut_review=beat_cut_review.options(d["beat_cut_review"]) if "beat_cut_review" in d else None
    pulse_options=audio_pulse.read_options(d["audio_pulse"]) if "audio_pulse" in d else None
    if pulse_options is not None and mix_plan is not None:
        raise ValueError("audio_pulse is not supported with sound_mix")
    if pulse_options is not None and sound is None:
        raise ValueError("audio_pulse needs a supplied sound track or synthetic audio")
    for i, (shot, ((incoming, _), (outgoing, _))) in enumerate(zip(shots, dip_windows)):
        incoming=max(incoming,opening_blends.get(i,{}).get("frames",0))
        hold = shot.get("reading_hold_frames",0)
        if hold and (outgoing or pulse_options is not None or incoming >= shot["frames"]-hold):
            raise ValueError("reading hold cannot overlap a picture transition or changing video pulse")
    src_audio=local_edit.input_file(sound,project.parent,{".wav",".m4a"}) if sound not in (None,"synthetic") else None
    align_reference=None
    if "sound_align_reference" in d:
        if not src_audio or Path(src_audio).suffix.lower()!=".wav" or "beat_cut_snap" in d:
            raise ValueError("sound alignment needs a supplied WAV and cannot be combined with beat_cut_snap")
        align_reference=local_edit.input_file(d["sound_align_reference"],project.parent,{".wav"})
    if sum(k in d for k in ("srt_file", "words", "lrc_file")) > 1:
        raise ValueError("use only one caption input: srt_file, words, or lrc_file")
    if "lrc_unit" in d and "lrc_file" not in d:
        raise ValueError("lrc_unit requires lrc_file")
    caption_source=None
    if "lrc_file" in d:
        source=local_edit.input_file(d["lrc_file"],project.parent,{".lrc"})
        captions,caption_source=production_captions.load_lrc_cues(source,d.get("lrc_unit","line"),total,fps)
    elif "srt_file" in d:
        captions=caption_import.load_srt(local_edit.input_file(d["srt_file"],project.parent,{".srt"}))["cues"]
    else:
        captions=d.get("words")
    if (isinstance(d.get("burn_captions"),dict) and "word_highlight" in d["burn_captions"]
            and "lyric_reference" not in d):
        raise ValueError("word_highlight requires lyric_reference")
    approved_lyrics=None
    if "lyric_reference" in d:
        if (not isinstance(d.get("burn_captions"),dict)
                or d["burn_captions"].get("layout")!="vertical_safe" or captions is None):
            raise ValueError("lyric_reference requires burned vertical_safe captions")
        approved_path=local_edit.input_file(d["lyric_reference"],project.parent,{".json"})
        approved_lyrics=lyric_review.reference(approved_path,captions)
    timing_audit=None
    if "lyric_timing_review" in d:
        if approved_lyrics is None:
            raise ValueError("lyric_timing_review requires approved lyric_reference captions")
        path=local_edit.input_file(d["lyric_timing_review"],project.parent,{".json"})
        timing_audit=lyric_timing_review.review(path,approved_lyrics[0],total*1000//fps)
    burn=burn_captions.compile_ass(d["burn_captions"],captions,width,height,fps,total) if "burn_captions" in d else None
    uses_aac=bool(src_audio and Path(src_audio).suffix.lower()==".m4a")
    master=loudness_master.options(d["audio_master"]) if "audio_master" in d else None
    if master is not None and (uses_aac or (sound is None and not (spatial or cross_plan or mix_plan))):
        raise ValueError("audio_master needs WAV, synthetic or mixed sound; preserved AAC is not changed")
    source_types = {"clip": {".mp4", ".mov", ".m4v"}, "reveal": {".png"}, "vector": {".svg"}}
    prepared = [local_edit.input_file(s["source"], project.parent,
                                      source_types.get(s["kind"], {".json"})) for s in shots]
    overlay_plans = [native_vector.overlay_plan(s["vector_overlay"], project.parent, s["frames"])
                     if "vector_overlay" in s else None for s in shots]
    stroke_plans = [stroke_overlay.prepare(
        read_obj(local_edit.input_file(s["stroke_overlay"], project.parent, {".json"}),250000),
        width,height,fps,s["frames"]) if "stroke_overlay" in s else None for s in shots]
    output=Path(output).absolute()
    if output.suffix.lower()!=".mp4" or output.exists() or output.is_symlink():raise ValueError("choose new MP4 output")
    side=output.with_suffix(".srt")
    evidence=output.with_suffix(".receipt.json")
    if any(x.exists() or x.is_symlink() for x in (side,evidence)):raise ValueError("companion file already exists")
    ff=shutil.which("ffmpeg")
    if not ff:raise ValueError("FFmpeg required")
    snap_result = None
    if "beat_cut_snap" in d:
        if (not src_audio or storyboard is not None or len(shots) < 2 or dips
                or captions is not None or any(s["kind"] != "clip" or s.get("reading_hold_frames") for s in shots)):
            raise ValueError("beat cut snap needs supplied audio and explicit clip shots without captions, holds or dips")
        fp=shutil.which("ffprobe")
        if not fp:raise ValueError("ffprobe required for beat cut snap")
        snap_options=beat_cut_snap.options(d["beat_cut_snap"])
        capacities=[beat_cut_snap.capacity(local_edit.receipt(fp,src),fps) for src in prepared]
        shots,snap_result=beat_cut_snap.snap(local_edit.run_tool,ff,src_audio,fps,shots,capacities,snap_options)
        if cut_review is not None and cut_review[0] not in (None,snap_options[0]):
            raise ValueError("beat cut review and snap need the same BPM")
        cut_review=(snap_options[0],cut_review[1] if cut_review else 1)
    with tempfile.TemporaryDirectory(prefix=".white-rose-produce-",dir=output.parent) as folder:
        work=Path(folder)
        alignment=None
        if align_reference is not None:
            corrected=work/"supplied.wav"
            alignment=wave_exact.align_wav(align_reference,src_audio,corrected)
            alignment.update(reference_file=Path(align_reference).name,target_file=Path(src_audio).name)
            src_audio=corrected
        cross_result = audio_crossfade.mix(cross_plan,work/"crossfade.wav") if cross_plan else None
        spatial_result = (sound_stage.mix(d["sound_stage"], project.parent, total, fps, work/"stage.wav")
                          if spatial else None)
        clips=[]; receipts=[]; at=0
        used_swatches = set()
        for i,(s,source) in enumerate(zip(shots,prepared)):
            kind=s["kind"];shot_frames=s["frames"]
            hold=s.get("reading_hold_frames",0);frames=shot_frames-hold
            item={"kind":kind,"start_frame":at,"end_frame_exclusive":at+shot_frames}
            if storyboard is not None:
                item["scene_id"] = storyboard["scenes"][i]["scene_id"]
            name=f"shot{i:02}.mp4"
            if kind in ("draw","language"):
                scene=read_obj(source,300000)
                if kind=="language":
                    scene,item["language_workers"]=language_layers.make_scene(scene,work)
                scene.update(fps=fps,frames=frames)
                if "rig" in scene:
                    rig=rig_motion.rig({**scene["rig"],"frames":frames})
                    qa=rig_motion.diagnose({"frames":rig["frames"]})
                    if not qa.get("pass"):raise ValueError("rig failed foot-contact check")
                    item["rig_contact_check"]=qa
                src=work/f"draw{i:02}.json";src.write_text(json.dumps(scene),encoding="utf8")
                drawing_result=local_draw.render(src,work/name,palette_overrides=palette if kind=="draw" else None)
                if kind=="draw":
                    used_swatches.update(drawing_result.get("drawing_palette", {}))
                for proof in ("stroke_schedule", "camera_2d", "camera_roll", "focus_light", "spark_burst", "drawing_exposure", "drawing_palette", "motion_wave", "focus_rack", "foil_sweep", "highlight_glow", "iris_aperture", "drifting_petals", "edge_vignette"):
                    if proof in drawing_result:
                        item[proof]=drawing_result[proof]
            elif kind=="pixel":
                scene=read_obj(source,200000)
                if scene.get("frames")!=frames:
                    raise ValueError("pixel source and production shot must have the same frame count")
                item["pixel"]=japan_pixel.render({**scene,"fps":fps},work/name)
            elif kind=="ink":
                item["ink"] = production_ink.render(read_obj(source, 50000), work/name,
                                                    width=width, height=height, fps=fps,
                                                    frames=frames, ff=ff)
            elif kind=="stroke_ir":
                item["stroke_ir"]=production_strokeir.render(read_obj(source,250000),work/name,
                                    width=width,height=height,frames=frames,fps=fps,ff=ff)
            elif kind=="hatch":
                item["hatch"]=production_hatch.render(read_obj(source,16000),work/name,
                                    width=width,height=height,frames=frames,fps=fps,ff=ff)
            elif kind=="cad3d":
                item["cad3d"]=native_cad_orbit.render(read_obj(source, 4096),work/name,
                                     width=width,height=height,frames=frames,fps=fps,ff=ff)
            elif kind=="cad":
                item["cad"]=native_cad.render(read_obj(source, 16000),work/name,
                                    width=width,height=height,frames=frames,fps=fps,ff=ff)
            elif kind=="document":
                item["document"]=document_shot.render(read_obj(source,16000),work/name,
                                    root=project.parent,width=width,height=height,frames=frames,fps=fps,ff=ff)
            elif kind=="photo":
                item["photo"]=photo_camera.render(read_obj(source, 16000),work/name,
                                    root=project.parent,width=width,height=height,frames=frames,fps=fps,ff=ff)
            elif kind=="poster":
                item["poster"]=native_poster.render(read_obj(source, 16000),work/name,
                                    root=project.parent,width=width,height=height,frames=frames,fps=fps,ff=ff)
            elif kind=="diagram":
                item["diagram"]=native_graph.render(read_obj(source, 16000),work/name,
                                    width=width,height=height,frames=frames,fps=fps,ff=ff)
            elif kind=="shader":
                layer_plan=overlay_plans[i]
                shader_output=work/(f"shader{i:02}.mp4" if layer_plan else name)
                item["shader"]=native_shader.render(read_obj(source, 4096),shader_output,
                                    width=width,height=height,frames=frames,fps=fps,ff=ff)
                if layer_plan:
                    item["vector_overlay"]=native_vector.composite(
                        shader_output,work/name,layer_plan,width=width,height=height,
                        frames=frames,fps=fps,ff=ff)
            elif kind=="vector":
                item["vector"]=native_vector.render(source,work/name,width=width,height=height,
                                                    frames=frames,fps=fps,ff=ff,stages=s.get("vector_stages"))
            elif kind=="reveal":
                item["reveal"] = reference_reveal.render(source, work/name, fps=fps, frames=frames, ff=ff)
            elif kind=="cinema":
                scene=read_obj(source,50000)
                c={**scene["cinema"],"fps":fps,"frames":frames}
                item["camera"]=cinema.proof(c,work/name)
            elif stroke_plans[i] is not None:
                item["stroke_overlay"]=stroke_overlay.composite(source,work/name,stroke_plans[i],
                                    width=width,height=height,fps=fps,frames=frames,ff=ff)
            elif overlay_plans[i] is not None:
                item["vector_overlay"] = native_vector.composite(
                    source, work/name, overlay_plans[i], width=width, height=height,
                    frames=frames, fps=fps, ff=ff)
            else:
                name=f"shot{i:02}"+Path(source).suffix.lower()
                shutil.copyfile(source,work/name)
            clip={"file":name,"frames":shot_frames}
            if hold: clip["reading_hold_frames"]=hold
            if s.get("reverse_picture"): clip["reverse_picture"]=True
            if "picture_freeze" in s: clip["picture_freeze"]=s["picture_freeze"]
            if "picture_retime" in s: clip["picture_retime"]=s["picture_retime"]
            if "picture_pov" in s: clip["picture_pov"]=s["picture_pov"]
            if "picture_handheld" in s: clip["picture_handheld"]=s["picture_handheld"]
            if "grade" in s: clip["grade"]=s["grade"]
            if "reframe_9_16" in s: clip["reframe_9_16"]=s["reframe_9_16"]
            clips.append(clip)
            receipts.append(item);at+=shot_frames
        unseen = sorted(palette.keys() - used_swatches)
        if unseen:
            raise ValueError("unused drawing_palette swatches: " + ", ".join(unseen))
        edit={"width":width,"height":height,"fps":fps,"clips":clips,"transitions":dips}
        if captions is not None:edit["words"]=captions
        if master is not None:edit["audio_master"]=master
        if spatial_result:
            audio=spatial_result
            edit["music"]="stage.wav"
        elif cross_result:
            audio=cross_result
            edit["music"]="crossfade.wav"
        elif mix_plan:
            audio=duck_audio.mix(mix_plan,work/"ducked-mix.wav")
            edit["music"]="ducked-mix.wav"
        elif sound=="synthetic":
            audio=_score(work/"score.wav",total,fps,[s["start_frame"] for s in receipts])
            edit["music"]="score.wav"
        elif src_audio and not uses_aac:
            if alignment is None:
                shutil.copyfile(src_audio,work/"supplied.wav")
            edit["music"]="supplied.wav"
            audio={"type":"supplied_wav_encoded_to_aac"}
            if alignment is not None:
                audio["alignment"]=alignment
        else:audio={"type":"none"}
        job=work/"edit.json";job.write_text(json.dumps(edit),encoding="utf8")
        test=work/"final.mp4"
        pulse=None
        if pulse_options is not None:
            analysis_source=work/"score.wav" if sound=="synthetic" else src_audio
            pulse=audio_pulse.analyze(local_edit.run_tool,ff,analysis_source,fps,total,pulse_options)
        result=local_edit.edit(job,test,pulse=pulse)
        if pulse is not None:
            result["audio_pulse"]=pulse
        srt_path=test.with_suffix(".srt")
        if burn:
            unburned=test
            ass=work/"captions.ass"
            ass.write_text(burn[0],encoding="utf-8")
            burned=work/"burned.mp4"
            reference=work/"plate-only.mp4" if approved_lyrics and "backplate" in burn[1] else None
            result["burn_captions"]=burn_captions.render(ff,test,burned,ass,burn[1],contrast_reference=reference)
            if reference is not None:
                unburned=reference
            test=burned
            result["sha256"]=hashlib.sha256(test.read_bytes()).hexdigest()
        if uses_aac:
            aac_out=work/"original-audio.mp4"
            audio=aac_preserve.copy_into(test,src_audio,aac_out)
            test=aac_out
            result.update(audio="aac_packet_copy",source_audio_preserved=True,sha256=hashlib.sha256(test.read_bytes()).hexdigest())
        if chapters is not None:
            chapter_out=work/"chaptered.mp4"
            fp=shutil.which("ffprobe")
            if not fp:raise ValueError("ffprobe required for chapters")
            result["chapters"]=production_chapters.remux(
                local_edit.run_tool,ff,fp,test,chapter_out,chapters,result["cut_ranges"],fps)
            test=chapter_out
            result["sha256"]=hashlib.sha256(test.read_bytes()).hexdigest()
        local_edit.run_tool(ff,["-v","error","-xerror","-nostdin","-protocol_whitelist","file","-f","mov","-i",str(test),"-f","null","-"],timeout=90)
        if cut_review is not None:
            result["beat_cut_review"]=beat_cut_review.report(
                local_edit.run_tool,ff,test,fps,total,result["cut_ranges"],sound is not None or mix_plan is not None or cross_plan is not None or spatial,cut_review)
        if snap_result is not None:
            result["beat_cut_snap"]=snap_result
            moved={c["new_frame"] for c in snap_result["cuts"] if c["delta_frames"]}
            measured={c["cut_frame"] for c in result["beat_cut_review"]["cuts"] if abs(c["delta_frames"]) <= 1}
            if not moved <= measured:
                raise ValueError("a moved cut did not match an audible beat in the exported soundtrack")
        result.update(file=output.name,subtitles=side.name if captions is not None else None,shots=receipts,sound=audio,decode_verified=True)
        if storyboard is not None:
            result["storyboard"] = storyboard
        if caption_source is not None:
            result["caption_source"]=caption_source
        if captions is not None:
            result["subtitle_sha256"]=hashlib.sha256(srt_path.read_bytes()).hexdigest()
        if approved_lyrics:
            result["lyric_review"]=lyric_review.report(ff,unburned,test,srt_path,approved_lyrics,result["burn_captions"])
        if timing_audit is not None:
            result["lyric_timing_review"]=timing_audit
        r=work/"receipt.json";r.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
        outputs=[(test,output),(r,evidence)]
        if captions is not None: outputs.append((srt_path,side))
        published=[]
        try:
            for a,b in outputs:os.link(a,b);published.append(b)
        except OSError:
            for p in published:p.unlink()
            raise
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("project",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args()
    try:print(json.dumps(produce(a.project,a.output),ensure_ascii=False,indent=2))
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError,StopIteration) as e:
        p.exit(2,f"White Rose production: {e}\n")
if __name__=="__main__":main()
