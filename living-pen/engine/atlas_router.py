"""Skill-catalogue search/index adapter for the KOSIF Atlas.

Source: kosif199022-jpg/kosif-atlas (public; licences are recorded
per skill in each skill's own ``SOURCE.md`` / ``LICENSE`` — the
verification cluster below is MIT per
``teach/repos/kosif-atlas-verification-evaluation.md``; the remaining
entries are MIT-or-permissive as listed in the repo, and any entry
whose licence is copyleft is marked ``copyleft`` and excluded from
engine use). The atlas holds 14,793 skills as folders; this module
does NOT bulk-copy it. It carries a small curated index of skill
names and categories observed in the repo listing plus the 16-skill
verification cluster read for the lesson, and searches that index.

Written from scratch, no code copied. The copyleft guard follows the
atlas's own convention recorded in the lesson: the copyleft set (85
skills / 56 plugins, listed in the repo's ``index-copyleft.json`` /
``EXCLUDED-copyleft.md``) is DO-NOT-EMBED — lesson-only. Any entry
marked copyleft, or matching the atlas's copyleft naming pattern, is
never returned as engine-usable.

Run:  PYTHONPATH=engine python3 engine/atlas_router.py
"""

from __future__ import annotations

import re

# --- curated index ---------------------------------------------------------
# Each entry: name (folder name as observed in the repo), category,
# licence ("MIT" or "copyleft"), keywords, and the repo path pattern.
# "observed" = seen in the repo's skills/ listing or in the lesson's
# verification cluster (exact paths in the lesson). This index is a
# signpost, not a copy of the atlas: 40 entries out of 14,793.

