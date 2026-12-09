"""Typeset approved one-line cues into an ASS track without interpreting markup."""
from math import ceil
import shutil
import unicodedata

from . import aac_preserve, arabic_copy, caption_vertical_safe, local_edit, media

FONT="Noto Naskh Arabic"
COLORS={"warm":"&H00B6DEFF","white":"&H00FFFFFF"}


def compile_ass(spec, cues, width, height, fps, frames):
    if not isinstance(spec,dict) or set(spec)-{"style","copy_check","layout"}:
        raise ValueError("burn_captions accepts style, copy_check and layout")
    style=spec.get("style","warm")
    if not isinstance(style,str) or style not in COLORS:
        raise ValueError("burn_captions style must be warm or white")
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
    head=f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Caption,{FONT},{size},{COLORS[style]},&H00FFFFFF,&H00101010,&H60101010,-1,0,0,0,100,100,0,0,1,{max(1,round(size*.09))},1,2,{margin},{margin},{bottom},1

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
    events=[]
    covered=[]
    for cue in cues:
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
        events.append(f"Dialogue: 0,{stamp(start)},{stamp(stop)},Caption,,0,0,0,,{text}")
        covered.append([start,stop])
    details={"style":style,"font":FONT,"cue_frame_ranges":covered}
    if review is not None:
        details["copy_check"]=review
    if layout is not None:
        details["layout"]=layout
    return head+"\n".join(events)+"\n", details


def render(ff, source, target, ass, expected):
    fc=shutil.which("fc-match")
    fp=shutil.which("ffprobe")
    if not fc or not fp:
        raise ValueError("burn_captions requires Fontconfig and ffprobe")
    family=local_edit.run_tool(fc,["-f","%{family}",FONT],stdout=True,timeout=6).decode()
    if FONT not in family.split(","):
        raise ValueError(f"burn_captions requires the {FONT} font")
    if "layout" in expected:
        layout=expected["layout"]
        layout["cue_boxes_px"]=caption_vertical_safe.verify(ff,ass,layout,len(expected["cue_frame_ranges"]))
        layout["bbox_luma_threshold"]=caption_vertical_safe.LUMA_THRESHOLD
    before=local_edit.receipt(fp,source)["streams"]
    local_edit.run_tool(ff,["-v","error","-nostdin","-filter_threads","1",
                         "-protocol_whitelist","file","-f","mov","-threads","2","-i",str(source),
                         "-map","0:v:0","-map","0:a:0?","-vf","ass=filename=captions.ass:shaping=complex",
                         "-c:v","libx264","-threads","2","-preset","veryfast","-crf","18",
                         "-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",str(target)],
                         timeout=90,cwd=ass.parent)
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
