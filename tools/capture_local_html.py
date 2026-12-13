"""White Rose: capture an explicitly approved, self-contained local HTML scene.
Requires already installed Playwright, Chrome/Chromium and optionally FFmpeg.
Scene contract: window.renderFrame(index, seconds) returns after drawing.
No source-pack imports, remote asset requests, install or upload.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

def capture(html, output, *, width=720, height=1280, fps=24, frames=24,
            browser=None, encode=False):
    from playwright.sync_api import sync_playwright
    source, output = Path(html).resolve(), Path(output).resolve()
    if source.suffix.lower() != ".html" or not source.is_file():
        raise ValueError("An approved local HTML file is required")
    if output.exists():
        raise FileExistsError(output)
    if not (16 <= width <= 4096 and 16 <= height <= 4096 and
            1 <= fps <= 60 and 1 <= frames <= 3600):
        raise ValueError("Invalid capture dimensions, fps or frame count")
    if encode and (width % 2 or height % 2):
        raise ValueError("H.264 output requires even dimensions")
    if source.stat().st_size > 8 * 1024 * 1024:
        raise ValueError("Scene exceeds 8 MiB")
    data = source.read_bytes()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="white-rose-capture-", dir=output.parent) as tmp:
        stage = Path(tmp) / "result"
        stage.mkdir()
        records = []
        blocked = []
        errors = []
        with sync_playwright() as pw:
            b = pw.chromium.launch(headless=True, executable_path=browser,
                args=["--disable-background-networking"])
            try:
                context = b.new_context(viewport={"width": width, "height": height},
                    device_scale_factor=1, service_workers="block", offline=True)
                def reject(route):
                    blocked.append(route.request.url[:200])
                    route.abort()
                context.route("**/*", reject)
                page = context.new_page()
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.set_default_timeout(10000)
                page.set_content(data.decode("utf-8-sig"), wait_until="load")
                if not page.evaluate("typeof window.renderFrame === 'function'"):
                    raise ValueError("Scene must define window.renderFrame(index, seconds)")
                page.evaluate("document.fonts.ready")
                for i in range(frames):
                    page.evaluate("async ([i,t]) => { await window.renderFrame(i,t); await document.fonts.ready; }",[i,i/fps])
                    name = f"frame-{i:06d}.png"
                    raw = page.screenshot(path=str(stage/name), animations="disabled")
                    records.append({"index": i, "seconds": i/fps, "file": name,
                                    "sha256": hashlib.sha256(raw).hexdigest()})
                    if blocked or errors:
                        raise RuntimeError("Scene made a blocked request or raised an error")
            finally:
                b.close()
        report = {"source_sha256": hashlib.sha256(data).hexdigest(),
                  "width":width, "height":height, "fps":fps, "frames":records,
                  "blocked_requests":len(blocked), "page_errors":len(errors)}
        if encode:
            ffmpeg = shutil.which("ffmpeg")
            ffprobe = shutil.which("ffprobe")
            if not ffmpeg or not ffprobe:
                raise RuntimeError("Existing ffmpeg and ffprobe required")
            subprocess.run([ffmpeg,"-v","error","-framerate",str(fps),"-i",
                str(stage/"frame-%06d.png"),"-frames:v",str(frames),"-c:v","libx264",
                "-pix_fmt","yuv420p","-movflags","+faststart",str(stage/"film.mp4")],
                check=True, timeout=600)
            info = json.loads(subprocess.check_output([ffprobe,"-v","error","-count_frames",
                "-select_streams","v:0","-show_entries","stream=nb_read_frames,width,height",
                "-of","json",str(stage/"film.mp4")],timeout=60))["streams"][0]
            if (int(info["nb_read_frames"]),info["width"],info["height"]) != (frames,width,height):
                raise RuntimeError("Encoded frame count or dimensions differ")
            report["video"] = {"file":"film.mp4","decoded_frames":frames,
                               "sha256":hashlib.sha256((stage/"film.mp4").read_bytes()).hexdigest()}
        (stage/"capture.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
        stage.rename(output)
    return report

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--approved-html",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--width",type=int,default=720)
    p.add_argument("--height",type=int,default=1280)
    p.add_argument("--fps",type=int,default=24)
    p.add_argument("--frames",type=int,default=24)
    p.add_argument("--browser")
    p.add_argument("--encode",action="store_true")
    a=p.parse_args()
    r=capture(a.approved_html,a.out,width=a.width,height=a.height,fps=a.fps,
              frames=a.frames,browser=a.browser,encode=a.encode)
    print(json.dumps({"frames":len(r["frames"]),"video":r.get("video")}))
