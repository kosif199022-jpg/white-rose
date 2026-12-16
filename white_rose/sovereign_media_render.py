"""Real local procedural PNG image and H.264 MP4 video renderer for White Rose Sovereign Studio.

Uses only White Rose's local core dependencies (Pillow, numpy, ffmpeg/ffprobe) with zero
external API calls, deterministic seeded output, and ffprobe stream verification.
"""

from __future__ import annotations

import base64
import hashlib
import io
import math
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import sovereign_studio as ss

PROTOCOL_PALETTES: dict[str, dict[str, Any]] = {
    "pharaoh": {
        "sky_top": (24, 18, 28),
        "sky_mid": (132, 74, 34),
        "sky_bot": (232, 168, 72),
        "accent": (245, 206, 112),
        "sil": (20, 14, 12),
        "beam": (255, 218, 130),
        "kelvin": "3400K",
        "lens": "24mm Anamorphic f/2.0",
        "particle": "dust",
    },
    "potter": {
        "sky_top": (14, 18, 32),
        "sky_mid": (58, 34, 24),
        "sky_bot": (208, 132, 54),
        "accent": (255, 196, 102),
        "sil": (18, 13, 14),
        "beam": (255, 185, 92),
        "kelvin": "2700K",
        "lens": "35mm Cooke Prime f/2.0",
        "particle": "embers",
    },
    "conan": {
        "sky_top": (10, 14, 24),
        "sky_mid": (26, 40, 60),
        "sky_bot": (78, 106, 136),
        "accent": (206, 162, 74),
        "sil": (8, 10, 16),
        "beam": (175, 208, 240),
        "kelvin": "4500K",
        "lens": "50mm Noir Prime f/1.8",
        "particle": "rain",
    },
    "action": {
        "sky_top": (12, 16, 26),
        "sky_mid": (46, 36, 48),
        "sky_bot": (224, 92, 42),
        "accent": (56, 189, 248),
        "sil": (12, 12, 16),
        "beam": (255, 136, 72),
        "kelvin": "5200K",
        "lens": "28mm Handheld 120fps",
        "particle": "sparks",
    },
    "tao": {
        "sky_top": (18, 22, 30),
        "sky_mid": (56, 48, 44),
        "sky_bot": (162, 124, 96),
        "accent": (235, 214, 192),
        "sil": (22, 18, 18),
        "beam": (244, 216, 184),
        "kelvin": "4200K",
        "lens": "85mm Portrait Prime f/1.4",
        "particle": "bokeh",
    },
}


def _clean_str(v: Any) -> str:
    return str(v).strip() if v is not None else ""


def _safe_output(path_str: str, suffix: str) -> Path:
    """New files only: refuse overwrite, symlinks and the wrong extension."""
    out_p = Path(path_str)
    if out_p.suffix.lower() != suffix:
        raise ValueError(f"output_path must end with {suffix}")
    if out_p.exists() or out_p.is_symlink():
        raise ValueError(f"output_path already exists (never overwritten): {out_p}")
    return out_p


def _load_font(size: int) -> ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for path in candidates:
        if Path(path).is_file():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                pass
    return ImageFont.load_default()


