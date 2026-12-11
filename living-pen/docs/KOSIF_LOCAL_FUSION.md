# Local KOSIF fusion bridge

This additive bridge calls an explicitly selected, trusted local Red Rose checkout. It never downloads or installs tools, copies private source, or executes a command from a receipt. The source checkout and its dependencies remain the owner's responsibility. No private media, databases, fonts or restricted material are transferred.

From the standalone repo's engine directory, using the approved Python environment:

```
python rose.py pen kosif-fusion audit --source PATH_TO_RED_ROSE_CHECKOUT
python rose.py pen kosif-fusion lesson --source PATH_TO_RED_ROSE_CHECKOUT --lesson camera --frames 72 --approve-write
python rose.py pen kosif-fusion dua-check --source PATH_TO_RED_ROSE_CHECKOUT --job LOCAL_JOB.json
python rose.py pen kosif-fusion evidence --workspace APPROVED_LOCAL_WORKSPACE --manifest LOCAL_FRESH_RUNS.json
```

The audit compares both live capability registries and 22 selected source features. File presence and ready flags do not establish execution. The lesson route executes the original source language lesson with bounded frames and an exclusive temporary output, validates native flags, variation and curve digest, and returns JSON. The dua route uses the source's original mandatory preflight, not a replacement gate. A passed gate is not visual QA or rights approval. Evidence verifies only program and artifact hashes under the approved workspace; it never runs manifest commands or certifies engine identity or scene contribution.

Windows comparison (2026-12-03): 78 shared registry IDs, 78 ready flags on each with the installed dependencies, 14 of 22 selected features absent in standalone (dua playbook/gate/fast/outro/audio, couple motion, font shaping, montage, motion capture/replay, metacognition, knowledge, source preflight, studio). 15 of 22 tool names on PATH; this is not 173-engine qualification. The historical 16 fresh production receipts matched program/artifact hashes, not a new production run. Eight focused tests passed locally. The original camera exercise produced 72 samples through the bridge. More source adapters, rights-reviewed migration, integration and per-engine execution remain required. Preserve the restrained Arabic typography policy and use the current source playbook for approved dua-specific work.
