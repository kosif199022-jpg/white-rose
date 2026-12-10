"""Explicit, local access to reviewed helpers imported from the owner's bundle."""
import argparse
import json
from pathlib import Path

from . import beat_continuity, ledger_match, reasoning, speech_sync

_MODULES = (beat_continuity, ledger_match, reasoning, speech_sync)
HANDLERS = {k:v for m in _MODULES for k,v in m.HANDLERS.items()}
INFO = {k:v for m in _MODULES for k,v in m.INFO.items()}


def execute(name, payload):
    if name not in HANDLERS:
        raise ValueError("unknown review tool")
    if not isinstance(payload, dict):
        raise ValueError("payload must be a JSON object")
    return HANDLERS[name](payload)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("tool", choices=["list", *sorted(HANDLERS)])
    p.add_argument("input", type=Path, nargs="?")
    a = p.parse_args(argv)
    if a.tool == "list":
        if a.input:
            p.error("list does not read a file")
        result = {k: {"description":v[0], "input":v[1]} for k,v in sorted(INFO.items())}
    else:
        if not a.input:
            p.error("provide one local JSON file")
        try:
            with a.input.open("rb") as h:
                data = h.read(2*1024*1024+1)
            if not 2 <= len(data) <= 2*1024*1024:
                raise ValueError("use a JSON file up to 2 MiB")
            result = execute(a.tool, json.loads(data.decode("utf-8-sig")))
        except (OSError, ValueError) as exc:
            p.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
