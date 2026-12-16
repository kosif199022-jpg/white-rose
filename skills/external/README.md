# External skills approved by the owner (2026-12-16)

The owner sent a list of 12 free Claude skills and said «ثبتها كلها وطور بها الوردة البيضاء». Nine were
identified (items 10-12 were cut off in the screenshot and are not installed). Each is pinned to a
commit with its licence in [`EXTERNAL_SKILLS.json`](EXTERNAL_SKILLS.json); install on any machine with

```sh
python tools/install_external_skills.py --list
python tools/install_external_skills.py --install            # into ~/.claude/skills
```

They run in Claude Code beside White Rose. The White Rose runtime never imports them (AGENTS.md);
what was worth keeping is re-implemented natively and listed below.

| # | Skill (repo, licence) | Installed as | How White Rose uses it |
|---|---|---|---|
| 1 | Impeccable (pbakaus, Apache-2.0) | `impeccable` | design vocabulary for critique/polish of any page White Rose renders (reports, artifact pages) |
| 2 | Unslop (heydamir, CC BY 4.0) | `unslop` | **native capability `design.slop_audit`**: its sign list, incl. the Arabic/RTL rules, as a deterministic scan with line and fix. Credit kept in every result |
| 3 | Hallmark (Nutlope, MIT) | `hallmark` | new pages that look designed; cross-checked for `design.slop_audit` |
| 4 | UI UX Pro Max (nextlevelbuilder, MIT) | `ui-ux-pro-max` + 6 | palettes, font pairings and UX rules when White Rose builds a UI; contrast stays with `look.palette_gate` |
| 5 | HyperFrames (HeyGen, Apache-2.0) | `hyperframes` + 8 | HTML-to-video films; complements `render.local_html_capture` and `film.frameclock` |
| 6 | Archify (tt-a1i, Apache-2.0) | `archify`, `archify-pr` | diagrams of the White Rose capability graph and pipelines |
| 7 | Cloudflare Security Audit (MIT) | `security-audit` | security review of White Rose changes before a release |
| 8 | Matt Pocock skills (MIT) | 23 skills; `code-review` installed as `matt-code-review` (clashes with Claude Code's built-in) | `handoff`, `grill-me`, `tdd`, `writing-for-agents` for White Rose work and its MEMORY.md entries |
| 9 | Superpowers (obra, MIT) | 15 skills | `verification-before-completion`, `systematic-debugging`, `writing-plans` match the constitution's rule: no "done" without evidence |

Rules that still hold: no payment, publishing, device access or messaging from any of these skills
without the owner's explicit yes; a skill being installed is not proof it worked on a White Rose task.
