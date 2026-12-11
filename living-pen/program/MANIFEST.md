# Living Pen program — manifest (v1.2, built 2026-12-03)

## Contents

- `engine/`: 291 files, 4171 KB
- `examples/`: 6 files, 12 KB
- `fonts/`: 10 files, 1833 KB
- `skill/`: 27 files, 170 KB
- `tools/`: 2 files, 10 KB
- `packages/`: 2 files, 769 KB — the installable Python package:
  `living_pen-1.1.0-py3-none-any.whl` (429,182 bytes) and
  `living_pen-1.1.0.tar.gz` sdist (357,831 bytes). Install with one
  pip command; provides the `pen` console script. NOT on PyPI yet.
- `packaging/`: 153 files, 1065 KB — the package build sources
  (`pyproject.toml`, package README, `living_pen/` tree with the
  `__main__.py` entry-point shim, and the 13 flat top-level modules)
  so an agent can rebuild or modify the wheel.
- `AGENT_BOOTSTRAP.md`: 16471 bytes
- `README.md`: 3068 bytes
- `install.py`: 12206 bytes
- `install.sh`: 541 bytes
- `requirements.txt`: 947 bytes

**Total: 497 files, ~7.9 MB** (excluding .venv, lessons/, output/)

## Pinned versions

- Python 3.10–3.12 (verified on 3.12.3)
- numpy==1.26.4, Pillow==10.2.0, opencv-python-headless==4.9.0.80
- ffmpeg/ffprobe + git are system packages, not pinned here.

## SHA-256 of bundled fonts (OFL 1.1)

- `Amiri-Bold.ttf`: `cfccb794268e7d573d857e6d6a67f89cf8a053e8ffd85dfa0c8ec1bb36fc4827`
- `ArefRuqaa-Bold.ttf`: `247071015b7eefd63f94d6e47949c5d10294ed31bd432f809ba9a219d93f91bb`
- `Gulzar-Regular.ttf`: `246337973ac64e8b70fe611405dcf32a395a8885c4497dc45dbc4975d3ac0831`
- `NotoNaskhArabic-Bold.ttf`: `b5cbcb561b4b540ff11d7b6934577dbbbbb9e1d152d47f6f31f19176d58ff39c`
- `NotoNaskhArabic-Regular.ttf`: `8c67eaa2f0086872628fc3f7f760386f83c8be5c5e9a1ba3a38891237b2ac7cb`

## Sources

- Skill + engine: installed Living Pen skill (2026-12-03) and public-repo build
  (kosif199022-jpg/living-pen, MIT; private main @5fa3e39).
- Fonts: Amiri (aliftype), Noto Naskh Arabic + Aref Ruqaa + Gulzar (google/fonts), OFL 1.1.
- One local code patch: engine/living_pen/science/optics.py — np.trapezoid -> np.trapz
  fallback for NumPy 1.26.4 (the only divergence from upstream).

## What is NOT in this package

- lessons/ (cloned by the installer from the public repo)
- .venv/ (created by the installer)
- rose.py / Red Rose tree (private repository, not bundled)
- Approved dua footage library, reference audio, owner avatar
- Any secret, credential, style pack, or copyleft code.
