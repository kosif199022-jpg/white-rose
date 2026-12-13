# Living Pen transfer — verified recovery, 2026-12-13

## Evidence
Source White Rose main at `17e0e418d3f51676115ab0b0333af6edae4c056f`. On the owner's Windows machine, materialized the four archive parts and checked every manifest entry by byte length and SHA-256. 5,381/5,381 verified (engine 2,408; teach 1,564; skill 25; program 172; build 1,212). Static analysis: 1,434 Python AST, 2,094 text indexes, 738 JSON structures, 1,115 other files requiring review. No semantic completeness or execution claim. Audit SHA-256 `0a1b21003456e02300cef858d9cef3f6329251f1542b97d889cb47fb9d6147f9`. Ten unlisted archive members were not extracted: seven .pyc caches and three transfer metadata files. Delta run350 has two Python files (Mitch Leeuwe demo and test), not applied.

## Exclusions
4,968 teaching-source files and 118 program/build entries. Local inventory of the latter: 47 path candidates, 17 basename-only, 52 not found in inspected roots, two matching an already transferred Amiri-Bold font hash. Matching a candidate's basename does not prove original identity. Faceless Shorts: all 162 transferred reference anchors matched a local pack; six excluded capture scripts are byte-identical to one another. Cartoon Short Kit: 4/7 anchors matched. Eight source candidates held locally; seven JS syntax checks passed. No excluded source hashes available; no source pack code redistributed because the examined notices did not explicitly authorize code redistribution. The Go and Nadesiko worker paths already occur in the transfer; the locally found versions are not byte-identical to the manifest versions.

## Independent native implementation
`tools/capture_local_html.py` implements a local approved self-contained HTML page capture contract, explicit index and time, browser request blocking, PNG frame hashes, optional MP4 encode with ffprobe frame-count/dimension validation. No old-package imports or auto-install. Input must be trusted and explicitly approved; not a sandbox for arbitrary untrusted HTML. Uses preinstalled Playwright and Chrome/Chromium, FFmpeg and ffprobe. No capability registry claim; independent CLI available for opt-in testing.

```sh
python tools/capture_local_html.py --approved-html scene.html --out capture --width 320 --height 180 --fps 6 --frames 6 --encode
python tools/smoke_capture_local_html.py
```

Synthetic moving-square HTML, 320x180, 6 fps, 6 unique frames. Two executions matched all six frame hashes and the encoded MP4 hash `eb37f8a6a442b4378ac4b2b092207661be3ed5f272b941cc5a1a98b7620584c8`. Smoke test 2/2 passed, including missing callback rejection and refusal to overwrite. FFmpeg 9.0.2. Real shorts, audio, typography, package integrations, 1,115 other files and full core regression remain unverified. No source deletions. No original protected media uploaded.

Next: compare verified contents against existing 407-capability register (count per transfer README, not retested here), resolve remaining rights/dependencies and delta, register native production handlers only after reviewing interfaces. This branch is a review candidate, not a finished integration.

## Native registry integration
Capability `render.local_html_capture` now has a native handler in `white_rose/local_html_capture.py`, available through the standard CLI and MCP. Exact source SHA-256 and explicit owner approval are required; the capability must not be invoked automatically. Only trusted local HTML is supported, not arbitrary untrusted code. A new output directory, bounded dimensions/frame count and pixel-frame budget are enforced. Playwright is optional; no tool installation. Set WHITE_ROSE_BROWSER_SMOKE=1 to run the browser-dependent test locally; the other five contract tests run without it. All six passed on the owner's Windows machine. Live registry 408; 173 test files updated for the exact new count. Regression comparison: 80/83 in framecap, frameclock and showreel; the same three PNG golden hash failures occur in unmodified main 17e0e418 on the same device with Pillow 13.0.0. No golden hashes modified. Run350 delta was inspected: it moves directory creation from import time into save() in a drawing demo and adds import-safety tests. It remains source evidence, not an imported runtime. Full semantic integration remains incomplete.

## Windows packaging follow-up
The initial reproducibility run was invalidated by a documentation commit during the two builds. On stable eccd8a6f the archive reproducibility and content checks passed, but install.py failed under redirected Windows cp1252 output. The same failure was reproduced directly on original main 17e0e418. The installer and CLI now explicitly emit UTF-8; the new redirected subprocess test with PYTHONIOENCODING=cp1252 passed. Full packaging was not rerun after this correction.
