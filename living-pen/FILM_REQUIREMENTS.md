# Living Pen — Local Film Runtime Requirements Checklist

Owner order 2026-12-04 21:53. Purpose: everything the Pen needs to make films
ENTIRELY LOCALLY, free tools + code only — no AI video generation, nothing paid.
Verified on this machine 2026-12-04. Companion research: `FILM_RESEARCH.md`.
Pipeline code: `engine/film_pipeline.py`, `film_character.py`, `film_camera.py`,
`film_lighting.py`, `film_composite.py`, `film_audio.py`, `film_export.py`
(72 tests passing, demo clip `film_demo/final-film-demo.mp4`, 6 s, 1080x1920, 24 fps).

## 1. Verified present on this machine (first-run bootstrap must check these)

| Requirement | Verified version / path | Notes |
|---|---|---|
| Python | 3.12.3 (`/usr/bin/python3`) | Pen supports 3.10–3.12 |
| NumPy | 1.26.4 | Pinned — newer NumPy breaks the Debian stack |
| Pillow | 10.2.0 | Pinned |
| SciPy | 1.11.4 | Audio + math helpers |
| opencv-python-headless | 4.9.0.80 | Installed during this task; `import cv2` verified. Used only for resize — compositing is pure NumPy, so the pipeline still works without it |
| FFmpeg + ffprobe | 8.1.2 (`/usr/bin/ffmpeg`) | REQUIRED for all export/muxing. GPL build with x264/x265/opus |
| Node.js | 24.22.1 | Only needed for Remotion/Tone.js/cannon-es lessons |
| Arabic display font | NotoKufiArabic-Bold at `/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf` | Used by the demo title card. Bootstrap must ensure an Arabic font exists: system `fonts-noto-core`, or the program's bundled OFL fonts (Amiri-Bold, Noto Naskh Arabic, Aref Ruqaa, Gulzar) |
| librosa | 1.0.1 in `~/workspace/librosa-venv/` ONLY | NOT in system Python. Audio-analysis venv; the pure-NumPy beat path in `film_audio.py` / `beat_sync.py` works without it |
| Disk | 138 GiB free on /home | Full-HD frame sequences are heavy; keep ≥20 GiB free for film work |
| CPU / GPU | 4 CPUs, 7.7 GiB RAM, **no GPU** (`/dev/dri` absent) | Hard ceiling: CPU-only rendering. 6 s of 1080x1920 took ~229 s (~1.6 s/frame). Short clips at 720p first; longer films need float32 lighting passes and downscaled grade passes |

## 2. NOT installed — optional, and what each unlocks

