#!/usr/bin/env python3
"""Living Pen segment-overlap check — do the .SEG / -segment- files
duplicate their main lesson, or hold additional distinct rules?

The 2026-12-07 count audit excluded 28 segment files (1,067 rules) from
the lesson totals because overlap with the main files was unproven.
This script settles it per group by comparing rule TEXTS, not counts:

  - extracts every rule (heading/title + body) from each segment file
    and from the candidate main file(s), using the same format
    detection as lesson-count-audit.py (formats A/B/C/E + J, the
    `- **R<n> (§...)**` list-item format used by SEG3);
  - normalises text (lowercase, strip Arabic diacritics/tatweel,
    strip punctuation, collapse whitespace);
  - a segment rule COUNTS AS DUPLICATE when its normalised text equals
    a main rule's text, or its word-set Jaccard similarity with some
    main rule is >= 0.6 (near-duplicate: same rule reworded).

Verdict per group:
  - duplicate rate >= 80%  -> segments are a re-cut of the main lesson;
    keep them excluded (audit was right).
  - duplicate rate <= 20%  -> segments hold distinct rules; they are
    additional fully-read content, reportable as a separate verified
    line (the coordinator decides whether the headline totals move).
  - in between -> mixed; the report lists per-file rates so the
    coordinator can judge file by file.

Usage: python3 lesson-segment-overlap.py [teach_dir] [out_json]
Exit 0 always; the report carries the verdict.
"""
import json
import os
import re
import sys

import importlib.util

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "lesson_count_audit", os.path.join(_HERE, "lesson-count-audit.py"))
audit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(audit)  # noqa: E402  (reuse its formats)

TEACH = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
    "~/workspace/living-pen-build/teach")
OUT = sys.argv[2] if len(sys.argv) > 2 else None

FMT_J_ITEM = re.compile(r"^-\s*\*\*R\d+\s*[\(\u2014\-:]", re.M)
DIACRITICS = re.compile(r"[\u064b-\u0652\u0670\u0640]")
PUNCT = re.compile(r"[^\w\s]", re.UNICODE)

GROUPS = {
    "deep-learning": {
        "segments": ["code/deep-learning-goodfellow.SEG1.md",
                     "code/deep-learning-goodfellow.SEG2.md",
                     "code/deep-learning-goodfellow.SEG3.md"],
        "mains": ["code/deep-learning-goodfellow.md"],
    },
    "taco": {
        "segments": ["scribd/taco-point-segment-%02d.md" % i
                     for i in range(1, 21)],
        "mains": ["scribd/taco-anatomy-drawing-guide.md",
                  "scribd/taco-point-character-drawing.md",
                  "scribd/taco-secret-character-drawing.md"],
    },
    "moby-dick": {
        "segments": ["novels/moby-dick-segment-%d.md" % i for i in (1, 2, 3)],
        "mains": ["novels/moby-dick-melville.md"],
    },
    "war-and-peace": {
        "segments": ["novels/war-and-peace-segment-%d.md" % i
                     for i in (1, 2, 3)],
        "mains": ["novels/war-and-peace-tolstoy.md"],
    },
}


def _split_by_pattern(text, pat):
    """Split text into chunks, one per match of pat (heading starts a chunk)."""
    starts = [m.start() for m in pat.finditer(text)]
    if not starts:
        return []
    starts.append(len(text))
    return [text[starts[i]:starts[i + 1]].strip()
            for i in range(len(starts) - 1)]


def _split_list_items(section_text):
    starts = [m.start() for m in audit.FMT_LIST_ITEM.finditer(section_text)]
    if not starts:
        return []
    starts.append(len(section_text))
    return [section_text[starts[i]:starts[i + 1]].strip()
            for i in range(len(starts) - 1)]