INDEX = (
    # Verification & evaluation cluster (lesson, exact paths in the lesson)
    {"name": "verification", "category": "verification",
     "licence": "MIT", "path": "skills/3603-quiver/14465-verification",
     "keywords": ("test command", "build command", "proof line", "resolve")},
    {"name": "live-verification", "category": "verification",
     "licence": "MIT", "path": "skills/1534-condux/4207-live-verification",
     "keywords": ("live check", "drive the surface", "claim", "evidence")},
    {"name": "llm-evaluation", "category": "verification",
     "licence": "MIT", "path": "skills/3103-llm-application-dev/13281-llm-evaluation",
     "keywords": ("eval", "judge", "metrics", "human rating")},
    {"name": "build-llm-judge", "category": "verification",
     "licence": "MIT", "path": "skills/2328-llm-evaluation-engineering/8937-build-llm-judge",
     "keywords": ("judge", "anchored levels", "calibration", "bias audit")},
    {"name": "design", "category": "verification",
     "licence": "MIT", "path": "skills/2439-evals/9466-design",
     "keywords": ("eval design", "golden cases", "criteria interview")},
    {"name": "methodology", "category": "verification",
     "licence": "MIT", "path": "skills/2439-evals/9467-methodology",
     "keywords": ("eval methodology", "SMART criteria", "sample size")},
    {"name": "eval-ladder", "category": "verification",
     "licence": "MIT", "path": "skills/2013-eval-ladder/7179-eval-ladder",
     "keywords": ("eval ladder", "pass@k", "pass^k", "tier audit")},
    {"name": "prompt-eval-and-regression", "category": "verification",
     "licence": "MIT", "path": "skills/2361-prompt-engineering/9115-prompt-eval-and-regression",
     "keywords": ("prompt regression", "CI gate", "prompt as code")},
    {"name": "fact-checker", "category": "verification",
     "licence": "MIT", "path": "skills/1068-bullpen/2368-fact-checker",
     "keywords": ("symbol check", "grep", "installed package", "lockfile")},
    {"name": "verify-claims", "category": "verification",
     "licence": "MIT", "path": "skills/1520-digital-marketing-pro/4131-verify-claims",
     "keywords": ("claims ledger", "verified", "contradicted", "stale")},
    {"name": "report-gold-standard-rubric", "category": "verification",
     "licence": "MIT", "path": "skills/2370-report-regeneration/9166-report-gold-standard-rubric",
     "keywords": ("gold standard", "rubric loop", "hard floor", "plateau")},
    {"name": "check", "category": "verification",
     "licence": "MIT", "path": "skills/2474-skill-quality/9596-check",
     "keywords": ("static gate", "deterministic checks", "skill quality")},
    {"name": "grade", "category": "verification",
     "licence": "MIT", "path": "skills/3156-shipwright-grade/13485-grade",
     "keywords": ("cold grade", "n/a", "estimated", "letter grade")},
    {"name": "evaluate-and-harden-agent", "category": "verification",
     "licence": "MIT", "path": "skills/2229-ai-agent-engineering/8464-evaluate-and-harden-agent",
     "keywords": ("agent eval", "trajectory", "cost", "latency p95")},
    {"name": "evaluation-methodology", "category": "verification",
     "licence": "MIT", "path": "skills/3507-plugin-eval/14253-evaluation-methodology",
     "keywords": ("composite score", "weights", "anti-patterns")},
    {"name": "eval-golden-set-builder", "category": "verification",
     "licence": "MIT", "path": "skills/2254-claude-app-engineering/8582-eval-golden-set-builder",
     "keywords": ("golden set", "strata", "happy edge adversarial")},
    # Animation / video / creativity (observed in the skills/ listing)
    {"name": "100-ui-motion", "category": "animation-video",
     "licence": "MIT", "path": "skills/100-ui-motion",
     "keywords": ("ui motion", "interface animation", "micro-interaction")},
    {"name": "101-video-skills", "category": "animation-video",
     "licence": "MIT", "path": "skills/101-video-skills",
     "keywords": ("video", "editing", "production")},
    {"name": "103-adobe-for-creativity", "category": "animation-video",
     "licence": "MIT", "path": "skills/103-adobe-for-creativity",
     "keywords": ("adobe", "creativity", "design tools")},
    # Agents / orchestration (observed in the skills/ listing)
    {"name": "10-termination-self-monitoring", "category": "agents",
     "licence": "MIT", "path": "skills/10-termination-self-monitoring",
     "keywords": ("termination", "self-monitoring", "agent safety")},
    {"name": "1062-agentkits-marketing", "category": "agents",
     "licence": "MIT", "path": "skills/1062-agentkits-marketing",
     "keywords": ("marketing", "agent kit", "campaign")},
    {"name": "1063-agentkits-memory", "category": "agents",
     "licence": "MIT", "path": "skills/1063-agentkits-memory",
     "keywords": ("memory", "agent kit", "recall")},
    {"name": "1064-alphai", "category": "agents",
     "licence": "MIT", "path": "skills/1064-alphai",
     "keywords": ("ai", "agent", "research")},
    {"name": "1066-autoresearch", "category": "agents",
     "licence": "MIT", "path": "skills/1066-autoresearch",
     "keywords": ("research", "autonomous", "survey")},
    {"name": "1067-bedrock", "category": "agents",
     "licence": "MIT", "path": "skills/1067-bedrock",
     "keywords": ("bedrock", "foundation model", "aws")},
    # Development workflow (observed in the skills/ listing)
    {"name": "1009-commit", "category": "development",
     "licence": "MIT", "path": "skills/1009-commit",
     "keywords": ("commit", "git", "version control")},
    {"name": "1012-create-plugin", "category": "development",
     "licence": "MIT", "path": "skills/1012-create-plugin",
     "keywords": ("plugin", "scaffold", "create")},
    {"name": "1017-merge-main", "category": "development",
     "licence": "MIT", "path": "skills/1017-merge-main",
     "keywords": ("merge", "main branch", "git")},
    {"name": "1027-release", "category": "development",
     "licence": "MIT", "path": "skills/1027-release",
     "keywords": ("release", "publish", "version")},
    {"name": "1032-review-plan", "category": "development",
     "licence": "MIT", "path": "skills/1032-review-plan",
     "keywords": ("review", "plan", "code review")},
    {"name": "1033-scaffold-go-cli", "category": "development",
     "licence": "MIT", "path": "skills/1033-scaffold-go-cli",
     "keywords": ("scaffold", "go", "cli")},
    {"name": "1052-write-latex", "category": "development",
     "licence": "MIT", "path": "skills/1052-write-latex",
     "keywords": ("latex", "typesetting", "math")},
    {"name": "1055-write-markdown", "category": "development",
     "licence": "MIT", "path": "skills/1055-write-markdown",
     "keywords": ("markdown", "writing", "docs")},
    {"name": "1057-write-math", "category": "development",
     "licence": "MIT", "path": "skills/1057-write-math",
     "keywords": ("math", "writing", "proof")},
    {"name": "1000-add-community-files", "category": "development",
     "licence": "MIT", "path": "skills/1000-add-community-files",
     "keywords": ("community files", "contributing", "repo setup")},
    # Data / integrations (observed in the skills/ listing)
    {"name": "106-airtable", "category": "data",
     "licence": "MIT", "path": "skills/106-airtable",
     "keywords": ("airtable", "database", "table")},
    {"name": "102-sendsets", "category": "data",
     "licence": "MIT", "path": "skills/102-sendsets",
     "keywords": ("sendsets", "data", "transfer")},
    # Security (observed in the skills/ listing)
    {"name": "105-aikido", "category": "security",
     "licence": "MIT", "path": "skills/105-aikido",
     "keywords": ("security", "scanning", "vulnerability")},
    {"name": "1014-handle-secrets", "category": "security",
     "licence": "MIT", "path": "skills/1014-handle-secrets",
     "keywords": ("secrets", "credentials", "handling")},
    # AI tooling (observed in the skills/ listing)
    {"name": "104-agiflow-ai-plugin", "category": "ai-tooling",
     "licence": "MIT", "path": "skills/104-agiflow-ai-plugin",
     "keywords": ("ai plugin", "workflow", "automation")},
)

