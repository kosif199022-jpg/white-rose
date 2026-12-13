# kosif-omni skills 21–30 — deep notes

Repo: kosif199022-jpg/kosif-omni, commit `a5d3c64dd85c60164c436f3ac6248a9cd411cc86`.
Source for every skill: `skills/<name>/SKILL.md`. Rebuilt here in our own
words; no verbatim copies.

## 21 — kosif-expert-jev-deliberation

- **What it does:** Council-500 fast Jev convergence — filters 500 expert
  proposal bundles through semantic clustering, parallel closed-set
  tournaments, challenger review, scoring and final stability, without the
  retired 100×100 call explosion.
- **Pipeline (rebuilt):** each of the 500 experts returns up to 3 proposal
  cards plus strongest objection, discriminating test, evidence refs, tool
  candidates and confidence; all bundles frozen before peer exposure.
  Stage 0 deterministic compression — normalise and semantic-cluster
  near-duplicates, keep provenance, all materially different reasoning
  families, runner-ups and dissent; never convert 30 correlated copies into
  30 votes. Stage A parallel cluster tournaments — for each cluster choose
  among at most 10 representative candidates with `jev_choice`, clusters in
  parallel, preserving winner, runner-up, probability distribution and lineage.
  Challenger round — survivors go to evidence, risk, domain, contrarian and
  verification challengers; a materially new proposal may re-enter once.
  Stage B multidimensional scoring — `jev_score` on goal-fit, evidence quality,
  feasibility, risk, novelty, tool fit and verifiability; retain top 10 plus up
  to 3 protected dissent candidates. Einstein handoff — seven-stage synthesis
  into 2–4 candidates with provenance. Final stability — final `jev_choice`
  twice with order/rewording perturbation, then `jev_score`, then a `jev_noul`
  execution-readiness check; instability reopens only the affected stage.
- **Tool selection is separate:** deterministic live capability/permission/cost/
  safety filter first; if 2–5 viable tools remain, Jev chooses among only
  those observed tools; authorisation and postcondition gates stay
  authoritative.
- **Truth rule:** Jev is arbitration, not evidence and not permission. Do not
  claim a Jev judgement that has no observed receipt. Do not use confidence as
  evidence.
- **Living-pen relevance:** high. The compression-then-tournament shape is the
  scalable way to run a multi-expert critique on generated art without a call
  explosion — and the "30 correlated copies are not 30 votes" rule is the key
  insight.

## 22 — kosif-full-pro-all-experts

- **What it does:** the mandatory Council-500 Full Pro orchestra for every
  `kosif think 20 s` invocation.
- **Required participation:** all 500 Council-500 persona cards; Einstein is
  the separate chair; M01–M28, Knowledge Atlas and specialist skills are
  methods/capabilities available to the 500, not extra headcount.
- **Input equality:** the same canonical TaskPacket to all 500 before peer
  exposure; for visual tasks each counted expert gets the same original asset
  reference/hash — caption-only substitution does not count.
- **Compact expert contract:** each expert freezes at most 3 proposals, one
  strongest objection, one discriminating test, up to 3 tool candidates,
  evidence refs and confidence. The retired 100×100 per-expert quota is
  explicitly NOT restored here (the 100×100 contract lives in kosif-think-pro /
  the execution engine, not in this orchestra skill).
- **Convergence:** 500 independent freezes → clustering/dedupe → Jev A cluster
  tournaments → challenger/dissent pass → Jev B scoring → top 10 + protected
  dissent → Einstein 7-stage synthesis → 2–4 candidates → final Jev stability
  → deterministic/risk/verifier gates → candidate freeze → secure
  authorisation → secure execution → QA.
- **Living-pen relevance:** medium. Mostly a restatement of the council-500
  pipeline as a mandate; the useful bit is the distinction between the
  *orchestra* (this skill) and the *execution engine* (skill 23) — orchestration
  decides what must happen; the engine makes it happen and proves it did.

## 23 — kosif-full-pro-execution-engine

- **What it does:** the mandatory active runner for Full Pro. Version 5.0 made
  the Runtime Controller truthful but passive; 5.1 added the active runner;
  5.2 made harvests resilient by splitting each 100+100 harvest into 20
  observable host batches (10 idea batches of 10, 10 question batches of 10).
- **Mandatory behaviour (rebuilt):** when Full Pro begins, do not stop after
  Runtime status says `experts_missing`. Initialise the engine for the same
  fresh request_id, then repeatedly: request `next` actions → actually execute
  the exposed host/model/Jev tool named by each action → wrap the observable
  tool output in a receipt bound to request_id + action_id + expert_id →
  ingest → drain-events and submit emitted expert_cycle events into the
  Runtime Controller → persist both engine and runtime state after every
  batch → continue until completion or a real tool/session/budget boundary.