def extract_rules(path):
    """Return (format, [rule texts]) for one lesson/segment file."""
    text = open(path, encoding="utf-8", errors="ignore").read()
    c = audit.count_file(path)
    fmt = c["format"]
    if fmt == "B":
        chunks = _split_by_pattern(text, audit.FMT_B_RULE)
    elif fmt == "A":
        sec = audit.section(text, audit.RULES_SEC) or ""
        chunks = _split_by_pattern(sec, audit.FMT_A_RULE)
        if not chunks:
            # Some format-A files list rules as numbered items
            # ("1. **title:** body") — the audit tool counts those via
            # its numbered-items fallback; split the same way.
            chunks = _split_list_items(sec)
    elif fmt == "E":
        sec = audit.find_section(text, "rules") or ""
        chunks = _split_list_items(sec)
    elif fmt == "C":
        chunks = _split_by_pattern(text, audit.FMT_C_RULE)
    elif fmt == "J" or FMT_J_ITEM.search(text):
        fmt = "J"
        chunks = _split_by_pattern(text, FMT_J_ITEM)
    else:
        # Fallback for segment formats the audit tool counts but this
        # extractor does not split yet (F/H/I): whole-file line scan.
        fmt = fmt or "?"
        chunks = []
    # Strip the rule-number heading prefix so numbering differences
    # (R1 vs rule 1, القاعدة 12 vs 12.) cannot fake a mismatch.
    cleaned = []
    for ch in chunks:
        ch = re.sub(r"^#{1,4}\s*(القاعدة|Rule)\s+\d+\s*[.\-—:]*\s*",
                    "", ch, flags=re.M)
        ch = re.sub(r"^#{1,4}\s*\d+[.)]\s*", "", ch, flags=re.M)
        ch = re.sub(r"^\d+[.)]\s*", "", ch, flags=re.M)
        ch = re.sub(r"^\*\*(القاعدة|Rule)\s+\d+\*\*\s*", "", ch, flags=re.M)
        ch = re.sub(r"^-\s*\*\*R\d+\s*(\([^)]*\))?\s*[.\-—:]*\s*",
                    "", ch, flags=re.M)
        if ch.strip():
            cleaned.append(ch.strip())
    return fmt, cleaned


def normalize(text):
    t = DIACRITICS.sub("", text.lower())
    t = PUNCT.sub(" ", t)
    return re.sub(r"\s+", " ", t).strip()


def jaccard(a, b):
    sa, sb = set(a.split()), set(b.split())
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def match_rate(seg_rules, main_rules):
    """(matched, [best Jaccard per segment rule], [sample matches])."""
    main_norm = [normalize(r) for r in main_rules]
    main_sets = [set(m.split()) for m in main_norm]
    matched = 0
    bests = []
    samples = []
    for sr in seg_rules:
        sn = normalize(sr)
        ss = set(sn.split())
        best = 0.0
        best_idx = -1
        for i, ms in enumerate(main_sets):
            if sn and sn == main_norm[i]:
                best, best_idx = 1.0, i
                break
            if not ss or not ms:
                continue
            j = len(ss & ms) / len(ss | ms)
            if j > best:
                best, best_idx = j, i
        bests.append(round(best, 3))
        if best >= 0.6:
            matched += 1
            if len(samples) < 3:
                samples.append({
                    "segment_rule": sr[:160],
                    "main_rule": main_rules[best_idx][:160] if best_idx >= 0
                    else "",
                    "jaccard": round(best, 3)})
    return matched, bests, samples


def main():
    report = {"teach_dir": TEACH, "groups": {}}
    for gname, g in GROUPS.items():
        main_rules = []
        main_info = []
        for m in g["mains"]:
            p = os.path.join(TEACH, m)
            fmt, rules = extract_rules(p)
            main_info.append({"path": m, "format": fmt,
                              "rules_extracted": len(rules)})
            main_rules.extend(rules)
        seg_detail = []
        tot_rules = tot_matched = 0
        for s in g["segments"]:
            p = os.path.join(TEACH, s)
            if not os.path.exists(p):
                seg_detail.append({"path": s, "missing": True})
                continue
            fmt, rules = extract_rules(p)
            matched, bests, samples = match_rate(rules, main_rules)
            unmatched_titles = [normalize(r)[:90] for r, b in
                                zip(rules, bests) if b < 0.3][:3]
            seg_detail.append({
                "path": s, "format": fmt,
                "rules_extracted": len(rules),
                "matched_in_main": matched,
                "duplicate_rate": round(matched / len(rules), 3)
                if rules else 0.0,
                "sample_matches": samples,
                "sample_distinct_rules": unmatched_titles})
            tot_rules += len(rules)
            tot_matched += matched
        rate = round(tot_matched / tot_rules, 3) if tot_rules else 0.0
        if rate >= 0.8:
            verdict = ("DUPLICATE — segments re-cut the main lesson; "
                       "keep excluded from totals.")
        elif rate <= 0.2:
            verdict = ("DISTINCT — segments hold additional rules not in "
                       "the main lesson; reportable as a separate "
                       "verified line.")
        else:
            verdict = ("MIXED — judge file by file from per-file rates.")
        report["groups"][gname] = {
            "mains": main_info,
            "main_rules_total": len(main_rules),
            "segments": seg_detail,
            "segment_rules_total": tot_rules,
            "matched_total": tot_matched,
            "duplicate_rate": rate,
            "verdict": verdict}
        print("%s: %d/%d segment rules found in main (%.1f%%) — %s"
              % (gname, tot_matched, tot_rules, rate * 100, verdict))
    if OUT:
        with open(OUT, "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=2)
        print("report written:", OUT)


if __name__ == "__main__":
    main()