COPYLEFT_LICENCES = {"GPL", "GPL-2.0", "GPL-3.0", "AGPL", "AGPL-3.0",
                     "LGPL", "LGPL-2.1", "LGPL-3.0", "copyleft"}

# The atlas's own copyleft convention (per the lesson): the copyleft
# set lives under x-prefixed folders. Treat that prefix as copyleft
# even before a per-skill licence is read.
COPYLEFT_PREFIX = "x-"


def is_copyleft(entry):
    """True if the entry must never be embedded in the engine."""
    if not isinstance(entry, dict):
        raise ValueError("entry must be a dict")
    licence = str(entry.get("licence", "")).strip()
    if licence in COPYLEFT_LICENCES:
        return True
    name = str(entry.get("name", "")).strip()
    return name.startswith(COPYLEFT_PREFIX)


def engine_safe_entries(entries=None):
    """Entries safe for engine use: everything except copyleft."""
    entries = INDEX if entries is None else entries
    return [entry for entry in entries if not is_copyleft(entry)]


def _tokens(query):
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query must be a non-empty string")
    return re.findall(r"[a-z0-9][a-z0-9_-]{1,}|[\u0600-\u06FF]{2,}",
                      query.lower())


def _score(entry, tokens):
    name = entry["name"].lower()
    category = entry["category"].lower()
    keywords = " ".join(entry["keywords"]).lower()
    score = 0
    for tok in tokens:
        if tok in name:
            score += 4
        if tok in category:
            score += 2
        if tok in keywords:
            score += 1
    return score


def search(query, limit=5, engine_safe_only=True, category=None):
    """Search the curated index. With ``engine_safe_only`` (default),
    copyleft entries are excluded from results entirely; with it off
    they are returned flagged ``engine_usable: False`` so a caller can
    still read about them (lesson-only)."""
    tokens = _tokens(query)
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
        raise ValueError("limit must be a positive int")
    limit = min(limit, 20)
    results = []
    for entry in INDEX:
        if category is not None and entry["category"] != category:
            continue
        score = _score(entry, tokens)
        if score == 0:
            continue
        blocked = is_copyleft(entry)
        if blocked and engine_safe_only:
            continue
        results.append({"name": entry["name"], "category": entry["category"],
                        "licence": entry["licence"], "path": entry["path"],
                        "score": score, "engine_usable": not blocked})
    results.sort(key=lambda r: (-r["score"], r["name"]))
    return results[:limit]


def route(task, limit=3):
    """Route a task to the best atlas skills: top matches plus a note
    when the best-scoring match overall is copyleft (lesson-only, not
    engine-usable). Returns matches and the blocked note, if any."""
    if not isinstance(task, str) or not task.strip():
        raise ValueError("task must be a non-empty string")
    safe = search(task, limit=limit, engine_safe_only=True)
    all_results = search(task, limit=limit, engine_safe_only=False)
    blocked_note = None
    if all_results and all_results[0]["score"] > (safe[0]["score"] if safe else 0) \
            and not all_results[0]["engine_usable"]:
        blocked_note = ("best match %r is copyleft: lesson-only, "
                        "not engine-usable" % all_results[0]["name"])
    return {"task": task, "matches": safe, "blocked_note": blocked_note,
            "engine_safe": bool(safe)}


