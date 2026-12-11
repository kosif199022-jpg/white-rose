# Red Rose and Living Pen adoption report

Adopted 2026-12-02 from kosif199022-jpg/golden-dragon-alloy-private, branch main,
path red-rose for Red Rose and path red-rose/living_pen for Living Pen.
Adoption used only the GitHub read tool. Nothing was pushed to GitHub.
No tokens appear in this report or in the adopted skills.

## What was adopted

- `~/workspace/custom-skills/red-rose/SKILL.md` and `skill.yaml`: the full adopted Red Rose skill.
- `~/workspace/custom-skills/red-rose/code/red-rose`: the fetched executable tree, 213 files, 165 Python files, 4.2 MB. File list in `code/FETCHED_FILES.txt`.
- `~/workspace/custom-skills/red-rose/references/capability-inventory.md`: every capability found, with its status.
- `~/workspace/custom-skills/red-rose/references/entry-points.md`: verified CLI entry points.
- `~/workspace/custom-skills/living-pen/SKILL.md` and `skill.yaml`: the Living Pen engine as its own skill.
- `~/workspace/custom-skills/living-pen/code/run-pen.sh`: helper that runs `rose.py pen` with the paths set.
- `~/workspace/custom-skills/living-pen/references/api-inventory.md`: per-module API inventory.
- `~/workspace/custom-skills/living-pen/references/verified-vs-prose.md`: what is code and what is prose only.
- Working notes from the four research workers live in `~/workspace/custom-skills/red-rose/.scratch/`: `core-docs-summary.md`, `inventory.md`, `living-pen-summary.md`, `test-results.md`, plus raw listings in `.scratch/data` and the fetcher in `.scratch/fetch/fetch.py`.

## File inventory

Repo root `red-rose/` on branch main: 442 entries, 430 files plus 12 directories, 6,256,782 bytes.
Root by extension: 324 Python, 60 Markdown, 43 JSON, 1 gitignore, 1 SRT, 1 HTML.
Root Python: 141 non-test modules (3,547,335 bytes) plus 183 test files (1,220,797 bytes).
All 12 first-level directories exist: living_pen, magic_pen, references, scripts, catalog, examples, recipes, agent, characters, drafts, evals, questions.
Grand total inventoried at levels 1 to 3, no double counting: 693 files, 44 directories, 10,764,532 bytes. Level 4 and deeper was not listed.

Key subdirectories:

- `living_pen/`: 101 entries at top level (97 files, 4 dirs, 752,555 bytes). Recursively fetched: 178 files including five_books, science, workers and runtime_profiles. 135 files and 14,293 Python lines were read in full by the Living Pen worker.
- `magic_pen/`: exactly 1 file, SKILL.md, 2,461 bytes. No code.
- `references/`: 18 files, 1,360,165 bytes, including OPS_CATALOG.json at 1,075,743 bytes and the DUA_REELS_PLAYBOOK.md.
- `scripts/`: 4 files, 99,100 bytes, dua fast and outro scripts.
- `catalog/`: 3 files, 36,928 bytes.
- `examples/`: 3 files, 8,200 bytes.
- `recipes/`: 8 files, 22,373 bytes, one JSON per recipe.
- `agent/`: 33 entries, 426,803 bytes, 11 subdirectories for dua audio, fast reel, lyric motion, mimic, trend and more.
- `questions/`: 31 entries, 658,486 bytes, G01 to G30 JSON plus an owner_1400 directory.
- Largest root files: QUESTIONS_1500_AGENT_DRAFT.md 623,947 bytes, ROADMAP_1400_STATUS.json 147,393 bytes, graphics_v27.py 132,924 bytes, NEXT_AGENT_HANDOFF.md 62,809 bytes, SKILL.md 39,201 bytes, README.md 30,309 bytes.

Fetched locally for execution: 213 files, 165 Python files, 4.2 MB. That is the adopted code in `code/red-rose`, not the whole repo. Not fetched: QUESTIONS_1500_AGENT_DRAFT.md and ROADMAP_1400_STATUS.json (skipped by size), the questions directory, evals, drafts, and most root JSON profiles. The fetcher is `.scratch/fetch/fetch.py`.

## Capabilities preserved

Everything found was preserved and labelled, nothing was dropped. Status labels used: verified in code, coded but untested, candidate, spec-only, prose-only, explicitly not claimed.

