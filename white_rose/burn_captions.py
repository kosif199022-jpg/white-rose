"""Typeset approved one-line cues into an ASS track without interpreting markup."""
from math import ceil
import shutil
import unicodedata

from . import aac_preserve, arabic_copy, caption_vertical_safe, kinetic_text, local_edit, media

FONT="Noto Naskh Arabic"
COLORS={"warm":"&H00B6DEFF","white":"&H00FFFFFF"}


def _highlight(cues, sizes):
    if (not isinstance(sizes,list) or not 1<=len(sizes)<=48
            or any(type(n) is not int or not 1<=n<=4 for n in sizes)
            or sum(sizes)!=len(cues) or len(cues)>48):
        raise ValueError("word_highlight pages must cover all 1–48 cues with 1–4 words per page")
    decorated=[]
    start=0
    for n in sizes:
        page=cues[start:start+n]
        words=[cue["text"] for cue in page]
        if any(len(word)>28 or not word or any(c.isspace() for c in word) for word in words):
            raise ValueError("word_highlight requires one approved word per cue")
        if len(" ".join(words))>84:
            raise ValueError("word_highlight line is too long; split the page")
        if any(a["end_ms"]!=b["start_ms"] for a,b in zip(page,page[1:])):
            raise ValueError("word_highlight needs contiguous timings inside each page; split at pauses")
        for active in range(n):
            # Only generated overrides are inserted. Without per-word scaling,
            # complex Arabic shaping and the full line keep the same layout.
            decorated.append(" ".join(r"{\1c&H5EE4FF&}"+w+r"{\1c&HFFFFFF&}"
                                      if i==active else w for i,w in enumerate(words)))
        start+=n
    return decorated


def _rise_events(text,start,stop,width,height,bottom,fps):
    if stop-start < 6:
        raise ValueError("kinetic captions need at least six displayed frames per cue")
    # Use the whole authored string as one shaped unit. There are no tags
    # inside it, and no repeated entrance with a new time origin mid-line.
    rise=max(2,round(height*.018))
    ramp=min(8,max(3,round(fps*.28)),stop-start-1)
    plan=kinetic_text.kinetic_text_sample(
        [{"word":text,"start_s":0,"end_s":(ramp+1)/fps}],fps=fps,
        enter_s=ramp/fps,exit_s=0,rise_px=rise,highlight_scale=1)
    out=[]
    for step in range(ramp):
        state=plan["frames"][step]["words"][0]
        opacity=.25+.75*state["opacity"]
        alpha=round(255*(1-opacity))
        y=height-bottom+round(state["dy_px"])
        overrides=rf"{{\pos({width//2},{y})\alpha&H{alpha:02X}&}}"
        out.append((start+step,start+step+1,overrides+text))
    out.append((start+ramp,stop,rf"{{\pos({width//2},{height-bottom})}}"+text))
    return out,plan["sha256"]


