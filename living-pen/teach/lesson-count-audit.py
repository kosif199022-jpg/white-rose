#!/usr/bin/env python3
"""Living Pen lesson-count audit — verifies PROGRESS.md totals against disk.

Counts lessons / rules / exercises from the actual lesson .md files under
teach/, handling every rule/exercise format used across the waves:

  Format A (early waves):  ## (أ) القواعد — Rules section, rules are
      `### N. <title>` headings inside it; exercises are `N. **...**`
      numbered items inside ## (د) التمارين — Exercises.
  Format B (later waves):  `### القاعدة N` / `### التمرين N` headings.
  Format C:                `**القاعدة N**` / `**التمرين N**` bold lines.
  Format D (English):      `### Rule N` / `### Exercise N` headings.
  Format E (English lists): `## RULES` / `## EXERCISES` sections with
      numbered-list items (also `### A.` subsections inside RULES).
  Format F (scribd parts):  `# الجزء الأول: القواعد` + rules as
      `## قاعدة N — <title>` headings.
  Format G (scribd parts):  `# الجزء الثاني: القواعد` + rules as numbered
      list items `N. **R<n> — ...**` (e.g. FORCE mattesi).
  Format H (scribd wave 2): `## ٢. القواعد (RULES)` + rules as bold lines
      `**R<n> — <title>**` (e.g. Morpho Lauricella).
  Format I (scribd wave 2): rules as a Markdown table `| R<n> | **title** |
      application |` inside the rules section (e.g. Gheno anatomy guide).
  Format J (deep-learning SEG3): rules as list items
      `- **R<n> (§...)** ...` (numbered R1-R78, one per bullet).
  Format K (scribd drawing wave): rules as `### قاعدة N — <title>` /
      `#### قاعدة N — <title>` headings (H3/H4, no definite article —
      format F is H2 only, format B needs «القاعدة»). Placed LAST like
      J: it can only fire for files no earlier format matched (verified
      2026-12-07: the pattern matches exactly 10 files in teach/, 7 of
      them already counted via earlier formats, 3 newly counted).
  Format L (montage wave, 2026-12-07): rules as bold lines
      `**قاعدة N — <title>**` (no definite article) INSIDE the
      `## (أ) القواعد` section. A refinement of format A, not a new
      branch: format A counts `### N.` headings, which in this file are
      subsection headings (Exposure, Lenses, … — 5 of them), not rules;
      the real rules are the 24 bold lines. L fires only inside the A
      branch, only when the bold numbers form the complete sequence
      1..M with M > the A count — so a genuine A file with a stray bold
      cross-reference keeps its A count. Blast radius verified
      2026-12-07: exactly 2 files in teach/ carry bold `**قاعدة N`
      lines — american-cinematographer-manual.md (A, 5 -> 24) and
      directing-actors-weston.md (B, already 40 = 40, unaffected).
  Section titles may carry Latin (a)/(b)/(c)/(d) or Arabic (أ)/(ب) markers,
  'الجزء الأول:' prefixes, or '1)'/'٢.' numbering — all stripped before
  matching the leading title word.

Segments (.SEG / -segment- files) are counted separately — they are parts
of one lesson, not lessons. BLOCKED/PARTIAL files hold no counted lesson.
Attachments (teach/attachments/) are counted separately, matching the
PROGRESS.md "(ومع المرفقات: ...)" convention.

Usage: python3 lesson-count-audit.py [teach_dir] [out_json]
Exit 0 always; the report carries the verdict.
"""
import json
import os
import re
import sys
from collections import Counter

TEACH = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
    "~/workspace/living-pen-build/teach")
OUT = sys.argv[2] if len(sys.argv) > 2 else None

