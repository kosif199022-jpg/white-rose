"""The pen's book adviser: search the rules it learned from books and get the ones that fit a task.

The lessons live in the repository's `teach/` folder as Markdown, one file per book, each rule
under a heading `### القاعدة N — title` (our own summaries, with the source in each file).
This module indexes those headings and bodies in memory and ranks them for a query, so an agent
or a person can ask "what do the books say about hatching / two-point perspective / edge
darkening" before drawing. It also reads the combined export `كل-استفادة-الكتب` (the index file
or its `parts/*.md`) when `LIVING_PEN_BOOKS` points at it.

Standard library only. Nothing is fetched; if the lessons are not on disk, the index is empty
and `status()` says so.
"""
from __future__ import annotations

import math
import os
import re
from pathlib import Path

_HERE = Path(__file__).resolve()
_TASHKEEL = re.compile(r"[ً-ٰٟـ]")
_WORD = re.compile(r"[A-Za-z0-9ء-ي]+")
_RULE = re.compile(r"^###\s+(?:القاعدة|قاعدة|Rule)\s*([0-9٠-٩]+)\s*[—:\-–.]*\s*(.*)$")
_STOP = set("في من على الى إلى عن مع هذا هذه ذلك التي الذي ما لا ان أن إن كل او أو ثم قد هو هي كان the a an of to in and or is for on with".split())
_CACHE = {}


def normalize(text):
    """Arabic-aware folding: no diacritics or tatweel, unified alef / yaa / taa marbuta, lowercase."""
    t = _TASHKEEL.sub("", text.lower())
    return t.translate(str.maketrans("أإآٱىة", "اااايه"))


def tokens(text):
    out = []
    for w in _WORD.findall(normalize(text)):
        if w in _STOP or len(w) < 2:
            continue
        if len(w) > 4 and w.startswith("ال"):
            w = w[2:]
        elif len(w) > 5 and w[:3] in ("وال", "بال", "كال", "فال"):
            w = w[3:]
        elif len(w) > 4 and w.startswith("لل"):
            w = w[2:]
        out.append(w)
    return out


def default_roots():
    env = os.environ.get("LIVING_PEN_BOOKS")
    roots = [Path(env)] if env else []
    roots.append(_HERE.parents[3] / "teach")          # <repo>/teach
    return [r for r in roots if r.exists()]


def _files(root):
    if root.is_file():
        return [root]
    out = []
    for p in sorted(root.rglob("*.md")):
        parts = p.relative_to(root).parts
        if any(s.startswith(".") for s in parts) or p.name.endswith(".BLOCKED.md"):
            continue
        out.append(p)
    return out


def parse_lessons(text, file="", track=""):
    """Rules of one Markdown lesson (or of a combined export, where `## ` starts a new book)."""
    rules, book, cur = [], "", None
    for line in text.splitlines():
        if line.startswith("# ") and not book:
            book = line[2:].strip()
        elif line.startswith("## ") and "—" in line and not line.startswith("## ("):
            book = line[3:].strip()                   # combined export: one "## book" per lesson
        m = _RULE.match(line)
        if m:
            cur = dict(book=book, file=file, track=track, number=int(m.group(1)), title=m.group(2).strip(), body=[])
            rules.append(cur)
        elif line.startswith("#"):
            cur = None
        elif cur is not None:
            cur["body"].append(line)
    for r in rules:
        r["body"] = "\n".join(r["body"]).strip()
    return rules


def load(roots=None, max_bytes=80_000_000):
    """All rules under the roots: list of dict(book, file, track, number, title, body)."""
    roots = [Path(r) for r in roots] if roots else default_roots()
    key = tuple(str(r) for r in roots)
    if key in _CACHE:
        return _CACHE[key]
    rules, total = [], 0
    for root in roots:
        for p in _files(root):
            size = p.stat().st_size
            if total + size > max_bytes:
                break
            total += size
            rel = p.relative_to(root) if root.is_dir() else Path(p.name)
            track = rel.parts[0] if len(rel.parts) > 1 else ""
            rules += parse_lessons(p.read_text(encoding="utf-8", errors="replace"), str(rel).replace(os.sep, "/"), track)
    df = {}
    for r in rules:
        r["_title"] = tokens(r["title"])
        r["_body"] = tokens(r["body"])
        for w in set(r["_title"]) | set(r["_body"]):
            df[w] = df.get(w, 0) + 1
    _CACHE[key] = dict(rules=rules, df=df)
    return _CACHE[key]


def status(roots=None):
    idx = load(roots)
    tracks = {}
    for r in idx["rules"]:
        tracks[r["track"] or "-"] = tracks.get(r["track"] or "-", 0) + 1
    return dict(rules=len(idx["rules"]), books=len({r["file"] for r in idx["rules"]}), tracks=tracks,
                roots=[str(r) for r in (roots or default_roots())],
                note="" if idx["rules"] else "no lessons on disk: clone the repository with teach/ or set LIVING_PEN_BOOKS")


def advise(query, k=8, track=None, roots=None, body_chars=600):
    """The k rules that best match a query (Arabic or English). Title matches count three times;
    rare words count more (idf). Returns list of dict(book, file, track, number, title, body, score)."""
    if not isinstance(query, str) or not query.strip() or len(query) > 2000:
        raise ValueError("query must be a non-empty string up to 2000 characters")
    if type(k) is not int or not 1 <= k <= 50:
        raise ValueError("k must be an integer in 1..50")
    idx = load(roots)
    q = list(dict.fromkeys(tokens(query)))
    n = max(len(idx["rules"]), 1)
    scored = []
    for r in idx["rules"]:
        if track and r["track"] != track:
            continue
        title, body = r["_title"], r["_body"]
        s, hit = 0.0, 0
        for w in q:
            tf = 3.0 * title.count(w) + body.count(w)
            if tf:
                hit += 1
                s += math.log(1 + n / idx["df"].get(w, 1)) * (tf / (tf + 1.5))
        if hit:
            scored.append((s * (hit / len(q)) ** 0.5, r))
    scored.sort(key=lambda x: -x[0])
    return [dict(book=r["book"], file=r["file"], track=r["track"], number=r["number"], title=r["title"],
                 body=r["body"][:body_chars], score=round(s, 3)) for s, r in scored[:k]]
