"""Review exact shot frames from a local White Rose production MP4."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from .local_edit import receipt, run_tool

LESSON = "https://github.com/kosif199022-jpg/living-pen/blob/715b1cc20ac8b69e0d5b54ecbd67f4d5ed856bf0/teach/repos/video-shotcraft.md"
TILE = (160, 200)


def _hash(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def points(plan):
    """Take start, middle and end of every cut, without sampling drift."""
    frames, fps = plan.get("frames"), plan.get("fps")
    cuts = plan.get("cut_ranges")
    if (type(frames) is not int or type(fps) is not int or not 12 <= fps <= 30
            or not 1 <= frames <= 20 * fps or not isinstance(cuts, list)
            or not 1 <= len(cuts) <= 6):
        raise ValueError("expected a bounded White Rose production timeline")
    result, at = [], 0
    for i, cut in enumerate(cuts, 1):
        if not isinstance(cut, dict):
            raise ValueError("invalid cut range")
        start, end = cut.get("start_frame"), cut.get("end_frame_exclusive")
        if type(start) is not int or type(end) is not int or start != at or not start < end <= frames:
            raise ValueError("cut ranges must be contiguous and ordered")
        for label, f in (("START", start), ("MID", (start + end - 1)//2), ("END", end-1)):
            result.append({"shot": i, "label": label, "frame": f, "time_seconds": f/fps})
        at = end
    if at != frames:
        raise ValueError("cut ranges must cover the entire video")
    return result


def create(video, proof, output):
    from PIL import Image, ImageDraw
    video, proof, output = Path(video), Path(proof), Path(output)
    if (video.suffix.lower() != ".mp4" or not video.is_file()
            or not 1 <= video.stat().st_size <= 150_000_000):
        raise ValueError("expected a local production MP4 up to 150 MB")
    if not proof.is_file() or not 1 <= proof.stat().st_size <= 500_000:
        raise ValueError("expected a local production receipt")
    if output.suffix.lower() != ".png":
        raise ValueError("choose a PNG for the contact sheet")
    sidecar = output.with_suffix(".qa.json")
    if any(p.exists() or p.is_symlink() for p in (output, sidecar)):
        raise ValueError("contact sheet and receipt must be new")
    plan = json.loads(proof.read_bytes())
    if not isinstance(plan, dict) or plan.get("decode_verified") is not True:
        raise ValueError("expected a verified production receipt")
    picks = points(plan)
    source_digest = _hash(video)
    if source_digest != plan.get("sha256"):
        raise ValueError("video does not match the production receipt")
    ff, fp = shutil.which("ffmpeg"), shutil.which("ffprobe")
    if not ff or not fp:
        raise ValueError("FFmpeg and ffprobe are required")
    meta = receipt(fp, video.resolve(strict=True))
    v = [s for s in meta["streams"] if s.get("codec_type") == "video"]
    if (len(v) != 1 or v[0].get("nb_frames") != str(plan["frames"])
            or v[0].get("width") != plan.get("width") or v[0].get("height") != plan.get("height")
            or not 1 <= v[0]["width"] <= 1080 or not 1 <= v[0]["height"] <= 1920):
        raise ValueError("video metadata differs from the production receipt")
    unique = sorted({p["frame"] for p in picks})
    w,h = TILE
    selection = "+".join(f"eq(n\\,{i})" for i in unique)
    filt = (f"select={selection},scale={w}:{h}:force_original_aspect_ratio=decrease"
            f",pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x161923")
    raw = run_tool(ff, ["-v","error","-xerror","-nostdin","-protocol_whitelist","file",
                        "-f","mov","-i",str(video.resolve(strict=True)),"-map","0:v:0",
                        "-an","-sn","-dn","-filter_threads","1","-vf",filt,
                        "-frames:v",str(len(unique)),"-fps_mode","passthrough",
                        "-pix_fmt","rgb24","-threads","1","-f","rawvideo","-"],
                   stdout=True, timeout=90)
    stride = w*h*3
    if len(raw) != stride*len(unique) or _hash(video) != source_digest:
        raise ValueError("could not extract all exact review frames")
    tiles={f:raw[i*stride:(i+1)*stride] for i,f in enumerate(unique)}
    label_h, top = 25, 38
    sheet = Image.new("RGB", (3*w+32, top+(h+label_h)*(len(picks)//3)+8), (22,25,35))
    draw = ImageDraw.Draw(sheet)
    draw.text((8,10), "WHITE ROSE  /  SHOT REVIEW   [START | MID | END]", fill=(241,235,217))
    for i,p in enumerate(picks):
        x,y = (w+8)*(i%3)+8, top+(i//3)*(h+label_h)
        rgb = tiles[p["frame"]]
        p["tile_sha256"] = hashlib.sha256(rgb).hexdigest()
        sheet.paste(Image.frombytes("RGB", (w,h), rgb), (x,y))
        draw.text((x+2,y+h+5), f"S{p['shot']:02d} {p['label']}  #{p['frame']:03d}  {p['time_seconds']:.2f}s",
                  fill=(241,235,217))
    with tempfile.TemporaryDirectory(dir=output.parent,prefix=".film-review-") as d:
        png, report = Path(d)/"sheet.png", Path(d)/"review.json"
        sheet.save(png)
        result={"lesson":LESSON,"rule":"video-shotcraft:12","review_status":"human_review_required",
                "video_sha256":source_digest,"sheet_sha256":_hash(png),"samples":picks}
        report.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
        os.link(png,output)
        try:
            os.link(report,sidecar)
        except OSError:
            output.unlink()
            raise
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("video","production_receipt","output"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    try:
        print(json.dumps(create(a.video,a.production_receipt,a.output),indent=2))
    except (ValueError,OSError,KeyError,TypeError,subprocess.SubprocessError) as err:
        p.exit(2,f"White Rose film review: {err}\n")


if __name__=="__main__":
    main()
