"""Composite shot-local timed ink onto an imported canvas-ready video."""
import hashlib
from pathlib import Path
import shutil
import tempfile

from . import local_edit, production_strokeir


def prepare(spec, width, height, fps, frames):
    if width*height*frames>160_000_000 or not 12<=frames<=96:
        raise ValueError("stroke_overlay exceeds raster or frame budget")
    if not isinstance(spec,dict) or set(spec)-{"strokes","source","params","ink"}:
        raise ValueError("stroke_overlay expects strokes, source, optional params and ink; paper is transparent")
    ink=spec.get("ink","#f4cca5")
    # The shared compiler validates geometry, provenance, timeline and color.
    # Choose a distinct paper for its input contract; never rasterize it.
    paper="#ffffff" if isinstance(ink,str) and ink.lower()=="#000000" else "#000000"
    ir,colors=production_strokeir.prepare({**spec,"paper":paper},width,height,(frames-1)/fps)
    return ir,colors[1]


def composite(source, dest, plan, *, width, height, fps, frames, ff):
    from PIL import Image

    ir, ink = plan
    fp=shutil.which("ffprobe")
    if not fp:
        raise ValueError("stroke_overlay requires ffprobe")
    video=next((s for s in local_edit.receipt(fp,source)["streams"] if s.get("codec_type")=="video"),{})
    if ((video.get("width"),video.get("height"))!=(width,height)
            or video.get("sample_aspect_ratio") not in (None,"1:1","N/A")):
        raise ValueError("stroke_overlay requires matching canvas and square pixels")
    with tempfile.TemporaryDirectory(prefix="ink-overlay-",dir=Path(dest).parent) as folder:
        work=Path(folder)
        layer=Image.new("RGBA",(width,height),ink)
        distinct=set()
        contact=[]
        for i,mask in enumerate(production_strokeir.masks(ir,width,height,fps,frames)):
            if mask.getbbox():
                contact.append(i)
            distinct.add(hashlib.sha256(mask.tobytes()).hexdigest())
            layer.putalpha(mask)
            layer.save(work/f"ink-{i:03}.png",compress_level=1)
        if not contact or len(distinct)<2:
            raise ValueError("stroke_overlay needs visible progressive ink")
        filters=(f"[0:v:0]setpts=PTS-STARTPTS,fps={fps},setsar=1,format=rgb24[base];"
                 "[1:v:0]format=rgba[art];"
                 "[base][art]overlay=shortest=1:format=rgb:alpha=straight[picture]")
        local_edit.run_tool(ff,["-v","error","-nostdin","-xerror",
            "-protocol_whitelist","file","-noautorotate","-threads","2","-f","mov","-i",str(source),
            "-protocol_whitelist","file","-framerate",str(fps),"-f","image2","-i",str(work/"ink-%03d.png"),
            "-filter_complex_threads","1","-filter_complex",filters,"-map","[picture]",
            "-frames:v",str(frames),"-an","-sn","-dn","-c:v","libx264","-threads","2",
            "-crf","15","-pix_fmt","yuv420p",str(dest)],timeout=90)
    if int(local_edit.receipt(fp,dest)["streams"][0].get("nb_frames",0))!=frames:
        raise ValueError("stroke_overlay clip is shorter than the requested shot")
    return {"ir_sha256":ir["sha256"],"stroke_count":ir["stroke_count"],
            "width_mode":ir["width_mode"],"first_visible_frame":contact[0],
            "distinct_alpha_frames":len(distinct),"audio_route":"unchanged_production_sound"}
