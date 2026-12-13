# Free Local Film Tools — Research for the Living Pen
**Date:** 2026-12-04 · **Researcher:** free-local-film-tools subagent · **Scope:** research + verify only — no engine code written, nothing pushed to GitHub.

Goal (owner order 2026-12-04 21:53): make the Living Pen produce films at Disney/Hollywood level **entirely locally, free tools + code only** — no AI video generation, nothing paid.

---

## 1. This machine — verified state (2026-12-04, read-only checks)

| Item | Result |
|---|---|
| OS / CPU / RAM | Ubuntu 24.04 (Debian-based), 4 CPUs, 7.7 GiB RAM (~650 MiB free at check time — tight) |
| Disk | `/home` 150 GiB, 138 GiB free · `/` overlay 7.5 GiB, 7.4 GiB free |
| GPU | **NONE** — no `/dev/dri`, no VGA device in `lspci`. All rendering here is CPU / software-GL (llvmpipe). This is the single biggest quality/speed constraint. |
| sudo | Available passwordless (`sudo -n true` → exit 0) |
| pip | pip 24.0 (system, PEP 668 externally-managed — needs `--break-system-packages` or a venv) |
| flatpak / snap | **Not installed** (no `flatpak`/`snap` binary) — AppImage/Flatpak routes need flatpak installed first |
| Node.js | v24.22.1 + npm present (`/opt/hatch-image/bin/npm`) |
| Chromium / Chrome | **Not installed** (Remotion downloads its own Chromium on first render, ~150 MB) |
| FFmpeg / ffprobe | **8.1.2 installed** (`/usr/bin/ffmpeg`, GPL build with libx264, libx265, libvpx, libopus, libass, libfreetype, libsvtav1…) — current-generation |
| Python | 3.12.3 system; NumPy 1.26.4, SciPy 1.11.4, Pillow 10.2.0, matplotlib 3.6.3 |
| OpenCV | **opencv-python-headless 4.9.0.80 installed, importable** — `import cv2` → 4.9.0 (verified twice; one earlier transient import failure in the same session did not reproduce) |
| librosa (system) | **NOT installed** in system Python |
| librosa (venv) | **1.0.1 in `~/workspace/librosa-venv/`** (NumPy 2.5.5, SciPy 1.18.1, numba 0.68.1, scikit-learn 1.9.1, soundfile, soxr) — the working audio-analysis environment |
| aubio | **Nowhere** — not in system Python, not in librosa-venv (earlier memory note said 0.4.9 installed; not found on disk now) |
| manim | Not installed |

### Graphics / video apps installed here: NONE
`blender, natron, opentoonz, synfig, krita, godot, davinci-resolve, kdenlive, olive, shotcut, audacity` — all missing from PATH and `/usr/bin`.

### Ubuntu 24.04 apt availability (candidate versions, not installed)
| Package | apt candidate | Note |
|---|---|---|
| `blender` | 4.0.2+dfsg | Old (upstream is 5.3 / 4.5 LTS); official tarball is the better route |
| `krita` | 5.2.2 | Old (upstream 5.3.5) but usable |
| `kdenlive` | 23.08.5 | Very old (upstream 26.08.3); AppImage/Flatpak better |
| `shotcut` | 24.02.29 | Old (upstream 26.11.15); AppImage better |
| `audacity` | 3.4.2 | Old (upstream ~3.7) but usable |
| `synfigstudio` | 1.5.1 | Development line; stable is 1.4.5, dev 1.5.5 |
| `godot`, `opentoonz`, `natron`, `manim`, `olive-editor` | **not in apt** | Need direct download / pip / AppImage |

---

## 2. Tool table — the free local film pipeline