# Top-level non-lesson files (indexes, lists, audits, scouts, QA batches).
SKIP_TOP = {
    "PROGRESS.md", "CURRICULUM.md", "DRAWING.md", "DRAWING100.md",
    "DRAWING100_CANON.md", "DRAWING_THOUSANDS.md", "MATH_PHYSICS.md",
    "NOVELS.md", "PLANNING_THINKING.md", "PROMPT_100_LIST.md",
    "PROMPT_50_LIST.md", "PROMPT_IMAGE.md", "PROMPT_WRITING.md",
    "REPOS.md", "REPOS_INTEGRATION.md", "TOP30_DRAWING.md",
    "ARCHIVE_DRAWING.md", "AUDIT_FULL_VS_PARTIAL.md", "AUDIT_VERIFY1.md",
    "ATTACHMENTS.md", "LOCAL_LIBRARY_TRIAGE.md", "SCRIBD_VERIFIED.md",
    "THINKING_DIRECTING100.md", "WAVE10.md", "sin-identity-verdict.md",
}
SKIP_NAME = re.compile(r"(SCOUT|QA_BATCH|drawing100-source-check|_scout_)")
SKIP_DIR = {".venv-demos", "__pycache__", ".scratch-taco-secret"}

RULES_SEC = re.compile(r"^##\s*\(?[أa]\)?\s*القواعد", re.M)
RULES_SEC_LOOSE = re.compile(r"^#{1,3}\s*.*القواعد", re.M)
EX_SEC = re.compile(r"^#{1,3}\s*.*تمارين", re.M)
RULES_SEC_EN = re.compile(r"^#{1,3}\s*RULES\b", re.M)
EX_SEC_EN = re.compile(r"^#{1,3}\s*EXERCISES\b", re.M)
H2 = re.compile(r"^#{1,3}\s", re.M)
FMT_F_RULE = re.compile(r"^##\s*قاعدة\s+\d+", re.M)
FMT_H_RULE = re.compile(r"^\*\*R\d+\s*[—\-:]", re.M)
FMT_I_RULE = re.compile(r"^\|\s*R\d+\s*\|", re.M)
FMT_J_RULE = re.compile(r"^-\s*\*\*R\d+\s*[(\u2014\-:]", re.M)
FMT_K_RULE = re.compile(r"^#{2,4}\s*قاعدة\s+\d+", re.M)
FMT_L_RULE = re.compile(r"^\*\*قاعدة\s+\d+", re.M)


def count_in_rules_section(text, pat):
    rs = find_section(text, "rules")
    return len(pat.findall(rs)) if rs else 0

FMT_B_RULE = re.compile(r"^#{1,4}\s*القاعدة\s+\d+", re.M)
FMT_B_EX = re.compile(r"^#{1,4}\s*التمرين\s+\d+", re.M)
FMT_C_RULE = re.compile(r"^\*\*القاعدة\s+\d+", re.M)
FMT_C_EX = re.compile(r"^\*\*التمرين\s+\d+", re.M)
FMT_D_RULE = re.compile(r"^#{1,4}\s*Rule\s+\d+", re.M)
FMT_D_EX = re.compile(r"^#{1,4}\s*Exercise\s+\d+", re.M)
FMT_A_RULE = re.compile(r"^###\s+\d+[.)]\s", re.M)
FMT_A_EX = re.compile(r"^\d+[.)]\s+\*\*", re.M)
FMT_LIST_ITEM = re.compile(r"^\d+[.)]\s", re.M)


def count_exercises_in_section(text):
    """Exercises inside a التمارين/EXERCISES section: bold numbered items,
    else any numbered items. Returns (count, style)."""
    es = section(text, EX_SEC) or section(text, EX_SEC_EN)
    if es is None:
        return 0, None
    n = len(FMT_A_EX.findall(es))
    if n:
        return n, "numbered-bold-items"
    n = len(FMT_LIST_ITEM.findall(es))
    return n, ("numbered-items" if n else None)


def count_rules_in_section(text, sec_pat):
    """Rules inside a RULES section: ### N. headings, else numbered items."""
    rs = section(text, sec_pat)
    if rs is None:
        return 0, None
    n = len(FMT_A_RULE.findall(rs))
    if n:
        return n, "numbered-headings"
    n = len(FMT_LIST_ITEM.findall(rs))
    return n, ("numbered-items" if n else None)


