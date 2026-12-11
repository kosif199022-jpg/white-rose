# QA Report — Living Pen build (القلم الحي)

- **Date:** 2026-12-02
- **Repo:** kosif199022-jpg/living-pen (local build only; no GitHub calls made)
- **Working dir:** `~/workspace/living-pen-build/engine`
- **Environment:** `PYTHONDONTWRITEBYTECODE=1` for all runs
- **Scope:** tests/QA specialist. No code was fixed, nothing was pushed to GitHub, nothing was written outside this staging dir (`stage/specialists/tests-qa/`).

## Summary

| Suite | Ran | Passed | Failed | Errors | Result |
|---|---|---|---|---|---|
| `test_living_pen_scene` | 3 | 3 | 0 | 0 | PASS |
| `test_living_pen_v74` | 17 | 16 | 0 | 1 | FAIL (1 error) |
| `rose.py capabilities` | 78 capabilities listed | 73 ready | — | 5 not ready | — |
| Smoke tests (`stage/*/docs/smoke_*.py`) | 73 across 27 files | 70 | 3 | 0 | 3 files FAIL |
| **Total unit tests** | **20** | **19** | **0** | **1** | — |

## 1. `python3 -m unittest test_living_pen_scene -v`

**3/3 pass, 0 failures, 0 errors. OK.**

- `test_duplicate_stroke_identity` — ok
- `test_random_access_pose` — ok
- `test_reference_and_rig_composite` — ok

Ran 3 tests in 2.303s.

## 2. `python3 -m unittest test_living_pen_v74 -v`

**16/17 pass, 1 error. FAILED (errors=1).**

Passing (16):
- `test_circle_length`, `test_cli_utf8_approval_no_overwrite`, `test_deterministic_png`,
  `test_horizontal_width`, `test_invalid_angle`, `test_invalid_points`, `test_invalid_pressure`,
  `test_invalid_spec`, `test_minimum_jerk`, `test_parallel_and_zero_pressure_render_blank`,
  `test_parallel_perpendicular`, `test_pressure_scales_width`, `test_profiles`,
  `test_registration`, `test_render_width_and_antialias`, `test_straight_arc_and_spacing`

Error (1):
- `test_sample` — **ERROR**, `FileNotFoundError: [Errno 2] No such file or directory:
  '/home/hatch/workspace/living-pen-build/engine/living_pen/sample_salam.png'`
  (raised in `test_living_pen_v74.py` line 135, `Image.open(ROOT/"living_pen"/"sample_salam.png")`).

### Note on `test_sample` vs. the adoption report

The adoption report (`~/workspace/custom-skills/red-rose/ADOPTION_REPORT.md`, line 65)
records `test_sample` as a golden-file comparison failure: 16 of 17 pass, with `test_sample`
failing on rasterization drift. **In this build run the failure mode is different and worse:
the golden PNG is absent from the build tree, so the test errors before any comparison runs.**
`sample_salam.json` exists in `engine/living_pen/`, but `sample_salam.png` does not;
the PNG exists only in the adopted skill source at
`~/workspace/custom-skills/red-rose/code/red-rose/living_pen/sample_salam.png`.
No fix was applied (out of scope for QA); the build team should decide whether to copy the
golden fixture into the build tree or regenerate it — regenerating would change a committed
fixture (see known-drift note below).

## 3. `python3 rose.py capabilities`

**78 capabilities listed: 73 ready (`"ready": true`), 5 not ready (`"ready": false`).**

Not-ready capabilities (all `"status": "adapter_implemented"`, `"verification": "runtime_check_required"`):
- `pen.video_repaint` (dependency: `pen_repaint`)
- `fusion.frame` (dependency: `pillow_cairosvg`)
- `fusion.render` (dependency: `pillow_cairosvg`)
- `video.preview` (dependency: `cairosvg`)
- `video.produce` (dependency: `cairosvg`)

All 78 entries report `"status": "adapter_implemented"`.

## 4. Smoke tests — `stage/*/docs/smoke_*.py`

**27 files found, 73 tests ran, 70 passed, 3 failed, 0 errors, 0 skipped.**

