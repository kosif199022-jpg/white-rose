# Living Pen CI — القلم الحي

## What the workflow checks

`ci.yml` (to be placed at `.github/workflows/ci.yml` in
`kosif199022-jpg/living-pen`) runs on every push and pull request to `main`,
on `ubuntu-latest` with Python 3.12. It performs four checks, in order:

1. **Install dependencies** — `pip install -r requirements.txt`
   (NumPy ≥ 1.26, Pillow ≥ 10.2; verified against NumPy 1.26.4 / Pillow 10.2.0
   on Python 3.12, 2026-12-02).
2. **Compile-check the engine** — `python3 -m compileall -q engine`,
   so a syntax error anywhere in `engine/` fails the build fast.
3. **Run the unit tests** — `python3 -m unittest test_living_pen_scene
   test_living_pen_v74` (with `PYTHONPATH=engine`, since the test modules
   live in `engine/`).
4. **Run the demo** — `python3 examples/demo_draw.py`, proving the
   end-to-end draw path still produces output.

## Known issue: `test_sample` golden-PNG drift

One test compares rendered output byte-for-byte (or pixel-for-pixel)
against a golden PNG. Pillow and NumPy change rasterisation details
(anti-aliasing, resampling, PNG encoding) between versions, so this
`test_sample` comparison is **expected to fail on some Pillow/NumPy
versions** even when the drawing is correct. If CI fails only on that
golden-image comparison, check the Pillow/NumPy versions in the log
first: a small pixel diff is drift, not a drawing regression. Do not
"fix" it by loosening the engine; regenerate or re-baseline the golden
PNG against the pinned versions (NumPy 1.26.4, Pillow 10.2.0) instead.

## Secrets

**No secrets are used.** The workflow needs no tokens, keys, or
credentials: it only checks out public build steps, installs packages
from PyPI, and runs local Python. Nothing is deployed or pushed, and
no secret should ever be added to this workflow.
