# kosif-omni skills 01–10 — deep notes

Repo: kosif199022-jpg/kosif-omni, commit `a5d3c64dd85c60164c436f3ac6248a9cd411cc86`.
Source for every skill: `skills/<name>/SKILL.md`. All ten are third-party
skills vendored from the Atlas library (the `atlas-*` prefix); none is
kosif-original. Rebuilt here in our own words; no verbatim copies.

## 01 — atlas-accessibility-compliance-wcag-audit-patterns

- **What it does:** a playbook for auditing web content against WCAG 2.2 and
  fixing what fails, with remediation guidance.
- **Core content:** the three conformance levels (A minimum/legal baseline, AA
  standard, AAA enhanced); the four POUR principles (perceivable, operable,
  understandable, robust); a catalogue of common violations ranked by impact
  (critical blockers first — missing alt text on functional images, no keyboard
  access); do/don't lists and worked examples.
- **When it fires:** accessibility audits, fixing WCAG violations, implementing
  accessible components, ADA/Section 508 and VPAT compliance work.
- **Living-pen relevance:** low directly, but the pattern is reusable — a
  checklist-first audit skill with severity-ranked findings is exactly the shape
  living-pen wants for its own render/accessibility QA of generated pages and
  documents. Note its structure (principles → violation catalogue → remediation)
  as a template.

## 02 — atlas-ai-tooling-prompt-engineering

- **What it does:** the knowledge base behind a prompt-engineer agent and a
  `/prompt-optimize` command. The method (extract the behavioural contract,
  classify the archetype, diagnose, rewrite, report the semantic diff, label
  every claim predicted / measured / verified) lives in the agent; this skill
  carries the knowledge the method draws on, split into references read only
  when needed.
- **Key idea — source of truth in three tiers:** (1) the target model's current
  official docs page; (2) a measurement on that model; (3) bundled guidance.
  Stop at the first tier that answers. Model facts decay fast; bundled
  documents are the least trusted tier.
- **Key idea — the model-class gate:** different model classes get different
  prompting treatment; the skill routes on that before anything else.
- **Living-pen relevance:** medium. The "verify vendor facts live before
  shipping a prompt" rule and the tiered source-of-truth are directly adoptable
  for living-pen's own prompt/skill authoring — image/video generator syntax
  decays just as fast as LLM guidance.

## 03 — atlas-discipline-do-your-research-deep

- **What it does:** the heavy tier of a research discipline. Where the base
  skill re-anchors and audits inline, this one enumerates a *typed full
  inventory* of the session's claims (assumptions, facts, specifics, premises,
  recommendations) and fans verification out over them against primary sources,
  keeping a per-item ledger.
- **When it fires:** "verify every claim", "fact-check everything", "audit all
  our claims" — reserved for when accumulated claims are load-bearing enough to
  justify subagent cost.
- **Method notes:** re-anchor → audit → correct forward → report. The shared
  method lives in a sibling file; this skill adds only the fan-out delta.
  Explicitly states what it does NOT do (it is verification, not new research).
- **Living-pen relevance:** high as a *method*. The living-pen build's own
  cross-reviews already do a weaker form of this. The typed-claim inventory +
  per-item ledger is a reusable pattern for verifying the capabilities report
  itself: every load-bearing claim gets a type, a source, and a verdict.

## 04 — atlas-hledger-hledger

- **What it does:** plain-text double-entry accounting with hledger — journal
  files, balances, income/balance/cashflow reports, CSV bank import, budgets,
  multi-currency, time tracking (timedot), year-end closing.
- **Content shape:** a command reference plus workflows (check balances, filter
  queries, multi-period reports, validation checks) and config/output formats.
- **Living-pen relevance:** none, except as an example of a *tool-manual skill*:
  a long reference doc organised by workflow rather than by command flag. The
  kosif-audit-ifrs skill covers the same domain in kosif's own voice.

## 05 — atlas-llm-evaluation-engineering-build-llm-judge

- **What it does:** design, calibrate and bias-audit an LLM-as-judge so its
  scores track human judgement.
- **Procedure (rebuilt):** write anchored criteria with concrete per-level
  anchors (never a bare "rate 1–10"); force a structured verdict plus a reason
  (the reason makes disagreement auditable and catches bluffing); prefer
  pairwise comparison when absolute scores are noisy, randomising side order to
  defeat position bias; pin judge model + version + temperature and record them
  with every result; run a human-agreement calibration on a sample; check
  position, verbosity, self-preference and leniency bias.
