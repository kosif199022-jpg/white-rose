# Living Pen — portable program (v1)

A complete, installable copy of the Living Pen (القلم الحي) that any AI
agent can install on its own machine or cloud environment and start
working with professionally. Built 2026-12-03 from the verified
installed skill + engine snapshot on the owner's machine.

## What is inside

| Path | What it is |
|---|---|
| `skill/` | The Living Pen skill snapshot: SKILL.md, skill.yaml, `code/engine/` (12 new engine modules + 2 test files, 74 tests), `references/` (API inventory, verified-vs-prose, repo state, V74/V77/V78 pen docs). |
| `engine/` | The runnable engine snapshot (from the public living-pen repo build): the `living_pen` package (strokes, render, scene, magic ink, schools, science, numerics, five-books) + top-level modules + the full pen test suite. |
| `fonts/` | Bundled OFL font fallbacks (Amiri-Bold, Aref Ruqaa, Noto Naskh Arabic, Gulzar) with licence texts. The installer tries the official sources first. |
| `examples/` | Three worked examples (draw a scene / start a lesson / minimal reel), all verified. |
| `tools/` | `pen.py` (the pen CLI), `readiness.py` (the readiness report). |
| `install.py`, `install.sh` | The installer (cross-platform Python + Linux/macOS shell wrapper). |
| `requirements.txt` | Pinned, verified dependencies. |
| `AGENT_BOOTSTRAP.md` | **Read this first if you are an AI agent receiving this program.** |
| `lessons/` | Created by the installer: shallow clone of the public teaching repo (kosif199022-jpg/living-pen, MIT). Not in the zip. |

## Quick start (for an agent)

```sh
python3 install.py          # or: sh install.sh
python3 tools/readiness.py  # re-check at any time
python3 tools/pen.py pen lesson eye --step 1 --out eye.png --approve-write
python3 examples/draw_scene.py
```

Then read `AGENT_BOOTSTRAP.md` — it has the exact verify commands
with expected output, the honest capability limits, and the three
worked examples.

## Honest limits (short version)

- Stage 1 only: deterministic strokes → PNG. Stages 2–7 (Arabic
  calligraphy shaping, ink/paper physics, inverse painting, mesh
  animation, audio sync) are specifications, not code.
- No `rose.py` CLI in this package (it lives in the private Red Rose
  repository). `tools/pen.py` covers the same pen subcommands from the
  bundled engine.
- No AI video generation (regionally blocked), no paid services.
- Dua reels need the owner's approved footage library, the reference's
  own audio, and the owner's avatar for the outro — none are bundled.
- Couple work uses ONLY the two characters: the braided girl
  (burgundy coat, red boots) and the curly-haired boy (glasses, maroon
  scarf, grey coat). No other characters, no invented names.

## Licences

- Engine + skill + lessons: MIT (public repo kosif199022-jpg/living-pen).
- Fonts: SIL Open Font License 1.1 (see `fonts/OFL-*.txt`). Fonts are
  bundled in THIS distributable only and must never be committed to
  the public living-pen GitHub repo.
- No secrets, no credentials, no copyleft code, no style packs in this
  package.