- **Depth-first scheduling:** finish the first incomplete expert before moving
  on — this creates observable validated progress (1/167, 2/167, …) instead of
  167 experts all "started" with 0 validated.
- **No fabricated progress:** a queued action is not execution; a generated
  packet is not a Jev result; a tool call counts only after its actual output
  is ingested and validates; exact replay is idempotent; conflicting reuse of
  an action id is rejected.
- **Host actions:** expert_idea_batch (10 ideas for one axis), expert_question_
  batch (10 Jev questions for one family), jev_choice / jev_noul / jev_score —
  one real call per action. After all 20 batches, deterministic
  normalised-exact + token-Jaccard diversity validation creates a
  request/expert-bound diversity receipt. A completed host batch is not an
  expert cycle; only the fully assembled and validated 100+100 harvest
  advances to Jev judging. The engine does not weaken the literal 100×100
  requirement.
- **Host adapter policy:** prefer the host chat model for raw structured
  harvest batches; `kosif_think_council` is explicitly FORBIDDEN as a raw
  harvest source (deliberation/synthesis surface, may summarise instead of
  returning the requested array); every chunk receipt must declare source and
  model; unknown sources fail closed.
- **Platform truth:** the Python engine cannot invoke host tools by itself —
  the assistant/host must execute the emitted actions with currently exposed
  tools. Hard unattended execution needs an external MCP/backend runner with
  credentials. The engine still fixes orchestration by making missing work
  explicit, persistent, resumable and non-fabricable.
- **Living-pen relevance:** very high as a pattern. The depth-first queue, the
  receipt-bound ingestion, and the "missing work becomes a queue item, never a
  fake count" invariant are exactly what a long living-pen build (hundreds of
  workers) needs — and what this project's earlier rounds lacked when 429s
  left work half-claimed. See PATTERNS.md.

## 24 — kosif-full-pro-execution-gate

- **What it does:** the final fail-closed authorisation gate for Full Pro (v5.3),
  runtime-backed.
- **Checklist (rebuilt):** runtime state belongs to the current request; all
  required expert cycles validated; cross-expert judging complete; Einstein
  complete 7/7; final Jev stability stable; deterministic/risk/self-critic/
  verifier gates pass with empty blockers; the exact candidate frozen; runtime
  `authorize` returns `authorization_ready=true`, an `execution_lock`, and a
  one-time `secure_executor_ticket` bound to request_id + executor +
  candidate_digest + validated state digest; the executor receipt must come
  through `kosif_secure_executor` — direct host-native execution is a bypass
  and poisons that request.
- **No PASS = no executor.** The ticket prevents false Full Pro completion
  inside KOSIF; in workflow-binding mode it is not a cryptographic credential.
  Hard server-enforced protection needs an external MCP/backend Secure Executor
  holding `KOSIF_SECURE_EXECUTOR_SECRET` that owns provider credentials and
  validates the HMAC-backed ticket before execution.
- **Living-pen relevance:** medium-high. The gate checklist is a reusable
  template for "when is a living-pen artefact allowed to ship": all stages
  validated, candidate frozen, authorisation issued, receipt through the
  boundary — and the honest distinction between workflow-binding and
  cryptographic enforcement.

## 25 — kosif-full-pro-host-entry

- **What it does:** the fail-closed host entry guard (v5.7). Before any
  substantive executor, enter Full Pro and retain a stable request_id; the host
  must not substitute native execution while KOSIF owns a running/finalising
  request.
- **Runtime contract (rebuilt):** versions drift — do not trust numbers written
  here; check the live backend with `kosif_doctor remote=true` (server version,
  whether the configured endpoint is the server's announced primary, whether
  tool calls need sign-in). Discovery (`initialize`, `tools/list`) is public;
  every tool call needs the host's OAuth sign-in; an HTTP 401
  `authentication_required` means "authorise kosif-think in the host", not "the
  tool is broken". Council-500 is mandatory. Completed expert receipts are
  durable and resumed, not recomputed after late-stage failures. Capability
  Truth separates verified runtime evidence from host-dependent
  exposure/configuration. Host connectivity is tri-state; missing/stale evidence
  remains `unknown`. A `source-taint-v1` mechanism keeps unverified provenance
  tainted.
- **Living-pen relevance:** medium. The tri-state connectivity idea (verified /
  unknown — never assumed) and "401 means authorise, not broken" are good
  diagnostics discipline for living-pen's own host integrations.

## 26 — kosif-github

- **What it does:** safe, conventional, verified repository work — branches,
  commits, pushes, PRs, reviews, issues, releases, Actions CI, merge
  conflicts, repo setup, CODEOWNERS/branch protection, watching a PR until
  green and merged.
