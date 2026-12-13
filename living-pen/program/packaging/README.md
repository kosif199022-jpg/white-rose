# living-pen

Living Pen (القلم الحي) — a deterministic drawing, thinking and code
engine, Stage 1. It turns a pen path into a PNG, runs the teaching
library (drawing, science, mathematics), and verifies its own output
(CoVe checks, delivery quality gates).

## Install

```sh
pip install living-pen-1.1.0-py3-none-any.whl
```

Requires Python 3.10–3.12. Installs `numpy 1.26.4`, `Pillow 10.2.0`
and `opencv-python-headless 4.9.0.80` (pinned).

## Use

```sh
# Draw an Academy lesson to a NEW png (never overwrites):
pen lesson eye --step 1 --out eye.png --approve-write

# Numerical core self-test (V75 pen-math):
pen-math selftest

# Science library self-test (V77 pen-science):
pen-science selftest

# In Python:
python -c "from living_pen import numerics; print(numerics.selftest()['all_ok'])"
```

The `pen` command exposes the same subcommands as `rose.py pen ...`
from the Red Rose skill. Output is always a new `.png` file and the
command prints a JSON receipt with a SHA-256 hash.

## Honest limits

- Stage 1 only: pen path → PNG, plus the thinking mind and the
  teaching library. Stages 2–7 (Arabic calligraphy, ink/paper
  physics, inverse painting, mesh animation, audio sync) are
  specifications only, not code.
- The golden fixture `sample_salam.png` is deliberately kept out of
  the package, so `test_living_pen_v74::test_sample` errors by
  design (16/17 pass).

## Licence

MIT.
