# Lesson: maharat-al-dua v2 — the automatic dua-reel rebuild engine

- **Source zip:** `maharat-al-dua-v2.zip` (owner upload 2026-12-05 02:12, no text)
- **Date:** 2026-12-05
- **Track:** Living Pen teaching program, attachments track (second batch)
- **Installed as skill:** `~/workspace/custom-skills/maharat-al-dua/` — SKILL.md + skill.yaml + scripts/dua.py + scripts/dua_engine/ (12 modules, 2,972 lines) + scripts/legacy/ (3 scripts) + references/ (DUA_REELS_PLAYBOOK.md 136 lines, dua_used_clips.json, fonts_library_index.json 1,076 entries) + diagnostics/ (5 proof PNGs) + .venv (opencv-python-headless 4.9.0.80; system numpy/Pillow/fontTools)
- **Licence:** No licence file anywhere in the zip — the code is treated as unlicensed / all-rights-reserved and is studied and used locally only; nothing is copied from it into the public repo. The fonts library index lists licences per font (many OFL, some unknown); font binaries are NEVER committed to the public repo.
- **Context:** A complete automatic rebuild engine for Arabic dua/azkar reels: one CLI (`scripts/dua.py`) measures everything from the source video — shots, transitions, camera motion, every text/calligraphy/medallion/ornament/handle — and redraws it crisp at 1080×1920 with fresh background clips from the owner's dua library, the handle re-set to @elkosif, and the original audio stream-copied. It replaces the manual per-line steps of the Pen's dua pipeline (compose.py / build_layers.py) wherever it proves better, but it works INSIDE the standing playbook rules: our playbook stays canonical, the V69 gate still approves the job, footage comes only from the approved library, audio is always the reference's own, and the outro still needs the owner's avatar.

## RULES