def compile_ass(spec, cues, width, height, fps, frames):
    if not isinstance(spec,dict) or set(spec)-{"style","copy_check","layout","backplate","word_highlight","motion"}:
        raise ValueError("burn_captions accepts style, copy_check, layout, backplate, word_highlight and motion")
    style=spec.get("style","warm")
    if not isinstance(style,str) or style not in COLORS:
        raise ValueError("burn_captions style must be warm or white")
    motion="motion" in spec
    if motion and (spec["motion"]!="soft_rise" or spec.get("layout")!="vertical_safe"
                   or "backplate" in spec or "word_highlight" in spec):
        raise ValueError("soft_rise motion needs vertical_safe and does not combine with backplate or word_highlight")
    media.captions({"words":cues})
    size=max(14,round(min(width,height)*.085))
    margin=max(4,round(width*.085))
    bottom=max(6,round(height*.13))
    layout=None
    if "layout" in spec:
        if spec["layout"] != "vertical_safe":
            raise ValueError("burn_captions layout must be vertical_safe")
        layout=caption_vertical_safe.prepare(width,height,len(cues))
        margin=max(margin,ceil(width*.145))
        bottom=ceil(height*.325)
    if "backplate" in spec and (spec["backplate"]!="dark" or layout is None):
        raise ValueError("dark caption backplate requires vertical_safe layout")
    # Infer the base direction for the whole highlighted line, not each span.
    encoding=-1 if "word_highlight" in spec or motion else 1
    head=f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Caption,{FONT},{size},{COLORS[style]},&H00FFFFFF,&H00101010,&H60101010,-1,0,0,0,100,100,0,0,1,{max(1,round(size*.09))},1,2,{margin},{margin},{bottom},{encoding}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    gate=spec.get("copy_check")
    if gate not in (None,"report","strict"):
        raise ValueError("copy_check must be report or strict")
    review=None
    if gate:
        lines=[{"text":c["text"],"duration_s":(c["end_ms"]-c["start_ms"])/1000} for c in cues]
        review=arabic_copy.arabic_copy_report(arabic_copy.arabic_copy_plan(lines))
        if gate=="strict" and not review["ok"]:
            raise ValueError("Arabic copy check rejected the cues; run in report mode to inspect findings")
    pages=None
    if "word_highlight" in spec:
        if layout is None or style!="white":
            raise ValueError("word_highlight requires vertical_safe layout and white style")
        pages=_highlight(cues,spec["word_highlight"])
    events=[]
    covered=[]
    pose_counts=[]
    pose_hashes=[]
    for i,cue in enumerate(cues):
        text=cue["text"]
        if any(c in "{}\\<>" or unicodedata.category(c)[0]=="C" for c in text):
            raise ValueError("burn_captions needs plain text without control codes or markup")
        if len(text)>84 or max(map(len,text.split()),default=0)>28:
            raise ValueError("split long captions before burning them")
        start=(cue["start_ms"]*fps+999)//1000
        stop=(cue["end_ms"]*fps+999)//1000
        if cue["end_ms"]*fps>frames*1000 or not 0<=start<stop<=frames:
            raise ValueError("burned cue is outside the timeline or shorter than one displayed frame")
        def stamp(frame):
            centiseconds=frame*100//fps
            return f"{centiseconds//360000}:{centiseconds//6000%60:02}:{centiseconds//100%60:02}.{centiseconds%100:02}"
        display=pages[i] if pages is not None else text
        if motion:
            poses,pose_hash=_rise_events(display,start,stop,width,height,bottom,fps)
            pose_counts.append(len(poses))
            pose_hashes.append(pose_hash)
        else:
            poses=[(start,stop,display)]
        events.extend(f"Dialogue: 0,{stamp(a)},{stamp(b)},Caption,,0,0,0,,{line}"
                      for a,b,line in poses)
        covered.append([start,stop])
    details={"style":style,"font":FONT,"cue_frame_ranges":covered}
    if motion:
        caption_vertical_safe.prepare(width,height,len(events))
        details["motion"]={"preset":"soft_rise","event_counts":pose_counts,
                           "plan_sha256":pose_hashes}
    if pages is not None:
        details["word_highlight"]={"page_sizes":spec["word_highlight"],"active_hex":"#FFE45E",
                                   "timing":"exact_authored_word_intervals","layout":"fixed_full_line"}
    if review is not None:
        details["copy_check"]=review
    if layout is not None:
        details["layout"]=layout
    if "backplate" in spec:
        details["backplate"]="dark"
    return head+"\n".join(events)+"\n", details


def _plate_script(body, layout, *, text_visible):
    """Raster-verified caption area with padding, bound to the same ASS timestamps."""
    raw_lines=body.splitlines()
    glyphs=[line for line in raw_lines if line.startswith("Dialogue: 0,")]
    boxes=layout["cue_boxes_px"]
    if len(glyphs)!=len(boxes):
        raise ValueError("caption backplate cue count mismatch")
    width=layout["canvas_px"][0]
    padding=max(3,round(width*.02))
    sl,st,sr,sb=layout["safe_box_px"]
    plates=[]
    regions=[]
    for line,box in zip(glyphs,boxes):
        left,top,right,bottom=box
        l,t,r,b=left-padding,top-padding,right+padding,bottom+padding
        if not (sl<=l<r<=sr and st<=t<b<=sb):
            raise ValueError("caption backplate leaves the safe region; shorten the cue")
        _,start,end,_=line.split(",",3)
        # This path is constructed entirely from measured integer pixels.
        drawing=r"{\an7\pos(0,0)\bord0\shad0\p1}"+f"m {l} {t} l {r+1} {t} {r+1} {b+1} {l} {b+1}"
        plates.append(f"Dialogue: 0,{start},{end},Plate,,0,0,0,,{drawing}")
        regions.append([l,t,r,b])
    out=[]
    for line in raw_lines:
        if line.startswith("Dialogue: 0,"):
            continue
        out.append(line)
        if line.startswith("Style: Caption,"):
            fields=line.split(",")
            fields[0]="Style: Plate"
            fields[3]="&H18201912"
            out.append(",".join(fields))
    if text_visible:
        layout["plate_boxes_px"]=regions
    return "\n".join(out+plates+([line.replace("Dialogue: 0,","Dialogue: 1,",1) for line in glyphs]
                                if text_visible else []))+"\n"


