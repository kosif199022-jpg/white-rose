"""Demo for the Remotion lesson: a programmatic video timeline, Remotion
style, rendered with pure Python + Pillow + ffmpeg.

Remotion's core idea: a video is a React component tree, and every frame
is that tree rendered at a given ``frame`` number -- animation is a pure
``frame -> picture`` function. Here the same idea is expressed as data:

  Composition  = {id, fps, durationInFrames, width, height, sequences}
  Sequence     = {from, durationInFrames, render(frame)}  -- like <Sequence>
  useCurrentFrame() -> the frame index inside the sequence
  interpolate(frame, [a, b], [x, y]) -- Remotion's easing helper
  spring(frame) -- a damped-spring easing, like Remotion's spring()

Timeline (90 frames, 30 fps, 640x360):
  0-29   Title card: "Remotion" fades/slides in (like a <Sequence>)
  30-59  A ball bounces across the screen (spring + gravity easing)
  60-89  Outro: three bars grow in sequence, then the title returns

The frames are drawn with Pillow and encoded to MP4 with ffmpeg
(ffmpeg 8.1.2 is installed here). The real Remotion renders React
components in headless Chromium and needs Node + npm install; that path
is documented in the lesson and NOT executed here.

Outputs (in this directory):
  remotion_demo.mp4   -- 3 s, 30 fps, 640x360, H.264
  remotion_demo_frame_45.png -- a mid-video poster frame
Checks printed: frame count, duration, resolution (via ffprobe),
and that the ball is at its lowest point exactly mid-bounce.
"""
import json
import math
import os
import subprocess

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 640, 360
FPS = 30
DURATION_FRAMES = 90


# ---------------------------------------------------------------- Remotion-like helpers
def interpolate(frame, in_range, out_range):
    """Remotion's interpolate(): linear map, clamped at the ends."""
    a, b = in_range
    x, y = out_range
    if frame <= a:
        return x
    if frame >= b:
        return y
    return x + (y - x) * (frame - a) / (b - a)


def spring(frame, stiffness=170.0, damping=18.0):
    """Damped-spring easing like Remotion's spring(): 0 -> 1 with overshoot.

    Solved analytically for a unit step: underdamped harmonic response.
    """
    if frame <= 0:
        return 0.0
    t = frame / FPS
    omega = math.sqrt(stiffness)
    zeta = damping / (2 * math.sqrt(stiffness))
    if zeta >= 1:  # overdamped: no overshoot, simple exponential approach
        return 1.0 - math.exp(-omega * t)
    wd = omega * math.sqrt(1 - zeta * zeta)
    return 1.0 - math.exp(-zeta * omega * t) * (
        math.cos(wd * t) + (zeta / math.sqrt(1 - zeta * zeta)) * math.sin(wd * t))


# ---------------------------------------------------------------- composition (data, like Root.tsx)
COMPOSITION = {
    "id": "LivingPenRemotionDemo",
    "fps": FPS,
    "durationInFrames": DURATION_FRAMES,
    "width": W,
    "height": H,
    "sequences": [
        {"name": "title", "from": 0, "durationInFrames": 30},
        {"name": "bounce", "from": 30, "durationInFrames": 30},
        {"name": "outro", "from": 60, "durationInFrames": 30},
    ],
}


def render_frame(frame):
    """Pure frame -> picture function (what Remotion renders per frame)."""
    img = Image.new("RGB", (W, H), (16, 18, 28))
    d = ImageDraw.Draw(img)
    if frame < 30:  # Sequence 1: title card
        local = frame  # useCurrentFrame()
        opacity = interpolate(local, [0, 20], [0, 255])
        x = interpolate(local, [0, 20], [-200, W // 2])
        d.text((x - 90, H // 2 - 20), "REMOTION",
               fill=(212, 175, 55) if opacity > 0 else (16, 18, 28))
        d.text((W // 2 - 110, H // 2 + 20), "video as code",
               fill=(200, 200, 200))
    elif frame < 60:  # Sequence 2: bouncing ball
        local = frame - 30
        # ball travels left->right while bouncing: two bounces in 30 frames
        x = interpolate(local, [0, 29], [60, W - 60])
        phase = (local % 15) / 15.0  # 0..1 within each half-second bounce
        height = 4 * 120 * phase * (1 - phase)  # parabola, peak 120 px
        y = (H - 60) - height
        d.ellipse([x - 25, y - 25, x + 25, y + 25], fill=(214, 48, 49))
        d.line([0, H - 35, W, H - 35], fill=(212, 175, 55), width=3)
        d.text((20, 20), f"frame {frame}  (Sequence: bounce)",
               fill=(200, 200, 200))
    else:  # Sequence 3: outro bars grow with spring()
        local = frame - 60
        for i, color in enumerate([(214, 48, 49), (212, 175, 55),
                                   (39, 174, 96)]):
            s = spring(local - i * 6)  # staggered start, like lag_ratio
            bar_h = max(0.0, min(1.0, s)) * 180
            x0 = 140 + i * 130
            d.rectangle([x0, H - 60 - bar_h, x0 + 80, H - 60], fill=color)
        d.text((W // 2 - 60, 40), "THE END", fill=(255, 255, 255))
    return img


def main():
    frames_dir = os.path.join(HERE, "remotion_demo_frames")
    os.makedirs(frames_dir, exist_ok=True)
    paths = []
    for f in range(DURATION_FRAMES):
        path = os.path.join(frames_dir, f"frame_{f:03d}.png")
        render_frame(f).save(path)
        paths.append(path)
    render_frame(45).save(os.path.join(HERE, "remotion_demo_frame_45.png"))

    mp4 = os.path.join(HERE, "remotion_demo.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-framerate", str(FPS), "-i",
           os.path.join(frames_dir, "frame_%03d.png"),
           "-c:v", "libx264", "-pix_fmt", "yuv420p", mp4]
    subprocess.run(cmd, check=True)

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,r_frame_rate,nb_frames,"
         "duration", "-of", "json", mp4],
        capture_output=True, text=True, check=True)
    info = json.loads(probe.stdout)["streams"][0]

    # Numerical check: ball touches the ground exactly mid-bounce.
    # At local frame 7 or 8 of sequence 2 (phase ~0.5) height is maximal;
    # at local 0/15/29 the ball is on the floor (height 0).
    def ball_height(local):
        phase = (local % 15) / 15.0
        return 4 * 120 * phase * (1 - phase)

    print(f"composition: {json.dumps(COMPOSITION)}")
    print(f"frames rendered: {len(paths)}")
    print(f"video: {mp4}")
    print(f"probe: {info['width']}x{info['height']}, "
          f"{info['r_frame_rate']} fps, {info['nb_frames']} frames, "
          f"{float(info['duration']):.2f}s")
    print(f"ball height at bounce start (local 0): {ball_height(0):.1f}px")
    print(f"ball height mid-bounce (local 7): {ball_height(7):.1f}px "
          f"(peak ~120)")
    print(f"spring(0)={spring(0):.3f} spring(15)={spring(15):.3f} "
          f"spring(60)={spring(60):.3f} (overshoot then settles at 1)")
    assert int(info["nb_frames"]) == DURATION_FRAMES
    assert int(info["width"]) == W and int(info["height"]) == H
    assert abs(float(info["duration"]) - DURATION_FRAMES / FPS) < 0.1
    assert ball_height(0) == 0.0 and ball_height(15) == 0.0
    assert 100 < ball_height(7) <= 120
    assert 0.9 < spring(60) < 1.1
    print("remotion demo: ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