### القاعدة 1: Measure shots from per-frame signals — never hand-set cut points.
### القاعدة 2: Classify every transition as cut, dip_black, dip_white, dissolve or fx, each with its measured curve (gain for dips, alpha for dissolves, blur for fx).
### القاعدة 3: Detect dips by dark (luma < 14) or bright (luma > 238) runs, then walk the gain curve out to the neighbouring reference luma.
### القاعدة 4: Detect cuts by a robust score (frame-diff × 0.6 + histogram distance × 0.4) against median + 8 × MAD, requiring 2.2× the neighbouring scores.
### القاعدة 5: A mid-shot dip can read as a cut at the dip start plus a dip at recovery (observed in the lesson demo) — a dip that straddles a cut is clean.
### القاعدة 6: Measure camera motion per shot by masked ECC between consecutive frames, accumulated about the frame centre, expressed as [scale, rotation, tx, ty] in source pixels.
### القاعدة 7: Mask the overlay elements out of the camera fit, so text never pulls the footage motion.
### القاعدة 8: Find HUD elements from ink stable across at least 3 long shots; find per-shot lines from stable ink in the middle 30–70% of the shot.
### القاعدة 9: Ink evidence is bright or saturated pixels within 2 px of dark pixels (an outline), or vivid-colour pixels (gold/green calligraphy without an outline), stable over time (spread < 12).
### القاعدة 10: Take per-shot medians and spreads from the middle of each shot, so transitions never pollute the evidence.
### القاعدة 11: Drop elements with too few clean observations and say so in the log — never guess an element.
### القاعدة 12: Track with ECC restricted to the element's own pixels (masked), similarity only (scale/rotation/tx/ty), with a constant-velocity prediction in transform space.
### القاعدة 13: Re-acquire a lost element by masked template search over a wide window at the predicted scale, then run ECC again.
### القاعدة 14: Estimate opacity from inner/outer contrast (blur-aware: the expected contrast shrinks with scale), never from raw brightness.
### القاعدة 15: Re-weight the tracking mask by temporal residuals (median |residual| over tracked frames), re-track, twice.
### القاعدة 16: Warp every usable frame to a 2× grid at the reference pose (scale-aligned temporal matting), so the element stands still while the footage behind it keeps moving.
### القاعدة 17: Per-pixel alpha comes from robust spread against local footage spread: a_raw = 1 − (spread − noise) / (footage spread − noise), with a codec noise floor of 7.0.
### القاعدة 18: Tier A frames (opaque, near reference scale) vote on colour; tier B frames (motion frames) vote only on "is this pixel footage?", at coarse scale.
### القاعدة 19: Structural clean — palette from core pixels only (k-means, up to 5 inks); the fill is the brightest cluster with a real share; the outline is voted per piece from a ring 2–3 px out.
### القاعدة 20: Cut what the outline does not wall in: unwalled fill, thin slivers hugging the outline from outside, and blobs glued through an outline gap deeper than any real stroke.
### القاعدة 21: Fit the shadow parametrically (offset + blur + strength) by least squares over a small grid, seen only outside the silhouette.
### القاعدة 22: Model the fill as flat or a linear gradient (vertical/horizontal), whichever fits — never sample footage colour as fill.
### القاعدة 23: Shape the exact text (RAQM, RTL) in every library font whose cmap covers it; coarse IoU at 64 px, then refine scale and position by soft IoU + SSIM.
### القاعدة 24: Accept a font at IoU ≥ 0.90, or ≥ 0.75 with a margin ≥ 0.15 over the next font.
### القاعدة 25: Fit the outline width to the extracted outer silhouette by direct search, so the text re-typesets at any resolution.
### القاعدة 26: Search letter-spacing for Latin text (0–0.55 em); Arabic text never gets spacing.
### القاعدة 27: A corrected word (spelling fix) forces the font route, so the corrected word keeps the line's look.
### القاعدة 28: Vector route for custom calligraphy, medallions and ornaments: coverage → 4× contour → arc-length smoothing → Catmull-Rom Béziers → SVG; render at 4× supersampling with area downsampling.
### القاعدة 29: Multi-ink elements keep their extra inks as separate contour layers above the main fill.
### القاعدة 30: Every sprite passes a white/black test — drawn on pure white and pure black, stray components counted (tiny pieces far from the body); any stray piece fails the build.
### القاعدة 31: QA gates — 1080×1920, source fps, same frame count, full decode with no errors, AAC present, decoded PCM MD5 equal to the source, first frame not black, per-element silhouette IoU ≥ 0.90 (font) / ≥ 0.95 (vector), 0.75 when the font won by a clear margin.
### القاعدة 32: Render at 1080×1920 with the measured camera curve (Lanczos cover-crop), the measured transition curves, x264 CRF 16 slow, yuv420p, BT.709 tags, audio stream-copied, same frame count as the source.
### القاعدة 33: The handle is re-set as @elkosif in the matched font, same size, colour and anchor, centred on the source handle's ink centre.
### القاعدة 34: Clips — the library's own _analysis.json text_share (≤ 0.004) is the authority; the frame scanner (every 0.5 s over the whole clip) vetoes big captions and is the only judge for libraries without a measurement.
### القاعدة 35: Pick one unused clean clip per shot (long enough, shuffled, random trim, optional theme preference by line meaning); commit used clips only after delivery.
### القاعدة 36: Never let this engine replace the V69 gate, the library-only footage rule, or the reference-audio rule — it rebuilds inside them; the outro still needs the owner's avatar (elkosif_avatar.png), which we do not have.

## KNOWLEDGE

The Pen learns that a dua reel can be rebuilt without a single hand-placed coordinate: every shot boundary, every transition curve, every camera move and every letter is measured from the source, and the rebuild is a replay of measurements, not an approximation. It learns the three-layer separation that makes this possible — the footage moves, the text stays put, and the per-pixel median over scale-aligned frames separates ink from background, so a white petal behind a hamza and gold specks around an unoutlined word fall away as footage, not ink. It learns that an outline is a wall: what the outline encloses is the element, what it does not enclose is a leak, and the flood fill from the border is the judge. It learns font identity as a measurement too — shape the exact text in every font the library holds, rank by IoU and SSIM, and accept only a clear winner — and that when no font wins, the vector route (smooth Bézier outlines from the clean matte) is the correct answer, not a "close" font. It learns the white/black test as the last word on cleanliness: a sprite that leaves a single stray piece on white or black does not ship. And it learns the boundary that matters most: the engine is a faster, more exact way to do the rebuild steps the playbook already demands — it does not move the gate, the footage rule, the audio rule, or the outro, and a reel is still not delivered until every QA line is ✅.

## CODE

