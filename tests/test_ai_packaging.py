"""AI-tool packaging: index, agent files, MCP server and the release archive.

The archive test unpacks a build into an empty folder and starts White Rose
from there, the way a downloaded copy is used.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from white_rose import agent_index, core  # noqa: E402

MCP_TOOLS = {"white_rose_capabilities", "white_rose_plan", "white_rose_describe", "white_rose_run"}


def mcp_session(start_script, cwd, calls):
    lines = [{"jsonrpc": "2.0", "id": 1, "method": "initialize",
              "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                         "clientInfo": {"name": "test", "version": "0"}}},
             {"jsonrpc": "2.0", "method": "notifications/initialized"}]
    lines += [{"jsonrpc": "2.0", "id": 10 + i, "method": m, "params": p}
              for i, (m, p) in enumerate(calls)]
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    out = subprocess.run([sys.executable, str(start_script)], cwd=cwd, env=env,
                         input="".join(json.dumps(x) + "\n" for x in lines),
                         capture_output=True, text=True, encoding="utf-8", timeout=120)
    replies = {r["id"]: r for r in map(json.loads, out.stdout.splitlines())}
    return replies


class IndexTests(unittest.TestCase):
    def test_index_covers_live_registry(self):
        index = agent_index.build()
        ids = [c["id"] for c in index["capabilities"]]
        self.assertEqual(index["count"], len(core.HANDLERS))
        self.assertEqual(set(ids), set(core.HANDLERS))
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(index["entry_points"]["mcp_stdio"]["tools"]), MCP_TOOLS)
        for c in index["capabilities"]:
            self.assertTrue(c["module"].startswith("white_rose."))
            self.assertTrue(c["purpose"] and c["inputs"])
            for key in ("payload_examples", "sample_output"):
                if c[key]:
                    self.assertTrue((ROOT / c[key]).is_file(), c[key])

    def test_committed_index_names_only_real_capabilities(self):
        data = json.loads((ROOT / "capabilities.json").read_text(encoding="utf-8"))
        self.assertEqual(data["schema"], agent_index.SCHEMA)
        self.assertLessEqual({c["id"] for c in data["capabilities"]}, set(core.HANDLERS))

    def test_describe(self):
        d = agent_index.describe("edit.srt")
        self.assertEqual(d["run"]["mcp"]["tool"], "white_rose_run")
        with self.assertRaises(ValueError):
            agent_index.describe("no.such.capability")

    def test_doctor_reports_optional_programs(self):
        report = agent_index.doctor()
        self.assertIn("ffmpeg", report["optional_programs"])
        self.assertTrue(all(isinstance(v, bool) for v in report["optional_programs"].values()))


class AgentFileTests(unittest.TestCase):
    def test_instruction_files_share_one_source(self):
        for name in ("CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn("AGENTS.md", text, name)
            self.assertIn("docs/AI-AGENT-GUIDE.md", text, name)
        self.assertTrue((ROOT / "docs/AI-AGENT-GUIDE.md").is_file())

    def test_mcp_configs_start_the_local_server(self):
        configs = {".mcp.json": ("mcpServers",), ".vscode/mcp.json": ("servers",),
                   "gemini-extension.json": ("mcpServers",)}
        for name, (key,) in configs.items():
            server = json.loads((ROOT / name).read_text(encoding="utf-8"))[key]["white-rose"]
            self.assertTrue(server["args"][-1].endswith("start_mcp.py"), name)
        ext = json.loads((ROOT / "gemini-extension.json").read_text(encoding="utf-8"))
        self.assertTrue((ROOT / ext["contextFileName"]).is_file())

    def test_requirements_pin_pillow(self):
        lines = [l for l in (ROOT / "requirements.txt").read_text().splitlines()
                 if l and not l.startswith("#")]
        self.assertTrue(lines and all(l.startswith("Pillow==") for l in lines))


class McpTests(unittest.TestCase):
    def test_tools_from_another_folder(self):
        with tempfile.TemporaryDirectory() as elsewhere:
            replies = mcp_session(ROOT / "start_mcp.py", elsewhere, [
                ("tools/list", {}),
                ("tools/call", {"name": "white_rose_describe", "arguments": {"capability": "edit.srt"}}),
                ("tools/call", {"name": "white_rose_run", "arguments": {
                    "capability": "edit.srt",
                    "payload": {"words": [{"text": "وردة", "start_ms": 0, "end_ms": 800}]}}}),
            ])
        self.assertEqual({t["name"] for t in replies[10]["result"]["tools"]}, MCP_TOOLS)
        described = json.loads(replies[11]["result"]["content"][0]["text"])
        self.assertEqual(described["id"], "edit.srt")
        ran = replies[12]["result"]
        self.assertNotIn("isError", ran)
        self.assertEqual(json.loads(ran["content"][0]["text"])["status"], "executed_unreviewed")


class WindowsEncodingTests(unittest.TestCase):
    def test_redirected_arabic_output_uses_utf8(self):
        env = {**os.environ, "PYTHONIOENCODING": "cp1252"}
        install = subprocess.run([sys.executable, "install.py"], cwd=ROOT,
                                 env=env, capture_output=True, timeout=120)
        self.assertEqual(install.returncode, 0, install.stderr)
        self.assertIn("\u0627\u0639\u0645\u0644", install.stdout.decode("utf-8"))
        listing = subprocess.run([sys.executable, "-m", "white_rose", "capabilities"],
                                 cwd=ROOT, env=env, capture_output=True, timeout=120)
        self.assertEqual(listing.returncode, 0, listing.stderr)
        self.assertEqual(len(json.loads(listing.stdout.decode("utf-8"))), len(core.HANDLERS))


class ReleaseArchiveTests(unittest.TestCase):
    def test_archive_runs_from_a_clean_folder(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import build_release
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            first = build_release.build(tmp / "a")
            second = build_release.build(tmp / "b")
            self.assertEqual(first["sha256"], second["sha256"], "archive must be reproducible")
            with zipfile.ZipFile(first["archive"]) as zf:
                names = zf.namelist()
                self.assertTrue(all(n.startswith("white-rose/") for n in names))
                self.assertFalse([n for n in names if "__pycache__" in n or "/releases/" in n
                                  or n.startswith("white-rose/.git/")])
                for required in build_release.REQUIRED + build_release.GENERATED:
                    self.assertIn("white-rose/" + required, names)
                manifest = json.loads(zf.read("white-rose/RELEASE-MANIFEST.json"))
                for name, digest in manifest["files"].items():
                    self.assertEqual(hashlib.sha256(zf.read("white-rose/" + name)).hexdigest(),
                                     digest, name)
                zf.extractall(tmp / "x")
            app = tmp / "x" / "white-rose"
            env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
            check = subprocess.run([sys.executable, "install.py"], cwd=app, env=env,
                                   capture_output=True, text=True, encoding="utf-8", timeout=120)
            self.assertEqual(check.returncode, 0, check.stderr)
            listed = subprocess.run([sys.executable, "-m", "white_rose", "capabilities"], cwd=app,
                                    env=env, capture_output=True, text=True, encoding="utf-8",
                                    timeout=120)
            self.assertEqual(len(json.loads(listed.stdout)), len(core.HANDLERS))
            index = json.loads((app / "capabilities.json").read_text(encoding="utf-8"))
            self.assertEqual(index["count"], len(core.HANDLERS))
            replies = mcp_session(app / "start_mcp.py", tmp, [("tools/list", {})])
            self.assertEqual({t["name"] for t in replies[10]["result"]["tools"]}, MCP_TOOLS)


class ReleaseSourceTests(unittest.TestCase):
    def test_build_fails_closed_and_only_packs_committed_runtime(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import build_release
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            root.mkdir()
            out = Path(tmp) / "out"
            def write(name, body="synthetic"):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(body, encoding="utf-8")
            def git(*args):
                subprocess.run(["git", "-C", str(root), *args], check=True,
                               capture_output=True)
            write("capabilities.json", "stale standing index")
            fixture = json.dumps({
                "version": "1.2.3", "count": 1, "requirements": {
                    "optional_programs": {}, "optional_python": {},
                }, "capabilities": [{
                    "id": "edit.srt",
                    "payload_examples": "examples/prompt.json",
                    "sample_output": "docs/sources.lock.json",
                }],
            })
            write("white_rose/agent_index.py", "def render(): return " + repr(fixture))
            for name in build_release.REQUIRED + ("docs/sources.lock.json",
                    "examples/prompt.json", ".gitignore", "local.note", "white_rose/native.rb"):
                write(name, "ignored.local\n" if name == ".gitignore" else "synthetic")
            with patch.object(build_release, "ROOT", root):
                with self.assertRaisesRegex(SystemExit, "verifiable Git checkout"):
                    build_release.build(out)
                git("init", "-q")
                git("add", "-A")
                git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                    "commit", "-qm", "Fixture")
                write("ignored.local")
                one = build_release.build(out)
                two = build_release.build(Path(tmp) / "again")
                self.assertEqual(one["sha256"], two["sha256"])
                with zipfile.ZipFile(one["archive"]) as zf:
                    for name in ("docs/sources.lock.json", "local.note", "ignored.local"):
                        self.assertNotIn("white-rose/" + name, zf.namelist())
                    self.assertIn("white-rose/white_rose/native.rb", zf.namelist())
                    entry = json.loads(zf.read("white-rose/capabilities.json"))["capabilities"][0]
                    self.assertIsNone(entry["sample_output"])
                    self.assertEqual(entry["payload_examples"], "examples/prompt.json")
                write("extra.tmp")
                with self.assertRaisesRegex(SystemExit, "clean checkout"):
                    build_release.build(out)
                (root / "extra.tmp").unlink()
                write("white_rose/core.py", "unsaved edits")
                with self.assertRaisesRegex(SystemExit, "clean checkout"):
                    build_release.build(out)


if __name__ == "__main__":
    unittest.main()
