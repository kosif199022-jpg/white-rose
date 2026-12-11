# The Think Framework — deep analysis

Date: 2026-12-02. Worker: motion/montage + thinking deep-read (Living Pen project,
repo `kosif199022-jpg/living-pen`).
Method: local stage files first (`stage/think/extractor/REPORT.md`,
`docs/USAGE.md`, `review/REVIEW.md`, `cross-review/REVIEW.md`,
`porter-2/README.md` — the repo's own README, 18,919 bytes, staged in full),
then live GitHub re-checks on 2026-12-02 (no HTTP 429 this round; see
`../RECHECKS.md`). Everything is paraphrased in my own words; no large
verbatim copies. Paths are given as `repo:path`.

Evidence honesty: unlike most repos in this set, think was verified **in code**
this round — `src/kosif_think/lanes/reasoning/strategies.py` (15,982 bytes) and
`thought_map.py` (15,045 bytes) read in full, `core/risk_gate.py` read in full,
and the `src/kosif_think/` tree listed down to the reasoning lane and core
modules. Claims that were README-only in the stage reports are now marked
verified-in-code or still-README-only below. Nothing was adopted as code into
living-pen; these are patterns to re-implement in living-pen's own coordinator.

## 1. What think is

Source: `think` — README.md (SHA `5e65f55e27789c0ac197f12236e999f472656882`,
commit `4fb0c8c5e05a71a23e3e838798e31abd06c1f257`), root listing, `src/` listings
this round.

KOSIF Think is a Python "super-intelligence" orchestration framework, not a
drawing or animation engine. It has 12 autonomous execution lanes (reasoning,
mobile, telephony/voice, research, Office, desktop automation, cloud browser,
coding, graphics, WhatsApp, iOS, voice), an open-weights model hub, and a
claimed 104-test suite. The package is `src/kosif_think/` with a `think` CLI
(`pyproject.toml`, Python 3.10+), `cli.py` alone is 44,967 bytes, and there is
a `model_gateway_router.py` (4,332 bytes) plus `connectors/`, `core/`,
`lanes/` and `server/` subpackages. It contains no pen, stroke, calligraphy,
animation-timeline or Arabic-typography code anywhere in its description —
and nothing in the code I read contradicts that. Its value to living-pen is
entirely in its **thinking model**: how it reasons, critiques itself,
plans, and gates risky actions.

## 2. The thinking model

The framework's core idea is that a hard task is never answered in one pass.
Instead, a request goes through: **plan → decompose → attempt → verify →
reflect → retry or debate → decide**, with beliefs tracked explicitly and
risky steps held at human checkpoints. Three layers carry this:

1. **Reasoning strategies** (`lanes/reasoning/strategies.py`, verified in
   code) — interchangeable, paper-cited methods that all take a model client
   and return a plain dict with the final answer, the intermediate calls and
   token usage. Every model call is recorded in a trace (prompt, response,
   input/output tokens), so the reasoning is auditable, not just its answer.
2. **Thought maps** (`lanes/reasoning/thought_map.py`, verified in code) —
   the working memory of a deliberation: a hierarchical tree of nodes with
   beliefs that update as evidence arrives, branches that get pruned, and
   HTML/Mermaid visualisation.
3. **Core orchestration** (`core/`: `planner.py` 18,395 bytes, `dag_engine.py`,
   `executor.py`, `router.py`, `verifier.py`, `guardrails.py`,
   `risk_gate.py`, `audit.py`, `cancellation.py`, `preflight.py`,
   `recovery.py`, `memory.py`, `knowledge_graph.py` — listed, not read
   except `risk_gate.py`) — planning, dependency-ordered execution,
   verification, risk gating, audit logging, cancellation and recovery.

Around those sit the 12 lanes, a model router over Claude / Ollama /
OpenAI-compatible servers, and a memory system described as four tiers
(working, episodic, semantic, procedural — README-only).

## 3. Key ideas, verified in code

### 3.1 The strategy library (`think:src/kosif_think/lanes/reasoning/strategies.py`)
Verified in code: the module docstring cites the exact papers, and the code
implements them as functions over a `ModelClient` (Claude, Ollama, any
OpenAI-compatible server, or a scripted client in tests):

- **Self-consistency** (Wang et al. 2022): sample several reasoning
  trajectories, extract the answer from each (the text after the last
  `Answer:` line, else the last non-empty line), normalise answers
  (lowercase, strip punctuation, numbers without separators) and take the
  majority vote, with Shannon entropy over the vote distribution as a
  confidence signal.
- **Chain-of-Verification / CoVe** (Dhuliawala et al., Meta 2023, factored
  variant): draft an answer, generate verification questions, answer each
  question *without seeing the draft*, then revise. The factoring is the
  point — verification that can see the draft just agrees with it.
- **Self-Refine** (Madaan et al. 2023): generate, give itself feedback,
  refine, repeat.
- **Reflexion** (Shinn et al. 2023): attempt → evaluator → verbal reflection
  (a written lesson, not a numeric reward) → retry with the reflection in
  context. See also the standalone `reflexion.py` (2,188 bytes).
- **Tree-of-Thoughts, BFS** (Yao et al., Princeton 2023): propose several
  next states, value them (sure / likely / impossible), keep the best,
  backtrack. Standalone `tree_of_thoughts.py` (5,805 bytes),
  `graph_of_thoughts.py` (3,820 bytes), `mcts.py` (2,877 bytes).
- **Multi-agent debate** (Du et al. 2023): agents argue rounds and converge.
  Standalone `multi_agent_graph.py` (3,265 bytes) and `council.py`
  (2,544 bytes).
- **Least-to-most** (Zhou et al. 2022): decompose a hard problem into
  ordered sub-problems and solve them in sequence, each answer feeding the
  next.

Supporting files in the same lane (listed, not read): `engine.py`
(15,111 bytes), `self_consistency.py`, `cove.py`, `deep_think.py`
(7,323 bytes), `tournament_verifier.py` (pairwise single-elimination over
reasoning paths), `symbolic_verifier.py` (9,641 bytes — SAT truth tables,
solvers, interval bounds), `dspy_optimizer.py`, `rlvr_reasoner.py`,
`rag_engine.py`, `react_engine.py` (Thought-Action-Observation loop),
`repo_intelligence.py` (28,890 bytes), `coala_memory.py`,
`code_agent.py`.

### 3.2 Thought maps with Bayesian belief (`think:src/kosif_think/lanes/reasoning/thought_map.py`)
Verified in code: a pure-Python, zero-dependency engine. Nodes carry a
category (goal, subgoal, hypothesis, evidence, counter-example, invariant,
decision, conclusion), a belief clamped to 0.01–0.99, a status (active /
verified / refuted / pruned), details and metadata, and children with parent
links. The map object manages generation, expansion, Bayesian belief
updating and visualisation (interactive HTML5 canvas, Mermaid `mindmap`
export — the export/visualisation part is README-described; the node/belief
machinery is verified in code). Branch pruning is a first-class operation:
a refuted branch is marked pruned rather than deleted, so the deliberation
history survives.

### 3.3 Multi-agent cyclic graph (README-only, plausible)
The README describes a LangGraph/AutoGen-style state machine with
Supervisor / Researcher / Coder / Critic roles plus MetaGPT-style SOP roles.
The lane listing supports the shape (`multi_agent_graph.py`, `council.py`,
`code_agent.py` exist), but I did not read those files, so whether the
state machine is real or a sketch remains **unverified**. Do not build on
it without a code read.

### 3.4 Honest simulation flags (README-only)
The extractor reports that `LLMRouter` / model clients mark template
results `simulated: true`. I did not verify the flag in code (the
`connectors/models` module it would live in was not listed or read), so
this is **still README-only** — but the *precedent* is worth adopting
regardless: living-pen should label emulated vs model-backed output
explicitly instead of silently faking it. (Living-pen's own engine is
already honest in this sense: deterministic, offline, no model.)

### 3.5 Graphics lane (README-only)
Mermaid architecture diagrams, responsive SVGs, standalone HTML5 Canvas
visualisation widgets. The lane directory exists (`lanes/graphics/`), but
no file inside it was listed or read, so scope and quality are unverified.
It is diagram-oriented, not calligraphic — a reference pattern for
living-pen's canvas/SVG rendering at most.

### 3.6 Office document builders (README-only)
Word/PowerPoint/Excel builders in pure-Python OpenXML (`.docx` headings,
tables, callouts; `.pptx` layouts, speaker notes, themes; `.xlsx` formulas
and financial models). The lane directory exists (`lanes/office/`), no file
was read. Useful only if living-pen ever exports storyboards, calligraphy
workbooks or production sheets as real documents.

### 3.7 Risk gate (`think:src/kosif_think/core/risk_gate.py`, verified in code)
A small, genuinely reusable module: risk levels LOW / MEDIUM / HIGH /
CRITICAL; pattern lists for critical actions (pay/purchase/checkout, OTP,
2FA, card numbers — in English and Arabic), destructive actions (delete,
drop database, format, `rm -rf`, permanent removal — English and Arabic)
and CAPTCHA/bot-checks; an `evaluate_step` that classifies a planned step
from its intent, description, value and target; and a checkpoint
precondition check that raises `CheckpointRequired` (a mandatory human
checkpoint) when approval is missing. WhatsApp-lane steps are
medium-risk by default. This is the most directly portable single file in
the repo for living-pen: the pattern, not the import.

### 3.8 Other core machinery (listed, not read)
`core/planner.py` (18,395 bytes — the largest core file), `dag_engine.py`
(dependency-ordered execution), `executor.py`, `router.py`,
`verifier.py`, `guardrails.py`, `audit.py` (audit logging), `cancellation.py`,
`preflight.py`, `recovery.py`, `memory.py`, `knowledge_graph.py`.
Their existence confirms the orchestration layer is real code, not just a
README; their behaviour is unverified.

## 4. What is NOT relevant (and must stay out)
- Mobile/ADB/iOS control, telephony/SIP/VoIP, WhatsApp automation, desktop
  keystroke automation, cloud-browser anti-bot stealth — all out of scope
  for a pen/drawing engine. The lanes exist (`mobile/`, `telephony/`,
  `ios/`, `computer/`, `browser/`, `whatsapp/`, `voice/`); living-pen
  takes none of them.
- The "104 tests, 100% passing" claim is README-only; `tests/` was never
  listed or counted.
- The open-weights model hub is mentioned in the README and never
  substantiated anywhere I read.

## 5. Reusable patterns — what living-pen should take

| Pattern | Think source | Living-pen application |
|---|---|---|
| **CoVe as the quality loop** | `lanes/reasoning/strategies.py` + `cove.py` | After living-pen drafts a drawing/animation plan, generate verification questions, answer them without seeing the draft, then revise. This is the single highest-value take. |
| **Reflexion (verbal lesson → retry)** | `strategies.py` + `reflexion.py` | When a render/plan fails QA, write the lesson in words and retry with it in context — instead of silently retrying the same prompt. |
| **Self-consistency + entropy** | `strategies.py` + `self_consistency.py` | When several plan variants exist, vote; use entropy as the "ask the user" signal when votes split. |
| **Tree-of-Thoughts BFS with backtracking** | `strategies.py` + `tree_of_thoughts.py` | Explore several scene/composition branches, value them, prune, backtrack — instead of committing to the first composition. |
| **Least-to-most decomposition** | `strategies.py` | Break a complex scene into ordered sub-problems (layout → figures → shading → motion), each feeding the next. |
| **Thought map as scene planner** | `lanes/reasoning/thought_map.py` | Model a composition as a goal tree (scene → shots → strokes) with a belief per node, pruned branches kept as history, Mermaid export for review. |
| **Full call trace** | `strategies.py` `_Trace` | Record every reasoning call (prompt, response, tokens) so a living-pen decision is auditable. Living-pen's deterministic engine already hashes outputs; add the same trace discipline to its planner. |
| **Risk gate + human checkpoint** | `core/risk_gate.py` | Classify planned steps (LOW→CRITICAL, incl. Arabic patterns), raise a checkpoint exception for anything destructive, payment- or credential-adjacent. Mirrors living-pen's existing `--approve-write` gate — generalise it. |
| **Supervisor / Researcher / Coder / Critic roles** | `multi_agent_graph.py` (unverified) | Maps onto a living-pen coordinator team (planner, draftsman, critic) — but verify the file first; do not build on the README claim alone. |
| **Honest `simulated` labelling** | README-only | Label emulated vs model-backed output explicitly in living-pen. |
| **Supervisor/council debate for contested choices** | `council.py`, `tournament_verifier.py` (unverified) | For contested style/composition choices, run a small debate + pairwise tournament instead of a single judgement. Verify before use. |

**What living-pen should NOT take:** the framework itself. Do not import or
vendor `kosif_think` — 12 lanes of device/telephony/browser automation
would bloat a deterministic drawing engine and import an unverified test
suite. Re-implement the strategies above inside living-pen's own
coordinator, in living-pen's own code, at living-pen's scale. The strategy
functions are small, paper-cited and model-client-agnostic; that is what
makes them portable.

## 6. Per-repo deep-read status (thinking set)

| Repo | Status this round | Evidence level |
|---|---|---|
| think | Deep-read (partial) — strategy + thought-map + risk-gate code read in full; `src/` tree listed to lane/core level | Code-verified for the reasoning core; lanes other than reasoning, and `core/` except `risk_gate.py`, listed not read |
| app | Indexed (patterns only) — see §7 | README-level only; no code read; root listing never obtained |
| whatsapp-personal-bridge | Indexed (pattern only) — see §7 | README-level only; no code read |

## 7. Governance patterns — correction and short section

**Correction to the task brief:** the queue / authorisation / kill-switch
pattern does **not** belong to `app`. Nothing in `app`'s staged files
(extractor report, USAGE.md, cross-review) mentions a queue, authorisation
or kill-switch. The pattern belongs to **`whatsapp-personal-bridge`**
(`stage/whatsapp-personal-bridge/docs/USAGE.md`, `docs/cross-reviews/
whatsapp-personal-bridge.md`), and it is README-only there too — its
`src/` was never ported and its README was never fetched. I record it here
under its correct owner so the index does not misattribute it.

**The pattern (whatsapp-personal-bridge, README-only, INDEX-ONLY):**
a token-gated Cloudflare Worker queue for outbound messages — `POST /send`
enqueues a recipient + message, `GET /queue` lets an external executor read
pending messages, `POST /authorize` enables automatic sending in advance,
`POST /stop` is an immediate kill-switch that halts sending and clears the
queue, `GET /status` reports authorisation, executor and queue state. Every
request requires a bearer token; the README warns against putting WhatsApp
tokens or login data in GitHub or Cloudflare. Honest scope limit: the Worker
alone cannot drive a WhatsApp Web session — it needs a separate always-on
executor (Playwright browser) or the official WhatsApp Cloud API.

**What living-pen should take:** the *design* only — a token-gated queue
with pre-authorisation, a status endpoint and a kill-switch that clears the
queue — as the reference for any future outbound-notification/delivery
feature. Living-pen must never hold messaging credentials, and the bridge
must stay a separate service. Do not copy its code (none was verified).

**App itself (`kosif199022-jpg/app`, Basma Studio):** an Arabic-first AI
video-editing / motion-graphics app whose current editor lives mainly in a
single `index.html` over 1 MB (README-derived, root listing 429-blocked, so
unverified). Its patterns-only value is different: a Vite server-side proxy
for Gemini/Claude (`/api/gemini/*`, `/api/anthropic/*`) with server-side
secrets, a local media-extraction helper (`basma_media.py`, port 8771,
optional yt-dlp / gallery-dl), and a read-only integration-status page
(`integration-status.html`) for safe config/connectivity checks without
exposing keys. Plus a security warning (unverified, README-reported): prior
commits tracked a `.env.local` with real credentials that must be rotated
and purged from history — no secret file or history was fetched, opened or
copied by anyone in this build, and none should be. Verdict for app:
BLOCKED, provisional INDEX-ONLY (patterns only, no code).
