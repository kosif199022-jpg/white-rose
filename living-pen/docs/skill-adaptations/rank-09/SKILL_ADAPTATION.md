# SKILL_ADAPTATION — rank 09: audio-reactive-captions-studio

- **Source:** `kosif199022-jpg/100-superskills`, `skills/audio-reactive-captions-studio/SKILL.md` (branch `main`, superskill 106, version 1.2.0)
- **Fetched:** 2026-12-02, 2 GitHub calls, no 429. Verbatim copy: `SOURCE_SKILL.md` (SHA `1bffb65604125e8bc328f9f17b944e0e1b0eed89`, 8107 bytes).
- **Verdict: highly relevant — one of the closest fits for Living Pen's lyric-video work.**

## What the skill contributes

1. **Deterministic per-frame audio data as the motion driver.** `scripts/extract_audio_data.py` (ffmpeg → PCM) computes, for every video frame, RMS + 16 normalised frequency bands + approximate BPM + beat positions, into a precomputed `audio-data.json`. Living Pen should adopt this exact discipline: no live audio analysis inside the render page; the timeline is built from data computed before filming/rendering.
2. **A disciplined audio→motion mapping.** Bass → large movements (scale, glow, displacement); treble → fine detail (shimmer, edges); RMS → background brightness. Only 2–3 properties react to audio, smoothing 0.25 (0.1–0.2 sharp, 0.3–0.5 flowing), with a floor above zero so quiet passages stay alive. In Living Pen terms: bass drives stroke weight / brush scale and ink glow, treble drives edge shimmer, RMS drives paper/background luminance — never more than three at once.
3. **Word-by-word Arabic captions (TikTok style).** `scripts/captions_pages.py` turns Whisper word timestamps into caption pages changing every ~1200 ms, plus SRT, VTT and ASS karaoke output, preserving spaces before words. Display rules: highlight the spoken word in a single colour, 42 characters per line, two lines, inside the safe area, correct Arabic font, highlighted word in sync with the voice within ±1 frame (checked on 5 samples), captions never covering a face or important text, and — critical for Arabic — never breaking connected letters.
4. **Typewriter with a single pulsing cursor.** 3–5 chars/s dramatic, 8–12 natural, 15–20 energetic; one visible cursor that pulses at rest and holds steady while typing; reverse erase done manually, not via a plugin. This maps directly onto Living Pen's "pen writes the lyric" moments.
5. **Beat-synced cutting.** Beat positions from the extraction feed `edl.json` (pro-video-editor-ffmpeg) or scene times in claude-animation-studio. For Living Pen: scene/verse changes and stroke flourishes land on beats, not arbitrarily.
6. **Audio visualiser on two Canvas layers** (bars, wave, circle). Adapt as ink: a brush-drawn waveform / ink bars rendered by the Living Pen stroke engine, not a generic Canvas overlay.

## How it adapts to Living Pen (live Arabic-first drawing/animation engine)

- **Audio data becomes a Living Pen input channel:** an `audio-data.json` (RMS + 16 bands + BPM + beats, per frame at the video fps) sits alongside the stroke/motion plan, loaded synchronously/embedded — never fetched asynchronously after the timeline is built.
- **Typography stays the hero.** The user's standing rule for lyric videos is typography first, no motion-graphics overlays. So audio reactivity must be applied *to the lettering itself* (weight, glow, scale, ink flow) and to the pen strokes, not as bouncing bars or effects layered on top. The visualiser idea is kept only as an optional, restrained ink-waveform mode.
- **Arabic correctness is a gate, not a detail:** connected letters are never split, the highlighted word matches the sung word within one frame, and caption pages use proper Arabic (Naskh) typography in the safe area.
- **Quality gates to carry over verbatim:** deterministic precomputed data; ≤3 audio-reactive properties; captions clear of faces/important text; word sync ±1 frame; no broken Arabic letter joins.

## What does NOT transfer

- Nothing to drop outright. The TikTok-caption styling and Canvas visualiser need Living Pen restyling (ink/pen idiom, gold Naskh typography), but the underlying pipeline — extract → JSON → 2–3 mapped properties → captioned pages → beat cuts → render — transfers whole.