HEADING = re.compile(r"^(#{1,6})\s+(.*)$", re.M)


def _title_key(title):
    """Strip leading section markers so the real title word leads:
    (أ)/(د), الجزء الأول:, Arabic/Latin digits + ./), RULES — / EXERCISES —.
    Strips repeat until stable (e.g. '5. (د) التمارين' -> 'التمارين')."""
    t = title.strip()
    while True:
        t2 = re.sub(r"^\([أابجدهـوabcdABCD]\)\s*", "", t)
        t2 = re.sub(r"^الجزء\s+\S+\s*:\s*", "", t2)
        t2 = re.sub(r"^[٠-٩0-9]+\s*[.)\)]\s*", "", t2)
        if t2 == t:
            return t
        t = t2


def section_regex(text, start_pat):
    """Section by raw regex heading match (old behaviour): from the match to
    the next heading of equal or lower level. Used for the strict format-A
    '## (أ) القواعد' section only."""
    m = start_pat.search(text)
    if not m:
        return None
    level = len(m.group(0)) - len(m.group(0).lstrip("#"))
    rest = text[m.start():]
    for mm in re.finditer(r"^#{1,6}\s", rest, re.M):
        if mm.start() == 0:
            continue
        lvl = len(mm.group(0)) - len(mm.group(0).lstrip("#"))
        if lvl <= level:
            return rest[:mm.start()]
    return rest


def find_section(text, kind):
    """Text of the rules/exercises section: the first heading whose title
    STARTS with القواعد/RULES (kind='rules') or تمارين/EXERCISES
    (kind='exercises'), up to the next heading of equal or higher level.
    A rule heading like '### القاعدة 40 — ... تمارين ...' does NOT match:
    the title word must lead, so embedded mentions cannot hijack it."""
    heads = [(m.start(), len(m.group(1)), m.group(2).strip())
             for m in HEADING.finditer(text)]
    # Two passes: section-level headings (H1/H2) first — a '### التمارين ...'
    # knowledge subsection must not hijack the real '## (د) التمارين' section.
    for max_level in (2, 6):
        for i, (pos, level, title) in enumerate(heads):
            if level > max_level:
                continue
            key = _title_key(title)
            if kind == "rules":
                hit = (key.startswith("القواعد") or key.startswith("قواعد")
                       or key.upper().startswith("RULES"))
            else:
                hit = (key.startswith("تمارين") or key.startswith("التمارين")
                       or key.upper().startswith("EXERCISES"))
            if not hit:
                continue
            end = None
            for j in range(i + 1, len(heads)):
                if heads[j][1] <= level:
                    end = heads[j][0]
                    break
            return text[pos:end] if end else text[pos:]
    return None


def section(text, start_pat):
    """Back-compat wrapper. The strict format-A pattern uses the regex
    section finder (only the literal '## (أ) القواعد' heading); every other
    pattern uses the title-key section finder."""
    if start_pat is RULES_SEC:
        return section_regex(text, RULES_SEC)
    if start_pat is RULES_SEC_LOOSE or start_pat is RULES_SEC_EN:
        return find_section(text, "rules")
    return find_section(text, "exercises")