Preserved and verified: knowledge search, route and stats, memory recall, learning record, style list, character SVG, video verify and produce, scene analyze, recut, timeline analyze, edit suggest, shot score, audio analyze, loudness fix, the eight recipes, the Living Pen Stage 1 qalam path, the five book schools, the science library, the numerics library, the roadmap adapters (physics, math, science, thinking, decision, code analysis, accounting, governance, architecture, agents, learning, compose, roadmap status), the 22 styles with borrow and direct, and the intelligence adapters as read-only assessment.

Preserved as coded but untested: the eight V27 and V28 fusion adapters, where the source records an owner order not to test them.

Preserved as candidate: the 107 language academy (5 implemented lessons out of 107), the global drawing workers (one fixed 17-point curve each), the book, cartoon and animation schools, and the Disney study.

Preserved as spec-only: Living Pen stages 2 to 7, namely calligraphy, ink and paper physics, inverse painting, mesh animation, and audio sync. The files media.py, paper.py, calligraphy.py, plan.py, inverse.py, animate.py and audio_sync.py do not exist in the repo.

Preserved as explicitly not claimed: semantic scene understanding, speech detection, phoneme recognition, photorealism, 3D rigging, AI image to video, motion capture, model training, continuous autonomous learning, and completion of the 1400 questions.

Living Pen, Magic Ink and magic_pen are kept distinct. Living Pen is the whole living_pen package and engine. Magic Ink is a style and workflow inside Living Pen that produces JSON pose plans, not video. magic_pen is a production workflow skill with one SKILL.md file and no code.

## Tests run, with pass and fail

Environment for the re-verification on 2026-12-02: Python 3.12.3, NumPy 1.26.4, Pillow 10.2.0, Linux. pytest is not installed, so tests ran through unittest. All runs were offline. Zero videos were made for testing.

- `python3 -m py_compile` on every fetched Python file: 165 of 165 pass. The first fetch run failed 100 of 100 only because the fetcher prepended the GitHub tool status line to every file. Fixed by reading resource.text only, then re-fetched.
- `python3 -m unittest test_living_pen_scene`: 3 of 3 pass, 0.5 seconds.
- `python3 -m unittest test_living_pen_v74`: 16 of 17 pass, 1 fail. The failing test is test_sample, a golden-file comparison of render_spec(sample_salam.json) against the committed PNG. 102 of 3,499,200 elements differ (0.00291 percent), maximum absolute difference 28 of 255. Shape and dark-pixel assertions in the same test pass. This is rasterization drift from the Pillow and NumPy versions, not a logic failure. No fix was applied. The fetch worker reported 15 of 16 through its own runner, which excluded the subprocess CLI test; the direct unittest run above includes it and it passes, giving 16 of 17.
- `python3 rose.py --help`: exit 0, lists 57 subcommands.
- `python3 rose.py capabilities`: exit 0, valid JSON, 78 capabilities. Pen capabilities: 13 total, 12 ready, pen.video_repaint not ready.
- `python3 rose.py pen stroke` in a temporary directory: without --approve-write exits 3 with no PNG and an approval error; with --approve-write exits 0, writes a 340 byte 128x96 PNG, and the printed SHA-256 matches the file; a repeat run exits 1 and refuses to overwrite. Temporary directory removed.
- `sh living-pen/code/run-pen.sh stroke --help`: exit 0, prints the pen stroke usage.
- Dependency closure: importing rose.py first failed on audio_scene_v17, then arabic_shape, then fusion_map_v27. Each missing sibling module was fetched with the same fetcher, 65 extra modules in total. No repo code was modified.
- GitHub rate limit: the first bulk fetch hit HTTP 429 nine times and succeeded on retry after 20 second sleeps. A second bulk fetch hit 429 once and succeeded on retry.

## Known errors and gaps

