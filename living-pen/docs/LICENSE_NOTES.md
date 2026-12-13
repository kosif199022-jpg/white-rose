# Living Pen — License Notes

**Repo:** kosif199022-jpg/living-pen ("القلم الحي")
**Date:** 2026-12-02
**Scope:** Local files only. No GitHub calls were made for this note. Sources: `~/workspace/custom-skills/red-rose/ADOPTION_REPORT.md` (sections "Known errors and gaps" and "Safety flags") and `~/workspace/living-pen-build/docs/capability-inventory.md`.

## 1. The license situation, honestly

- **No LICENSE file exists in the source repo.** The adoption report states this directly: "No LICENSE file exists at the repo root" (of the source tree, kosif199022-jpg/golden-dragon-alloy-private, path red-rose, branch main, from which Living Pen was adopted). No licence was found in the adopted Living Pen tree either.
- **No licence may be invented or chosen here.** The absence of a LICENSE file means there is no open-source licence to rely on, and no one may assume one. Adding any licence to living-pen is a decision for the repo owner only.
- **Default position until the owner decides:** all rights reserved. Nothing in the source grants a right to copy, redistribute, sublicense, or relicense the code.
- **Owner decision 2026-12-02: MIT licence.** The owner chose the MIT licence; see the `LICENSE` file at the repo root. This decision supersedes the all-rights-reserved default for living-pen; every restriction in §2 below still applies in full.

## 2. Restrictions that already apply to the material

- **Style-pack licences forbid republishing.** The adoption report records that style-pack licences forbid republishing. Style packs therefore must not be redistributed as part of living-pen (or separately) without a separate permission covering that use.
- **The five book schools embed book page references.** The five book schools in Living Pen embed references to book pages. Rights review is required before redistributing that material or claiming the books were ingested. Do not describe the books as ingested, licensed, or cleared unless and until that review is done and documented.
- **kosif-atlas copyleft plugins are segregated and not for embedding.** Copyleft-licensed (GPL / AGPL / MPL / CC-BY-SA) plugins from kosif-atlas are segregated from the Living Pen tree and must not be embedded in it. Embedding copyleft code would impose copyleft obligations on the combined work; segregation is the control that prevents that, and it must be maintained.
- **kosif-atlas-private is do-not-redistribute.** Material from kosif-atlas-private must not be redistributed at all. It must not be copied into living-pen, published, or shared outside its existing private scope.
- **Other gaps that affect licensing claims:** there is no requirements.txt, setup.py, or pyproject.toml in the source; dependencies are only inferable from imports. RELEASE_MANIFEST.json is stale (version 11 only) and RELEASE_MANIFEST_V19.json is referenced but does not exist. None of this changes the licence position, but it means no licence or provenance claim should be made on the basis of those manifests.

## 3. Recommendation

**Update 2026-12-02:** the owner chose the MIT licence, so this recommendation is superseded for living-pen; the §2 restrictions still apply in full.

**Do NOT add an open-source licence to living-pen without the owner's explicit decision.** The owner must choose the licence (or choose to keep all rights reserved) and state that choice explicitly. No licence text is to be added to the repo, and no licence is to be claimed in any README, notice, or release, until that decision is recorded.

## 4. Draft NOTICE file (for owner approval only)

**Update 2026-12-02:** superseded by the `LICENSE` file (MIT licence) per the owner's decision; the text below remains as a historical record only.

The text below is a draft only. It is **not** approved, **not** to be added to the repo, and **not** to be published unless and until the owner approves it explicitly.

---

```
Living Pen (القلم الحي)
Copyright — all rights reserved unless stated otherwise.

This repository is provided by its owner. All rights are reserved
unless a licence or permission is stated here or in a file in this
repository. No open-source licence currently applies to this work,
and none should be assumed.

Attribution
-----------
Living Pen was developed from the Red Rose / Living Pen work in the
private repository kosif199022-jpg/golden-dragon-alloy-private
(path red-rose / red-rose/living_pen). Attribution to that source
and to its owner is required in any permitted use.

Restrictions
------------
- Style packs: the licences of the included style packs forbid
  republishing. Do not republish style-pack material.
- Book schools: the five book schools embed references to book
  pages. Rights review is required before redistributing that
  material or claiming the books were ingested.
- Copyleft plugins: GPL / AGPL / MPL / CC-BY-SA plugins from
  kosif-atlas are segregated and must not be embedded in this
  repository.
- Private material: material from kosif-atlas-private is
  do-not-redistribute and must not be copied into this repository
  or shared.

No licence is granted by this notice. Any use beyond what the owner
has expressly permitted requires the owner's permission.
```

---

## 5. What is still needed from the owner

1. ~~Explicit decision: keep all rights reserved, or choose a named open-source licence (owner to name it).~~ **Decided 2026-12-02: MIT licence.**
2. Approval (or amendment) of the draft NOTICE text above.
3. Rights review of the five book schools before any redistribution or any claim that the books were ingested.
4. Confirmation that the kosif-atlas copyleft segregation and the kosif-atlas-private do-not-redistribute boundary are maintained in the living-pen build.