def _encode(ff, source, target, ass):
    local_edit.run_tool(ff,["-v","error","-nostdin","-filter_threads","1",
                         "-protocol_whitelist","file","-f","mov","-threads","2","-i",str(source),
                         "-map","0:v:0","-map","0:a:0?","-vf",f"ass=filename={ass.name}:shaping=complex",
                         "-c:v","libx264","-threads","2","-preset","veryfast","-crf","18",
                         "-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",str(target)],
                         timeout=90,cwd=ass.parent)


def render(ff, source, target, ass, expected, *, contrast_reference=None):
    fc=shutil.which("fc-match")
    fp=shutil.which("ffprobe")
    if not fc or not fp:
        raise ValueError("burn_captions requires Fontconfig and ffprobe")
    family=local_edit.run_tool(fc,["-f","%{family}",FONT],stdout=True,timeout=6).decode()
    if FONT not in family.split(","):
        raise ValueError(f"burn_captions requires the {FONT} font")
    if "layout" in expected:
        layout=expected["layout"]
        motion=expected.get("motion")
        if motion:
            bounds=caption_vertical_safe.verify(ff,ass,layout,sum(motion["event_counts"]),opaque=True)
            i=0
            layout["cue_boxes_px"]=[]
            for n in motion["event_counts"]:
                b=bounds[i:i+n]
                layout["cue_boxes_px"].append([min(x[0] for x in b),min(x[1] for x in b),
                                               max(x[2] for x in b),max(x[3] for x in b)])
                i+=n
            motion["verified_raster_poses"]=i
        else:
            layout["cue_boxes_px"]=caption_vertical_safe.verify(ff,ass,layout,len(expected["cue_frame_ranges"]))
        if "word_highlight" in expected:
            # Fix the plate to the union of measured boxes on the same page.
            # Accent-colored edge pixels can cross the luma threshold by 1 px.
            boxes=layout["cue_boxes_px"]
            i=0
            for size in expected["word_highlight"]["page_sizes"]:
                group=boxes[i:i+size]
                fixed=[min(b[0] for b in group),min(b[1] for b in group),
                       max(b[2] for b in group),max(b[3] for b in group)]
                boxes[i:i+size]=[fixed[:] for _ in group]
                i+=size
        layout["bbox_luma_threshold"]=caption_vertical_safe.LUMA_THRESHOLD
    if "backplate" in expected:
        body=ass.read_text(encoding="utf-8")
        ass.write_text(_plate_script(body,layout,text_visible=True),encoding="utf-8")
        if contrast_reference is not None:
            baseline=ass.with_name("plate-only.ass")
            baseline.write_text(_plate_script(body,layout,text_visible=False),encoding="utf-8")
            _encode(ff,source,contrast_reference,baseline)
    before=local_edit.receipt(fp,source)["streams"]
    _encode(ff,source,target,ass)
    after=local_edit.receipt(fp,target)["streams"]
    info=lambda streams:[(x.get("width"),x.get("height"),x.get("nb_frames"),x.get("avg_frame_rate"))
                         for x in streams if x.get("codec_type")=="video"]
    if info(before)!=info(after):
        raise ValueError("caption render changed video geometry or timing")
    n_before=sum(x.get("codec_type")=="audio" for x in before)
    n_after=sum(x.get("codec_type")=="audio" for x in after)
    if n_before!=n_after:raise ValueError("caption render changed audio stream count")
    expected["edited_audio_packets_unchanged"]=None
    if n_before:
        def packets(path):
            return aac_preserve._packet_values(aac_preserve._probe(fp,path,packets=True))
        if packets(source)!=packets(target):
            raise ValueError("caption render changed encoded audio packets")
        expected["edited_audio_packets_unchanged"]=True
    return expected
