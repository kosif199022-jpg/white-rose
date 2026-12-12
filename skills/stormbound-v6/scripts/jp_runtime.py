"""Find and run the Japanese motion runtimes, with evidence.

    python3 jp_runtime.py doctor                 # which runtimes answer, and their versions
    python3 jp_runtime.py run LANG SCRIPT OUT    # run a curve script, hash its output

LANG: ruby | nadesiko | tonyu2 | pyxel | pmpost | upmpost
`run` writes OUT (stdout of the script) and prints {lang, version, sha256}.
Those three fields are what delivery_report.py needs to list a tool as used.
Nothing is installed here: a missing runtime is reported, not fetched.
Nadesiko note: the counter of 「AからBまで繰り返す」 must be named
(「iを0からNまで繰り返す」); 「対象」 stays 0 there (regression found 2026-12-12).
"""
import hashlib, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def which_nako():
    for c in (os.environ.get("CNAKO3"), shutil.which("cnako3"), os.path.expanduser("~/jp-tools/node_modules/.bin/cnako3"),
              "/root/jp-tools/node_modules/.bin/cnako3"):
        if c and os.path.isfile(c):
            return c
    return None


RUNTIMES = {
    "ruby": (lambda: shutil.which("ruby"), ["--version"], lambda exe, s: [exe, s]),
    "nadesiko": (which_nako, ["-v"], lambda exe, s: [exe, s]),
    "tonyu2": (lambda: os.environ.get("TONYU2_RUN"), ["--version"], lambda exe, s: [exe, s]),
    "pyxel": (lambda: shutil.which("python3") if _has_module("pyxel") else None, ["-c", "import pyxel;print(pyxel.VERSION)"],
              lambda exe, s: [exe, s]),
    "pmpost": (lambda: shutil.which("pmpost"), ["--version"], lambda exe, s: [exe, "-ini", s]),
    "upmpost": (lambda: shutil.which("upmpost"), ["--version"], lambda exe, s: [exe, "-ini", s]),
}


def _has_module(name):
    import importlib.util
    return importlib.util.find_spec(name) is not None


def version(lang):
    find, vargs, _ = RUNTIMES[lang]
    exe = find()
    if not exe:
        return None, None
    try:
        out = subprocess.run([exe, *vargs], capture_output=True, text=True, timeout=30)
        line = (out.stdout or out.stderr).strip().splitlines()
        return exe, (line[0] if line else "unknown")
    except Exception as e:  # noqa: BLE001
        return exe, f"error: {e}"


def doctor():
    rep = {}
    for lang in RUNTIMES:
        exe, ver = version(lang)
        rep[lang] = {"present": bool(exe), "exe": exe, "version": ver}
    return rep


def run(lang, script, out):
    exe, ver = version(lang)
    if not exe:
        return {"lang": lang, "ok": False, "error": "runtime not found; install only with the owner's approval"}
    cmd = RUNTIMES[lang][2](exe, script)
    p = subprocess.run(cmd, capture_output=True, timeout=600)
    if p.returncode != 0:
        return {"lang": lang, "ok": False, "version": ver, "error": p.stderr.decode(errors="replace")[-800:]}
    with open(out, "wb") as fh:
        fh.write(p.stdout)
    return {"lang": lang, "ok": True, "version": ver, "script": script, "out": out,
            "sha256": hashlib.sha256(p.stdout).hexdigest(), "bytes": len(p.stdout)}


def main(argv):
    if len(argv) >= 2 and argv[1] == "doctor":
        print(json.dumps(doctor(), ensure_ascii=False, indent=1))
        return 0
    if len(argv) == 5 and argv[1] == "run":
        r = run(argv[2], argv[3], argv[4])
        print(json.dumps(r, ensure_ascii=False))
        return 0 if r["ok"] else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
