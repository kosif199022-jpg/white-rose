#!/bin/sh
# Living Pen — one-command installer (Linux / macOS).
# Thin wrapper around install.py, which does the real work and prints the
# readiness report. Usage:
#   sh install.sh            # full install (venv + deps + fonts + lessons + tests)
#   sh install.sh --offline  # use only bundled files, skip downloads/clone
#   sh install.sh --skip-tests
set -eu
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null 2>&1; then
  echo "ERROR: python3 not found. Install Python 3.10+ first." >&2
  exit 1
fi
exec python3 install.py "$@"