| Tool | Role in pipeline | Latest stable (Dec 2026) | Linux install route | Truly free? | Installed here? | Licence |
|---|---|---|---|---|---|---|
| **FFmpeg** | Encode/decode, mux, filters, image-sequence → video, audio mix, subtitles, colour | 8.1 (8.1.2 here) | apt (already here) | Yes, fully | **YES 8.1.2** | GPL/LGPL |
| **OpenCV (headless)** | Frame processing, tracking, compositing, filters, face/object detection, video I/O | 4.12 / 4.9.0.80 here | pip (already here) | Yes | **YES 4.9.0** | Apache-2.0 |
| **Blender** | 3D modelling, rigging, animation, Grease Pencil 2D, EEVEE (realtime) + Cycles (path-traced) rendering, compositing, video sequencer — the single biggest tool | 5.3 (Nov 2026); **4.5 LTS** supported to Jul 2027; 5.2 LTS also live | Official tarball from blender.org (~250–350 MB) or `sudo apt install blender` (old 4.0.2) | Yes — no paid edition, no feature held back | NO | GPL-3.0 |
| **Krita** | Hand-drawn/painted 2D animation: timeline, onion skinning, audio track, storyboard docker, video export; concept art & matte painting | 5.3.5 (18 Nov 2026); 6.0.5 Qt6 early-access | AppImage 364 MB from krita.org, or apt 5.2.2 | Yes — Steam/$9.99 build is only a convenience copy | NO | GPL-3.0 |
| **OpenToonz** | Studio-style traditional 2D pipeline: raster+vector levels, ink & paint, xsheet, node effects — the Toonz software Studio Ghibli used | 1.8.0 (19 Jun 2026) | Official builds are Windows/macOS; Linux via community AppImage / build from source | Yes, incl. commercial use | NO | New BSD |
| **Synfig Studio** | Vector tweening + bone rigs — set key poses, it in-betweens; cutout character animation without drawing every frame | Stable 1.4.5 (May 2024); dev 1.5.5 (Mar 2026) | apt `synfigstudio` 1.5.1, or AppImage from synfig.org | Yes | NO | GPL-3.0 |
| **Natron** | Node-based compositing (Nuke/After-Effects-class): roto, keying, tracking, OpenFX plugins | Upstream stable 2.5.0 (Nov 2022); active fork Niik-l/Natron 2.6 (26 Nov 2026, +Cycles/3D/particles) | AppImage ~494 MB from GitHub releases; **not in apt** | Yes | NO | GPL-2.0 |
| **Godot** | Real-time 3D/2D engine: PBR, SDFGI, particles, skeletal animation, physics (Jolt), scripted scenes — render film shots in real time | 4.7.2 (Aug 2026); 4.6.2 LTS-line Jan 2026 | ~40–70 MB zip from godotengine.org; no apt package | Yes — MIT, no royalties | NO | MIT |
| **DaVinci Resolve (free)** | Professional NLE + colour grade + Fusion VFX + Fairlight audio in one app; exports to 4K, no watermark | 21 / 21.2 (2026); Studio $295 one-time | Installer from blackmagicdesign.com (~3–4 GB) | Free tier is genuinely full-featured; Studio adds H.264/HEVC decode on Linux, noise reduction, Magic Mask | NO — **and blocked by hardware here**: official Linux minimum is Rocky 8.6, **32 GB RAM, discrete GPU ≥4 GB VRAM**; free Linux build **cannot decode H.264/H.265/AAC** (transcode with FFmpeg first) | Proprietary freeware |
| **Kdenlive** | Multi-track NLE: proxy editing, colour, speech-to-text (Whisper), object mask; decodes everything via FFmpeg | 26.08.3 (7 Nov 2026) | AppImage or Flatpak (needs flatpak installed); apt has old 23.08.5 | Yes | NO | GPL-3.0 |
| **Shotcut** | Simple stable NLE, MLT/FFmpeg-based, native-format editing, 4K/8K, hardware encode | 26.11.15 (15 Nov 2026) | AppImage / Flatpak; apt has old 24.02.29 | Yes | NO | GPL-3.0 |
| **Olive** | NLE + node compositing (Fusion-like), multithreaded | 0.2.0 nightly (Dec 2024 rebuild) — **alpha, project paused**, README calls it "highly unstable" | Nightly AppImage from GitHub; Flathub has ancient 0.1.2 | Yes | NO | GPL-3.0 |
| **Manim CE** | Code-driven math/diagram animation (Python) — precise vector scenes, equations, camera moves | 0.22.1 (27 Oct 2026) | `pip install manim` (+ system Cairo/Pango/LaTeX for full features) | Yes | NO | MIT |
| **Remotion** | Code-driven video in React/TypeScript; templates, bulk rendering, captions; official agent skills | 4.0.547 (Nov 2026) | `npx create-video@latest` (Node present; downloads Chromium on first render) | Source-available licence; free for ≤3-person companies, paid from 4 people; v5 licence changes coming — **read the licence before embedding** | NO | Remotion Licence (not OSI) |
| **Audacity** | Audio recording/editing, cleanup, mixing, effects | ~3.7 (2026) | apt 3.4.2, or AppImage/Flatpak | Yes | NO | GPL-2.0/3.0 |
| **librosa** | Audio analysis: beat tracking, tempo, chroma, onset — "story on beat" | 1.0.1 (in venv) / 0.11.x upstream | pip in venv (already here) | Yes | **YES (venv only)** | ISC |
| **aubio** | Fast onset/pitch/tempo analysis | 0.4.9 | `pip install aubio` (needs build tools) | Yes | NO | GPL-3.0 |
| **LMMS** | Free DAW for composing original music (synths, samples) | 1.2.x | apt / AppImage | Yes | NO | GPL-2.0 |

