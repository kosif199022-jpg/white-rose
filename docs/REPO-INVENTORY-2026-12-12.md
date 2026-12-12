# جرد مستودعات المالك ونقل قدراتها إلى الوردة البيضاء — 2026-12-12

أمر المالك: «اعمل جرد لكل المستودعات وانقل كل قدراتها للورد البيضاء وادمجها للمين فورا» ثم «ادمج كل حاجة بدون اي قيود». النتيجة: 29 مستودعًا جُردت (قائمة GitHub الحية user:kosif199022-jpg)، القدرات 311 ← 323 (motionpack+truedoc من دلتا القلم + 10 من هذا الجرد). حدود باقية فقط: أسرار/مفاتيح/.env (وجودها فقط، لا قيم)، مواد طرف ثالث محمية (نصوص كتب/صفحات ممسوحة — حُوّلت لقواعد وأفكار سابقًا، قوالب طرف ثالث)، كود copyleft لطرف ثالث (عقد فقط). ملحوظة تشغيلية: GitHub connector رد HTTP 429 أثناء الجرد فتوقفت القراءات الحية؛ النقل الحرفي لمحتوى مستودعات المالك مؤجل لتشغيل لاحق عند عودة الحصة، وما نُفذ الآن إعادة تنفيذ + نقل حرفي لملفات مجسات/إيصالات القلم وrose_direct_v71 الأصلية.

## Cluster A
# Cluster A — audit/finance/reader inventory sweep (2026-12-12)

Staging only. Nothing in `~/workspace/white-rose/` was edited.
Owner update 2026-12-12 08:44 («ادمج كل حاجة بدون اي قيود») noted:
literal transfer from the owner's own repos is authorized. In this run
GitHub returned **HTTP 429 (hard stop)** after the first repos, so no
further GitHub requests were made and no literal code could be fetched;
the three modules below are therefore marked **re-implemented**, not
literal-merged, for that operational reason only — not a policy hold.
A follow-up run with GitHub quota can literal-merge own-repo
docs/assets/examples on top.

## Inventory (owner kosif199022-jpg)

HEAD "verified" = `list_commits` this run; "pinned" = SHA from
`docs/CAPABILITY-SOURCE-MAP.json`, not live-verified (429).
Licence: no LICENSE file was seen in the root listings obtained and
the source map records none — licence **unverified** for all ten;
they are the owner's own repos and literal transfer is
owner-authorized per the update above. Third-party material inside
them (book text, TTS voices, standards text) remains excluded.

| Repo | HEAD | Capabilities (contract) | Already in White Rose | Gap |
|---|---|---|---|---|
| mafateeh-al-tharwa | a182735f verified 2026-08-23 | book reader (seek/search/annotations), PDF text, audio ambience/mix/waveform, wave alignment, materiality, TTS audiobook generation | reader.*, pdf_text, wave_align (±6s), wave_exact (PCM-identical), materiality | TTS (no local engine — excluded); precise alignment of sample-changed recordings (wave_align envelope correlation already covers the local contract) |
| mafateeh-al-tharwa2 | fc851866 verified 2026-08-15 | older narrower deploy snapshot of v1 (Next.js/Drizzle app/, build/, db/) | reader.seek/search, audio.mix_wav | none transferable beyond v1; Piper/Gemini TTS + external services only |
| - (dash, ALTAREEQ) | a48db7e9 verified 2026-08-24 | clean-room accounting: trial balance, reconcile, rollforward, period close, chart tree | audit.trial_balance/reconcile/rollforward, period_close, coa_map (name mapping) | **account tree validation + rollup** → implemented `accttree` |
| moon | 52baec7a verified 2026-09-02 | professional audit file: trial balance, sampling, journal flags, rollforward, materiality, risk | audit.*, audit_controls (sample/journal_flags), materiality | **audit risk model** → implemented `auditrisk` |
| kosif-audit-studio | 60352af4 verified 2026-10-11 | audit studio: sampling, provenance, rollforward, materiality, reference registry, tenant guard | audit.sample/provenance/rollforward/materiality, permission_log | full professional standards text (third-party — excluded, contract only); risk model covered by `auditrisk` |
| smart-trial-balance-review | 9b646fd7 pinned | trial-balance review, COA mapping (js/mapping.js), composite analysis | audit.trial_balance/reconcile/rollforward, coa_map | **composite analysis** → implemented `tbtrend` |
| kosif-audit-pro | 1be540e2 pinned | reviewer board, journal flags, provenance, approval/delegation | audit.journal_flags/provenance, approval_board | external board-system integration (excluded) |
| new | e0a0cc35 pinned | planning documents only on main, no code (per source map; investor site lives on gh-pages, another session) | — | nothing transferable |
| see | 43ba3a9e pinned | evidence model, evidence–finding graph, permission-scoped evidence upload, audit-board paths | evidence_bundle, permission_log, audit.provenance | board paths / upload service (external service — excluded; local permission contract already in permission_log) |
| think | 4fb0c8c5 pinned | reasoning lanes, rule retrieval, option comparison, skill mix, local FTS | think.retrieve_rules/compare_options/skill_mix, fts_index | external reasoning/search providers (excluded); evidence-correctness is a judgement, not a local contract |

