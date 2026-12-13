# Adaptation — automation-scripts-cli (rank 10) → Living Pen

**Skill:** `automation-scripts-cli` — سكربتات الأتمتة وأدوات سطر الأوامر (superskill 65, v1.2.0).
**Source:** `skills/automation-scripts-cli/SKILL.md` in `kosif199022-jpg/100-superskills` (main), fetched verbatim to `SOURCE_SKILL.md`.
**Verdict:** Strong, directly useful contribution — not about drawing itself, but about how Living Pen is *operated, tested and shipped* as a tool. This skill shapes the engine's command-line surface and its build/render pipeline discipline.

## What the skill teaches

- **One-line contract before writing:** input, output, and side effect stated in a single line before any code.
- **CLI interface discipline:** `argparse`/`click`, help with examples, and `--dry-run` for every mutating command.
- **Robustness:** UTF-8 for Arabic, paths with spaces, explained errors, exit codes.
- **Safety:** no permanent delete — move to a trash folder or require confirmation.
- **Test + ship:** test on a temporary folder, README with the install line, `tool.py`/`tool.sh` + `README.md` + `tests/`.

## How it adapts to Living Pen (القلم الحي)

Living Pen is a live Arabic-first drawing/animation engine. It is driven by scripts and rendered in batches, so it needs exactly this kind of CLI discipline:

1. **The `qalam` CLI as a first-class tool.** Every Living Pen command — `qalam draw`, `qalam animate`, `qalam render`, `qalam export` — gets the skill's treatment: clear arguments, `--help` with Arabic examples, and `--dry-run` for any command that writes files (frames, video, exported assets). A dry run prints the planned stroke plan / frame list / output paths without rendering a single frame.
2. **Arabic-safe paths and names.** Scene files, brush presets and output videos carry Arabic names and spaces (`مشهد الوردة الحمراء.mp4`). All Living Pen scripts must handle UTF-8 paths end-to-end (the skill's robustness gate), and its own quality gate already requires "works with Arabic names and spaces".
3. **Safe file handling in the render pipeline.** Rendering overwrites frames and deletes temp frames; under this skill, nothing is permanently deleted — intermediate frames go to a trash/ staging folder first, and destructive cleanup requires confirmation. This protects the user's artwork from an accidental wipe.
4. **Batch automation scripts.** The skill's production line maps directly onto Living Pen helpers: batch rename of exported frames, organizing a project's assets, converting a folder of SVGs into stroke data, and a `render-all` script that walks a project directory and renders every scene — each with `--dry-run`, logging, and an exit code so the build can fail loudly instead of silently producing a broken reel.
5. **Tests and README for every tool.** Each Living Pen helper ships with `tests/` run against a temporary folder (never the user's real artwork) and a README with the one-line install command — so the engine's tooling stays reproducible across machines.
6. **General rules that already fit:** "think first — frame the task, audience, success criterion, untrusted inputs before executing", "every number computed by code, every claim has evidence, every 'done' has an inspectable output", and "Arabic in means Arabic out unless asked otherwise" — all of which are core Living Pen principles (Arabic-first output, verifiable renders).

## What does NOT transfer

- The scaffolding entries for Go/Rust/Zig CLIs (`scaffold-go-cli`, `scaffold-rust-cli`, `scaffold-zig-cli`, `go-cli-release-automation`) are irrelevant: Living Pen's tooling is Python/Bash. Ignore them; do not port them.
- `google-workspace-cli` is out of scope for the drawing engine.

## Concrete Living Pen adoption

- Add `--dry-run` to every mutating `qalam` subcommand; a dry run lists planned outputs and never writes.
- Route all temp-frame cleanup through a trash folder, never `rm`/`shutil.rmtree` directly.
- Ship each automation helper as `tool.py` + `README.md` + `tests/`, tested on a temp folder with Arabic filenames.
- Enforce the skill's quality gates in the Living Pen build: dry-run present, Arabic/space paths work, no delete without confirmation.
