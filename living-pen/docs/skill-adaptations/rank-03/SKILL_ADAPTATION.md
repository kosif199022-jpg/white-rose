# Skill Adaptation — rank 03: accounting-ifrs-journal

- **Source skill:** `accounting-ifrs-journal` (superskill 85, v1.2.0) — المحاسبة والقيود وIFRS
- **Source file:** `SOURCE_SKILL.md` (verbatim fetch from `kosif199022-jpg/100-superskills`, branch `main`, path `skills/accounting-ifrs-journal/SKILL.md`)
- **Verdict:** almost nothing in its subject matter transfers to Living Pen; its *working discipline* transfers well.

## What does NOT transfer

The core of the skill is accounting: journal entries (debit/credit), IFRS 15 revenue recognition, IFRS 16 leases, provisions, VAT, and bank reconciliation. None of that is drawing or animation. Living Pen should not import IFRS rules, account charts, or tax treatment, and should not present itself as an accounting tool on the strength of this skill.

## What DOES transfer — discipline, not domain

1. **Analyse before executing.** The skill's pipeline starts by analysing the transaction and naming the governing standard before writing any entry. Living Pen equivalent: analyse the scene/shot first — what is being drawn, for whom, what counts as success, what inputs are untrusted — before any stroke is made.
2. **Quality gates before delivery.** "No delivery before passing the gates" maps directly: every frame/timing/amount is computed by code, never guessed; every claim has evidence; every "done" has a checkable output. For Living Pen: no video/scene ships until its frame count, timing, and typography checks pass.
3. **A journal / ledger for the work.** The skill's outputs (`journal.md`, `ledger-check.json`, `reconciliation.md`) suggest a Living Pen session ledger: a stroke/scene journal (what was drawn, when, in what order), a machine-checkable ledger (planned vs. rendered frames, durations, layers), and a reconciliation sheet listing pending/unmatched items (e.g. storyboard shots not yet rendered, text not yet placed) with settlement actions.
4. **Reconciliation as a habit.** Bank reconciliation — list pending items in a table, write settlement entries, verify totals — becomes: reconcile the storyboard against the rendered output, item by item, and do not call a scene complete while items are still pending.
5. **Separate tracks, stated explicitly.** The skill keeps the tax entry separate from the main entry. Living Pen equivalent: keep typography/text, drawing strokes, and audio as separate, separately checkable tracks/layers rather than blurring them into one pass.
6. **Precise Arabic, Arabic in → Arabic out.** The skill insists on accurate Arabic accounting terms and on answering in Arabic when addressed in Arabic. That is already a Living Pen core value: Arabic-first typography and terminology, exact rather than approximate.
7. **External actions stop at the user.** Publishing, sending, paying, or deleting wait for the user — the same boundary Living Pen keeps for publishing or sharing finished work.

## Concrete borrowings for Living Pen

- A per-project `journal.md`-style scene log and a `ledger-check.json`-style machine-checkable manifest (frames, durations, layers, assets used).
- A "pending items" reconciliation table at the end of each render pass.
- The gate checklist, adapted: timings computed by code; Arabic text verified glyph-by-glyph; no delivery with unmatched storyboard items.

## Bottom line

Do not adapt the accounting content. Adopt the skill's rigour: think first, log everything in a checkable ledger, reconcile plan against output, gate delivery on verification, and keep Arabic precise.