Gap check method: `grep` over `white_rose/*.py` — no `risk_model` /
`inherent_risk` / `detection_risk`, no `benford` / accounting `flux` /
ratio analytics, no account-tree / tree-rollup module existed.

## Implemented (all re-implemented, stdlib only, gate pattern)

1. **`white_rose/auditrisk.py`** — capability `audit.riskmodel`
   (from moon + kosif-audit-studio contract). AR = IR × CR × DR per
   assertion area; qualitative bands (low/medium/high/maximum =
   0.30/0.60/0.90/1.00, declared model assumption); required DR solved
   from target (capped 1); assurance units −ln(DR); planned DR whose
   achieved AR exceeds target blocks; every area needs a response
   procedure, high-RMM (≥0.60) needs a substantive one.
   6 guarantees. Demo sha256
   `bd87d732b44832ad0419b1dddcb5d7c542673fba25870fc040831408595ce745`.
2. **`white_rose/tbtrend.py`** — capability `audit.tbtrend`
   (from smart-trial-balance-review composite analysis). Multi-period
   flux (threshold % + optional materiality floor, written explanation
   required for flagged), trend direction + CAGR per account,
   per-period ratios (debt/equity/margin/ROA/expense) with named
   zero denominators, Benford first-digit MAD conformity.
   7 guarantees. Demo sha256
   `adbae19225ebdb3f910aa265304ec5f2dbc9e31e82af62d924efb16810c5d401`
   (1 warning: Benford nonconformity on the synthetic demo — a
   screening signal, by design not blocking).
3. **`white_rose/acctree.py`** — capability `audit.acctree`
   (from `-`/ALTAREEQ chart tree). Unique codes, known parents,
   acyclicity, type + normal side, postings only on active leaves,
   exact Decimal rollup to roots, signed balance, debit = credit.
   7 guarantees. Demo sha256
   `44be704a370d0b9a32a8e77c7ba7f869a879f9c4ea6b1079bc26dbea3d64740b`.

Each: `*_compile`, `*_export_json_text`, `*_export_csv_text`,
`*_plan/check/report/text/coverage`, `HANDLERS`, `INFO`, waivers by
exact code + reason, rendered-mismatch block, contract-only licence.

Tests: `tests/test_auditrisk.py`, `tests/test_tbtrend.py`,
`tests/test_acctree.py` — 12 + 12 + 12 = **36 tests, all passing**
standalone against a temp copy of white-rose + staged modules
(`python3 -m unittest tests.test_auditrisk tests.test_tbtrend
tests.test_acctree` → OK). Tests import `white_rose.<module>`
submodules directly so they run before core registration too.
Examples: `examples/{auditrisk,tbtrend,accttree}_demo.json`, each
with `sample_application`, `rendered`, `report`, and `sha256` inside.

## Suggested core registration

