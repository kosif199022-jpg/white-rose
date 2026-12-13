#!/usr/bin/env python3
"""Worked example 2 — start teaching the Pen from a book (scaffolding).

This script does NOT teach the Pen by itself. It reads a plain-text
book file, measures it (lines/words, SHA-256), and writes a LESSON
SKELETON the agent then fills in by actually reading the book in full,
extracting rules in its own words, writing executable code, and passing
QA — exactly the process in AGENT_BOOTSTRAP.md.

Rules this scaffolding enforces:
  - The skeleton records the file's SHA-256 and the exact lines read,
    so a partial read can never be presented as complete.
  - No book text is copied into the lesson. Rules are written by the
    agent in its own words, with a page/line reference only.
  - A lesson counts only after QA (rules counted, code executed with
    passing output, figures on disk).

Run from the program root:
    python3 examples/teach_from_book.py examples/sample-text.txt
    python3 examples/teach_from_book.py path/to/book.txt --title "My Book" --out lessons/
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

TEMPLATE = """# Lesson (DRAFT — not counted until QA passes): {title}

> Source: `{source}` (SHA-256 `{sha256}`, {n_lines} lines, {n_words} words)
> Track: {track}
> Status: DRAFT — skeleton only. Count this lesson ONLY after a full
> read of the source, rules written in your own words, code executed
> with passing output, and a QA pass.

## Honesty Note
- Read in full: NO — not yet (skeleton generated {when}).
- Lines read: 0 of {n_lines}.
- What was NOT read: everything. Do not count, do not quote, do not
  present this lesson as complete.
- No book text is copied here. Rules below must be paraphrases with a
  page/line reference, never verbatim passages.

## Rules
<!-- One rule per line, in your own words, each with a source ref. -->
<!-- 1. ... (source p. ...) -->

## Knowledge
<!-- Concepts the Pen must be able to reuse, in your own words. -->

## Code
<!-- Executable Python (stdlib + numpy + Pillow only) that demonstrates
     the rules. Run it; paste the real output. No output = not done. -->
```python
# TODO: working demo code for this lesson
```

## Exercises (10)
<!-- 1. ... -->
"""


def main() -> int:
    ap = argparse.ArgumentParser(description="Living Pen lesson scaffolding")
    ap.add_argument("book", help="plain-text book file (.txt)")
    ap.add_argument("--title", default=None)
    ap.add_argument("--track", default="drawing")
    ap.add_argument("--out", default="examples/output/lessons")
    args = ap.parse_args()

    book = Path(args.book)
    data = book.read_bytes()
    text = data.decode("utf-8", errors="replace")
    lines = text.splitlines()
    words = text.split()
    sha = hashlib.sha256(data).hexdigest()
    title = args.title or book.stem.replace("_", " ").replace("-", " ").title()

    from datetime import datetime, timezone
    when = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    body = TEMPLATE.format(title=title, source=book.name, sha256=sha,
                           n_lines=len(lines), n_words=len(words),
                           track=args.track, when=when)
    out_dir = ROOT / args.out
    out_dir.mkdir(parents=True, exist_ok=True)
    slug = book.stem.lower().replace(" ", "-").replace("_", "-")
    out_path = out_dir / f"{slug}.md"
    if out_path.exists():
        print(f"REFUSED: {out_path} already exists (never overwrite).")
        return 1
    out_path.write_text(body, encoding="utf-8")
    print(f"OK: skeleton written to {out_path}")
    print(f"    source: {len(lines)} lines, {len(words)} words, sha256 {sha[:16]}...")
    print("    Next: read the book IN FULL, fill the sections, run the code, QA it.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