| # | Smoke file | Ran | Passed | Failed | Result |
|---|---|---|---|---|---|
| 1 | `stage/100-superskills/docs/smoke_100_superskills.py` | 3 | 3 | 0 | PASS |
| 2 | `stage/CLOUDFLARE_API_TOKEN/docs/smoke_cloudflare_api_token.py` | 1 | 0 | 1 | **FAIL** |
| 3 | `stage/ai-style-atlas-prompts/docs/smoke_ai_style_atlas_prompts.py` | 3 | 3 | 0 | PASS |
| 4 | `stage/app/docs/smoke_app.py` | 3 | 3 | 0 | PASS |
| 5 | `stage/black-dragon-skill/docs/smoke_black_dragon_skill.py` | 3 | 3 | 0 | PASS |
| 6 | `stage/dash/docs/smoke_dash.py` | 2 | 2 | 0 | PASS |
| 7 | `stage/fastify-motion-bro/docs/smoke_fastify_motion_bro.py` | 3 | 3 | 0 | PASS |
| 8 | `stage/golden-dragon-alloy-private/docs/smoke_golden_dragon_alloy_private.py` | 3 | 3 | 0 | PASS |
| 9 | `stage/kosif-atlas-private/docs/smoke_kosif_atlas_private.py` | 2 | 1 | 1 | **FAIL** |
| 10 | `stage/kosif-atlas/docs/smoke_kosif_atlas.py` | 3 | 3 | 0 | PASS |
| 11 | `stage/kosif-audit-pro/docs/smoke_kosif_audit_pro.py` | 1 | 1 | 0 | PASS |
| 12 | `stage/kosif-audit-studio/docs/smoke_kosif_audit_studio.py` | 3 | 3 | 0 | PASS |
| 13 | `stage/kosif-omni/docs/smoke_kosif_omni.py` | 3 | 3 | 0 | PASS |
| 14 | `stage/kosif-one/docs/smoke_kosif_one.py` | 3 | 3 | 0 | PASS |
| 15 | `stage/kosif-render-lab/docs/smoke_kosif_render_lab.py` | 3 | 3 | 0 | PASS |
| 16 | `stage/kosif-studio/docs/smoke_kosif_studio.py` | 3 | 3 | 0 | PASS |
| 17 | `stage/kosif-tool/docs/smoke_kosif_tool.py` | 3 | 3 | 0 | PASS |
| 18 | `stage/kosif-wow/docs/smoke_kosif_wow.py` | 3 | 3 | 0 | PASS |
| 19 | `stage/mafateeh-al-tharwa/docs/smoke_mafateeh_al_tharwa.py` | 3 | 3 | 0 | PASS |
| 20 | `stage/mafateeh-al-tharwa2/docs/smoke_mafateeh_al_tharwa2.py` | 2 | 2 | 0 | PASS |
| 21 | `stage/moon/docs/smoke_moon.py` | 3 | 2 | 1 | **FAIL** |
| 22 | `stage/new/docs/smoke_new.py` | 3 | 3 | 0 | PASS |
| 23 | `stage/red-rose-outputs/docs/smoke_red_rose_outputs.py` | 3 | 3 | 0 | PASS |
| 24 | `stage/see/docs/smoke_see.py` | 3 | 3 | 0 | PASS |
| 25 | `stage/smart-trial-balance-review/docs/smoke_smart_trial_balance_review.py` | 2 | 2 | 0 | PASS |
| 26 | `stage/think/docs/smoke_think.py` | 3 | 3 | 0 | PASS |
| 27 | `stage/whatsapp-personal-bridge/docs/smoke_whatsapp_personal_bridge.py` | 3 | 3 | 0 | PASS |

### Failing smoke tests (detail)

All three failures involve a `review/REVIEW.md` file inside the stage dir:

1. **`stage/CLOUDFLARE_API_TOKEN/docs/smoke_cloudflare_api_token.py`** — `test_no_files_fetched_from_repo` FAILS:
   `Unexpected files in .../stage/CLOUDFLARE_API_TOKEN (nothing may be fetched from the CLOUDFLARE_API_TOKEN repo): [PosixPath('review/REVIEW.md')]`
2. **`stage/kosif-atlas-private/docs/smoke_kosif_atlas_private.py`** — `test_only_allowed_files_present` FAILS:
   `Unexpected files in kosif-atlas-private staging dir: ['review/REVIEW.md']`
3. **`stage/moon/docs/smoke_moon.py`** — `test_no_live_secrets` FAILS:
   `live-secret pattern found in: ['review/REVIEW.md: ghp_']`

No smoke test was skipped. No smoke test file was missing — all 27 expected files exist and ran.

## Known issue — `test_sample` golden-PNG drift (from ADOPTION_REPORT.md)

Per `~/workspace/custom-skills/red-rose/ADOPTION_REPORT.md` (lines 65 and 77):
`python3 -m unittest test_living_pen_v74`: 16 of 17 pass, 1 fail. The failing test is
`test_sample`, a golden-file comparison of `render_spec(sample_salam.json)` against the
committed PNG. **102 of 3,499,200 elements differ (0.00291 percent), maximum absolute
difference 28 of 255.** Shape and dark-pixel assertions in the same test pass. This is
rasterization drift from the Pillow and NumPy versions, not a logic failure. No fix was
applied. The fetch worker reported 15 of 16 through its own runner, which excluded the
subprocess CLI test; the direct unittest run above includes it and it passes, giving 16 of 17.

Re-generating the golden file on this machine would fix the test but would change a committed
fixture, so it was left as is. Open decision (ADOPTION_REPORT.md line 105): decide whether to
regenerate the `test_sample` golden PNG on this machine or keep the committed fixture and
record the drift as a known failure.

**QA note for this build:** the drift described above could not be re-observed here because
the golden PNG is missing from the build tree (see §2) — `test_sample` now errors on the
missing file before comparing pixels. Once the fixture is restored, the 102/3,499,200-element
drift is the expected residual failure unless the fixture is regenerated.

## Open items for the build team (not fixed by QA)

1. Restore or regenerate `engine/living_pen/sample_salam.png` so `test_sample` can run its
   golden comparison (and decide on the drift question above).
2. Resolve the three smoke failures caused by `review/REVIEW.md` files in
   `CLOUDFLARE_API_TOKEN`, `kosif-atlas-private`, and `moon` stage dirs (unexpected-file
   guards; the `moon` one is a `ghp_` live-secret-pattern match).
3. Five capabilities report `ready: false` (`pen.video_repaint`, `fusion.frame`,
   `fusion.render`, `video.preview`, `video.produce`) — dependencies `pen_repaint`,
   `pillow_cairosvg`, `cairosvg`.