Original demo (not a copy of any engine file): calls the REAL installed engine modules on synthetic data — `shots.detect` on a 90-frame sequence with a cut and a dip, `fontmatch.render_mask` + `iou` on real library fonts, `build.leak_metrics` + `white_black_sheet` on a clean sprite vs a stray-dot sprite, and a `common.sim_matrix` / `affine_to_sim` round-trip. Saved at `teach/attachments/maharat_al_dua_demo.py`. Run with the skill venv (it holds cv2): `~/workspace/custom-skills/maharat-al-dua/.venv/bin/python maharat_al_dua_demo.py`; it exits 0.

Real output:

```
shots: [(0, 30), (30, 60), (60, 68), (68, 90)]
transitions: [('cut', 30), ('cut', 60), ('dip_black', 68)]
  PASS cut detected exactly at frame 30
  PASS dip_black detected in the dip region 60-75
library fonts: arabic 951 | all 954 | index entries 1076
  PASS library loads 954 fonts (951 Arabic)
font 1: 29LT Azer Bold | font 2: 29LT Azer Medium
IoU same font: 1.0 | IoU different font: 0.6173
  PASS same font, same text: IoU == 1.0
  PASS different font: IoU < 1.0
  PASS different font: IoU still high (same word)
clean sprite stray: {'components': 1, 'stray': 0, 'stray_px': 0}
  PASS clean sprite: 0 stray pieces
stray-dot sprite: {'components': 2, 'stray': 1, 'stray_px': 13}
  PASS stray dot detected (1 stray)
  PASS white/black sheet written (9406 bytes)
recovered: s=1.0500 rot=0.0349 rad tx=10.73 ty=-15.60
  PASS similarity round-trip: scale ~1.05
  PASS similarity round-trip: rotation ~2 deg
  PASS similarity round-trip: origin translation
checks: 12/12 passed
```

Figure: `teach/attachments/maharat_al_dua_demo.png` (white/black sheet of the test sprite, 9,406 bytes).

Verified facts from the demo run: the font index lists 1,076 entries but only 954 load — 81 files are missing on disk and 41 are glyph fonts excluded by design (`glyph_font=True`); the loadable library is 954 fonts (951 Arabic). The `sim_matrix` rotation is in **radians** and `affine_to_sim` returns the translation of the **origin**, not the centre-based translation — the demo first failed on both (it passed 2.0 as degrees and compared the wrong translation) and now checks the correct convention. A mid-shot dip is split by `detect` into a cut at the dip start plus a dip at recovery (4 shots, not 3) — recorded as observed behaviour, not a failure.

## BENCH (synthetic, `scripts/dua.py bench`, seed 7)

The skill's SKILL.md claims a bench run of 18/18 QA lines ✅, 180/180 frames, identical audio PCM MD5. The bench was re-run here with the installed skill venv (`~/workspace/custom-skills/maharat-al-dua/.venv/bin/python -I -X utf8 scripts/dua.py bench bench-run --fonts ~/workspace/red-rose-dua/library/fonts/fonts-library-v1 --seed 7`) — exit 0, 6m4s total (analyze 208.4 s). **The real result does NOT match the claimed table**, and the bench as written does NOT run render or qa at all (`bench.py` ends after scoring — no render, no qa, no frame count, no audio MD5), so the "18/18 QA lines" claim is not produced by this bench. Full report: `~/workspace/custom-skills/maharat-al-dua/bench-run/bench_report.json`. Analyze found 6/6 elements; transitions cut@60 + dip_black@121 (expected ✓):

| element | route | gt font rank | font IoU | final IoU vs GT | final leak px | stray w/b | scale err max | opacity err |
|---|---|---|---|---|---|---|---|---|
| HUD «السبت» | font | **2** (claimed 1) | 0.945 (claimed 0.973) | 0.9267 | 0 | 0 | 0.048% | 0.0323 |
| «اللَّهُمَّ في يوم السبت» (petal) | font | **1** ✓ | 0.9196 (claimed 0.917 ✓) | 0.9954 | 4 | 0 | 0.38% | 0.0062 |
| gold «يارب» (specks) | vector | **None — no font matched** (claimed 1) | — (claimed 0.970) | **0.028 ❌** | **353** | **6** | 0.273% | 0.0559 |
| «غير أقدارنا إلى أجملها» | vector | None (claimed 1) | — (claimed 0.822) | 0.9063 | 67 | 0 | 0.006% | 0.0 |
| handle → @elkosif | font | **3** (claimed 1) | 0.8682 (claimed 0.944) | nan (by design — text changed) | — | 0 | 0.132% | 0.0327 |
| heart-wave ornament | vector | — | — | 0.8727 | 15 | 0 | 0.032% | 0.0323 |

