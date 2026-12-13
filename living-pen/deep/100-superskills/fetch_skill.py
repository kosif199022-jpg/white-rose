#!/usr/bin/env python3
"""Fetch one 100-superskills SKILL.md via the GitHub connector CLI.
Usage: fetch_skill.py <skill-name>
Writes: ~/workspace/living-pen-build/deep/100-superskills/sources/<skill>.md
Exit 0 on success, 2 on 429/blocked, 1 on other failure.
"""
import json, subprocess, sys, os

BASE = os.path.expanduser("~/workspace/living-pen-build/deep/100-superskills/sources")
os.makedirs(BASE, exist_ok=True)

skill = sys.argv[1]
out = os.path.join(BASE, skill + ".md")
if os.path.exists(out) and os.path.getsize(out) > 500:
    print(f"SKIP {skill} already fetched")
    sys.exit(0)

args = json.dumps({"owner": "kosif199022-jpg", "repo": "100-superskills",
                   "path": f"skills/{skill}/SKILL.md"})
r = subprocess.run(["/opt/hatch/bin/github", "call-read-tool",
                    "--name", "get_file_contents", "--arguments-json", args],
                   capture_output=True, text=True, timeout=120)
try:
    d = json.loads(r.stdout)
except Exception:
    print(f"FAIL {skill}: unparseable output: {r.stdout[:300]} {r.stderr[:300]}")
    sys.exit(1)
blob = json.dumps(d)
if "429" in blob or "rate limit" in blob.lower():
    print(f"BLOCKED-429 {skill}")
    sys.exit(2)
if not d.get("ok"):
    print(f"FAIL {skill}: {blob[:400]}")
    sys.exit(1)
text = None
for item in d.get("result", {}).get("content", []):
    res = item.get("resource")
    if res and res.get("text"):
        text = res["text"]
        break
if not text:
    print(f"FAIL {skill}: no resource text: {blob[:400]}")
    sys.exit(1)
with open(out, "w", encoding="utf-8") as f:
    f.write(text)
print(f"OK {skill} {len(text)} bytes")