def count_file(path):
    text = open(path, encoding="utf-8", errors="ignore").read()
    fmt = None
    rules = exercises = 0
    eb = len(FMT_B_EX.findall(text))

    def ex_total():
        sec_n, _ = count_exercises_in_section(text)
        c_ex = len(FMT_C_EX.findall(text))
        d_ex = len(FMT_D_EX.findall(text))
        return max(eb, sec_n, c_ex, d_ex)

    # Format B first (most common in later waves).
    rb = len(FMT_B_RULE.findall(text))
    if rb:
        fmt, rules, exercises = "B", rb, ex_total()
    else:
        ra, _ = count_rules_in_section(text, RULES_SEC)
        if ra:
            # Format L (see docstring): bold **قاعدة N** lines inside
            # the rules section outnumber the ### N. headings only when
            # those headings are subsection titles, not rules. Require
            # the bold numbers to be exactly 1..M so a stray bold
            # cross-reference can never hijack a genuine A file.
            rl = count_in_rules_section(text, FMT_L_RULE)
            if rl > ra:
                rs_l = find_section(text, "rules") or ""
                nums_l = [int(n) for n in re.findall(
                    r"^\*\*قاعدة\s+(\d+)", rs_l, re.M)]
                if sorted(nums_l) == list(range(1, rl + 1)):
                    fmt, rules, exercises = "L", rl, ex_total()
                else:
                    fmt, rules, exercises = "A", ra, ex_total()
            else:
                fmt, rules, exercises = "A", ra, ex_total()
        else:
            rf = len(FMT_F_RULE.findall(text))
            if rf:
                fmt, rules, exercises = "F", rf, ex_total()
            else:
                re_, _ = count_rules_in_section(text, RULES_SEC_EN)
                if re_:
                    fmt, rules, exercises = "E", re_, ex_total()
                else:
                    rg, _ = count_rules_in_section(text, RULES_SEC_LOOSE)
                    if rg:
                        fmt, rules, exercises = "G", rg, ex_total()
                    else:
                        rh = count_in_rules_section(text, FMT_H_RULE)
                        if rh:
                            fmt, rules, exercises = "H", rh, ex_total()
                        else:
                            ri = count_in_rules_section(text, FMT_I_RULE)
                            if ri:
                                fmt, rules, exercises = "I", ri, ex_total()
                            else:
                                rc = len(FMT_C_RULE.findall(text))
                                if rc:
                                    fmt, rules, exercises = "C", rc, ex_total()
                                else:
                                    rd = len(FMT_D_RULE.findall(text))
                                    if rd:
                                        fmt, rules, exercises = "D", rd, ex_total()
                                    else:
                                        # Format J second-to-last: it can
                                        # only fire for files no earlier
                                        # format matched, so existing counts
                                        # cannot move (verified 2026-12-07:
                                        # the pattern matches exactly one
                                        # file in teach/, SEG3, 78 lines).
                                        rj = len(FMT_J_RULE.findall(text))
                                        if rj:
                                            fmt, rules, exercises = (
                                                "J", rj, ex_total())
                                        else:
                                            # Format K LAST (after J): same
                                            # guarantee (verified 2026-12-07:
                                            # the pattern matches exactly 10
                                            # files in teach/, 7 already
                                            # counted, 3 newly counted).
                                            rk = len(FMT_K_RULE.findall(text))
                                            if rk:
                                                fmt, rules, exercises = (
                                                    "K", rk, ex_total())
    # Duplicate rule numbers inside the counted format (real double-count risk).
    dup = []
    if fmt == "K":
        nums = re.findall(r"^#{2,4}\s*قاعدة\s+(\d+)", text, re.M)
        dup = [k for k, v in Counter(nums).items() if v > 1]
    elif fmt == "B":
        nums = re.findall(r"^#{1,4}\s*القاعدة\s+(\d+)", text, re.M)
        dup = [k for k, v in Counter(nums).items() if v > 1]
    elif fmt == "A":
        rs = section(text, RULES_SEC) or ""
        nums = re.findall(r"^###\s+(\d+)[.)]", rs, re.M)
        dup = [k for k, v in Counter(nums).items() if v > 1]
    elif fmt == "H":
        rs = find_section(text, "rules") or ""
        nums = re.findall(r"^\*\*R(\d+)\s*[—\-:]", rs, re.M)
        dup = [k for k, v in Counter(nums).items() if v > 1]
    elif fmt == "L":
        rs = find_section(text, "rules") or ""
        nums = re.findall(r"^\*\*قاعدة\s+(\d+)", rs, re.M)
        dup = [k for k, v in Counter(nums).items() if v > 1]
    return {"path": path, "format": fmt, "rules": rules,
            "exercises": exercises, "dup_rule_numbers": dup}