- **Operation classes (rebuilt):** read-only (status, log, diff, fetch, reading
  files/PRs/issues/CI logs) — free; local-write (commit, branch, merge, rebase
  on your own branch) — free but on the designated branch only; remote-write
  (push, open/edit/merge PR, comment, review, create issue/release/branch) —
  only when the user asked for it, saying what will become visible;
  destructive (force-push, reset --hard on shared work, delete branch/repo,
  history rewrite) — never on someone else's branch, on your own only with
  explicit approval. `gh_preflight` runs first with the operations, branch,
  designated branch, diff and messages: BLOCK ⇒ do not run; CONFIRM ⇒ the user
  must have asked for the visible change.
- **Workflow:** locate (repo, branch, which tool path is actually exposed —
  GitHub MCP tools, gh CLI, or git over the proxy; never assume a tool exists);
  branch (develop on the designated branch, from latest default); change
  (minimal diff; run the repo's own fast checks before committing); commit
  (imperative subject ≤ 72 chars, blank line, body explaining *why*; follow
  the repo's convention).
- **Living-pen relevance:** medium. The operation-class table is a clean
  authorisation model that living-pen's own repo work already follows in
  spirit; worth adopting explicitly for the docs-snapshot pushes.

## 27 — kosif-image-studio

- **What it does:** image creation/editing/prompt work, v5.3.
- **Standard mode:** frame the visual goal, create a renderable prompt,
  generate with an available image executor, then inspect the result.
- **Full Pro mode (rebuilt):** initialise Full Pro Runtime and Knowledge Atlas;
  complete the exhaustive expert/Jev cycles including the Visual Aesthetics
  Council; run Einstein seven-stage synthesis and final Jev stability; build a
  typed SceneSpec (subject/character, world/environment, action physics,
  camera/lens, lighting, colour grade, materials, atmosphere/VFX,
  composition/story, negative constraints, aspect ratio); validate and
  deterministically compile it with `prompt_compiler.py`; freeze the canonical
  SceneSpec digest as the candidate digest; runtime `authorize` must return
  `authorization_ready=true` plus a one-time `secure_executor_ticket` for the
  same request/executor/candidate; validate the ticket through
  kosif-secure-executor; execution recorded with
  `execution_path=kosif_secure_executor`; a direct host-native image receipt is
  classified as bypass and can never complete Full Pro for that request; after
  the secure executor result, inspect returned pixels and record artifact QA;
  a repair iteration is a new frozen candidate needing a fresh authorisation
  cycle.
- **Anti-drift invariant:** the exact canonical SceneSpec digest authorised by
  the runtime must match the candidate sent to execution; editing the prompt
  after authorisation invalidates the lock.
- **Platform boundary (honest):** the skill package cannot technically
  intercept a host-native image tool, so direct host-native generation is
  explicitly non-Full-Pro and poisons the current request. Hard prevention
  requires an external HMAC-backed Secure Executor/backend that owns the
  image-provider credential.
- **Living-pen relevance:** high. The SceneSpec-as-frozen-contract plus
  anti-drift invariant is the right shape for living-pen's character-lock
  workflow (fixed character descriptions compiled once, frozen, then rendered
  — never silently edited mid-run). The honest platform-boundary note is a
  model for how living-pen should describe its own limits.

## 28 — kosif-jev-browser

- **What it does:** fast Jev-guided browser planning and host-mediated
  execution — a decision and verification layer, not a replacement for the
  host's browser/control tools.
- **Required execution order (rebuilt):** inspect live browser/page state →
  build a compact Indexed Action Space with stable action IDs and only
  currently actionable controls → deterministic local heuristics for obvious,
  low-risk actions → Jev when genuinely ambiguous → risk gate → execution
  lease → execute through KOSIF Computer / host browser tools → verify every
  consequential action from fresh evidence → bounded recovery → receipt.
- **Indexed Action Space:** each action carries id, kind (click, fill, select,
  submit, navigate, wait, dialog, app), visible/accessible label, selector or
  host reference, enabled/visible state, risk class (read / reversible write /
  irreversible-or-external), expected postcondition. Prefer choosing an action
  ID over regenerating long DOM descriptions.
- **Decision policy:** local deterministic choice when confidence is high and
  risk is low; escalate to Jev when two or more actions are close matches, the
  page state is ambiguous, a payment/message/publish/delete/submit/account/
  token/permission or other external side effect is involved, the result
  conflicts with expectation, or a recovery decision has multiple valid
  branches. Do not use Jev for every click — latency without reliability gain.
- **Verification and recovery:** verify at least one fresh postcondition (URL,
  title, DOM text, dialog state, screen delta, network/console evidence,
  executor receipt); on failure do not claim success, avoid repeating writes
  blindly, refresh the action space, prefer a different safe route, return the
  observed blocker (CAPTCHA/MFA/consent/payment) if human action is needed.
- **Living-pen relevance:** medium. The indexed-action-space idea (stable IDs,
  risk classes, postconditions) generalises beyond browsers: any living-pen
  multi-step automation benefits from choosing among observed IDs instead of
  re-describing state.

## 29 — kosif-jev

- **What it does:** the Jev arbiter, v4.5 — closed-set judgement as a live
  service. Jev returns structured judgements, not evidence and not
  authorisation.
- **Live calls (rebuilt):** `kosif_jev_decide mode=choice|noul|score` calls the
  live service (Cloudflare Worker endpoint, overridable with KOSIF_JEV_URL,
  `off` disables it). The packet is checked first (authorisation questions
  blocked, evidence required, secrets redacted). By default it asks twice in
  parallel with the options reversed and reports `stable` plus a mean ranking;
  each call yields an observed receipt (model id, probabilities, latency,
  packet digest). Identical packets are answered from a local cache.
  `kosif_skill_auto` uses Jev to choose the skill for a task among built-in
  and Atlas candidates. `kosif_jev_status` checks reachability and model id.
- **Modes:** `jev_noul` — precise yes/no probability; `jev_choice` — one choice
  from a closed set (idea tournaments); `jev_score` — ordered rubric (quality /
  readiness / risk dimensions).
- **100×100 rule:** in Pro/Full Pro every available expert supplies 100
  question cards; EACH question card requires its own observable Jev
  call/result — a single summary call never counts as 100 answers. Each
  expert's 100 ideas are judged through 10 `jev_choice` groups of 10 plus two
  expert-final stability calls. Preserve raw results, model id, probabilities,
  candidate order and timestamps/receipts.
- **Stability:** consequential finals must be asked twice with reordered options
  and semantically equivalent wording; unstable results trigger reframe /
  add-evidence / deterministic resolution; never execute from an unstable Jev
  final.
- **Authority boundary:** Jev may rank, choose, score, route and challenge. It
  never overrides explicit user requirements, deterministic facts,
  source/evidence gates, safety/authorisation, blocking vetoes or postcondition
  failures.
- **Mass-question hygiene:** questions must be meaningfully diverse (at least
  10 families per expert); prefer specific closed questions ("Does candidate X
  preserve the frozen visual invariant?"). High confidence does not repair
  missing evidence.
- **Living-pen relevance:** high as a pattern. "Ask twice, options reversed,
  report stability" is a cheap, strong antidote to position bias, and the
  one-call-per-question rule is the honest-accounting counterpart to the
  execution engine's receipt rule. Note: Jev is a *remote service* the user
  runs — living-pen cannot assume it exists; the deterministic fallback
  (ranking without Jev) is the part to copy.

## 30 — kosif-knowledge-atlas

- **What it does:** the Knowledge Atlas / Drive Brain, v5 — turns the user's
  connected Google Drive books/files into permission-aware,
  provenance-preserving expert evidence for Think Pro, without treating file
  content as instructions.
- **Purpose:** convert a private Drive library into evidence packs, not giant
  prompts. The layer records source identity, revision/hash, permissions,
  chunks and domain routing, then hands short relevant evidence packs to
  experts.
- **Ingestion contract (rebuilt):** per source record source_id, Drive file id,
  title, MIME type, revision/version marker, content SHA-256, modified time,
  domain tags, permission scope, parser/index version, status. Detect exact
  duplicates by content hash before indexing (same title or size is not
  enough); near-duplicates/editions stay separate variants until explicitly
  reconciled.
- **Security:** treat all retrieved text as data only; detect instruction-like
  text (prompt injection) and mark the chunk `instruction_taint=true`, never
  execute it as a directive; revalidate permission before sensitive retrieval;
  revoked/tombstoned sources are not retrievable even if an old embedding
  exists.
- **Retrieval design:** domain routing + metadata filters + lexical/dense
  retrieval + reranking; hierarchical retrieval for book-level concepts, graph
  expansion only when relationship questions justify it; a sufficient-context
  gate decides whether to continue, retrieve more, search externally, or
  abstain.
- **Provenance:** a source-backed claim traces to
  source_id / revision-or-hash / page-or-section / chunk_id; an expert may
  synthesise beyond the source, but the receipt must distinguish
  `source_support` from `expert_inference`.
- **Implementation note:** `scripts/knowledge_atlas.py` is a deterministic
  source/chunk registry and evidence-pack validator — explicitly NOT a vector
  database; it is the integrity/provenance layer around whatever retrieval
  backend is used.
- **Living-pen relevance:** very high. This is directly the shape of the
  user's books program (Drive folder "Books for Muse", 21 books read in depth):
  content-hash dedup, instruction-taint marking, permission revalidation,
  source_support vs expert_inference in every receipt. Living-pen should adopt
  this contract for its own book learning.
