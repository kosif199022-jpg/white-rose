"""Generate a timed camera track and optionally render its original Blender proof."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

MOVES = {"push", "orbit", "reveal", "locked"}

def track(config):
    if not isinstance(config, dict) or config.keys() - {"move", "frames", "fps"}:
        raise ValueError("cinema accepts move, frames and fps only")
    move, n, fps = config.get("move", "push"), config.get("frames", 24), config.get("fps", 12)
    if not isinstance(move, str) or move not in MOVES or type(n) is not int or not 12 <= n <= 96 or type(fps) is not int or not 8 <= fps <= 30:
        raise ValueError("choose push/orbit/reveal/locked, 12–96 frames and 8–30 fps")
    poses = []
    for i in range(n):
        t = i / (n - 1)
        x = min(1, max(0, (t - .12) / .76))
        u = x*x*(3-2*x)
        if move == "push": xyz = (2.5-.55*u,-7+1.8*u,3.05-.45*u)
        elif move == "orbit": xyz = (2.5-4*u,-7-.35*4*u*(1-u),3.05)
        elif move == "reveal": xyz = (2.5-2.2*u,-7+.6*u,3.05+.3*u)
        else: xyz = (2.5,-7,3.05)
        poses.append({"frame": i+1, "position": xyz, "aim": (0,0,1.35)})
    return {"move":move,"fps":fps,"frames":n,"seconds":n/fps,"poses":poses,"lens_mm":44,
            "direction":["hold the opening composition","ease into motion while keeping the subject framed","hold the last composition for the cut"]}

def proof(config, out):
    blender, ffmpeg = shutil.which("blender"), shutil.which("ffmpeg")
    if not blender or not ffmpeg: raise ValueError("the proof renderer requires Blender and FFmpeg")
    out = Path(out).resolve()
    if out.suffix.lower() != ".mp4" or not out.parent.is_dir() or out.exists():
        raise ValueError("choose a new MP4 in an existing output folder")
    plan = track(config)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        work = Path(tmp)
        (work/"camera.json").write_text(json.dumps(plan),encoding="utf-8")
        result = subprocess.run([blender,"-b","--factory-startup","--disable-autoexec","-t","4","--python-exit-code","9",
                        "--python",str(Path(__file__).with_name("_cinema_blender.py")),"--",str(work)],
                       stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=360)
        if result.returncode != 0: raise ValueError("Blender failed: " + result.stdout[-1700:])
        frames = sorted(work.glob("frame*.png"))
        if len(frames) != plan["frames"]: raise ValueError("Blender did not deliver the complete frame sequence")
        subprocess.run([ffmpeg,"-v","error","-nostdin","-framerate",str(plan["fps"]),"-i",str(work/"frame%04d.png"),
                        "-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart","-threads","2",str(work/"proof.mp4")],check=True,timeout=60)
        os.link(work/"proof.mp4",out)
    return {k:v for k,v in plan.items() if k!="poses"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("project",type=Path)
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    try:
        with a.project.open("rb") as f: raw=f.read(900001)
        if len(raw)>900000: raise ValueError("project JSON too large")
        d=json.loads(raw)
        if not isinstance(d,dict) or d.get("mode")!="pro": raise ValueError("choose pro mode for cinema")
        c=d["cinema"]
        print(json.dumps(proof(c,a.out) if a.out else track(c),ensure_ascii=False))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as e:
        p.exit(2,f"White Rose cinema: {e}\n")

if __name__=="__main__": main()
