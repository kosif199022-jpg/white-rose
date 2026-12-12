"""film.blender_connect: Step 0 contract, honest absence, and a real subprocess
run of the check script against a stand-in Blender (Blender itself is not
needed for these tests)."""
import json
import os
import socket
import stat
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

from white_rose import blender_connect, core

FAKE_BLENDER = textwrap.dedent('''\
    #!{python}
    """Stand-in for `blender -b --factory-startup --python SCRIPT -- OUT [render]`."""
    import runpy, sys, types
    args = sys.argv[1:]
    script = args[args.index("--python") + 1]
    tail = args[args.index("--"):]
    class Objects(list):
        def new(self, name, data): return types.SimpleNamespace(name=name, data=data)
        def remove(self, obj, do_unlink=True): super().remove(obj)
    class Mesh:
        def __init__(self): self.vertices = []
        def from_pydata(self, v, e, f): self.vertices = list(v)
    objects = Objects()
    class Linker:
        def link(self, obj): objects.append(obj)
    render = types.SimpleNamespace(engine="BLENDER_EEVEE_NEXT", resolution_x=0, resolution_y=0,
                                   resolution_percentage=0, filepath="")
    scene = types.SimpleNamespace(collection=types.SimpleNamespace(objects=Linker()),
                                  render=render, camera=None)
    def do_render(write_still=True):
        open(render.filepath, "wb").write(b"png")
    class RenderEngine: pass
    class AbstractRenderEngine(RenderEngine): pass  # no bl_idname, like Blender 4.3
    bpy = types.SimpleNamespace(
        app=types.SimpleNamespace(version_string="9.9.9 stand-in", background=True),
        types=types.SimpleNamespace(RenderEngine=RenderEngine),
        context=types.SimpleNamespace(scene=scene),
        data=types.SimpleNamespace(objects=objects,
            meshes=types.SimpleNamespace(new=lambda n: Mesh(), remove=lambda m: None),
            cameras=types.SimpleNamespace(new=lambda n: object())),
        ops=types.SimpleNamespace(render=types.SimpleNamespace(render=do_render)))
    sys.modules["bpy"] = bpy
    sys.argv = [script] + tail
    runpy.run_path(script, run_name="__main__")
''')


def fake_blender(folder):
    path = Path(folder) / ("blender.cmd" if os.name == "nt" else "blender")
    path.write_text(FAKE_BLENDER.format(python=sys.executable), encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return str(path)


@unittest.skipIf(os.name == "nt", "stand-in Blender uses a shebang script")
class BlenderConnectTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.blender = fake_blender(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.stack = mock.patch.dict(os.environ, {"BLENDER": self.blender})
        self.stack.start()
        self.addCleanup(self.stack.stop)

    def test_registered(self):
        self.assertIn("film.blender_connect", core.HANDLERS)
        ids = [s["id"] for s in core.plan("connect blender 3d test")["steps"]]
        self.assertIn("film.blender_connect", ids)

    def test_headless_check_passes_with_render(self):
        out = blender_connect.connect({"mode": "headless", "blender": self.blender,
                                       "run_test": True, "render": True})
        self.assertTrue(out["ready"], out)
        self.assertEqual(out["route"], "headless")
        self.assertEqual(out["check"]["blender_version"], "9.9.9 stand-in")
        ids = {c["id"]: c["ok"] for c in out["check"]["checks"]}
        self.assertEqual(ids, {"bpy-import": True, "scene-edit": True,
                               "render-still": True, "scene-clean": True})

    def test_found_but_not_run_is_not_ready(self):
        out = blender_connect.connect({"mode": "headless", "blender": self.blender})
        self.assertFalse(out["ready"])
        self.assertTrue(out["verdict"].startswith("not_tested"))

    def test_failing_blender_is_reported(self):
        bad = Path(self.tmp.name) / "broken"
        bad.write_text("#!/bin/sh\necho boom >&2\nexit 3\n")
        bad.chmod(0o755)
        with mock.patch.dict(os.environ, {"BLENDER": str(bad)}):
            out = blender_connect.connect({"mode": "headless", "run_test": True})
        self.assertFalse(out["ready"])
        self.assertIn("boom", out["check"]["error"])

    def test_absent_blender_is_honest(self):
        with mock.patch.object(blender_connect, "_candidates", return_value=[("PATH", "/nonexistent/blender")]):
            out = blender_connect.connect({"mode": "headless", "run_test": True})
        self.assertFalse(out["ready"])
        self.assertEqual(out["steps"][1]["state"], "skipped")
        self.assertIsNone(out["check"])

    def test_mcp_port_probe_localhost_only(self):
        server = socket.socket()
        server.bind(("127.0.0.1", 0)); server.listen(1)
        port = server.getsockname()[1]
        try:
            out = blender_connect.connect({"mode": "mcp", "port": port})
        finally:
            server.close()
        self.assertFalse(out["ready"])
        self.assertIsNone(out["route"])
        self.assertEqual(out["steps"][1]["state"], "unverified")
        self.assertIn("claude_code", out["mcp_register"])

    def test_payload_cannot_select_program_to_run(self):
        with mock.patch.object(blender_connect, "run_check") as runner:
            with self.assertRaisesRegex(ValueError, "host environment"):
                blender_connect.connect({"mode": "headless", "blender": sys.executable,
                                         "run_test": True})
            runner.assert_not_called()

    def test_file_bridge_never_started(self):
        out = blender_connect.connect({"mode": "auto", "blender": self.blender})
        bridge = [s for s in out["steps"] if s["id"] == "file-bridge"][0]
        self.assertEqual(bridge["state"], "not_started")

    def test_bad_payloads(self):
        for bad in ({"mode": "remote"}, {"blender": "relative/blender"}, {"run_test": "yes"},
                    {"timeout": 5}, {"port": 80}, {"host": "10.0.0.1"}):
            with self.assertRaises(ValueError):
                blender_connect.connect(bad)


if __name__ == "__main__":
    unittest.main()
