"""Combine seven creative techniques in one local ink-to-cinema production."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import random
import shutil
import tempfile
import wave

from . import creative_librosa, creative_rapier, local_edit, produce, spark_burst

WIDTH, HEIGHT, FPS = 216, 384, 24
ACTIVE, HOLD, CINEMA = 48, 24, 24
FRAMES = ACTIVE+HOLD+CINEMA
RATE = 24000


def soundtrack(path):
    """Read approved short PCM without scanning or importing any other asset."""
    import numpy as np
    with wave.open(str(path),"rb") as f:
        if (f.getsampwidth()!=2 or f.getframerate()!=RATE or f.getnchannels() not in (1,2)
                or f.getnframes()!=RATE*FRAMES//FPS):
            raise ValueError("use 4 seconds of 24 kHz 16-bit mono or stereo PCM WAV")
        n=f.getnchannels()
        raw=f.readframes(f.getnframes())
    if len(raw)!=2*n*RATE*FRAMES//FPS:
        raise ValueError("soundtrack is truncated")
    src=np.frombuffer(raw,dtype="<i2").reshape(-1,n).astype(float)/32768.
    return src.mean(axis=1)


def onset_frames(samples):
    """Measure positive log spectral flux; reject silence rather than guessing."""
    import numpy as np
    window,hop=480,120
    chunks=np.lib.stride_tricks.sliding_window_view(samples,window)[::hop]
    amps=np.abs(np.fft.rfft(chunks*np.hanning(window),axis=1))
    db=20*np.log10(np.maximum(amps,1e-4))
    flux=np.maximum(np.diff(db,axis=0),0).mean(axis=1)
    peaks=[(float(f),i) for i,f in enumerate(flux[1:-1],1)
           if f>=flux[i-1] and f>flux[i+1] and f>=max(.8,float(flux.max())*.23)]
    chosen=[]
    for _,i in sorted(peaks,reverse=True):
        frame=round((i+1)*hop/RATE*FPS)
        if 12<=frame<=ACTIVE-13 and all(abs(frame-other)>=6 for other in chosen):
            chosen.append(frame)
    return sorted(chosen)


def stagger(frame, count, *, start, span, delay):
    """Apply explicit, staggered smoothstep progress to stable object IDs."""
    if count<1 or span-delay*(count-1)<=0:
        raise ValueError("stagger has no positive active duration")
    out=[]
    for i in range(count):
        t=max(0.,min(1.,(frame-start-i*delay)/(span-delay*(count-1))))
        out.append(t*t*(3-2*t))
    return out


def seal_positions(contact_frame, *, frames=ACTIVE):
    """Fixed-step circle/plane collision with restitution and no penetration."""
    if not 12<=contact_frame<frames-4:
        raise ValueError("contact needs room before and after the impact")
    floor,radius=288.,9.
    start,gravity=219.,640.
    top=floor-radius
    # Express the incoming velocity against shot time, then advance at 240 Hz.
    dt=1/(FPS*10)
    hit_time=(10*contact_frame-.5)*dt
    velocity=(top-start)/hit_time-gravity*(hit_time+dt)/2
    y=start
    hits=[]
    values=[y]
    grounded=False
    for frame in range(1,frames):
        for j in range(10):
            if grounded:
                break
            velocity+=gravity*dt
            y+=velocity*dt
            if y>=top:
                y=top
                if velocity>25:
                    velocity*=-.46
                    if not hits or hits[-1]!=frame:
                        hits.append(frame)
                else:
                    velocity=0.
                    grounded=True
        values.append(y)
    return values,hits


def _art(seed):
    from PIL import Image, ImageDraw, ImageFilter
    from PIL.ImageChops import multiply

    rng=random.Random(seed)
    paper=Image.new("RGB",(WIDTH,HEIGHT))
    paper.putdata([(min(255,244+n),234+n,208+n) for n in
                   (rng.randint(-5,5) for _ in range(WIDTH*HEIGHT))])
    grit=Image.new("RGB",paper.size,"white")
    gd=ImageDraw.Draw(grit)
    for _ in range(370):
        x,y=rng.randrange(WIDTH),rng.randrange(HEIGHT)
        t=rng.randint(223,253)
        gd.line((x,y,x+rng.randint(1,6),y+rng.randint(-1,1)),fill=(t,t,t))
    paper=multiply(paper,grit)
    moon=Image.new("RGBA",paper.size)
    md=ImageDraw.Draw(moon)
    md.ellipse((126,70,174,118),fill=(167,41,27,182))
    motifs=[moon]
    for i,(h,alpha) in enumerate(((164,64),(194,95),(222,138))):
        ink=Image.new("RGBA",paper.size)
        ridge=[]
        for x in range(-1,WIDTH+2,2):
            y=h+math.sin((x+18*i)*.032)*(12+7*i)+math.sin(x*.105+i)*(2+i)+rng.uniform(-2,2)
            ridge.append((x,y))
        path=ridge+[(WIDTH,h+32),(0,h+30)]
        ed=ImageDraw.Draw(ink)
        ed.polygon(path,fill=(30,47,44,alpha))
        if i>0:
            ed.line(ridge,fill=(34,48,40,alpha+15),width=1)
        motifs.append(ink.filter(ImageFilter.GaussianBlur(.8-i*.19)))
    water=Image.new("RGBA",paper.size)
    d=ImageDraw.Draw(water)
    for j in range(28):
        y=256+j*1.2
        x=138-math.sin(j*1.7)*rng.uniform(7,32)
        d.line((x,y,x+rng.randint(6,40),y),fill=(40,57,49,rng.randint(24,110)))
    d.line((16,288,200,288),fill=(56,70,52,120))
    motifs.append(water)
    return paper,motifs


def painted_frames(seed, onset, *, motion=None):
    from PIL import Image, ImageDraw
    from PIL.ImageChops import multiply

    paper,motifs=_art(seed)
    y,hits=seal_positions(onset) if motion is None else motion
    if not hits or hits[0]!=onset:
        raise ValueError("contact and audio onset do not match")
    fx=spark_burst.prepare({"x":150,"y":278,"frame":hits[0],"duration":12,"count":28,
                            "seed":seed,"spread":37,"color":"#a16943"},WIDTH,HEIGHT,ACTIVE)
    for f in range(ACTIVE):
        im=paper.copy().convert("RGBA")
        for m,p in zip(motifs,stagger(f,len(motifs),start=0,span=35,delay=3)):
            if p>0:
                if p==1:
                    im.alpha_composite(m)
                    continue
                lead=(WIDTH+18)*p-1
                ramp=Image.new("L",(WIDTH,1))
                ramp.putdata([round(255*max(0,min(1,(lead-x)/16))) for x in range(WIDTH)])
                layer=m.copy()
                layer.putalpha(multiply(m.getchannel("A"),ramp.resize(m.size)))
                im.alpha_composite(layer)
        d=ImageDraw.Draw(im)
        cx=150
        d.ellipse((cx-9,y[f]-9,cx+9,y[f]+9),fill=(123,34,26,247),outline=(223,151,87,255),width=2)
        d.ellipse((cx-5,y[f]-5,cx+1,y[f]+1),outline=(255,200,146,240),width=1)
        im=im.convert("RGB")
        yield Image.frombytes("RGB",im.size,spark_burst.apply(im.tobytes(),WIDTH,HEIGHT,f,fx))


def render(audio, output, *, seed=2026, rapier_runtime=None, onset_engine="local"):
    if type(seed) is not int or not 0<=seed<=2**32-1:
        raise ValueError("seed must be an unsigned 32-bit integer")
    ff=shutil.which("ffmpeg")
    if not ff or not shutil.which("blender"):
        raise ValueError("creative suite needs FFmpeg and Blender on this computer")
    audio=Path(audio).resolve(strict=True)
    samples=soundtrack(audio)
    if onset_engine=="librosa":
        onset_receipt=creative_librosa.analyze(samples,rate=RATE,fps=FPS,
                                               first_frame=12,last_frame=ACTIVE-13)
        marks=[p["frame"] for p in onset_receipt["ticks"]]
    elif onset_engine=="local":
        marks=onset_frames(samples)
        onset_receipt={"engine":"white_rose_log_flux","candidate_frames":marks}
    else:
        raise ValueError("unknown onset analysis engine")
    if not marks:
        raise ValueError("no reliable audio onset in the first shot's impact window")
    onset=max(marks,key=lambda f:(-abs(f-24),-f))
    if rapier_runtime is None:
        tracks,hits=seal_positions(onset)
        physics={"engine":"white_rose_plane","max_penetration_px":0.}
    else:
        tracks,hits,physics=creative_rapier.simulate(rapier_runtime,onset)
    if hits[0]!=onset:
        raise ValueError("contact proof failed")
    output=Path(output).absolute()
    if output.suffix.lower()!=".mp4" or output.exists() or output.is_symlink():
        raise ValueError("choose a new MP4 output")
    with tempfile.TemporaryDirectory(prefix=".seven-creative-",dir=output.parent) as d:
        work=Path(d)
        hashes=[]
        for i,im in enumerate(painted_frames(seed,onset,motion=(tracks,hits))):
            hashes.append(hashlib.sha256(im.tobytes()).hexdigest())
            im.save(work/f"ink{i:03}.png",compress_level=1)
        local_edit.run_tool(ff,["-v","error","-nostdin","-protocol_whitelist","file",
            "-framerate",str(FPS),"-i",str(work/"ink%03d.png"),"-frames:v",str(ACTIVE),
            "-c:v","libx264","-pix_fmt","yuv420p","-threads","2",str(work/"ink.mp4")],timeout=45)
        (work/"cinema.json").write_text('{"cinema":{"move":"push"}}')
        shutil.copyfile(audio,work/"sound.wav")
        project={"mode":"pro","fps":FPS,"width":WIDTH,"height":HEIGHT,"sound":"sound.wav",
                 "shots":[{"kind":"clip","frames":ACTIVE+HOLD,"reading_hold_frames":HOLD,"source":"ink.mp4"},
                          {"kind":"cinema","frames":CINEMA,"source":"cinema.json"}]}
        p=work/"project.json"
        p.write_text(json.dumps(project))
        result=produce.produce(p,output)
    return {**result,"creative_seven":{"seed":seed,"measured_onset_frame":onset,
              "first_contact_frame":hits[0],"contact_frames":hits,"spark_start_frame":onset,
              "spark_end_frame_exclusive":onset+12,"drawn_source_frames":len(set(hashes)),
              "max_seal_center_y":max(tracks),"reading_hold_frames":HOLD,"native_blender_frames":CINEMA,
              "physics":physics,"audio_analysis":onset_receipt,"uses_external_mcp":False}}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--seed",type=int,default=2026)
    parser.add_argument("--rapier-runtime",type=Path,help="explicit pinned Rapier CJS file")
    parser.add_argument("--onset-engine",choices=("local","librosa"),default="local")
    a=parser.parse_args()
    try:
        print(json.dumps(render(a.audio,a.output,seed=a.seed,rapier_runtime=a.rapier_runtime,onset_engine=a.onset_engine),indent=2))
    except (OSError,ValueError,wave.Error) as exc:
        parser.exit(2,f"{exc}\n")


if __name__=="__main__":
    main()
