# SKILL_ADAPTATION.md — rank 08: audio-mastering-analysis

- **Source skill:** `audio-mastering-analysis` (superskill 83, v1.2.0) — Audio Analysis & Mastering / تحليل الصوت والماسترينغ.
- **Source file:** `SOURCE_SKILL.md` (verbatim fetch from `kosif199022-jpg/100-superskills`, branch `main`, `skills/audio-mastering-analysis/SKILL.md`).
- **Status:** Fetched successfully — NOT blocked.

## What the skill contributes to Living Pen

This skill has a **direct, practical contribution**. Living Pen (القلم الحي) is a live Arabic-first drawing/animation engine that produces videos and reels — and those videos carry audio: song clips (e.g. Instagram-reel audio), voiceover/narration, and lyric videos. Bad audio (clipping, uneven loudness, hum/noise) ruins an otherwise good drawing/animation, so audio mastering belongs in the Living Pen production pipeline as a post-animation audio pass.

## Adaptations for Living Pen

1. **Measure-first audio pass for every video with sound.** Before final delivery, measure integrated LUFS, true peak, dynamic range, spectrum and clipping/noise — by code (ffmpeg/Python), never by ear or estimate. This is the skill's core rule and Living Pen should adopt it as a quality gate.
2. **Platform targets.** Normalise to −14 LUFS for video/streaming (YouTube, Instagram reels) and −16 LUFS for podcast-style narration, with a −1 dBTP true-peak ceiling — the skill's stated targets.
3. **Mastering chain, in order.** Clean (noise/hum removal) → corrective EQ → compression → limiting, executed with ffmpeg `loudnorm` in two passes (or Python), then re-measure. This fits Living Pen's existing ffmpeg-based video assembly: the audio pass runs on the final soundtrack before muxing with the rendered frames.
4. **Beat/tempo awareness for animation sync.** The skill measures BPM and spectrum. In Living Pen, BPM can drive stroke timing / scene pacing so drawing motion lands on the music's beat, and spectrum analysis can inform which moments deserve emphasis — a bridge between the audio skill and the animation engine.
5. **Before/after report.** Deliver `analysis.json`, the mastered audio (`master.wav/mp3`) and a `report.md` with before/after numbers and an honest note of what cannot be fixed — matching the skill's outputs and its "measured, not estimated" gate. No delivery passes while clipping remains after processing.

## What does NOT transfer

- Nothing in the skill concerns drawing, strokes, typography or animation itself; it is purely an audio pipeline. It does not change how Living Pen draws — it only governs the sound that accompanies the drawing.
- The Atlas source table in the skill (`references/sources.md`) is read-only reference material; no code from it is run without reading it first.

## Verdict

**Adopt as a Living Pen audio quality gate / post-production step** — measure → clean → EQ → compress → limit (loudnorm two-pass) → re-measure → report — applied to every Living Pen video with audio, with BPM used to inform animation timing.