- Six nested directories were never listed because the GitHub tool returned HTTP 429 during the nested pass and that is a hard stop with no retry: living_pen/science was later listed by the Living Pen worker and the fetch worker, but evals/decoder, evals/journey, evals/routing, questions/owner_1400 and characters/el-ragel-wel-sit remain unlisted. A later run after the limit resets can list just those five paths.
- Level 4 and deeper directories were not listed, including agent subdirectories such as abu_cap/stories and agent fast_reel web, and living_pen/five_books/docs and samples beyond their top listing.
- The test_sample golden PNG drift described above: 102 of 3,499,200 elements differ. Re-generating the golden file on this machine would fix the test but would change a committed fixture, so it was left as is.
- No requirements.txt, setup.py, pyproject.toml or any .txt file exists in red-rose. Dependencies are only inferable from imports: stdlib plus NumPy plus Pillow for the tested paths, with optional cv2, cairosvg, numba, bpy, node, Ruby, Go, Java and ffmpeg for other paths.
- RELEASE_MANIFEST.json is stale, version 11 only, describing 35 early files and 58 tests. It does not describe the current tree.
- RELEASE_MANIFEST_V19.json is referenced by CAPABILITY_LEDGER_V19.md and does not exist at the repo root.
- No LICENSE file exists at the repo root. Style-pack licences forbid republishing, and the five book schools embed book page references, so rights review is required before redistributing that material or claiming the books were ingested.
- Source docs conflict on counts. Adapter counts appear as 11, 13, 15, 17, 21 proposed, 35, 51, 65, 68 and 78 at different snapshots. Test counts appear as 43, 68, 82, 130, 146, 154, 185, 574, 970, 1888 and 2110 on different branches and hosts. Fused units appear as 26214, 25675 and 35303. The live `capabilities` output (78) is the only count verified here.
- The 1400 questions are unresolved in two directions at once. The source records that the verbatim texts were never recovered after searching main, branches, pull requests 1 to 17, the owner device and local memory. It also reports 1398 of 1400 answered in tested code on one branch, from an owner ZIP that says it is a new redrafting, not verbatim texts. Do not present the 1400 as complete.
- V19 exists twice as competing tracks, PR 16 video.shot_quality against PR 17 video.shot_score. V44 is stacked on unmerged V43 PR 38. The roadmap branch is local and unpushed. PR 77 is a draft. No single agreed current branch exists.
- The dua gate and the owner-PC preflight are mandatory in the source but cannot be satisfied as written in Muse. The dua gate needs the owner private dua-telegram collection and owner approval of footage and fonts. The PC preflight needs the owner to confirm they are connected to their computer with the files. Both are translated in the adopted skills as questions to ask the user, not as facts to assume.
- The V74 spec is headed not built yet, while Stage 1 is claimed built and tested with 17 tests. Only Stage 1 is treated as built here. The real-nib photo comparison for Stage 1 was not tested.
- The V78 fusion release is blocked by a failed regression and a Stroke type incompatibility, with exact-head CI and owner sample review pending.

## Safety flags

- No secrets or tokens were copied. None appear in this report or in the adopted skills.
- A grep over all 91 Living Pen Python files for password, api-key, token, secret, credential, exfil, upload, requests, urllib, socket and getpass found zero hits.
- One fake demo fixture exists in code_analysis_v21.py at line 727, as a secret-scanning lesson with a fake key variable and a fake demo password. It is not a real credential and no value was copied.
- net_v28.py imports urllib and socket as a stdlib fetch adapter. It was never executed here. subprocess appears in 20 fetched files for local tool calls. The only subprocess run was the repo own rose.py pen CLI in a temporary directory.
- rose.py ingest refuses sensitive material, skipping .env files, private keys and api_key patterns, before writing its SQLite database.
- Not run and flagged only: social (paid ScrapeCreators), gpt and samak (Black Rose app bridge), library fetch (private GitHub release), dragon-sync and fuse-gd-knowledge. All need network or external setup and were out of scope for offline adoption.
- Repo instructions that were read but deliberately not followed: clone the private repo, push, branch, open pull requests or merge, run continuous learning that writes DISCOVERIES.md and NEXT_AGENT_HANDOFF.md, install packages or workforce cloud setup, fetch from TikTok, Instagram or Pinterest, run the full unittest suite on the owner PC, and publish reels. Each is recorded in the workers notes as out of scope for this adoption.
- The full-repo code scan for subprocess, network and credential patterns was not completed. Only the Living Pen package was fully grepped. A code content scan of the remaining 324 root Python files remains open work.

## Next steps

- List the five unlisted nested directories (evals/decoder, evals/journey, evals/routing, questions/owner_1400, characters/el-ragel-wel-sit) after the GitHub rate limit resets, and add the counts to this report.
- Ask the user which adapter count and which target version to advertise, V69 metadata against the V70 to V78 body, and whether the 107 academy, the book school and the cartoon, animation and Disney studies should be presented as candidates or left out of user-facing answers.
- Ask the user how the dua gate and the owner-PC preflight should work in Muse, since the private dua collection and the owner PC are not connected here.
- Decide whether to regenerate the test_sample golden PNG on this machine or keep the committed fixture and record the drift as a known failure.
- Run the wider offline test suite in small batches (for example the pen, science and editing test families) and record pass and fail counts, without running network or paid commands.
- Complete the code content scan for subprocess, network and credential patterns across the remaining root Python files.
- Verify the five real language lessons (cast, blink, gust, splash, camera) end to end on this machine, including node, Ruby, Go and Java availability, before claiming them to the user.
