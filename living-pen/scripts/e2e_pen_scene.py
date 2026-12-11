"""End-to-end Living Pen scene: native drawing -> motion -> beat timing -> Blender + MP4.

Usage (from the repository root):
  PYTHONPATH=engine python scripts/e2e_pen_scene.py OUT_DIR \
      --extension-profiles PROFILES --audio-python PY_WITH_LIBROSA_0_11 --approve-run --approve-write

1. AnimCJK draws 永 (upstream SVG animation checked in Chromium) -> untimed pen strokes.
2. PyMO computes a walk (upstream BVH forward kinematics) -> six poses with authored
   reveals that slide with the pen's own `travel` motion.
3. Librosa (pinned 0.11.0 in a separate interpreter) finds beats in a fixed 120 BPM
   click track and schedules the untimed kanji strokes on consecutive beats.
4. The timed scene is exported as an editable .blend (re-opened by Blender) and an
   MP4 (frames counted and fully decoded), then muxed with the click track as AAC.
OUT_DIR must not exist. Every artifact is hashed in receipt.json.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

import numpy as np

from living_pen import creative_blender, unified_scene, workforce_dec4_batch6 as b6

W = H = 480
FPS, SECONDS = 24, 6
FRAMES = FPS * SECONDS
BPM = 120
RATE = 22050


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def click_track(path):
    t = np.arange(RATE * SECONDS) / RATE
    sig = np.zeros_like(t)
    for k in range(int(SECONDS * BPM / 60)):
        start = k * 60 / BPM + 0.25  # first beat at 0.25 s
        m = (t >= start) & (t < start + 0.06)
        sig[m] += np.sin(2 * math.pi * 880 * (t[m] - start)) * np.exp(-(t[m] - start) * 60)
    pcm = (np.clip(sig, -1, 1) * 0.8 * 32767).astype("<i2")
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE); f.writeframes(pcm.tobytes())


def to_px(strokes, x0, y0, size):
    return [[[round(x0 + x * size, 2), round(y0 + y * size, 2)] for x, y in s] for s in strokes]


def build_scene(kanji, walker):
    ink = [[33, 29, 36], [33, 29, 36], [140, 30, 50], [33, 29, 36], [33, 29, 36]]
    kanji_rows = [dict(id=f"ei_{i+1}", points=pts, color=ink[i], radius=7.0, medium="swept")
                  for i, pts in enumerate(to_px(kanji, 40, 20, 330))]
    walk_rows = []
    pose_px = to_px(walker, 30, 195, 420)  # walker band centred near y=405
    for i, pts in enumerate(pose_px):
        pose = i // 5
        walk_rows.append(dict(id=f"pose{pose}_chain{i%5}", points=pts, color=[38, 70, 120], radius=1.6, medium="swept",
                              opacity=0.55 + 0.07 * pose, travel=[-60, 0], reveal=[pose * 20, pose * 20 + 12]))
    return dict(version=1, width=W, height=H, fps=FPS, frames=FRAMES, paper="washi", seed=11,
                layers=[dict(id="kanji", depth=0, strokes=kanji_rows),
                        dict(id="walker", depth=1, strokes=walk_rows)])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--extension-profiles", required=True)
    ap.add_argument("--audio-python", required=True)
    ap.add_argument("--approve-run", action="store_true")
    ap.add_argument("--approve-write", action="store_true")
    a = ap.parse_args(argv)
    if not (a.approve_run and a.approve_write):
        raise SystemExit("--approve-run and --approve-write required")
    out = Path(a.out).absolute()
    out.mkdir(parents=True, exist_ok=False)
    receipt = dict(schema="living-pen.e2e-scene.v1", steps=[])
    with tempfile.TemporaryDirectory(prefix="e2e-", dir=out) as tmp:
        root = Path(tmp)
        kanji, m1 = b6.animcjk(root, a.extension_profiles)
        walker, m2 = b6.pymo(root, a.extension_profiles)
    receipt["steps"] += [dict(step="draw", tool="AnimCJK", **m1), dict(step="motion", tool="PyMO", **m2)]
    scene = build_scene(kanji, walker)
    unified_scene.LivingPenScene(scene)
    (out / "scene_untimed.json").write_text(json.dumps(scene), encoding="utf-8")

    audio = out / "click_120bpm.wav"
    click_track(audio)
    env = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parents[1] / "engine"), PYTHONUTF8="1")
    beats = out / "beats.json"
    subprocess.run([a.audio_python, str(Path(__file__).resolve().parents[1] / "engine" / "rose.py"), "pen",
                    "creative-beats", str(audio), "--fps", str(FPS), "--scene", str(out / "scene_untimed.json"),
                    "--out", str(beats), "--approve-write"], check=True, env=env, timeout=300)
    report = json.loads(beats.read_text(encoding="utf-8"))
    timed = report["reveal_scene"]
    reveals = {r["id"]: r["reveal"] for l in timed["layers"] for r in l["strokes"] if r["id"].startswith("ei_")}
    beat_frames = [b["frame"] for b in report["beats"]]
    expected = [round((0.25 + k * 0.5) * FPS) for k in range(SECONDS * 2)]
    if any(min(abs(f - e) for e in expected) > 1 for f in beat_frames):
        raise ValueError("detected beats are not on the 120 BPM grid")
    if [reveals[f"ei_{i}"][0] for i in range(1, 6)] != beat_frames[:5]:
        raise ValueError("kanji strokes are not revealed on consecutive beats")
    lib_version = subprocess.run([a.audio_python, "-c", "import librosa;print(librosa.__version__)"],
                                 capture_output=True, text=True, check=True).stdout.strip()
    receipt["steps"].append(dict(step="beat-timing", tool="Librosa", version=lib_version,
                                 estimated_bpm=report["estimated_bpm"], beat_frames=beat_frames, kanji_reveals=reveals))
    scene_path = out / "scene_timed.json"
    scene_path.write_text(json.dumps(timed, ensure_ascii=False, indent=1), encoding="utf-8")

    parsed = unified_scene.load(scene_path)
    blend = creative_blender.handoff(parsed, FRAMES - 1, out / "scene_last_frame.blend", approved=True)
    receipt["steps"].append(dict(step="blender-export", tool="Blender", version=blend["blender_version"],
                                 native_reopened=blend["native_reopened"], sha256=blend["sha256"],
                                 editable_objects=len(blend["editable_objects"])))
    silent = out / "silent.mp4"
    stats = unified_scene.export(parsed, silent, approved=True)
    final = out / "scene.mp4"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-n", "-i", str(silent), "-i", str(audio),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
                    "-movflags", "+faststart", "-shortest", str(final)], check=True, timeout=120)
    probe = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-count_frames", "-show_entries",
         "stream=codec_type,codec_name,width,height,nb_read_frames,pix_fmt:format=duration", "-of", "json", str(final)]))
    v = next(s for s in probe["streams"] if s["codec_type"] == "video")
    au = next(s for s in probe["streams"] if s["codec_type"] == "audio")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(final), "-f", "null", "-"], check=True, timeout=120)
    if (int(v["nb_read_frames"]), v["width"], v["height"], v["pix_fmt"], au["codec_name"]) != (FRAMES, W, H, "yuv420p", "aac"):
        raise ValueError("final MP4 QA mismatch")
    silent.unlink()
    receipt["steps"].append(dict(step="mp4", tool="FFmpeg", frames=int(v["nb_read_frames"]),
                                 size=f"{W}x{H}", audio=au["codec_name"], duration=probe["format"]["duration"],
                                 fully_decoded=True, marks=stats["marks"]))
    for name in ("scene_untimed.json", "scene_timed.json", "click_120bpm.wav", "beats.json",
                 "scene_last_frame.blend", "scene.mp4"):
        receipt.setdefault("artifacts", {})[name] = sha(out / name)
    receipt["platform"] = sys.platform
    (out / "receipt.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(dict(ok=True, out=str(out), artifacts=receipt["artifacts"]), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
