# Portable-program note (read with SKILL.md)

This skill snapshot is bundled inside the Living Pen portable program.
One mapping differs from the original install:

- The original skill runs the full engine from
  `../red-rose/code/red-rose` (private Red Rose repository) with
  `rose.py pen ...`.
- In this program the engine lives in `../engine/` (program root) and
  the CLI is `python3 tools/pen.py pen ...` — same subcommands, same
  arguments, same JSON receipts, no private repository needed.

Everything else in SKILL.md applies unchanged: the capability list,
the honest limits, the test commands (run them from `skill/` and
`engine/` as written there), and the teaching corpus (fetched by the
installer into `lessons/` from the public repo).
