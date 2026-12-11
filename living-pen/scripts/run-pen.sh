#!/bin/sh
# Run a Living Pen subcommand through the engine CLI.
# Usage: sh scripts/run-pen.sh <pen-subcommand...>  (example: sh scripts/run-pen.sh stroke --help)
# The engine code lives in engine/ (rose.py + living_pen + sibling modules).
set -eu
ROOT="$(cd "$(dirname "$0")/../engine" && pwd)"
cd "$ROOT"
exec python3 rose.py pen "$@"