| Tool | Version / size | Install route | Unlocks | Status |
|---|---|---|---|---|
| aubio | 0.4.9 | `pip install aubio` (needs build tools) | Fast onset/pitch/tempo analysis | OPTIONAL — pure-NumPy path already works. NOTE: an earlier memory note claimed 0.4.9 was installed; it is nowhere on disk, that note is wrong |
| Blender | 4.5 LTS, ~300 MB tarball | Official tarball from blender.org (apt has old 4.0.2) | 3D modelling/rigging/animation, Grease Pencil 2D, EEVEE + Cycles render, compositing — the single biggest upgrade for film quality | RECOMMENDED, first heavy install |
| Godot | 4.7.2, ~70 MB zip | godotengine.org | Real-time PBR/SDFGI previs and stylised 3D shots; smallest heavyweight | RECOMMENDED for previs |
| Manim CE | 0.22.1 | `pip install manim` (+ system Cairo/Pango/LaTeX for full features) | Code-driven vector/diagram animation | OPTIONAL |
| Krita | 5.3.5, 364 MB AppImage | krita.org (apt has old 5.2.2) | Hand-drawn 2D animation, onion skinning, storyboard docker | OPTIONAL |
| Synfig Studio | 1.5.1 (dev line) | `sudo apt install synfigstudio` | Vector tweening + bone rigs, cutout animation | OPTIONAL |
| OpenToonz | 1.8.0 | Community AppImage / build from source (no official Linux build) | Studio-style traditional 2D pipeline (Ghibli's Toonz) | OPTIONAL |
| Natron | 2.6 fork, ~494 MB AppImage | GitHub releases | Node compositing (Nuke-class): roto, keying, tracking | OPTIONAL |
| Kdenlive | 26.08.3 AppImage | AppImage or Flatpak (apt has old 23.08.5) | Multi-track NLE edit/grade | OPTIONAL for post |
| Audacity | 3.4.2 | `sudo apt install audacity` | Audio recording/editing/mixing | OPTIONAL for post |
| DaVinci Resolve (free) | 21 | blackmagicdesign.com, ~3–4 GB | Pro NLE + grade + Fusion + Fairlight | **NOT VIABLE on this VM**: official Linux minimum 32 GB RAM + discrete GPU ≥4 GB VRAM; free Linux build cannot decode H.264/H.265/AAC. Do not install here |

## 3. Pipeline stage map (code modules that cover each stage)

storyboard → `film_pipeline.py` (shot list, panels) → animatic (`film_pipeline.py` + FFmpeg)
→ character/scene animation (`film_character.py`, `toon_timeline.py`, `manim_style.py`)
→ camera (`film_camera.py`) → lighting (`film_lighting.py`) → rendering (NumPy/PIL frames;
Blender/Godot when installed) → compositing (`film_composite.py`, Natron when installed)
→ sound design (`film_audio.py`, `beat_sync.py`, librosa venv) → colour grade
(`film_lighting.py`, `film_styles.py`) → export (`film_export.py`: 1080x1920 9:16 and
1920x1080 16:9, H.264 yuv420p + AAC, faststart).

## 4. First-run bootstrap checklist (what `install.py` / `readiness.py` must do)

- [ ] Check Python 3.10–3.12, NumPy 1.26.4, Pillow 10.2.0 present.
- [ ] Check `ffmpeg` + `ffprobe` on PATH (fail loudly with install hint if missing).
- [ ] `pip install opencv-python-headless==4.9.0.80` (optional but recommended; pipeline falls back to NumPy without it).
- [ ] Check for an Arabic font: `/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf` or the bundled OFL fonts in `fonts/`; warn if none found.
- [ ] If `~/workspace/librosa-venv/` exists, note it for audio analysis; otherwise the pure-NumPy beat path is used.
- [ ] Report optional heavy tools as NOT INSTALLED with their one-line install routes (Blender tarball, Godot zip) — never auto-download them without the owner's say-so.
- [ ] Verify with a smoke render: `python3 engine/demo_film_pipeline.py` (exit 0) and `ffprobe` on the demo clip.

## 5. Honest quality ceiling (what the Pen can and cannot do now)

- CAN NOW, code-only, no new installs: professional lyric/motion-graphics/explainer
  video; stylised 2D/vector short films (30 s–3 min) at a genuinely high standard;
  full local pipeline with sound on the beat and 9:16 + 16:9 export. Proven by
  `film_demo/final-film-demo.mp4`.
- NEEDS Blender + human artistry + render time: literal Disney/Pixar feature quality.
  Realistic proven bar is Blender Studio open-movie quality on short form.
- KNOWN LIMITS of the current demo: ~1.6 s/frame at 1080p (float64 lighting);
  faint concentric banding in the sun halo (discrete alpha circles — fix with a
  smooth radial-gradient sprite); procedural figures are simple by design.

## 6. Licence rules

All pipeline code is written from scratch; no copyleft code is embedded in the
engine. GPL/AGPL tools (Blender, Krita, Natron, Synfig, Kdenlive, Audacity,
aubio) are USED as applications, never embedded. Lessons only for copyleft
repos. OFL fonts only. No paid services, no AI video generation anywhere.