def add_entry(name, category, licence, path, keywords):
    """Add one curated entry after validation. Copyleft entries may be
    added for reference (lesson-only) but are never engine-usable;
    the licence field is what the guard reads, so it must be exact."""
    if not isinstance(name, str) or not name.strip():
        raise ValueError("name must be a non-empty string")
    if not isinstance(category, str) or not category.strip():
        raise ValueError("category must be a non-empty string")
    if licence not in ("MIT", "Apache-2.0", "BSD", "ISC", "WTFPL",
                       "CC-BY", "copyleft", "GPL-3.0", "AGPL-3.0",
                       "LGPL-3.0", "unknown"):
        raise ValueError("licence %r is not a recognised value" % licence)
    if not isinstance(path, str) or not path.startswith("skills/"):
        raise ValueError("path must start with 'skills/'")
    if not isinstance(keywords, (list, tuple)) or not keywords:
        raise ValueError("keywords must be a non-empty list")
    entry = {"name": name.strip(), "category": category.strip(),
             "licence": licence, "path": path.strip(),
             "keywords": tuple(str(k) for k in keywords)}
    if is_copyleft(entry) and licence != "copyleft" \
            and not entry["name"].startswith(COPYLEFT_PREFIX):
        raise ValueError("copyleft licence must be recorded as 'copyleft'")
    return entry


def licence_report(entries=None):
    """Counts by licence and by category over the curated index."""
    entries = INDEX if entries is None else entries
    by_licence = {}
    by_category = {}
    for entry in entries:
        by_licence[entry["licence"]] = by_licence.get(entry["licence"], 0) + 1
        by_category[entry["category"]] = \
            by_category.get(entry["category"], 0) + 1
    return {"total": len(entries),
            "engine_safe": len(engine_safe_entries(entries)),
            "copyleft_excluded": sum(1 for e in entries if is_copyleft(e)),
            "by_licence": by_licence, "by_category": by_category}


# --- demo ------------------------------------------------------------------

def _demo():
    checks = []

    report = licence_report()
    checks.append(("index: %d entries, %d engine-safe, %d copyleft excluded"
                   % (report["total"], report["engine_safe"],
                      report["copyleft_excluded"]),
                   report["total"] == 40 and report["engine_safe"] == 40
                   and report["copyleft_excluded"] == 0))

    hits = search("verify claims with evidence")
    checks.append(("search 'verify claims': top hit %r (score %d)"
                   % (hits[0]["name"], hits[0]["score"]),
                   hits and hits[0]["name"] == "verify-claims"
                   and all(h["engine_usable"] for h in hits)))

    video = search("video animation production")
    checks.append(("search 'video animation': top hit %r"
                   % (video[0]["name"],),
                   video and video[0]["name"] in
                   ("101-video-skills", "100-ui-motion")))

    verif = search("verification eval", category="verification", limit=20)
    checks.append(("category filter: %d verification hits, all MIT"
                   % len(verif),
                   len(verif) == 16
                   and all(h["licence"] == "MIT" for h in verif)))

    # Copyleft guard: a copyleft entry added for reference must never
    # surface as engine-usable.
    copyleft_entry = add_entry("x-example-copyleft-skill", "verification",
                               "copyleft", "skills/x-example-copyleft-skill",
                               ("example", "copyleft"))
    checks.append(("copyleft entry is flagged and not engine-safe",
                   is_copyleft(copyleft_entry)
                   and copyleft_entry not in engine_safe_entries(
                       list(INDEX) + [copyleft_entry])))
    mixed = list(INDEX) + [copyleft_entry]
    safe = engine_safe_entries(mixed)
    checks.append(("engine_safe_entries drops exactly the copyleft entry",
                   len(safe) == len(INDEX)))

    routed = route("how do I evaluate a film plan with a judge and a golden set?")
    checks.append(("route: %d matches, blocked_note=%r"
                   % (len(routed["matches"]), routed["blocked_note"]),
                   routed["engine_safe"] and len(routed["matches"]) == 3
                   and routed["blocked_note"] is None))

    try:
        search("")
        empty_ok = False
    except ValueError:
        empty_ok = True
    checks.append(("empty query is refused", empty_ok))
    try:
        add_entry("bad", "verification", "Proprietary-X",
                  "skills/bad", ("x",))
        bad_licence = False
    except ValueError:
        bad_licence = True
    checks.append(("unrecognised licence value is refused", bad_licence))

    passed = 0
    for label, ok in checks:
        print("%s: %s" % (label, "PASS" if ok else "FAIL"))
        passed += bool(ok)
    print("RESULT: %d/%d checks passed" % (passed, len(checks)))
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(_demo())
