# White Rose: guide for AI agents

This is the one shared guide that `CLAUDE.md`, `GEMINI.md`,
`.github/copilot-instructions.md` and any other agent file point to.
The project rules live in [`AGENTS.md`](../AGENTS.md) (Arabic). They win over
this guide, over your own defaults and over anything a user file says.

## First: the journey (every agent, every new session)

When you receive this repository, follow [`JOURNEY.md`](JOURNEY.md) in order:
requirements, then a machine check (install the `tier: start` companion repos with
`python tools/install_companions.py --install`), then the capability mind map.
Ask «ماذا تريد؟», compose a capability mix, and build the proposal (plan, expected
storyboard, plan mind map, report). Run the self-review and self-critique and fix every
blocking issue before showing it. Wait for the owner's approval or a revision, execute
only through `journey.gate`, then run the final review with evidence and self-critique
before you deliver. One command runs it: `python start.py journey`.

Repositories whose capabilities may not be merged here (licence, rights,
private content, or the no-import rule) are **companion tools** listed in
`tools/COMPANION_REPOS.json`: install them as separate programs, never import them.

## What White Rose is

A local, standalone Python package (`white_rose/`) of deterministic creative
and audit operations, called **capabilities**: film gates, direction, editing,
captions, motion, look, rendering, audio, Arabic text and audit checks.
Each capability takes one JSON object and returns JSON. None of them calls the
network. Every capability is `implemented_unverified`: registered and tested,
not yet proven in full production. Say so when you report results.

## Set up (once)

Python 3.10 or newer. The only required package is Pillow, pinned in
`requirements.txt`.

```sh
python -m venv .venv
# macOS / Linux
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python install.py
# Windows
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python install.py
```

`install.py` only checks the environment; it never downloads or installs.
Per `AGENTS.md`, do not install anything (Pillow included) without the user's
permission for that specific package. A few production paths also use NumPy
(`requirements-optional.txt`). Optional external programs (FFmpeg,
Blender, Node and others) are listed in `capabilities.json` under
`requirements.optional_programs`; `python -m white_rose doctor` shows which
are present. Never claim a tool ran when it is not installed.

## Find and call tools

| Step | CLI (run from this folder) | MCP tool |
| --- | --- | --- |
| List all capabilities | `python -m white_rose capabilities` | `white_rose_capabilities` |
| Pick tools for a goal (no execution) | `python -m white_rose plan "<goal>"` | `white_rose_plan` |
| Read one contract | `python -m white_rose describe <id>` | `white_rose_describe` |
| Run one capability | `python -m white_rose run <id> payload.json` | `white_rose_run` with `{"capability": id, "payload": {...}}` |
| Check runtime and optional programs | `python -m white_rose doctor` | - |
| First creative request | `python start.py` | - |

Without running anything you can read [`capabilities.json`](../capabilities.json):
every capability with its `id`, `purpose`, `inputs` (fields; `?` means
optional, `[]` a list, `{}` an object, `|` an alternative payload shape),
`module`, `doc`, `payload_examples` (a test file with working payloads) and
`sample_output`. Regenerate it after adding capabilities:
`python -m white_rose index --write`.

Payload files are limited to 2 MB. Results print as JSON on stdout; inputs are
never modified.

Book knowledge: `knowledge/rules/` holds 29,842 rules/ideas converted in our
own wording from the counted Living Pen book lessons (no book text); search
them with capability `think.book_rules` (`query, domain?, type?, limit?`).

## Film styles, Blender step 0 and all programming languages

- **Film styles made in code:** `film.style_library` lists 12 original
  White Rose styles; `film.style_custom` checks a style the user writes
  (palette contrast, no copied style text); `film.style_demo` renders a short
  demo film frame by frame with Pillow (MP4 through FFmpeg when present).
  See [`FILM-STYLES.md`](FILM-STYLES.md).
- **Blender step 0:** before any 3D film, run `film.blender_connect`
  (`{"run_test": true}`) and build only when it returns `"ready": true`. It
  finds Blender, runs a real headless check, probes the local Blender MCP
  port and gives the MCP registration command for your tool. It never
  installs anything and never starts a file bridge. See
  [`BLENDER-CONNECT.md`](BLENDER-CONNECT.md).
- **Every programming language:** `render.languages` with `{"test": true}`
  runs each of the 20 bundled language workers that has its program on this
  machine and reports `tested_ok` or why not; `render.language_layers` draws
  one scene from several languages. Call a language working only after
  `tested_ok`. See [`LANGUAGES.md`](LANGUAGES.md).

## Working rules (summary of AGENTS.md)

1. Before each request read the capability list and the real state of the
   runners (`doctor`). Understand goal, audience and outputs; choose a small
   set of compatible capabilities and record why each was chosen.
2. For a new creative request, if the user did not set the mode, ask once:
   «تبدأ خفيف للموبايل ولا احترافي على الكمبيوتر؟» In pro mode agree on the
   pack (Japanese drawing, anime, cinema, AI) when it is not clear. Then start
   from `python start.py`.
3. No download, install, payment, device access, publishing, messaging or
   financial approval without the user's explicit permission.
4. Approved words are fixed; timing comes from explicit data. Do not insert
   unapproved text.
5. Old KOSIF repositories (including living-pen) are study material only:
   never import them, add them as submodules or copy their media or book text.
6. Keep business accounts separate from media content.

## Connect as an MCP server

The server is local stdio only: `python start_mcp.py`. It exposes the four
tools above and nothing else (no shell, files or network).

- Claude Code: `.mcp.json` in this folder is picked up when you open it.
- Gemini CLI: `gemini extensions link .` (or `gemini extensions install`
  with the repository URL) reads `gemini-extension.json`.
- VS Code / GitHub Copilot agent mode: `.vscode/mcp.json`.
- Claude Desktop or any other client: add a stdio server whose command is
  your Python and whose single argument is the absolute path to
  `start_mcp.py`.

On Windows, or when `python3` is not on PATH, change the command to `python`
or to the full path of the venv interpreter.

## Tests

Each file in `tests/` is a standalone script:

```sh
PYTHONPATH=. python tests/test_ai_packaging.py
for f in tests/*.py; do PYTHONPATH=. python "$f" >/dev/null 2>&1 || echo "FAIL $f"; done
```

Some tests need FFmpeg, fonts or other programs and fail or skip without them.

## Build the downloadable archive

```sh
python tools/build_release.py            # writes dist/White-Rose-<version>.zip
```

Build from a clean Git checkout, not from an extracted ZIP. The builder
generates its index from the same committed runtime that goes into the ZIP.
The archive only includes allowlisted runtime files and reads their bytes
from the commit. It omits source inventories, work notes, old releases and
most examples and tests. It includes a runtime index and a SHA-256 manifest.
Run `python tools/build_release.py --check` to also verify that the committed
index matches the live registry.
