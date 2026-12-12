"""Public, plan-only entry point for the standalone Living Pen director."""
from __future__ import annotations

import argparse
import json
import math
import sys

from pen_director import KINDS, direct


def _duration(arg):
    try:
        seconds = float(arg)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected a number of seconds") from exc
    if not math.isfinite(seconds) or not 0 < seconds <= 600:
        raise argparse.ArgumentTypeError("duration must be in (0, 600] seconds")
    return seconds


def _styles(arg):
    styles = [part.strip() for part in arg.split("+")]
    if not styles or len(styles) > 8 or any(not s or len(s)>80 for s in styles):
        raise argparse.ArgumentTypeError("use 1–8 non-empty style labels separated by +")
    return styles


def _run(args):
    brief = args.brief.strip()
    if not brief or len(brief) > 4000:
        print("direct: expected a brief of 1–4000 characters", file=sys.stderr)
        return 2
    # Describe a style preference; this does not load a renderer or style plug-in.
    options = {"style": " + ".join(args.styles)} if args.styles else {}
    try:
        result = direct(brief, kind=args.kind, **options)
    except ValueError as exc:
        print(f"direct: {exc}", file=sys.stderr)
        return 2
    result.update(schema="living-pen.director-plan.v1", result_type="plan_only",
                  requested_duration_seconds=args.seconds, requested_styles=args.styles or [])
    print(json.dumps(result,ensure_ascii=False))
    return 0


def register(subparsers):
    cmd = subparsers.add_parser("direct", help="plan a shot with the Living Pen director (no render)")
    cmd.add_argument("brief", help="what the shot should communicate")
    cmd.add_argument("--kind",choices=KINDS,default="portrait")
    cmd.add_argument("--seconds",type=_duration,help="desired shot length recorded in the plan")
    cmd.add_argument("--styles",type=_styles,help="style preferences separated by +")
    cmd.set_defaults(ext_func=_run)