def _render_cinema_frame(
    width: int,
    height: int,
    protocol: str,
    title: str,
    subtitle: str,
    entity_codes: list[str],
    seed: int = 42,
    t: float = 0.0,
    camera_motion: str = "dolly_in",
    letterbox: bool = True,
    show_guides: bool = False,
    zoom_bias: float = 1.0,
) -> Image.Image:
    """Render one procedural cinematic RGB frame at exact (width, height) for normalized time t in [0, 1]."""
    style = PROTOCOL_PALETTES.get(protocol, PROTOCOL_PALETTES["pharaoh"])
    rng = np.random.default_rng(seed)

    # 1. Smooth 3-stop atmospheric sky gradient
    y = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, width, dtype=np.float32)[None, :]

    top = np.array(style["sky_top"], dtype=np.float32)
    mid = np.array(style["sky_mid"], dtype=np.float32)
    bot = np.array(style["sky_bot"], dtype=np.float32)

    upper = np.clip(y / 0.58, 0.0, 1.0)[..., None]
    lower = np.clip((y - 0.58) / 0.42, 0.0, 1.0)[..., None]
    grad = np.where(
        y[..., None] < 0.58,
        top * (1.0 - upper) + mid * upper,
        mid * (1.0 - lower) + bot * lower,
    )

    # 2. Animated key light sun / practical orb glow (shifts slightly with camera motion)
    pan_x = (t - 0.5) * 0.14 if camera_motion == "pan_right" else (-(t - 0.5) * 0.14 if camera_motion == "pan_left" else 0.0)
    dolly = (1.0 + 0.16 * t) * zoom_bias if camera_motion == "dolly_in" else (1.16 - 0.16 * t) * zoom_bias
    cx = 0.52 + pan_x
    cy = 0.44 - (0.06 * t if camera_motion == "tilt_up" else 0.0)
    dist = np.sqrt(((x - cx) * (width / max(1, height))) ** 2 + (y - cy) ** 2)
    glow = np.exp(-((dist * 2.2) ** 2))[..., None]
    beam_col = np.array(style["beam"], dtype=np.float32)
    frame = grad + glow * (beam_col * 0.52)

    # 3. Volumetric Tyndall light shafts sweeping subtly
    angle = np.arctan2(y - cy, (x - cx) * (width / max(1, height)))
    rays = np.clip(np.sin(angle * 9.0 + t * 2.2) * 0.5 + 0.5, 0.0, 1.0) ** 4
    ray_mask = np.exp(-dist * 1.4) * rays * 0.24
    frame += ray_mask[..., None] * beam_col

    # 4. Cinematic vignette + deterministic organic 35mm film grain
    vig_d = np.sqrt((x - 0.5) ** 2 + (y - 0.5) ** 2)
    vignette = np.clip(1.0 - (vig_d ** 2) * 1.15, 0.28, 1.0)[..., None]
    frame *= vignette

    grain = rng.normal(0.0, 4.2, size=(height, width, 1)).astype(np.float32)
    frame = np.clip(frame + grain, 0, 255).astype(np.uint8)
    img = Image.fromarray(frame, mode="RGB")

    # 5. Architectural / landscape silhouettes (scaled by dolly & shifted by pan)
    draw = ImageDraw.Draw(img, "RGBA")
    sil = style["sil"] + (255,)
    horizon_y = int(height * (0.66 + (0.03 * t if camera_motion == "tilt_up" else 0.0)))

    # Far dunes / hills wave
    hill_pts = [(0, height)]
    for ix in range(0, width + 16, 16):
        nx = (ix / max(1, width) + pan_x * 0.6) * math.pi * 2.2
        hy = horizon_y - int(height * 0.045 * math.sin(nx) + height * 0.02 * math.cos(nx * 2.3))
        hill_pts.append((ix, hy))
    hill_pts.append((width, height))
    draw.polygon(hill_pts, fill=(sil[0] + 12, sil[1] + 10, sil[2] + 14, 215))

    # Protocol-specific foreground architecture & hero silhouette
    if protocol == "pharaoh":
        # Colossal temple pillars flanking center
        col_w = int(width * 0.095 * dolly)
        for frac in (0.12, 0.88):
            px = int(width * (frac - pan_x * 0.9))
            draw.rectangle((px - col_w // 2, int(height * 0.08), px + col_w // 2, height), fill=sil)
            draw.rectangle((px - int(col_w * 0.72), int(height * 0.08), px + int(col_w * 0.72), int(height * 0.14)), fill=sil)
        # Distant pyramid silhouette
        px_mid = int(width * (0.50 - pan_x * 0.4))
        py_top = horizon_y - int(height * 0.22 * min(1.3, dolly))
        pw = int(width * 0.28 * min(1.3, dolly))
        draw.polygon([(px_mid, py_top), (px_mid - pw, horizon_y + 20), (px_mid + pw, horizon_y + 20)], fill=(sil[0] + 18, sil[1] + 14, sil[2] + 16, 230))
    elif protocol == "conan":
        # Venetian blind shadow bars across upper frame
        for by in range(0, int(height * 0.65), max(18, height // 24)):
            draw.rectangle((0, by, width, by + max(6, height // 70)), fill=(4, 6, 12, 95))
    elif protocol == "action":
        # Parabolic energy arc & shockwave ring
        arc_x = int(width * (0.20 + 0.60 * t))
        arc_y = int(horizon_y - height * 0.28 * (4 * t * (1 - t)))
        rad_s = int(min(width, height) * (0.05 + 0.04 * abs(math.sin(t * math.pi))))
        draw.ellipse((arc_x - rad_s, arc_y - rad_s, arc_x + rad_s, arc_y + rad_s), outline=style["accent"] + (210,), width=max(2, width // 220))

    # Foreground hero silhouette standing in golden ratio third
    hero_x = int(width * (0.48 - pan_x * 1.1))
    hero_h = int(height * 0.22 * min(1.35, dolly))
    hero_base = int(height * 0.84)
    head_r = max(8, hero_h // 8)
    draw.ellipse((hero_x - head_r, hero_base - hero_h, hero_x + head_r, hero_base - hero_h + 2 * head_r), fill=sil)
    # Cloak / shoulders trapezoid
    draw.polygon([
        (hero_x - int(head_r * 1.8), hero_base - hero_h + int(head_r * 2.1)),
        (hero_x + int(head_r * 1.8), hero_base - hero_h + int(head_r * 2.1)),
        (hero_x + int(head_r * 3.1), hero_base),
        (hero_x - int(head_r * 3.4), hero_base),
    ], fill=sil)
    # Practical lantern / rim highlight in hero hand
    lx, ly = hero_x + int(head_r * 2.4), hero_base - int(hero_h * 0.45)
    glow_r = max(10, head_r * 2)
    draw.ellipse((lx - glow_r, ly - glow_r, lx + glow_r, ly + glow_r), fill=style["accent"] + (95,))
    draw.ellipse((lx - glow_r // 3, ly - glow_r // 3, lx + glow_r // 3, ly + glow_r // 3), fill=(255, 248, 220, 235))

    # 6. Animated atmospheric particles (dust / rain / embers / sparks / bokeh)
    p_rng = np.random.default_rng(seed + 999)
    n_parts = 75
    pxs = p_rng.uniform(0.0, 1.0, n_parts)
    pys = p_rng.uniform(0.0, 1.0, n_parts)
    psizes = p_rng.uniform(1.5, 5.5, n_parts)
    ptype = style["particle"]
    for i in range(n_parts):
        if ptype == "rain":
            x0 = int(((pxs[i] - t * 0.18) % 1.0) * width)
            y0 = int(((pys[i] + t * 0.95) % 1.0) * height)
            draw.line((x0, y0, x0 - 4, y0 + int(height * 0.035)), fill=(210, 230, 255, 130), width=1)
        elif ptype == "embers" or ptype == "sparks":
            x0 = int(((pxs[i] + math.sin(t * 4.0 + i) * 0.03) % 1.0) * width)
            y0 = int(((pys[i] - t * 0.55) % 1.0) * height)
            r0 = max(2, int(psizes[i]))
            draw.ellipse((x0 - r0, y0 - r0, x0 + r0, y0 + r0), fill=style["accent"] + (190,))
        elif ptype == "bokeh":
            x0 = int(((pxs[i] + t * 0.06) % 1.0) * width)
            y0 = int(((pys[i] - t * 0.04) % 1.0) * height)
            r0 = max(6, int(psizes[i] * 3.5))
            draw.ellipse((x0 - r0, y0 - r0, x0 + r0, y0 + r0), fill=style["beam"] + (45,))
        else:  # dust motes
            x0 = int(((pxs[i] + t * 0.10) % 1.0) * width)
            y0 = int(((pys[i] + math.sin(t * 3.0 + i) * 0.025) % 1.0) * height)
            r0 = max(1, int(psizes[i] * 0.7))
            draw.ellipse((x0 - r0, y0 - r0, x0 + r0, y0 + r0), fill=style["beam"] + (155,))

    # 7. Optional rule-of-thirds overlay
    if show_guides:
        for frac in (1 / 3, 2 / 3):
            draw.line((int(width * frac), 0, int(width * frac), height), fill=(255, 255, 255, 55), width=1)
            draw.line((0, int(height * frac), width, int(height * frac)), fill=(255, 255, 255, 55), width=1)

    # 8. Cinematic letterbox & studio technical HUD slate
    bar_h = int(height * 0.075) if letterbox else 0
    if bar_h > 0:
        draw.rectangle((0, 0, width, bar_h), fill=(6, 8, 12, 245))
        draw.rectangle((0, height - bar_h, width, height), fill=(6, 8, 12, 245))

    font_sm = _load_font(max(12, width // 42))
    font_md = _load_font(max(15, width // 30))
    codes_txt = " | ".join(entity_codes) if entity_codes else "CHR-001 | LOC-001"
    top_hud = f"WHITE ROSE SOVEREIGN  •  {protocol.upper()}  •  {style['lens']}  •  {style['kelvin']}"
    bot_hud = f"{title}   —   {subtitle}   [{codes_txt}]"
    pad = max(12, width // 40)
    if bar_h > 0:
        draw.text((pad, max(4, (bar_h - font_sm.size) // 2)), top_hud, fill=(215, 224, 240, 230), font=font_sm)
        draw.text((pad, height - bar_h + max(4, (bar_h - font_md.size) // 2)), bot_hud, fill=style["accent"] + (245,), font=font_md)
    else:
        draw.rectangle((pad - 6, height - 46, width - pad + 6, height - 10), fill=(8, 10, 16, 175))
        draw.text((pad, height - 38), bot_hud, fill=style["accent"] + (245,), font=font_sm)

    return img


def render_storyboard_png(payload: dict[str, Any]) -> dict[str, Any]:
    """Render a real procedural cinematic PNG still or 2x2 multi-shot contact sheet."""
    title = _clean_str(payload.get("title")) or "Sovereign Scene"
    subtitle = _clean_str(payload.get("subtitle") or payload.get("subject")) or "Hero Keyframe"
    protocol = _clean_str(payload.get("protocol") or "pharaoh").lower()
    if protocol not in PROTOCOL_PALETTES:
        raise ValueError(f"unknown protocol: {protocol}. Valid: {', '.join(PROTOCOL_PALETTES)}")

    width = int(payload.get("width") or 720)
    height = int(payload.get("height") or 1280)
    if not (160 <= width <= 2160 and 160 <= height <= 2160):
        raise ValueError("width and height must be between 160 and 2160")

    mode = _clean_str(payload.get("mode") or "hero").lower()
    seed = int(payload.get("seed") if payload.get("seed") is not None else 42)
    entity_codes = [_clean_str(c) for c in (payload.get("entity_codes") or ["CHR-001", "LOC-001"]) if _clean_str(c)]
    show_guides = bool(payload.get("show_guides", False))
    include_b64 = bool(payload.get("include_base64", True))

    if mode == "grid_2x2":
        pw, ph = width // 2, height // 2
        panels = [
            ("1. WIDE ESTABLISHING", 0.05, 0.85, "pan_right"),
            ("2. MEDIUM ACTION", 0.35, 1.05, "dolly_in"),
            ("3. CLOSE-UP EMOTION", 0.65, 1.28, "dolly_in"),
            ("4. DETAIL / PAYOFF", 0.92, 1.15, "tilt_up"),
        ]
        canvas = Image.new("RGB", (pw * 2, ph * 2), (6, 8, 12))
        for idx, (lbl, t_val, zb, cm) in enumerate(panels):
            sub_img = _render_cinema_frame(
                pw, ph, protocol, title, lbl, entity_codes,
                seed=seed + idx * 17, t=t_val, camera_motion=cm,
                letterbox=True, show_guides=show_guides, zoom_bias=zb,
            )
            ox = (idx % 2) * pw
            oy = (idx // 2) * ph
            canvas.paste(sub_img, (ox, oy))
        final_img = canvas
    elif mode == "hero":
        final_img = _render_cinema_frame(
            width, height, protocol, title, subtitle, entity_codes,
            seed=seed, t=float(payload.get("t") or 0.45),
            camera_motion=_clean_str(payload.get("camera_motion") or "dolly_in"),
            letterbox=bool(payload.get("letterbox", True)),
            show_guides=show_guides,
        )
    else:
        raise ValueError(f"unknown mode: {mode}. Valid: hero, grid_2x2")

    buf = io.BytesIO()
    final_img.save(buf, format="PNG", optimize=True)
    raw = buf.getvalue()
    digest = hashlib.sha256(raw).hexdigest()

    out_path_str = _clean_str(payload.get("output_path"))
    saved_path = None
    if out_path_str:
        out_p = _safe_output(out_path_str, ".png")
        out_p.parent.mkdir(parents=True, exist_ok=True)
        with open(out_p, "xb") as fh:
            fh.write(raw)
        saved_path = str(out_p)

    res: dict[str, Any] = {
        "mode": mode,
        "protocol": protocol,
        "width": final_img.width,
        "height": final_img.height,
        "size_bytes": len(raw),
        "sha256": digest,
        "output_path": saved_path,
    }
    if include_b64:
        res["png_base64"] = base64.b64encode(raw).decode("ascii")
    return res


def _write_ambient_wav(wav_path: Path, duration_s: float, sample_rate: int = 44100) -> None:
    """Synthesize a clean, warm cinematic ambient drone WAV using numpy (zero external files)."""
    n_samples = max(1, int(duration_s * sample_rate))
    t = np.linspace(0.0, duration_s, n_samples, endpoint=False, dtype=np.float32)
    # Warm D-minor cinematic pad (D2=73.42Hz, A2=110Hz, F3=174.61Hz) with gentle swell
    env = np.minimum(1.0, t / 0.4) * np.minimum(1.0, (duration_s - t) / 0.5)
    pulse = 0.78 + 0.22 * np.sin(2.0 * math.pi * 0.5 * t)
    sig = (
        0.35 * np.sin(2.0 * math.pi * 73.42 * t)
        + 0.25 * np.sin(2.0 * math.pi * 110.0 * t)
        + 0.14 * np.sin(2.0 * math.pi * 174.61 * t)
    ) * env * pulse
    pcm = np.clip(sig * 0.45 * 32767.0, -32767, 32767).astype("<i2")
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())


def render_reel_mp4(payload: dict[str, Any]) -> dict[str, Any]:
    """Render a real playable H.264 MP4 animated reel with optional synthesized ambient audio and ffprobe verification."""
    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        raise ValueError("ffmpeg and ffprobe are required in PATH for render.sovereign_reel_mp4")

    title = _clean_str(payload.get("title")) or "Sovereign Reel"
    protocol = _clean_str(payload.get("protocol") or "pharaoh").lower()
    if protocol not in PROTOCOL_PALETTES:
        raise ValueError(f"unknown protocol: {protocol}. Valid: {', '.join(PROTOCOL_PALETTES)}")

    width = int(payload.get("width") or 540)
    height = int(payload.get("height") or 960)
    # Enforce even dimensions for H.264 yuv420p
    width -= width % 2
    height -= height % 2
    if not (160 <= width <= 1920 and 160 <= height <= 1920):
        raise ValueError("width and height must be between 160 and 1920")

    fps = int(payload.get("fps") or 24)
    duration_s = float(payload.get("duration_s") or 4.0)
    if not (1.0 <= duration_s <= 20.0) or not (12 <= fps <= 60):
        raise ValueError("duration_s must be in [1, 20] and fps in [12, 60]")

    seed = int(payload.get("seed") if payload.get("seed") is not None else 42)
    entity_codes = [_clean_str(c) for c in (payload.get("entity_codes") or ["CHR-001", "LOC-001"]) if _clean_str(c)]
    with_audio = bool(payload.get("with_audio", True))
    include_b64 = bool(payload.get("include_base64", False))
    scenes = payload.get("scenes") or [
        {"label": "BEAT 1: ESTABLISH", "protocol": protocol, "camera_motion": "pan_right"},
        {"label": "BEAT 2: CLIMAX PUSH", "protocol": protocol, "camera_motion": "dolly_in"},
    ]

    total_frames = max(1, int(round(duration_s * fps)))
    out_path_str = _clean_str(payload.get("output_path"))
    out_p = _safe_output(out_path_str, ".mp4") if out_path_str else None

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        frames_dir = tmp_dir / "frames"
        frames_dir.mkdir()

        for f_idx in range(total_frames):
            sc_idx = min(len(scenes) - 1, int((f_idx / total_frames) * len(scenes)))
            sc = scenes[sc_idx]
            sc_start = int((sc_idx / len(scenes)) * total_frames)
            sc_end = max(sc_start + 1, int(((sc_idx + 1) / len(scenes)) * total_frames))
            local_t = (f_idx - sc_start) / max(1, (sc_end - sc_start - 1))
            sc_proto = _clean_str(sc.get("protocol") or protocol).lower()
            if sc_proto not in PROTOCOL_PALETTES:
                sc_proto = protocol
            img = _render_cinema_frame(
                width, height, sc_proto, title,
                _clean_str(sc.get("label") or f"SCENE {sc_idx + 1}"),
                entity_codes, seed=seed + sc_idx * 101, t=local_t,
                camera_motion=_clean_str(sc.get("camera_motion") or "dolly_in"),
                letterbox=True,
            )
            img.save(frames_dir / f"frame_{f_idx:05d}.png", format="PNG")

        mp4_tmp = tmp_dir / "reel.mp4"
        cmd = [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
            "-framerate", str(fps),
            "-i", str(frames_dir / "frame_%05d.png"),
        ]
        if with_audio:
            wav_path = tmp_dir / "ambient.wav"
            _write_ambient_wav(wav_path, total_frames / fps)
            cmd += ["-i", str(wav_path)]

        cmd += [
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "22",
            "-movflags", "+faststart",
        ]
        if with_audio:
            cmd += ["-c:a", "aac", "-b:a", "128k", "-shortest"]
        cmd += [str(mp4_tmp)]

        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0 or not mp4_tmp.is_file():
            raise ValueError(f"ffmpeg render failed: {proc.stderr.strip()}")

        # Verify rendered MP4 via ffprobe
        probe = subprocess.run(
            [
                ffprobe, "-v", "error", "-select_streams", "v:0",
                "-show_entries", "stream=codec_name,width,height,nb_frames,duration",
                "-of", "default=noprint_wrappers=1", str(mp4_tmp),
            ],
            capture_output=True, text=True, check=True,
        )
        probe_info = {}
        for line in probe.stdout.strip().splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                probe_info[k.strip()] = v.strip()

        raw = mp4_tmp.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()

        saved_path = None
        if out_path_str:
            out_p.parent.mkdir(parents=True, exist_ok=True)
            with open(out_p, "xb") as fh:
                fh.write(raw)
            saved_path = str(out_p)

    res: dict[str, Any] = {
        "title": title,
        "protocol": protocol,
        "width": width,
        "height": height,
        "fps": fps,
        "frames_rendered": total_frames,
        "duration_s": round(total_frames / fps, 3),
        "with_audio": with_audio,
        "size_bytes": len(raw),
        "sha256": digest,
        "output_path": saved_path,
        "ffprobe_verified": probe_info,
    }
    if include_b64 and len(raw) <= 8_000_000:
        res["mp4_base64"] = base64.b64encode(raw).decode("ascii")
    return res


HANDLERS = {
    "render.sovereign_storyboard_png": render_storyboard_png,
    "render.sovereign_reel_mp4": render_reel_mp4,
}

INFO = {
    "render.sovereign_storyboard_png": (
        "تصيير صورة PNG سينمائية فعلية (إطار بطل أو شبكة 2x2) بإضاءة البروتوكولات وجزيئات الغبار/المطر وحبوب الفيلم وأكواد الكيانات",
        "title?, subtitle?, protocol?, mode?, width?, height?, seed?, entity_codes[]?, show_guides?, output_path?, include_base64?",
    ),
    "render.sovereign_reel_mp4": (
        "تصيير فيديو MP4 (H.264 + صوت محيطي AAC) متحرك فعليًا عبر Pillow وffmpeg مع حركة كاميرا وجزيئات وتدقيق ffprobe",
        "title?, protocol?, width?, height?, fps?, duration_s?, scenes[]?, entity_codes[]?, with_audio?, output_path?, include_base64?",
    ),
}