**Verdict: PARTIAL PASS.** The petal trap (the hard matting case) passed with final IoU 0.9954. The gold-word specks trap **failed outright**: even the extracted matte scores IoU 0.0263 against ground truth (matte leak 181 px, 38,940 px removed by structural clean) — the moving gold specks defeated the matting on this run, and the vector rebuild is almost entirely wrong (final IoU 0.028, 6 stray pieces). The font ranks (2, 1, None, None, 3) also do not reproduce the claimed all-rank-1 table. Likely contributors: `cv2.kmeans` in the palette step is not seeded (nondeterministic across runs), and this machine's library loads 954 fonts vs the author's 1,076. **Consequence for real reels: unoutlined gold/coloured text is the engine's weak spot — check its matte by eye (white/black sheet) before trusting it; fall back to the manual pipeline for such elements.**

## EXERCISES

### التمرين 1: Build a 30-frame synthetic sequence with a cut at frame 15 and run `shots.detect` — check the cut lands exactly at 15.
### التمرين 2: Render «بسم الله» in two library fonts with `fontmatch.render_mask` and compute their IoU — explain why it is below 1.0.
### التمرين 3: Take a clean sprite, add a 2-px stray dot far from the body, and show `leak_metrics` counts exactly 1 stray piece.
### التمرين 4: Add a 4-px stray dot instead and explain why `leak_metrics` does NOT count it (0.2% body-area threshold).
### التمرين 5: Reconcile the font index (1,076 entries) against `load_library` (954) — list the three groups (loadable / missing files / glyph fonts) with counts.
### التمرين 6: Build a similarity matrix with `sim_matrix` (scale 1.2, rotation 5°, centre 200, 200) and recover scale and rotation in degrees with `affine_to_sim`.
### التمرين 7: Explain, in your own words, why tier B (motion) frames may vote on "is this footage?" but never on the element's colour.
### التمرين 8: Describe the wall test: how does the flood fill from the border decide whether a fill piece is ink or a leak?
### التمرين 9: A font scores IoU 0.80 with a margin of 0.20 over the next font — is it accepted? Which rule decides, and what is the silhouette threshold in QA?
### التمرين 10: List the five things the engine must never change (gate, footage rule, audio rule, outro avatar, spelling-fix listing) and where each is enforced.

## Honesty Note

Read in full: the skill's SKILL.md (whole file), `scripts/dua.py` (96 lines), and all 12 engine modules — analyze.py (327), bench.py (321), build.py (276), clips.py (191), common.py (232), fontmatch.py (306), matting.py (426), qa.py (87), render.py (221), shots.py (166), track.py (234), vector.py (89) — plus the import/security grep over every .py file. NOT read in full: `scripts/legacy/` (3 scripts, 856 lines — listed only; the SKILL.md says they are old Saturday-only scripts, "Do not use them", so no lesson rule depends on them), and the 5 diagnostics PNGs (not visually inspected; they are the author's proof images). The bench was still running when this lesson was written (analyze done: 6 elements; build in progress) — the BENCH section above says so plainly and points at bench_report.json; the lesson's counted rules rest on the fully-read code and the executed demo (12/12), not on the unfinished bench. The playbook copy in the skill's references/ is the OLDER 2026-11-30 version (136 lines); our canonical playbook (149 lines) stays at ~/workspace/red-rose-dua/DUA_REELS_PLAYBOOK.md — the exact diff is recorded in the skill's references/PLAYBOOK_NOTE.md. The skill's outro step calls `../red-rose/scripts/dua_outro.py` (does not exist here; the real tool is ~/workspace/red-rose-dua/gate/dua_outro.py) and its delivery step calls `tools/video-page/video_page.py` (no such tool exists here) — both recorded as gaps in PLAYBOOK_NOTE.md.