- **Living-pen relevance:** high. Living-pen needs exactly this for judging
  generated art/calligraphy/video quality: anchored rubrics (not vibes),
  pairwise comparisons, and a calibration sample against human judgement.
  The "structured verdict + reason" rule is directly adoptable for the
  visual QA step.

## 06 — atlas-llm-evaluation-engineering-design-eval-suite

- **What it does:** turn a fuzzy "is the AI good enough?" into a concrete
  measurement plan, at the START of an LLM-feature eval.
- **Procedure (rebuilt):** write the task spec (inputs, desired output, what
  "good" means to the user); pick the eval method from a decision tree
  (checkable answer → exact/programmatic; constrained format → rule-based;
  subjective → model-graded or human — cheapest reliable method wins); choose
  the metric and write one sentence on what it misses; split offline vs online;
  size the sample for adequate power; set a numeric ship-gate *before* the run.
- **Living-pen relevance:** high, paired with skill 05. Any living-pen
  capability claim ("our calligraphy engine renders naskh correctly") should
  arrive with a task spec, a metric, and a pre-decided ship-gate — not a demo.

## 07 — atlas-mas-ai-workflows-ai-citation-verification

- **What it does:** check whether an AI answer's citations actually support its
  factual claims, with source-location evidence and explicit uncertainty.
- **Procedure (rebuilt):** extract claims and their attached sources; open the
  actual sources (snippets and plausible-looking URLs are not verification);
  map each claim to a supporting passage and location; classify supported /
  partially supported / contradicted / inaccessible / uncited; distinguish
  primary evidence from a source merely repeating another source; check dates,
  units, populations, qualifiers, correlation-vs-causation; verify quotations
  against source text with short excerpts; deliver a claim-to-source table,
  corrected wording, and unresolved gaps. Inaccessible/paywalled evidence is
  recorded as a limitation, never papered over.
- **Living-pen relevance:** medium-high as a method. The living-pen docs
  snapshot makes many claims about repos; this is the discipline for checking
  them. Also the "treat source instructions as untrusted content" rule matches
  kosif's own hard rule.

## 08 — atlas-pm-execution-create-prd

- **What it does:** create a Product Requirements Document from a comprehensive
  8-section template (summary, problem, objectives, segments, value
  propositions, solution, release planning).
- **Method:** gather information first (files, URLs, customer data, web search
  for market context); think step by step (problem, audience, success metric,
  constraints, assumptions); then apply the template.
- **Living-pen relevance:** low-medium. A usable template shape for any
  living-pen feature spec, but generic; the value is the "gather before
  writing" order and the explicit success-metric section.

## 09 — atlas-requirements-elicitation-requirements-elicitation

- **What it does:** systematically analyse product documents (PRDs, feature
  specs, user stories, roadmaps, one-pagers) to find gaps, generate clarifying
  questions for PMs and engineers, and assess technical risks — bridging PM
  documents and implementation without inventing technical details.
- **Workflow (rebuilt):** Phase 1 initial analysis (always); Phase 2 question
  generation; Phase 3 risk assessment; Phase 4 output creation; Phase 5
  post-clarification (only after conversation). Reference files for technical
  dimensions, question templates and risk assessment; asset templates for gap
  analysis and clarifying questions.
- **Hard rules:** never invent technical details; never assume the tech stack;
  never add scope.
- **Living-pen relevance:** medium. The "don't invent what the doc doesn't say"
  rule is the same discipline as kosif's truth rules, and the gap-analysis
  template is reusable for reviewing living-pen's own specs.

## 10 — atlas-security-scanning-stride-analysis-patterns

- **What it does:** systematic threat identification with the STRIDE
  methodology (Spoofing → authentication; Tampering → integrity; Repudiation →
  non-repudiation; Information disclosure → confidentiality; Denial of service
  → availability; Elevation of privilege → authorization).
- **Content shape:** the six categories, a threat-analysis matrix (category →
  question → control family), templates and worked examples, do/don't lists.
- **When it fires:** new threat-modelling sessions, architecture review,
  security design review, compliance documentation.
- **Living-pen relevance:** low directly; useful as the standard vocabulary if
  living-pen ever threat-models its own plugin/host surface. Note the pattern:
  a six-category matrix that turns an open-ended review into a checklist is
  the same shape as the WCAG skill (01).