def main():
    lessons, segments, attachments, other = [], [], [], []
    for root, dirs, files in os.walk(TEACH):
        rel_root = os.path.relpath(root, TEACH)
        dirs[:] = [d for d in dirs if d not in SKIP_DIR and not d.startswith(".")]
        for f in sorted(files):
            if not f.endswith(".md"):
                continue
            p = os.path.join(root, f)
            rel = os.path.relpath(p, TEACH)
            if rel_root == "." and f in SKIP_TOP:
                continue
            if SKIP_NAME.search(rel):
                continue
            if ".BLOCKED" in f or ".PARTIAL" in f:
                other.append({"path": rel, "kind": "blocked-or-partial"})
                continue
            c = count_file(p)
            c["path"] = rel
            if c["rules"] == 0:
                other.append({"path": rel, "kind": "no-rules"})
                continue
            if rel.startswith("attachments/"):
                attachments.append(c)
            elif ".SEG" in f or "-segment-" in f:
                segments.append(c)
            else:
                lessons.append(c)

    def totals(rows):
        return {"lessons": len(rows),
                "rules": sum(r["rules"] for r in rows),
                "exercises": sum(r["exercises"] for r in rows)}

    # Claim: read from PROGRESS.md's latest totals line instead of a
    # hardcoded constant (the constant went stale for days while the
    # file moved on). Fall back to the last known constants if the
    # file is missing or unparseable, so the audit still runs.
    def read_claim():
        fallback = ({"lessons": 615, "rules": 24022, "exercises": 6153},
                    {"lessons": 629, "rules": 24530, "exercises": 6293})
        try:
            text = open(os.path.join(TEACH, "PROGRESS.md"),
                        encoding="utf-8", errors="ignore").read()
        except OSError:
            return fallback
        main_m = re.findall(
            r"الإجماليات الجديدة:\s*([\d,]+)\s*/\s*([\d,]+)\s*/\s*([\d,]+)",
            text)
        att_m = re.findall(
            r"ومع المرفقات:\s*([\d,]+)\s*/\s*([\d,]+)\s*/\s*([\d,]+)",
            text)
        if not main_m or not att_m:
            return fallback
        def tup(m):
            return {"lessons": int(m[0].replace(",", "")),
                    "rules": int(m[1].replace(",", "")),
                    "exercises": int(m[2].replace(",", ""))}
        return tup(main_m[-1]), tup(att_m[-1])

    claim, claim_with_att = read_claim()
    main_t = totals(lessons)
    att_t = totals(attachments)
    seg_t = totals(segments)
    combined = {"lessons": main_t["lessons"] + att_t["lessons"],
                "rules": main_t["rules"] + att_t["rules"],
                "exercises": main_t["exercises"] + att_t["exercises"]}
    report = {
        "teach_dir": TEACH,
        "claimed_progress_md_latest": claim,
        "claimed_with_attachments": claim_with_att,
        "main_lessons": main_t,
        "attachments": att_t,
        "segments_parts_of_one_lesson": seg_t,
        "combined_main_plus_attachments": combined,
        "gap_combined_vs_claim": {
            k: combined[k] - claim_with_att[k] for k in claim_with_att},
        "gap_main_vs_claim": {
            k: main_t[k] - claim[k] for k in claim},
        "formats": dict(Counter(r["format"] for r in lessons + attachments)),
        "lessons_with_zero_exercises":
            sum(1 for r in lessons if r["exercises"] == 0),
        "lessons_with_dup_rule_numbers":
            [r["path"] for r in lessons + attachments if r["dup_rule_numbers"]],
        "no_rule_files": [o["path"] for o in other],
        "per_lesson": lessons,
        "per_attachment": attachments,
        "per_segment": segments,
    }
    print(json.dumps({k: v for k, v in report.items()
                      if k not in ("per_lesson", "per_attachment",
                                   "per_segment", "no_rule_files")},
                     ensure_ascii=False, indent=2))
    if OUT:
        with open(OUT, "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=2)
        print("report written:", OUT)


if __name__ == "__main__":
    main()
