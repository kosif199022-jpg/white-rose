# Red Rose entry points (verified 2026-12-02)

Run from inside `code/red-rose` with Python 3.12, NumPy, Pillow, ffmpeg and ffprobe on PATH.
`python3 rose.py --help` exits 0 and lists 57 subcommands.

## Core workflow

- `python3 rose.py start` (read-only start)
- `python3 rose.py brief "<words>"`
- `python3 rose.py describe <op>` (learn parameters before running an operation)
- `python3 rose.py run <ADAPTER.OP> key=value ...`
- `python3 rose.py check --request ... --draft ... --evidence ... --files ...` (delivery gate)
- `python3 rose.py doctor`
- `python3 rose.py capabilities` (live registry, 78 capabilities on 2026-12-02)
- `python3 rose.py capability-plan "TASK"`
- `python3 rose.py capability-run <adapter> '{"op":"...","params":{...}}'`

## Production and verification

- `python3 rose.py produce demo_v11.json output --fps 24 --width 480 --height 852`
- `python3 rose.py verify <mp4>`
- `python3 rose.py scene-analyze ...`
- `python3 rose.py recut ... --approve-write`
- `python3 rose.py timeline-analyze ...`
- `python3 rose.py edit-suggest ... --max-clips 3 --max-duration 30 --min-audible-ratio .2`
- `python3 rose.py shot-score VIDEO.mp4`
- `python3 rose.py recipe run <title-frame-ar|title-clip-mp4|shot-report-recut|captions-from-words|loudness-fix|bank-reconcile|iphone-export|beat-synced-cut> --work <work>` (add `--approve-write` only after explicit approval)

## Knowledge, roadmap and traceability

- `python3 rose.py question-audit`
- `python3 rose.py question-trace A17`
- `python3 rose.py roadmap`
- `python3 rose.py roadmap-topic 08.04`
- `python3 rose.py roadmap-question 351`
- `python3 rose.py dragon "<words>"`
- `python3 rose.py dragon-sync` (network and external import, do not run offline by default)
- `python3 rose.py install-skill --approve-write` (only with explicit approval)

## Pen, styles, directing and mind

- `python3 rose.py pen device-preflight --task drawing|animation|video --connection yes --verified-owner-host`
- `python3 rose.py pen learn brief "<task>"`
- `python3 rose.py pen draw`
- `python3 rose.py pen story-plan`
- `python3 rose.py pen story-replay`
- `python3 rose.py pen motion PLAN.json --out NEW.png --approve-write`
- `python3 rose.py pen video-repaint INPUT.mp4 --out NEW.mp4 --approve-write`
- `python3 rose.py pen magic-ink`
- `python3 rose.py pen fusion`
- `python3 rose.py pen bootstrap [--profile PROFILE --install --approve-install]`
- `python3 rose.py pen compiled-curve --worker cpp --out curve.png --approve-write`
- `python3 rose.py pen workforce-dragon --nadesiko-dir ... --tonyu-dir ... --out NEW.mp4 --preview --paint --approve-write`
- `python3 rose.py pen cartoon-lesson`
- `python3 rose.py pen animation-study`
- `python3 rose.py pen disney-study`
- `python3 rose.py pen school`
- `python3 rose.py pen rollback PRESET`
- `python3 rose.py global-draw --worker wenyan|lua|hsp|paper --out new.png --approve-write`
- `python3 rose.py styles menu [CLIP]`
- `python3 rose.py styles show ID`
- `python3 rose.py styles cocktail a+b+c --seconds S`
- `python3 rose.py styles ideas ["words"]`
- `python3 rose.py borrow [--for "..."]`
- `python3 rose.py direct "<request>" --seconds S [--styles a+b+c]`
- `python3 rose.py mind plan|review|calibrate INPUT.json`
- `python3 rose.py see route INPUT.json`
- `python3 rose.py intake search "..." --label atkinson-han-numerical-analysis-2009`
- `python3 rose.py library fetch dua_audio|dxh_pins|pins --approve-write` (network, do not run offline by default)
- `python3 rose.py maintain benchmark|repair`

## Exit codes

- 0 ok, 1 error, 2 usage, 3 approval_required, 4 unavailable_here, 5 example_only, 6 needs_input.
- Verified 2026-12-02: `pen stroke` without `--approve-write` exits 3 with no PNG; with `--approve-write` exits 0 and the printed SHA-256 matches the file; a repeat run exits 1 and refuses to overwrite.