In `white_rose/core.py`: add `auditrisk,tbtrend,accttree` to the
`from . import ...` line and to `_EXTENSIONS` (HANDLERS/INFO merge
automatically). In `plan()`, inside the audit branch (and mirrored
in the `else` branch like materiality/coa_map):

```python
if anyof("مخاطر مراجعة كامنة رقابة اكتشاف riskmodel"):
    add("audit.riskmodel","احسب نموذج مخاطر المراجعة ومخاطر الاكتشاف المطلوبة لكل منطقة تأكيد.")
if anyof("تحليل مركب تدفق نسب بنفورد اتجاه فترات tbtrend"):
    add("audit.tbtrend","حلّل ميزان المراجعة عبر الفترات: تدفق مشروح ونسب وبنفورد.")
if anyof("شجرة حسابات دليل تجميع أب أبناء accttree"):
    add("audit.acctree","تحقق من شجرة دليل الحسابات وجمّع المدين والدائن حتى الجذور.")
```

Arabic plan() trigger text (the `why` strings above):
«احسب نموذج مخاطر المراجعة ومخاطر الاكتشاف المطلوبة لكل منطقة
تأكيد» / «حلّل ميزان المراجعة عبر الفترات: تدفق مشروح ونسب
وبنفورد» / «تحقق من شجرة دليل الحسابات وجمّع المدين والدائن
حتى الجذور».

## Exclusions (documented only)

- Secrets/credentials/.env values: none read or copied. Root listing
  of `moon` shows `.env.example` exists (existence only, not opened);
  mafateeh-al-tharwa has deploy/TTS trigger files (names only).
- TTS (Gemini/Piper) and external reasoning/search/board/upload
  services: no local engine / paid or external — contract noted only.
- Full professional standards text (kosif-audit-studio): third-party
  copyrighted — contract only.
- Book texts / audiobook media (mafateeh*): third-party copyrighted.
- Business records / real ledgers: none transferred; all demo data
  synthetic.
- Literal own-repo code/docs/assets: authorized by owner update but
  **not fetched this run** due to GitHub 429 hard stop; 5 of 10 HEADs
  (smart-trial-balance-review, kosif-audit-pro, new, see, think) rely on source-map pinned SHAs. Re-run when quota returns
  to literal-merge and live-verify.

## Cluster B
# Cluster B (creative/media) — inventory sweep 2026-12-12

Owner update 08:44 «ادمج كل حاجة بدون اي قيود»: literal transfer of the
owner's own repos is authorized. **This run: literal-merged = none;
re-implemented = 3 modules.** Reason is technical, not policy: GitHub
connector returned **HTTP 429 (too many requests)** mid-inventory
(during kosif-tool), which is a hard stop for that provider in this
task, so source files could not be fetched for literal copying.
Follow-up run (after rate limit clears) should literal-merge own-repo
code/docs/assets/examples/data per the update, keeping only the hard
limits: secrets/.env values never, third-party copyrighted material
metadata-only, third-party copyleft contract-only.

Staging only — `~/workspace/white-rose/` was NOT edited.
Tests: copied tree to /tmp/clusterB-test + staged modules/tests,
`python3 -m unittest tests.test_exactredraw tests.test_renderfleet
tests.test_basmastamp` → **18 tests OK** (pytest not installed).

## Per-repo inventory (owner kosif199022-jpg)

