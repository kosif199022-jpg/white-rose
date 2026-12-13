"""Build the Living Pen demo film end to end (local pipeline only).

Story (all figures procedural originals — no likeness of any person
and not the user's two characters): sunrise over layered hills, a
small bird flies a C-curve across the sky, a simple walker crosses
the hill with squash-stretch breathing, the camera slowly pushes in,
and the title "القلم الحي" fades in at the end. Music bed on the
beat + a soft whoosh as the bird passes.

Output: ../film_demo/final-film-demo.mp4
        6 s, 1080x1920 9:16, 24 fps, H.264 + AAC, faststart.
        ../film_demo/frame_*.png — three verification frames.

Run:  python3 build_final_film.py   (from the film_demo/ directory,
      or anywhere — paths are resolved from this file)
"""
import os
import subprocess
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "..", "engine")
sys.path.insert(0, os.path.abspath(ENGINE))

from film_audio import impact, mix_plan, mix_tracks, music_bed, whoosh, write_wav  # noqa: E402
from film_camera import camera_transform, dolly_parallax  # noqa: E402
from film_character import (apply_squash_stretch, bird_on_c_curve,  # noqa: E402
                            blink_open, breathing_stretch, draw_bird,
                            draw_walker, walk_cycle_phase, walk_position)
from film_composite import alpha_over  # noqa: E402
from film_export import VERTICAL_9_16, frames_to_mp4, verify_output  # noqa: E402
from film_lighting import (glow, grade_dual_scheme, sun_position,  # noqa: E402
                           time_of_day, vignette)
from film_pipeline import (animatic_plan, make_shot, make_storyboard,  # noqa: E402
                           run_pipeline, total_duration)

W, H = 1080, 1920
FPS = 24
DURATION = 6.0
N_FRAMES = int(DURATION * FPS)
OUT_DIR = HERE
OUT_MP4 = os.path.join(OUT_DIR, "final-film-demo.mp4")
OUT_WAV = os.path.join(OUT_DIR, "final-film-demo.wav")
TITLE_FONT = "/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf"
GROUND_Y = 1560  # walker's feet


# ------------------------------------------------------------------ scene
def sky_gradient():
    """Dawn sky: deep blue-violet at top, warm orange at the horizon."""
    top = np.array([38, 48, 92], dtype=np.float64)
    mid = np.array([150, 90, 110], dtype=np.float64)
    horizon = np.array([255, 170, 90], dtype=np.float64)
    rows = np.arange(H, dtype=np.float64) / (H - 1)
    sky = np.zeros((H, W, 3), dtype=np.float64)
    upper = rows < 0.55
    t1 = (rows[upper] / 0.55)[:, None, None]
    sky[upper] = top * (1 - t1) + mid * t1
    t2 = ((rows[~upper] - 0.55) / 0.45)[:, None, None]
    sky[~upper] = mid * (1 - t2) + horizon * t2
    return np.clip(np.round(sky), 0, 255).astype(np.uint8)


def hill_layer(base_y, amp, freq, phase, colour):
    """One rolling-hill silhouette as an RGBA layer (opaque below the
    ridge, transparent above it)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    xs = list(range(0, W + 40, 40))
    pts = [(x, base_y + amp * np.sin(2 * np.pi * freq * x / W + phase))
           for x in xs]
    poly = pts + [(W, H), (0, H)]
    d.polygon(poly, fill=colour + (255,))
    return np.asarray(img)


def sun_sprite(size=360):
    """A glowing sun disc: hot core, soft halo, transparent outside."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = size // 2
    for r, alpha in ((170, 26), (140, 48), (110, 90), (85, 160)):
        d.ellipse([c - r, c - r, c + r, c + r],
                  fill=(255, 190, 90, alpha))
    d.ellipse([c - 62, c - 62, c + 62, c + 62], fill=(255, 232, 170, 255))
    return np.asarray(img)


