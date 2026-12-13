#!/usr/bin/env python3
"""Living Pen CLI for the portable program.

Thin wrapper around the engine's own command registry
(engine/living_pen/cli.py). It exposes exactly the same `pen`
subcommands the Red Rose CLI exposes (rose.py pen ...), without
needing the private Red Rose repository:

    python3 tools/pen.py pen lesson eye --step 1 --out eye.png --approve-write
    python3 tools/pen.py pen stroke spec.json --out out.png --approve-write
    python3 tools/pen.py pen science gravity-arc --out arc.png --approve-write
    python3 tools/pen.py pen exercise box --out box.png --approve-write

Rules (same as the engine): output must be a NEW .png file
(--approve-write is required; existing files are never overwritten),
and the result is printed as a JSON receipt with a SHA-256 hash.

Run from the program root; PYTHONPATH is set to engine/ automatically.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))


def main(argv=None) -> int:
    from living_pen import cli as pen_cli

    parser = argparse.ArgumentParser(
        prog="pen",
        description="Living Pen — native deterministic drawing (Stage 1).")
    sub = parser.add_subparsers(dest="cmd", required=True)
    pen_cli.register(sub)
    args = parser.parse_args(argv)
    func = getattr(args, "ext_func", None)
    if func is None:
        parser.print_help()
        return 2
    return func(args)


if __name__ == "__main__":
    raise SystemExit(main())