### Free sound & music sources (no payment, mind the licence per file)
- **Freesound.org** — 500,000+ CC sounds (filter CC0 / CC-BY; avoid CC-BY-NC for commercial work)
- **Pixabay Audio** — music + SFX under Pixabay licence (commercial use OK, no attribution needed)
- **Zapsplat** — 150,000+ SFX, free tier with attribution
- **BBC Sound Effects** — 33,000+ archive sounds, **RemArc licence: personal/educational/research only — NOT commercial, NOT social-media upload**
- **YouTube Audio Library, Mixkit, Free Music Archive, Musopen (classical), Kevin MacLeod / Incompetech (CC-BY)**
- **Generated music (code-only):** NumPy synthesis (sine/additive/FM), `pretty_midi` / `mido` + free SoundFonts (e.g. FluidR3) via `fluidsynth`, or LMMS for composed scores. Fully local, fully owned.
- **Generated SFX:** Bfxr/ChipTone-style synthesis, or NumPy noise shaping — no downloads needed.

---

## 3. Pipeline stage mapping (Disney/Pixar-style, local free equivalents)

Pixar/Disney feature pipeline (per Pixar's *Science Behind Pixar* + Disney process pages): story → art/visual development → modelling → surfacing/shading → rigging → layout → animation → simulation/effects → lighting → rendering → compositing → editorial/sound → grade → delivery. A feature takes 4–7 years and 500–800 people; the *stages* are what we copy, not the headcount.

| Stage | What happens | Free local tool(s) | Living Pen status today |
|---|---|---|---|
| 1. Story / script | Treatment, dialogue, beats | Pen lessons + plain text/Markdown | Pen already generates scripts/prompts |
| 2. Storyboard | Panels, shot list, staging | Krita (storyboard docker), Blender Grease Pencil, or Pen-drawn panels via Pillow/OpenCV | Partially — Pen draws panels as images |
| 3. Animatic / story reel | Timed boards + temp dialogue/SFX/music | FFmpeg (assemble), Kdenlive/Shotcut (cut) | **Doable now** — FFmpeg + image sequences |
| 4. Visual development | Colour script, style frames, character sheets | Krita, Pen image generation | Partially — character sheets exist |
| 5. Modelling / rigging | 3D characters, sets, skeletons | Blender (the only serious free option) | **Blocked — Blender not installed** |
| 6. Layout / previs | Cameras, staging, blocking per shot | Blender, Godot (real-time previs) | Blocked — needs Blender/Godot |
| 7. Animation | Key poses → in-betweens; 12 principles | Blender (3D + Grease Pencil 2D), OpenToonz/Synfig (2D), **Pen code-driven animation (Pillow/OpenCV/FFmpeg)** | **Code-driven animation works now** (procedural, rigged-vector style) |
| 8. Simulation / FX | Cloth, hair, particles, fire, water | Blender (physics, Geometry Nodes), Godot particles | Blocked — needs Blender |
| 9. Lighting | Key/fill/bounce, mood from colour script | Blender EEVEE/Cycles, Godot (SDFGI) | Blocked — needs Blender/Godot |
| 10. Rendering | Frames → image sequences | Blender (headless `blender -b`), Godot headless, Manim, FFmpeg | **FFmpeg/Manim path works now; Blender path blocked** |
| 11. Compositing | Layering, glow, depth, colour, titles | Natron, Blender compositor, OpenCV/FFmpeg filters | **FFmpeg/OpenCV compositing works now** |
| 12. Sound | Score, SFX, dialogue, mix | Audacity, LMMS, librosa (beat sync), FFmpeg mix | **Partially now** (librosa venv + FFmpeg); Audacity/LMMS one install away |
| 13. Edit / grade / export | Cut, colour grade, subtitles, final MP4 | Kdenlive/Shotcut (edit+grade), FFmpeg (export, subtitles, x264/x265) | **FFmpeg export works now**; NLE one install away |

---

## 4. Install routes (verified against this machine)

**One apt/pip command away (small, fast):**
```bash
sudo apt install audacity synfigstudio shotcut   # ~100–300 MB total; versions older than upstream
pip install manim          # + apt: libcairo2-dev libpango1.0-dev (LaTeX optional)
pip install aubio          # needs build tools; or apt python3-aubio if present
pip install librosa        # into a venv (system python is externally managed)
```

**One big download away (no apt package; needs a decision, not yet done):**
```bash
# Blender 4.5 LTS — official tarball, ~300 MB, extract and run; best value per MB
# Krita 5.3.5 AppImage — 364 MB
# Godot 4.7.2 — ~40–70 MB zip (smallest heavyweight tool available)
# Kdenlive 26.08.3 AppImage — ~100–150 MB (or: sudo apt install flatpak, then flathub)
# Natron 2.6 AppImage — ~494 MB
# Shotcut 26.11 AppImage — ~113–206 MB
# DaVinci Resolve 21 — ~3–4 GB installer, Rocky-targeted, 32 GB RAM + GPU required → NOT viable on this VM
```

**Hardware reality check:** this VM has no GPU, 4 CPUs, 7.7 GiB RAM. Blender Cycles will render on CPU only (slow: minutes per frame at 1080p for a lit scene); EEVEE will fall back to software GL (slow, may be unusable for preview). Godot real-time rendering also needs a GPU for its Vulkan path (falls back to Compatibility/OpenGL — usable for simple scenes). **Short clips (5–30 s, 720p/1080p, simple scenes) are realistic here; feature-length Cycles rendering is not.**

---

## 5. Honest quality ceiling

### What code-only / procedural animation can do NOW (no new installs)
- **Motion-graphics / lyric videos / explainers at a professional level:** the Pen already does this — timed text, easing, parallax, Ken Burns, particle fields, beat-synced cuts (librosa), colour-graded FFmpeg output. This is the strongest current capability and matches commercial lyric/motion work.
- **2D cutout / rigged-vector animation:** layered PNG characters, bone-style transforms (rotate/scale/translate per limb), squash & stretch, walk cycles from key poses, lip-sync approximated from audio amplitude/onsets. Quality ceiling: good explainer / children's-short / music-video level — **not** Disney hand-drawn fluidity, because true fluidity needs either many hand-drawn in-betweens or a 3D rig.
- **Procedural 3D-ish looks:** isometric rooms, rotating objects, particle systems, light rays, depth-of-field fakes — all via Pillow/OpenCV/NumPy. Convincing for stylised, flat-design, and "paper theatre" aesthetics; not photoreal.
- **Manim-style diagram/math films:** publication quality, essentially for free.

### What still needs a heavy install (Blender) or a human artist
- **Character acting** — expressive faces, weight, overlapping action, the 12 principles applied to a body. A rigged Blender character + a human animator (or a very good procedural rig + many key poses) is the only free route. Code alone cannot invent a performance.
- **Cinematic lighting / global illumination / volumetrics** — Cycles/EEVEE territory. FFmpeg glow + gradients can fake a grade, not light transport.
- **Cloth, hair, fluid, destruction** — Blender physics; no pure-Python equivalent at film quality.
- **Hand-drawn 2D fluidity** — OpenToonz/Krita + an artist's hand. Synfig tweening helps but looks "vector-rigged" unless drawn well.
- **Sound design at film level** — tools exist free (Audacity/LMMS/Freesound), but taste, mixing, and original score still need a human ear; NumPy synthesis gives pads/drones/percussion, not an orchestra.

### Realistic verdict
- **Short films (30 s–3 min) in a stylised 2D/vector/motion-graphics idiom: achievable at a genuinely high standard, locally, free, on this machine — today with FFmpeg+OpenCV+librosa, much better with Blender+Krita+Kdenlive installed.**
- **"Disney/Hollywood level" in the literal sense (feature-quality 3D character animation, photoreal lighting): not achievable by code alone on a 4-CPU, no-GPU VM.** The free tools *can* reach that bar — Blender has produced festival-grade shorts (e.g. Blender Studio open movies) — but it needs (a) Blender installed, (b) human artistry/direction, and (c) render time or a bigger machine. The honest target is: **Blender-Studio-open-movie quality on short form**, which is a real, free, local, proven bar — not a Pixar feature.
- The single highest-leverage next step is installing **Blender 4.5 LTS** (headless Python API = the Pen can drive it with code: build scenes, keyframe, render via `blender -b`), because it collapses stages 5–11 into one scriptable tool.

---

## 6. Licence rules (for the engine — do not violate)
- **Use-as-apps, never embed code:** Blender (GPL-3.0), Krita (GPL-3.0), Natron (GPL-2.0), Synfig (GPL-3.0), Kdenlive/Shotcut/Olive (GPL-3.0), Audacity (GPL), LMMS (GPL-2.0). The Pen may *call* them (CLI, files, Python API) but must not copy their source into the engine.
- **Permissive, safe to build on:** Godot (MIT), Manim (MIT), OpenCV (Apache-2.0), librosa (ISC), OpenToonz (New BSD), FFmpeg (GPL/LGPL — linking rules apply; shelling out to the binary is fine).
- **Caution:** Remotion licence is source-available, not OSI open source — free for ≤3-person companies, paid above that; check before any commercial use. DaVinci Resolve is proprietary freeware (free tier, not open source). BBC SFX are non-commercial only.

---

## 7. Top 3 recommendations
1. **Install Blender 4.5 LTS (official tarball) + drive it headless with Python.** It is the only free tool that covers modelling → animation → lighting → rendering → compositing in one scriptable package, and the Pen's code-driven approach maps directly onto `bpy`. Accept CPU-only rendering: short clips, 720p first, EEVEE-style or low-sample Cycles.
2. **Install Godot 4.7.2 (tiny, ~70 MB) for real-time previs and stylised 3D shots.** Fast iteration, PBR + SDFGI, scriptable scenes; a good second renderer where Blender is too slow, and the best "film look per CPU-minute" on a GPU-less machine.
3. **Install Kdenlive (AppImage) + Audacity (apt) to close the post pipeline.** FFmpeg already handles export, but a real NLE + audio editor is what turns rendered shots into a finished, graded, mixed film. (Skip DaVinci Resolve on this VM — hardware floor not met; skip Olive — alpha/paused.)

**Immediate next step (needs owner approval — installs were NOT done in this task):** `Blender 4.5 LTS tarball + Godot 4.7.2 zip + Kdenlive AppImage + sudo apt install audacity` — roughly 1 GB of downloads, then a headless Blender smoke test (`blender -b --python-expr "import bpy; print(bpy.app.version)"`) and a 24-frame test render to measure CPU render time on this VM.

## Sources
- System checks run live on this machine 2026-12-04 (see §1).
- Web: blender.org 4.5 LTS release notes; thetoolshelf/indietoolchest (OpenToonz 1.8.0, Synfig 1.5.5, Krita 5.3.4.1); Niik-l/Natron 2.6 release (26 Nov 2026) + Wikipedia (Natron 2.5.0); Godot 4.7.2 / Wikipedia; Krita 5.3.5 (18 Nov 2026); DaVinci Resolve 21 vs Kdenlive 26.08.3 comparisons (davinciresolveclub, sparki.io, iamtuber); Shotcut 26.11.15 / Kdenlive 26.08.3 / Olive 0.2.0-nightly (onlinevideoplayer, techhacks, fosslinux); Manim CE 0.22.1 / Remotion 4.0.547 (repotruss, beginnersinai); Freesound/BBC/Zapsplat/Pixabay (linraw, theeverythingfind); Pixar/Disney pipeline (vinc.ai, AUC Pixar process page).