def title_overlay(progress):
    """Title card layer: 'القلم الحي' fading in, white on a soft band."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    a = int(255 * max(0.0, min(1.0, progress)))
    if a == 0:
        return np.asarray(img)
    font = ImageFont.truetype(TITLE_FONT, 150)
    text = "القلم الحي"
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x, y = (W - tw) // 2 - bbox[0], 780 - bbox[1]
    # Soft dark band behind the title so it reads over the sky.
    d.rounded_rectangle([W // 2 - tw // 2 - 60, 760,
                         W // 2 + tw // 2 + 60, 760 + th + 60],
                        radius=30, fill=(20, 20, 40, int(110 * a / 255)))
    d.text((x + 4, y + 4), text, font=font, fill=(0, 0, 0, int(a * 0.55)))
    d.text((x, y), text, font=font, fill=(255, 244, 220, a))
    return np.asarray(img)


# ------------------------------------------------------------- per frame
def render_frame(t, scene):
    """One frame at time *t* (seconds)."""
    sky, hills, sun = scene["sky"], scene["hills"], scene["sun"]
    frame = sky.copy()

    # Sun rises over the shot.
    sx, sy = sun_position(t, DURATION, (W, H))
    frame = alpha_over(frame, sun, int(sx - sun.shape[1] // 2),
                       int(sy - sun.shape[0] // 2))

    # Hills with dolly parallax: near planes drift more than far ones.
    moved = dolly_parallax(hills, t, DURATION, pan_frac=0.05,
                           zoom_frac=0.0)
    for layer in moved:
        frame = alpha_over(frame, layer["image"], int(layer["x"]),
                           int(layer["y"]))

    # Bird on its C-curve across the sky.
    bx, by, angle = bird_on_c_curve(t, DURATION, (W, H))
    bird = Image.fromarray(
        draw_bird(wing_phase=walk_cycle_phase(t, 3.0), size=96))
    bird = bird.rotate(-angle, resample=Image.BICUBIC, expand=True)
    bird = np.asarray(bird)
    frame = alpha_over(frame, bird,
                       int(bx - bird.shape[1] // 2),
                       int(by - bird.shape[0] // 2))

    # Walker: walks in from the left, breathing as he goes.
    wx = walk_position(t, -260, 230)
    phase = walk_cycle_phase(t, 2.0)
    sprite = draw_walker(phase=phase,
                         blink=not blink_open(t, [2.0, 4.5]))
    sprite = apply_squash_stretch(sprite, breathing_stretch(t))
    frame = alpha_over(frame, sprite, int(wx - 100), GROUND_Y - 260)

    # Camera: slow push-in over the whole shot.
    frame = camera_transform(frame, t, DURATION,
                             {"kind": "push-in", "zoom": 0.10,
                              "cx": W // 2, "cy": 1150})

    # Lighting: dawn fades toward day as the sun climbs; then grade.
    dawn_strength = 0.55 * (1.0 - t / DURATION) + 0.12
    frame = time_of_day(frame, "dawn", strength=dawn_strength)
    frame = glow(frame, threshold=205.0, strength=0.35, blur_radius=14)
    frame = grade_dual_scheme(frame, 35.0, 210.0, strength=0.22)
    frame = vignette(frame, strength=0.28)

    # Title card fades in over the last 1.5 s.
    if t >= DURATION - 1.5:
        frame = alpha_over(frame, title_overlay((t - (DURATION - 1.5)) / 1.5),
                           0, 0)
    return frame


def frame_stream(scene):
    """Generate frames lazily so only one full-HD frame is held."""
    for i in range(N_FRAMES):
        yield render_frame(i / FPS, scene)


# ------------------------------------------------------------------- main
def main():
    started = time.monotonic()
    os.makedirs(OUT_DIR, exist_ok=True)
    ctx = {}

    def storyboard_stage(c):
        board = make_storyboard("Sunrise walk", [
            make_shot("s1", "Sunrise over layered hills; bird crosses; "
                            "walker enters from the left", DURATION,
                      "fade-black", {"kind": "push-in", "zoom": 0.10}),
        ], fps=FPS, width=W, height=H)
        c["board"] = board
        c["plan"] = animatic_plan(board)
        return {"shots": 1, "duration_s": total_duration(board),
                "frames": N_FRAMES}

    def scene_stage(c):
        c["scene"] = {
            "sky": sky_gradient(),
            "hills": [
                {"image": hill_layer(1190, 90, 1.0, 0.4,
                                     (96, 84, 130)), "depth": 4.0,
                 "x": 0, "y": 0},
                {"image": hill_layer(1340, 120, 1.6, 2.1,
                                     (64, 96, 78)), "depth": 2.0,
                 "x": 0, "y": 0},
                {"image": hill_layer(1500, 90, 2.3, 4.0,
                                     (44, 74, 52)), "depth": 0.0,
                 "x": 0, "y": 0},
            ],
            "sun": sun_sprite(),
        }
        return {"layers": 3, "sun": True}

    def audio_stage(c):
        sr = 44100
        bed = music_bed(bpm=100.0, duration=DURATION, sr=sr)
        sfx = np.zeros(int(DURATION * sr))
        w = whoosh(duration=0.6, sr=sr)
        sfx[int(1.2 * sr):int(1.2 * sr) + len(w)] += w
        hit = impact(duration=0.5, sr=sr)
        sfx[int(5.4 * sr):int(5.4 * sr) + len(hit)] += hit
        mix = mix_tracks({"music": (bed, 0.0), "sfx": (sfx, 0.0)},
                         mix_plan(), sr=sr)
        write_wav(OUT_WAV, mix, sr)
        c["audio"] = OUT_WAV
        return {"wav": OUT_WAV, "peak": round(float(np.max(np.abs(mix))), 3)}

    def export_stage(c):
        frames_to_mp4(frame_stream(c["scene"]), OUT_MP4,
                      VERTICAL_9_16, audio_path=c["audio"])
        c["mp4"] = OUT_MP4
        return {"mp4": OUT_MP4}

    def verify_stage(c):
        report = verify_output(OUT_MP4, VERTICAL_9_16, expect_audio=True,
                               min_duration_s=5.9)
        c["report"] = report
        if not report["ok"]:
            raise RuntimeError(f"verify failed: {report['checks']}")
        return {"checks": report["checks"], "info": report["info"]}

    report = run_pipeline([
        ("storyboard", storyboard_stage),
        ("animatic/scene", scene_stage),
        ("sound design", audio_stage),
        ("render+composite+grade+export", export_stage),
        ("verify", verify_stage),
    ], ctx)
    for s in report["stages"]:
        print(f"{s['stage']}: {s['status']} ({s['elapsed_s']}s)")
        print("   ", s["detail"])
    if not report["ok"]:
        return 1

    # Extract 3 verification frames and confirm the visuals change.
    means = []
    for i, sec in enumerate((1, 3, 5)):
        png = os.path.join(OUT_DIR, f"frame_t{sec}.png")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(sec),
                        "-i", OUT_MP4, "-frames:v", "1", png],
                       check=True)
        arr = np.asarray(Image.open(png))
        means.append(arr.mean(axis=(0, 1)).round(1))
        print(f"frame t={sec}s: {png} mean RGB {means[-1]}")
    distinct = len({tuple(m) for m in means})
    print(f"distinct frame means: {distinct}/3 "
          f"(visuals change over time: {distinct == 3})")
    print(f"total build time: {time.monotonic() - started:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
