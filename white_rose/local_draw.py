"""Render an explicit drawing scene locally to a silent video; not an MCP tool."""
import argparse
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from . import camera_2d, camera_roll, drawing_exposure, drifting_petals, edge_vignette, foil_sweep, focus_light, focus_rack, highlight_glow, iris_aperture, motion_wave, spark_burst
from .drawing import ink_schema, paint, paper, rain
from .production import integer
from .rig_motion import rig
from .local_edit import run_tool, receipt

def overlay_rain(pixels, w,h,drops):
    for x,y,tx,ty in drops:
        x,y,tx,ty=x*w,y*h,tx*w,ty*h
        n=min(160,max(1,round(math.hypot(x-tx,y-ty))))
        for i in range(n):
            t=i/n
            ix,iy=round(tx+(x-tx)*t),round(ty+(y-ty)*t)
            if 0<=ix<w and 0<=iy<h:
                o=(iy*w+ix)*3
                a=round(20+35*t)
                for j,k in enumerate((150,208,238)):
                    pixels[o+j]=(pixels[o+j]*(255-a)+k*a)//255

def render(src,dest, *, palette_overrides=None):
    ff=shutil.which("ffmpeg");fp=shutil.which("ffprobe")
    if not ff or not fp: raise ValueError("ffmpeg and ffprobe must be installed")
    with src.open("rb") as f: raw=f.read(500_001)
    if len(raw)>500_000: raise ValueError("oversized scene")
    data=json.loads(raw)
    if not isinstance(data,dict): raise ValueError("scene must be an object")
    fps=integer(data.get("fps",20),12,30)
    frames=integer(data.get("frames",40),2,120)
    timing, swatches = {}, {}
    sc=ink_schema(data,report=timing,palette_overrides=palette_overrides,palette_report=swatches)
    w,h=sc[:2]
    if w%2 or h%2 or frames*w*h>24_000_000:
        raise ValueError("even dimensions required; output must fit pixel budget")
    windows = camera = None
    if "camera_2d" in data:
        windows, camera = camera_2d.track(data["camera_2d"], frames, w, h)
        try:
            from PIL import Image
        except ImportError as exc:
            raise ValueError("camera_2d requires Pillow") from exc
    roll = camera_roll.prepare(data["camera_roll"], frames) if "camera_roll" in data else None
    mask = focus = None
    if "focus_light" in data:
        mask, focus = focus_light.prepare(data["focus_light"], w, h)
    sparks = (spark_burst.prepare(data["spark_burst"], w, h, frames)
              if "spark_burst" in data else None)
    exposure = (drawing_exposure.compile_exposure(data["drawing_exposure"], frames)
                if "drawing_exposure" in data else None)
    waves = (motion_wave.prepare(data["motion_wave"], w, h, frames)
             if "motion_wave" in data else None)
    rack = (focus_rack.prepare(data["focus_rack"], w, h, frames)
            if "focus_rack" in data else None)
    foil = (foil_sweep.prepare(data["foil_sweep"], w, h, frames)
            if "foil_sweep" in data else None)
    glow = highlight_glow.prepare(data["highlight_glow"]) if "highlight_glow" in data else None
    aperture=(iris_aperture.prepare(data["iris_aperture"],w,h,frames)
              if "iris_aperture" in data else None)
    petals=(drifting_petals.prepare(data["drifting_petals"],w,h,frames)
            if "drifting_petals" in data else None)
    vignette = (edge_vignette.prepare(data["edge_vignette"], w, h)
                if "edge_vignette" in data else None)
    strokes=sc[-1]
    estimated=0
    for _,_,r,_,points,_,_ in strokes:
        steps=sum(math.ceil(math.dist(a[:2],b[:2])/max(.7,r*.28))+2 
                  for a,b in zip(points,points[1:])) or 2
        estimated+=steps*(2*math.ceil(r)+3)**2
    if estimated*frames>130_000_000:
        raise ValueError("animation stroke work budget exceeded")
    poses=rig({**data["rig"], "frames":frames})["frames"] if "rig" in data else None
    drops=rain({**data["rain"],"frames":frames,"fps":fps})["frames"] if "rain" in data else None
    if drops is not None and len(drops)!=frames: raise ValueError("particle length must match scene")
    dest=dest.absolute()
    if dest.suffix.lower()!=".mp4" or dest.exists() or dest.is_symlink():
        raise ValueError("output must be a new mp4")
    with tempfile.TemporaryDirectory(dir=dest.parent,prefix=".white-rose-draw-") as folder:
        folder=Path(folder)
        stage=folder/"rgb.dat"; video=folder/"drawing.mp4";bg=paper(sc)
        with stage.open("wb") as f:
            previous_frame = None
            for i in range(frames):
                draw_frame = exposure[0][i] if exposure is not None else i
                if draw_frame != previous_frame:
                    draw_sc=sc
                    if poses is not None:
                        if estimated*frames>65_000_000: raise ValueError("reduce the scene before including a rig")
                        fr=poses[draw_frame]; x,y=fr["root"]
                        body=[{"points":[[x,y],[x,y-35]],"radius":4,"color":"#e3bf8e"},
                              {"points":[[x,y-46]],"radius":8,"color":"#f3dcb6"}]
                        for name,L in fr["limbs"].items():
                            color="#75b9be" if name.lower().startswith("left") else "#dc807f"
                            body.append({"points":[L["anchor"],L["joint"],L["tip"]],"radius":3.5,"color":color})
                        extra=ink_schema({"width":w,"height":h,"strokes":body})[-1]
                        draw_sc=(*sc[:-1],sc[-1]+extra)
                    base_pixels=paint(draw_sc,draw_frame/(frames-1),bg)
                    previous_frame=draw_frame
                pixels = motion_wave.apply(base_pixels, w, h, i, waves) if waves is not None else base_pixels
                if drops is not None:
                    pixels=bytearray(pixels)
                    overlay_rain(pixels,w,h,drops[i])
                if sparks is not None:
                    pixels = spark_burst.apply(pixels, w, h, i, sparks)
                angle = roll[0][1][i] if roll is not None else 0
                if angle:
                    box = windows[i] if windows is not None else (0, 0, w, h)
                    pixels = camera_roll.apply(pixels, w, h, box, angle, roll[0][0])
                elif windows is not None:
                    box = windows[i]
                    if box != (0, 0, w, h):
                        raster = Image.frombytes("RGB", (w,h), bytes(pixels))
                        pixels = raster.resize((w,h), resample=Image.Resampling.BICUBIC, box=box).tobytes()
                if rack is not None:
                    pixels = focus_rack.apply(pixels, w, h, i, rack)
                if mask is not None:
                    pixels=focus_light.apply(pixels,w,h,mask)
                if foil is not None:
                    pixels=foil_sweep.apply(pixels,w,h,i,foil)
                if glow is not None:
                    pixels=highlight_glow.apply(pixels,w,h,glow)
                if petals is not None:
                    pixels=drifting_petals.apply(pixels,w,h,i,petals)
                if vignette is not None:
                    pixels=edge_vignette.apply(pixels,w,h,vignette)
                f.write(iris_aperture.apply(pixels,w,h,i,aperture) if aperture is not None else pixels)
        run_tool(ff,["-nostdin","-hide_banner","-loglevel","error","-f","rawvideo",
                     "-pixel_format","rgb24","-video_size",f"{w}x{h}","-framerate",str(fps),
                     "-i",str(stage),"-an","-c:v","libx264","-threads","2","-pix_fmt","yuv420p",
                     "-crf","18","-movflags","+faststart",str(video)],timeout=40)
        probe=receipt(fp,video);stream=probe["streams"][0]
        if (len(probe["streams"]),stream.get("width"),stream.get("height"),int(stream.get("nb_frames",0)))!=(1,w,h,frames):
            raise ValueError("export check failed")
        os.link(video,dest)
    return {"file":dest.name,"frames":frames,"fps":fps,"width":w,"height":h,"audio":False,
            **({"stroke_schedule":timing} if timing else {}),
            **({"drawing_palette":swatches} if swatches else {}),
            **({"camera_2d":camera} if camera else {}),
            **({"camera_roll":roll[1]} if roll is not None else {}),
            **({"focus_light":focus} if focus else {}),
            **({"drawing_exposure":exposure[1]} if exposure is not None else {}),
            **({"spark_burst":sparks[0]} if sparks is not None else {}),
            **({"motion_wave":waves[0]} if waves is not None else {}),
            **({"focus_rack":rack[0]} if rack is not None else {}),
            **({"foil_sweep":foil[1]} if foil is not None else {}),
            **({"highlight_glow":glow[1]} if glow is not None else {}),
            **({"iris_aperture":aperture[1]} if aperture is not None else {}),
            **({"drifting_petals":petals[1]} if petals is not None else {}),
            **({"edge_vignette":vignette[1]} if vignette is not None else {})}

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("scene",type=Path);cli.add_argument("video",type=Path);a=cli.parse_args()
    try: print(json.dumps(render(a.scene,a.video),ensure_ascii=False,indent=2))
    except (OSError,ValueError,KeyError,TypeError,subprocess.TimeoutExpired) as e:
        cli.exit(2,f"white-rose local draw: {e}\n")
if __name__=="__main__":main()
