"""Bounded native Manim animation from data-only Living Pen strokes."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from .frame_exchange import make_packet
from .language_workers import _environment
from .unified_scene import load

SUPPORTED = "0.19.1"
FPS = 24
EXPECTED_FRAMES = 72
MAX_STROKES = 36
MAX_POINTS = 12000

# A fixed renderer only; caller data arrives over stdin. No user-supplied Python,
# imports, LaTeX, asset references or external scripting are accepted.
_WORKER = r"""
import json
import sys

import manim
import numpy as np
from manim import Create, LaggedStart, Dot, ManimColor, NumberPlane, Scene, VMobject, tempconfig

cfg = json.load(sys.stdin)
if manim.__version__ != cfg["version"]:
    raise SystemExit("unexpected Manim runtime version")

class PenInkReveal(Scene):
    def construct(self):
        width, height = cfg["width"], cfg["height"]
        if cfg["grid"]:
            step = max(8, min(width, height) // 8)
            self.add(NumberPlane(
                x_range=(-width / 2, width / 2, step),
                y_range=(-height / 2, height / 2, step),
                x_length=width, y_length=height,
                axis_config=dict(stroke_color="#6A8590", stroke_width=145, stroke_opacity=0.65),
                background_line_style=dict(stroke_color="#6A8590", stroke_width=100, stroke_opacity=0.3),
            ))
        animations = []
        for row in cfg["paths"]:
            pts = np.array([(x / 1000-width/2, height/2-y/1000, 0.0) for x, y in row["points"]])
            hue = ManimColor("#%02x%02x%02x" % tuple(row["color"]))
            opacity = row["opacity_permille"] / 1000
            stroke = row["width_mpx"] / 1000
            if len(pts) == 1 or np.all(pts == pts[0]):
                mark = Dot(pts[0], radius=stroke / 2, color=hue, fill_opacity=opacity)
            else:
                mark = VMobject().set_points_as_corners(pts)
                # Manim Cairo converts stroke widths with its own scene-size multiplier.
                mark.set_stroke(hue, width=stroke * 100, opacity=opacity)
            animations.append(Create(mark))
        self.wait(0.25)
        self.play(LaggedStart(*animations, lag_ratio=0.08), run_time=2.25)
        self.wait(0.5)

with tempconfig(dict(
    pixel_width=cfg["pixel_width"], pixel_height=cfg["pixel_height"],
    frame_width=cfg["width"], frame_height=cfg["height"], frame_rate=24,
    background_color="#%02x%02x%02x" % tuple(cfg["background"]),
    renderer="cairo", media_dir="media", video_dir="media/video",
    output_file="pen-manim", format="mp4", write_to_movie=True,
    disable_caching=True, preview=False, progress_bar="none", verbosity="ERROR",
)):
    PenInkReveal().render()
"""


def _render_data(scene, frame, grid):
    p = make_packet(scene, frame)
    paths = [
        {k: row[k] for k in ("points", "color", "opacity_permille", "width_mpx")}
        for row in p["paths"] if row["opacity_permille"] > 0 and row["points"]
    ]
    if not paths or len(paths) > MAX_STROKES or sum(len(r["points"]) for r in paths) > MAX_POINTS:
        raise ValueError("expected 1..36 visible strokes with at most 12000 points")
    return dict(
        paths=paths, width=p["width"], height=p["height"],
        pixel_width=p["width"] + p["width"] % 2,
        pixel_height=p["height"] + p["height"] % 2,
        background=p["background"], grid=bool(grid), version=SUPPORTED,
        approximations=p["approximations"],
    )


def _tool(name):
    exe = shutil.which(name)
    if not exe:
        raise FileNotFoundError(f"{name} was not found")
    return exe


def _verify(movie, data, worker_env):
    if not movie.is_file() or movie.stat().st_size > 32_000_000:
        raise ValueError("Manim produced no bounded MP4")
    probe = subprocess.run(
        [_tool("ffprobe"), "-v", "error", "-count_frames", "-select_streams", "v", "-show_streams",
         "-of", "json", str(movie)], capture_output=True, check=True, timeout=25, env=worker_env,
    )
    rows = json.loads(probe.stdout)["streams"]
    if (probe.stderr or len(rows) != 1 or (rows[0]["width"], rows[0]["height"]) != (data["pixel_width"], data["pixel_height"])
            or rows[0]["avg_frame_rate"] != f"{FPS}/1"
            or int(rows[0]["nb_read_frames"]) not in range(EXPECTED_FRAMES-1, EXPECTED_FRAMES+2)):
        raise ValueError("Manim MP4 dimensions, fps or video length mismatch")

    frames = []
    for second in ("0.04", "2.75"):
        decoded = subprocess.run(
            [_tool("ffmpeg"), "-nostdin", "-v", "error", "-ss", second, "-i", str(movie),
             "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
            capture_output=True, check=True, timeout=20, env=worker_env,
        ).stdout
        if len(decoded) != data["pixel_width"] * data["pixel_height"] * 3:
            raise ValueError("Manim frame could not be decoded")
        frames.append(decoded)
    changed = sum(
        max(abs(a[i]-b[i]) for i in range(3)) > 16
        for a, b in zip(zip(*[iter(frames[0])]*3), zip(*[iter(frames[1])]*3))
    )
    if changed < 3:
        raise ValueError("Manim did not draw discernible visible strokes")
    return int(rows[0]["nb_read_frames"]), changed


def render(scene, frame, output, *, grid=False, approved=False, python=None):
    """Render a 3-second progressive scientific-diagram shot."""
    if approved is not True:
        raise PermissionError("--approve-write required")
    out = Path(output)
    if out.suffix.lower() != ".mp4":
        raise ValueError("output must be .mp4")
    if out.exists() or out.is_symlink():
        raise FileExistsError(str(out))
    data = _render_data(scene, frame, grid)
    exe = Path(python if python is not None else sys.executable).absolute()
    with tempfile.TemporaryDirectory(prefix="lp-manim-") as root:
        env = dict(_environment(), HOME=root, XDG_CACHE_HOME=root)
        r = subprocess.run(
            [str(exe), "-P", "-s", "-B", "-c", _WORKER],
            input=json.dumps(data, allow_nan=False).encode("utf-8"), capture_output=True, timeout=90,
            cwd=root, env=env,
        )
        if r.returncode:
            raise ValueError("native Manim 0.19.1 render failed: " + r.stderr.decode("utf-8", "replace")[-400:])
        movie = Path(root) / "media/video/pen-manim.mp4"
        frames, changed = _verify(movie, data, env)
        raw = movie.read_bytes()
    started = False
    try:
        with out.open("xb") as f:
            started = True
            f.write(raw)
    except OSError:
        if started:
            out.unlink(missing_ok=True)
        raise
    return dict(ok=True, output=str(out), renderer="Manim Cairo", manim_version=SUPPORTED,
                fps=FPS, frames=frames, source_frame=frame, paths=len(data["paths"]),
                changed_pixels=changed, grid=bool(grid), approximations=data["approximations"],
                sha256=hashlib.sha256(raw).hexdigest())


def handle(args):
    try:
        if not args.approve_write:
            raise PermissionError("--approve-write required")
        print(json.dumps(render(load(args.spec), args.frame, args.out, grid=args.grid,
                                approved=True, python=args.runtime_python), ensure_ascii=False))
        return 0
    except PermissionError as exc:
        print(json.dumps(dict(ok=False, error=str(exc))))
        return 3
    except (ValueError, OSError, TypeError, subprocess.SubprocessError) as exc:
        print(json.dumps(dict(ok=False, error=str(exc))))
        return 1


def register(actions):
    p = actions.add_parser("creative-manim", help="render a Manim stroke animation from a Living Pen scene")
    p.add_argument("spec", help="Living Pen scene JSON")
    p.add_argument("--frame", type=int, default=0)
    p.add_argument("--out", required=True)
    p.add_argument("--grid", action="store_true", help="overlay a scientific coordinate grid")
    p.add_argument("--runtime-python", metavar="ABSOLUTE_PATH", help="trusted isolated Manim 0.19.1 Python interpreter")
    p.add_argument("--approve-write", action="store_true")
    p.set_defaults(ext_func=handle)
