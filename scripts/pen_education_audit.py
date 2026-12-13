"""Audit Living Pen teach/ corpus against White Rose capabilities.

Counts every file, extracts structural signals only (headings, rule
markers, demo function names, math notation presence) — no lesson text
is copied into the output. Original code, stdlib only.
"""
import ast
import json
import os
import re
import sys
from collections import Counter

ROOT = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "living-pen", "teach")
CAPS = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "capabilities.json")

RULE_MARK = re.compile(r"(?im)^\s*(?:[-*]\s*)?(?:قاعدة|rule)\s*\d+")
EX_MARK = re.compile(r"(?im)^\s*(?:[-*]\s*)?(?:تمرين|exercise)\s*\d+")
MATH = re.compile(r"[=<>≤≥√πθλΔΣ∫]|sin\(|cos\(|sqrt|atan2")


def audit(root=ROOT):
    files, by_top, by_ext = [], Counter(), Counter()
    rules = exercises = math_files = demo_funcs = 0
    topics = Counter()
    for dirpath, _dirs, names in os.walk(root):
        for name in sorted(names):
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, root)
            top = rel.split(os.sep)[0] if os.sep in rel else "(root)"
            by_top[top] += 1
            by_ext[os.path.splitext(name)[1].lower()] += 1
            files.append(rel)
            try:
                text = open(path, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            rules += len(RULE_MARK.findall(text))
            exercises += len(EX_MARK.findall(text))
            if MATH.search(text):
                math_files += 1
            if name.endswith(".py"):
                try:
                    tree = ast.parse(text)
                    demo_funcs += sum(
                        isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                        for n in ast.walk(tree))
                except SyntaxError:
                    pass
            for word in ("perspective", "anatomy", "colour", "color",
                         "composition", "light", "shadow", "motion",
                         "story", "prompt", "physics", "geometry"):
                if word in text.lower():
                    topics[word] += 1
    caps = json.load(open(CAPS, encoding="utf-8"))
    return {
        "teach_files": len(files),
        "by_top": dict(sorted(by_top.items())),
        "by_ext": dict(by_ext.most_common()),
        "rule_markers": rules,
        "exercise_markers": exercises,
        "files_with_math_notation": math_files,
        "demo_functions": demo_funcs,
        "topic_file_hits": dict(topics.most_common()),
        "white_rose_capabilities": caps["count"],
        "capability_groups": caps["groups"],
    }


if __name__ == "__main__":
    out = audit(sys.argv[1] if len(sys.argv) > 1 else ROOT)
    print(json.dumps(out, ensure_ascii=False, indent=1))