HEAD verified live via list_commits before the 429 unless noted;
licence: none declared in CAPABILITY-SOURCE-MAP for any of these
(owner's own repos; literal transfer now owner-authorized).

| repo | HEAD | capabilities / surface | already in White Rose | still_not_transferred (source map) |
|---|---|---|---|---|
| kosif-studio | c9fce48e666335bf3b290697782db497cf3a9190 (= pinned) | edit_pack.py, judge.py; partial edit, undo/redo | visual.svg, stroke_png, palette, mask_align, export_ora, stroke_reveal, pressure_png, bezier, edit.scene_history, local_draw, regional_recolor | exact redraw from images in full → **implemented here: visual.exact_redraw (re-implemented)** |
| kosif-render-lab | 1e0b9d9a692da26aadadfcbc843043459d67e498 (= pinned) | scripts/render.py, GH workflow render | frame_shards, stroke_reveal, rain_paths, motion.track, render.job_retry, local_draw/edit | distributed workers → **implemented here: render.fleet (re-implemented)** |
| kosif-one | 2529473ff7770ca33eebc4010dff605d7e4619d4 (= pinned) | tools/kosif-one/scripts/plan.py, kosif-mimic mm_analyze.py | edit.edl, color_transfer, rank_masks, production_brief, camera_motion, shot_analysis, video_analysis, font_match | optional publishing — already covered by existing `edit.film_publish_gate` (gates_delivery.py; grep-verified), no new module |
| kosif-wow | empty repo (409 Git Repository is empty, live-verified) | — | — | nothing to transfer |
| fastify-motion-bro | cb7fbd2502e38f0c536c2be2e119e85663ec5995 (= pinned) | scripts/planner.mjs, web/motion.js, scripts/qa.py | shot_plan, timeline, edl, production_brief, camera_motion, shot_board (+ waveform layer) | web studio + external generation path — external generation excluded; web studio is a host UI, literal-merge candidate next run |
| app | 4fa8a7c2a6a81a7c901d79465b12b6cd761ec24b (= pinned) | README, basma_media.py (surface only; file not read — 429). **.env.local exists in history per prior record — existence noted only, never read, no values copied** | edl, srt, word_shots, production_brief, local_edit | motion interface + Arabic video generation; basma (fingerprint) surface → **implemented here: media.basma_stamp (re-implemented, surface-only study)**. Arabic motion interface remains a gap / literal-merge candidate |
| kosif-tool | 90099c5ec5aa64ca0774a7f0aeea96ff5abeeb98 (pinned; live check hit 429) | tools/render_html.cjs, tools/verify_video.py | frame_shards, png_integrity, frame_clock, mix_wav, media_manifest, html_report, reencode, srt_ingest, aac_packet_copy | HTML rendering — documented not transferable locally (Chromium/Playwright absent, 2026-12-09); literal-merge candidate as external-runner contract next run |
| ai-style-atlas-prompts | e557c99378b731c0c13b6dc3e742897daa38b6c9 (root ref; list_commits hit 429) | prompt atlas (README + large data file at root) | prompt.template_catalog (metadata + synthetic examples) | original template texts — **third-party risk, metadata only** per hard limit (2); do not literal-merge prompt texts unless owner confirms authorship |
| golden-dragon-alloy-private | **3e878f3d9bfc5fb39fe5d966d0af2d4393fc1410** (moved from pinned cf87f36f; PUBLIC despite name) | red-rose/rose.py, red-rose/agent/mimic, living_pen (synced separately) | prompt.stages, srt, timeline, palette, color_transfer, mask_align, rank_masks, production_brief, word_shots, pressure_png, rig.*, rain_paths, motion.track, word_track, bg_rotation, reel_assemble, reel_render | external video generation (regional block). Delta cf87f36f→3e878f3d not inventoried (429) — first item next run; dua/red-rose literal merge candidate |
| black-dragon-skill | 74312374fa076f4977e21de832cc0b7096e0ded0 (= pinned) | scripts/rd.py, references/APPS_CAPABILITIES.md; **BOOT/SKILL held — not read/excerpted** | shot_plan, edl, prompt.stages, production_brief | external generation / command-to-video fabrication within permission — excluded (external generation) |

## Gap analysis (grep-verified in white_rose/*.py)

- `exact_redraw|طبق الأصل`: no hits. Near: scene_history (undo/redo),
  stroke_reveal, cosprite sprite redraw. → new module justified.
- `fleet|heartbeat|distributed`: no hits. Near: job_retry (in-process
  retries), frame_shards, shard_join (local MP4 join). → new module.
- `basma`: no hits; `watermark`: only a negative-prompt string in
  director.py. Near: media_manifest, reencode. → new module.
- publish gate: `edit.film_publish_gate` already exists → kosif-one
  optional publishing NOT re-implemented (duplicate avoided).

## Implemented (all re-implemented, stdlib + gate_report pattern)

1. `white_rose/exactredraw.py` — `visual.exact_redraw`: reference
   hash/size, normalized regions tiling frame w/o overlap, per-region
   target colour + colour error vs tolerance, strokes contained in
   their region, judge score/threshold/hash, probes {x,y,expect_region},
   compile/at/svg/manifest/json/csv, plan/check/report/text/coverage
   (7 guarantees), HANDLERS/INFO. No image opened; declared
   measurements judged for consistency only.
2. `white_rose/renderfleet.py` — `render.fleet`: frame shards tiling
   [0,total), workers capacity+heartbeat alive check, assignment within
   capacity + imbalance, leases expiry/retry budget, completion hashes,
   deterministic balanced `renderfleet_assign`, probes
   {frame,expect_shard,expect_worker}, full gate surface. No worker or
   external workflow executed.
3. `white_rose/basmastamp.py` — `media.basma_stamp`: asset hash,
   derivation chain (known parents, acyclic, hashed links, root),
   stamp box in safe margins clear of caption zone (y<0.78), metadata
   title/owner/language, stamp hash = sha256("basma:<asset_hash>:<id>")
   derivation check, probes {asset_id,expect_depth}, full gate surface.
   Surface-only study of basma_media.py (name + source map; 429).

Tests: `tests/test_{exactredraw,renderfleet,basmastamp}.py` — 6 each,
18 total, all pass standalone in merged /tmp tree. Demos:
`examples/{exactredraw,renderfleet,basmastamp}_demo.json` with
capabilities=313, sample_application, success/failure/warnings
summaries, and `sha256` = sha256 of canonical JSON (sort_keys,
separators, ensure_ascii=False) of the demo object without the sha256
field. Demo sha256: exactredraw 6cf8d020…, renderfleet 756524e3…,
basmastamp 2dc09e33….

## Exclusions + reasons

- Secrets/credentials/.env values: never copied; app .env.local
  existence only. (Hard limit 1; owner must rotate/purge per prior
  record.)
- ai-style-atlas prompt texts: metadata only (hard limit 2,
  third-party risk, no licence declared).
- black-dragon-skill BOOT/SKILL: held, not read/excerpted.
- AI/external video generation (golden-dragon, black-dragon,
  fastify-motion-bro, app): regional block + external generation.
- Paid services, style packs, media, book text: none transferred.
- Blender runtime: contract only (not in this cluster's gaps).
- kosif-tool HTML rendering: no local Chromium/Playwright; documented
  not transferable as stdlib.
- Literal own-repo merge: authorized but blocked this run by GitHub
  429 — deferred, not excluded. Next run: golden-dragon delta,
  fastify web studio, app Arabic motion interface + basma_media.py,
  kosif-tool render_html, kosif-studio/render-lab/kosif-one sources.

## Suggested core registration (for integrator; not done here)

In `white_rose/core.py`: add `exactredraw,renderfleet,basmastamp` to
the import line and `_EXTENSIONS` tuple (HANDLERS/INFO auto-merge;
capabilities 313→316), plus plan() triggers:

```python
if anyof("إعادة رسم طبق الأصل صورة مرجعية مناطق خطأ لون قاضٍ exact redraw reference regions colour error judge kosif-studio"):
    add("visual.exact_redraw","بوابة إعادة الرسم طبق الأصل: مناطق تبلط الإطار وخطأ لون لكل منطقة وضربات محصورة وحكم قاضٍ ومجسات منطقة قبل الشحن.")
if anyof("عمال موزعون تصيير شرائح نبضة قلب إيجارة سعة distributed render workers fleet shards heartbeat lease capacity kosif-render-lab"):
    add("render.fleet","بوابة عمال التصيير الموزعين: شرائح تبلط القطعة وعمال أحياء بسعة وإسناد متوازن وإيجارات وبصمات إتمام ومجسات إطار قبل الشحن.")
if anyof("بصمة وسائط ختم سلسلة مصدر اشتقاق علامة منطقة آمنة basma stamp fingerprint provenance chain watermark safe zone"):
    add("media.basma_stamp","بوابة بصمة الوسائط: سلسلة اشتقاق مبصومة بلا دورات وختم في منطقة آمنة لا يغطي التعليقات وبصمة ختم مشتقة ومجسات عمق قبل الشحن.")
```

Also update docs/CAPABILITY-SOURCE-MAP.json still_not_transferred for
kosif-studio / kosif-render-lab / app, and re-pin golden-dragon HEAD
3e878f3d after delta inventory.

## Cluster C
# Cluster C — skills/atlas/misc + Living Pen branch-merge delta (2026-12-12)

Staging only; `~/workspace/white-rose/` was not edited. Owner update
2026-12-12 08:44 applied: owner's own code/content literal transfer
authorized; hard limits kept (secrets never, CLOUDFLARE_API_TOKEN not
opened, third-party copyrighted/copyleft contract-only).

GitHub connector note: HEADs below were read via `list_commits`;
root listings for some repos succeeded, then GitHub returned HTTP 429
and connector calls stopped (hard stop). Licence/capability detail
therefore combines the verified HEADs, root listings obtained,
`docs/CAPABILITY-SOURCE-MAP.json`, and the local Pen mirror.

## Per-repo inventory

| Repo | HEAD (verified) | Licence | Capabilities / state |
|---|---|---|---|
| 100-superskills | af7a5dc3778c0e68ef935349a5c1650d15688277 | no root LICENSE confirmed (429 before read); per-skill licences vary | skill collection + ADVANCED-INDEX, tools/build.py pack building, animation-studio QA; source map: prompt.stages, render.frame_shards, think.skill_mix, think.cap_pack already related |
| kosif-omni | a5d3c64dd85c60164c436f3ac6248a9cd411cc86 | not confirmed (429) | MCP server (atlas.py), desktop/mouse/sheets/swarm agents, office/replicate; source map: retrieve_rules/skill_mix/fts_index related; desktop control + external services excluded |
| kosif-atlas | 99bb108dff169880dd531359f474a01b73c4b233 | no root LICENSE (per-skill LICENSE files under skills/*); NOTICES.md present | skill graph exports (github-actions refresh); reference_only in source map; third-party entries metadata/contract only |
| kosif-atlas-private | bf923746d42679c1ab3bcf3987dabd952b95415f | no root LICENSE (per-skill); restricted_reference | Atlas V14 private-reference distillation, EXCLUDED-blocked.md; no atlas content copied, generic specs only |
| whatsapp-personal-bridge | 85a7562656364040d1e00ea9c12d11f0e16b2160 | no LICENSE file | README + package.json landing/bridge; queue+delegation reference only; no send/remote control enabled |
| red-rose-outputs | 2bd9b6d0d7090c601418784a46fc3f4101a5df7a | no root LICENSE | outputs only (culture toolkits styles 48–50 etc.); own outputs inventory noted, no media/task-data migration staged here (media_manifest already in White Rose) |
| white-rose (itself) | remote 874c16c94d018fc7a9c0d814df369d1b356b4dcf ("Render verified Pencil Code and DXOpal samples (#143)", 2026-12-12) — ahead of local tree read here; no root LICENSE | target; local doctor already has motionpack+truedoc; NOTE remote already landed Pencil/DXOpal rendering — workforceprobe gate complements (receipt honesty), does not redo rendering |
| CLOUDFLARE_API_TOKEN | — | — | **excluded_security — NOT OPENED** |
| living-pen (delta only) | remote 2e425c0e205f9490b2603a3a26f11ec148967a1e; delta studied f14deca..be98331 (8 branch-merge commits, 23 files) | own repo | dec8 CindyScript (Apache-2.0)/DXOpal (MIT)/Pencil Code + Pyxel retest receipts (99/173 evidence, 70 unqualified, 4 research-only); dec09 NodeBox 3.2.0 (GPL-2.0, contract-only); dec11 PhysX/libfive receipts+probe examples; engine/rose_direct_v71.py plan-only director CLI |

## Gap analysis vs White Rose (grepped white_rose/ first)

Already present, not redone: fts_index, cap_pack, permission_log,
advisor/skill_mix, agent_index, book_rules, director.direct/KINDS,
languages (20 bundled workers), media_manifest, motionpack, truedoc.
Missing and implemented here (4):

1. **workforceprobe** (`render.workforceprobe`) — *re-implemented*
   gate over dec8/dec09/dec11 workforce receipts: native fixed-probe
   registered, no fallback, sha256 engine/geometry/artifact, limited
   scope, copyleft contract-only, honest non-verified states with
   reason, coverage accounting sums to catalog, probes.
   Own probe/receipt files *literal-merged* into
   `examples/workforce/` (Probe.java, probe.mjs, motif.c) and
   `examples/workforce-receipts/` (dec8/nodebox/physx/libfive JSON).
2. **directplan** (`direct.directplan`) — *literal-merged (adapted)*
   rose_direct_v71 entry point (`direct_plan_result`, `_duration`,
   `_styles`, `register`) wired to White Rose `.director` instead of
   `pen_director`, plus a *re-implemented* gate over the plan-only
   envelope (brief 1–4000, seconds (0,600], 1–8 styles ≤80 joined
   by +, schema/result_type, no render claim, prompt anatomy,
   character lock, overrides with rules). Original staged at
   `examples/rose_direct_v71.py.orig`. Bundle field is `scene_kind`
   (gate_plan stamps `kind`).
3. **skillgraph** (`think.skillgraph`) — *re-implemented* generic
   spec from superskills/atlas/omni: explicit skill cards, topo
   order, cycle/missing detection, tag selection + dependency
   closure, per-card licence mode (literal = owner source only,
   copyleft/non-commercial = contract-only). No atlas content copied.
4. **msgqueue** (`audit.msgqueue`) — *re-implemented* generic spec
   from whatsapp-personal-bridge: approval queue, idempotency,
   expiry, recipient label only (phone/address blocked), body
   hash+chars only, `send_enabled` always blocked. No sending,
   no remote control.

## Tests / demos

- `tests/test_<module>.py` ×4, 20 tests, pass standalone in a /tmp
  copy of White Rose with staged modules overlaid:
  `python3 -m unittest discover -s tests` → OK (20 tests).
- `examples/<module>_demo.json` ×4: good bundle + `compile_sha256`
  (workforceprobe e157215d…, directplan a99fae3b…, skillgraph
  4bb95bb2…, msgqueue b75a30cb…); each plan is ok + ready, 0 errors.
- Demo licence fields for PhysX/libfive are `declared-in-receipt`
  (not asserted; gate checks form/consistency, not licence truth).
  CindyScript Apache-2.0, DXOpal MIT, NodeBox GPL-2.0 are from the
  Pen verification docs read in the mirror.

## Core registration (for the integrator)

In `white_rose/core.py`: add `workforceprobe,directplan,skillgraph,
msgqueue` to the import line and to `_EXTENSIONS` (HANDLERS/INFO are
collected automatically; duplicate check will catch collisions).
Copy modules to `white_rose/`, tests to `tests/`, demos to
`examples/`; literal workforce examples/receipts to `examples/`
as staged. Then add plan() triggers, e.g.:

```python
if anyof("قوى عاملة مجسات تحقق أدوات خارجية إيصالات workforceprobe workforce probe receipt CindyScript DXOpal Pencil NodeBox PhysX libfive"):
    add("render.workforceprobe","بوابة إيصالات مجسات القوى العاملة dec8/dec09/dec11: تنفيذ أصلي بمجس ثابت بلا بديل وبصمات ونطاق محدود وحساب تغطية قبل الشحن.")
if anyof("خطة مخرج بلا تصيير موجز أساليب directplan director plan plan_only rose_direct"):
    add("direct.directplan","بوابة عقد خطة المخرج plan-only: موجز ونوع ومدة وأساليب ومغلف مختوم بلا ادعاء تصيير قبل الشحن.")
if anyof("رسم مهارات بطاقات اعتماديات أطلس skillgraph skill cards dependency atlas superskills"):
    add("think.skillgraph","بوابة رسم بطاقات المهارات: ترتيب طوبولوجي ودورات وإغلاق اختيار ووضع رخصة لكل بطاقة قبل الشحن.")
if anyof("طابور رسائل اعتماد مسودات واتساب msgqueue message queue approval whatsapp"):
    add("audit.msgqueue","بوابة طابور رسائل باعتماد بلا إرسال: عدم تكرار وانتهاء ووسم مستقبل وsend_enabled محظور قبل الشحن.")
```

Also update `docs/CAPABILITY-SOURCE-MAP.json` living-pen entry with
the dec8/dec09/dec11 + rose_direct delta, and re-check remote
white-rose HEAD 874c16c before integrating (it already contains
Pencil/DXOpal rendering; avoid duplicate registration).

## Exclusions (hard limits only)

- Secrets/credentials/.env values: none copied; CLOUDFLARE_API_TOKEN
  excluded_security, never opened.
- Third-party copyrighted material: atlas/superskills third-party
  skill content, book texts/scanned pages, style packs — metadata/
  contract only (skillgraph enforces mode per card).
- Third-party copyleft embedding: NodeBox GPL-2.0 and any GPL/AGPL/
  LGPL/CC BY-NC card — contract-only, documented, not embedded.
- Messaging send/remote control: not enabled (msgqueue blocks
  send_enabled); omni desktop/mouse control and external services
  not transferred.
- red-rose-outputs media/task data: inventory noted only here;
  no media migrated in this cluster.
- External workforce hosts (CindyJS/DXOpal/Pencil/NodeBox/PhysX/
  libfive binaries): not bundled; receipts/probes only, no claim
  they were run by White Rose in this staging.


## متابعة 2026-12-12 09:08–09:15 (عودة حصة GitHub)
- ريموت white-rose main أُعيد التحقق: `874c16c` (PR #143). زُومنت 101 ملفًا remote-only محليًا (وحدات art: libfive/physx/cindy/nodebox/pencil/dxopal/browser + edit_srt/eventsfx_wav/frame_clearance/framecap_sequence/lensblock_view/reelcue_wav/silencecut_audio/spookygroup_clip/storycanvas_route/stripboard_calendar/tooncraft_export/toontime_render + اختباراتها ووثائقها وvendor/code-animation-film)؛ عدا 3 ثنائيات remote-only لا تُرفع ولا تُنسخ (Pyxel mp4، standalone zip، windows proof mp4). وحدات الريموت مستقلة غير مسجلة في core (doctor الريموت 311)، فالنهائي doctor 323 = 311 + 12 محلية، بلا فقد أي محتوى ريموت. الملفات المشتركة (core/README/capabilities/source-map/عدّادات الاختبارات) المحلي أشمل منها.
- golden-dragon-alloy-private دلتا cf87f36f→3e878f3d: 3 كوميتات فقط، كلها maharat-al-dua v23 zip (67e1532، 99235e4، دمج PR #126) — المهارة موجودة محليًا V23 وقدرات الدعاء في الوردة (dua_*) قائمة؛ لا محتوى ناقص يُنقل.
- HEADs أُعيد التحقق منها حية: smart-trial-balance-review 9b646fd7، kosif-audit-pro 1be540e2، new e0a0cc35، see 43ba3a9e، think 4fb0c8c5، ai-style-atlas-prompts e557c993 — كلها مطابقة للمثبت، لا دلتا.
- kosif-tool تحرك 90099c5e→06b7387e: صفحة كتالوج قطع غيار بمخزون ومواقع (بيانات أعمال حقيقية — مستبعدة كبيانات، لا كقدرة؛ لا وحدة كتالوج مخزون جديدة تُبنى من بيانات حقيقية).
