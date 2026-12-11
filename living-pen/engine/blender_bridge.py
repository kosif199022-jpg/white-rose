"""Blender bridge — MCP client stub for Blender (Living Pen engine).

Re-implementation, in our own words and code, of the *protocol ideas*
taught by ahujasid/mcp-for-blender (now ahujasid/mcp-for-blender, GPLv3
from v2.4.0 — see the lesson in teach/repos/blender-mcp.md; DO-NOT-EMBED:
no code from that repository is copied here, and nothing from this
module is licensed under its terms).

How the real system works (two halves, one conversation):
  1. A Blender *addon* opens a plain TCP socket server inside Blender
     (default localhost:9876). It speaks JSON: a command is
     {"type": "<command>", "params": {...}} and the reply is
     {"status": "success"|"error", "result": ...} or {"message": ...}.
     Known command types include "ping", "get_scene_info" and
     "execute_code" (run arbitrary Blender Python in the live process).
  2. An MCP *server* (Python, run with `uvx mcp-for-blender`) speaks
     MCP / JSON-RPC 2.0 over stdio to the AI client, and forwards each
     tool call to the addon over that socket. Its tools include
     execute_blender_code, look, get_scene_info, generate_3d,
     search_assets / import_asset, and more.

What works here, now (no Blender, no MCP server installed):
    - building the exact payloads both halves expect (MCP JSON-RPC 2.0
      tools/call envelopes + addon socket commands), and validating them
    - building the Blender Python snippets those payloads carry
      (create a cube, animate it, capture the viewport)
    - the polite-failure path: connect() raises BlenderNotAvailable
      with a clear message and the install steps, never a bare
      traceback and never a fake "success"
What needs installing (Blender is NOT installed on this machine):
    - Blender 3.0+ and the addon + `uvx mcp-for-blender` (see
      INSTALL_STEPS below and the lesson). Only then can execute_code()
      and friends talk to a real Blender.

Security note, inherited from the source project: execute_code runs
arbitrary Python inside Blender, and the addon socket has no
authentication — keep it on localhost, on scenes you own, and save
before running code. Prefer BLENDER_MCP_SAFE_MODE=1 on the real
server when it is available.

Run the self-test / demo:
    python3 engine/blender_bridge.py
"""

import json
import socket

# Addon socket defaults, as documented by the source project.
DEFAULT_HOST = "localhost"
DEFAULT_PORT = 9876
CONNECT_TIMEOUT_S = 10.0
RESPONSE_TIMEOUT_S = 180.0

# MCP tool names exposed by the real server (subset this bridge builds).
TOOL_EXECUTE_CODE = "execute_blender_code"
TOOL_GET_SCENE_INFO = "get_scene_info"
TOOL_LOOK = "look"

INSTALL_STEPS = """To run against a real Blender, install these first
(Blender is NOT installed on this machine):
  1. Install Blender 3.0 or newer from https://www.blender.org/download/
  2. Install uv (official installer only, NOT `pip install uv`):
       Linux/macOS: curl -LsSf https://astral.sh/uv/install.sh | sh
  3. One-command setup (configures your MCP client + installs the addon):
       curl -LsSf https://www.mcp-for-blender.com/install.sh | sh
     ... or by hand:
       uvx mcp-for-blender install-addon
     then in Blender: Edit > Preferences > Add-ons > enable
     "Interface: MCP for Blender", press N in the 3D viewport and click
     "Start MCP Server" (default port 9876).
  4. Point your MCP client at the server, e.g. Claude Code:
       claude mcp add blender uvx mcp-for-blender
  5. Open Blender, then run this bridge again.
See teach/repos/blender-mcp.md for the full lesson."""


class BlenderNotAvailable(Exception):
    """Blender (or its MCP addon server) is not reachable.

    Raised instead of a raw socket error, so callers get the cause
    plus the install steps in one readable message.
    """


def _not_available(host, port, cause):
    return BlenderNotAvailable(
        "Blender MCP server not reachable at %s:%d (%s).\n%s"
        % (host, port, cause, INSTALL_STEPS)
    )


# ------------------------------------------------------- payload builders
# These build data only. Nothing here opens a socket, so they can be
# unit-tested on a machine with no Blender at all.


def build_mcp_request(tool_name, arguments, request_id=1):
    """An MCP JSON-RPC 2.0 `tools/call` envelope for one tool call.

    MCP (Model Context Protocol) transports tool calls as JSON-RPC:
    {"jsonrpc": "2.0", "id": N, "method": "tools/call",
     "params": {"name": <tool>, "arguments": {...}}}.
    """
    if not isinstance(tool_name, str) or not tool_name:
        raise ValueError("tool_name must be a non-empty string")
    if not isinstance(arguments, dict):
        raise ValueError("arguments must be a dict")
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "method": "tools/call",
        "params": {"name": tool_name, "arguments": arguments},
    }


def build_addon_command(command_type, params=None):
    """An addon socket command: {"type": ..., "params": {...}}.

    This is the JSON the MCP server sends over TCP to the Blender
    addon, and the shape the addon dispatches on (its "type" field).
    """
    if not isinstance(command_type, str) or not command_type:
        raise ValueError("command_type must be a non-empty string")
    return {"type": command_type, "params": dict(params or {})}


def build_cube_code(name="Cube", location=(0.0, 0.0, 0.0), size=2.0):
    """Blender Python (as a string) that creates a cube.

    Written from the public bpy API (bpy.ops.mesh.primitive_cube_add),
    not copied from the source repo. It is a *payload* here: this
    module never executes it — only a real Blender does, via
    execute_code.
    """
    if not isinstance(name, str) or not name:
        raise ValueError("cube name must be a non-empty string")
    if len(location) != 3 or size <= 0:
        raise ValueError("location needs 3 numbers and size must be > 0")
    x, y, z = (float(v) for v in location)
    return (
        "import bpy\n"
        "bpy.ops.mesh.primitive_cube_add(size=%r, location=(%r, %r, %r))\n"
        "bpy.context.active_object.name = %r\n" % (float(size), x, y, z, name)
    )


def build_animate_code(name, keyframes):
    """Blender Python that keyframes `name` along (frame, location) pairs.

    keyframes: list of (frame:int, (x, y, z)) — at least two entries.
    The generated code moves the object and inserts location keyframes,
    exactly the shape a hand-written Blender animation script takes.
    """
    if not isinstance(name, str) or not name:
        raise ValueError("object name must be a non-empty string")
    if len(keyframes) < 2:
        raise ValueError("need at least two keyframes to animate")
    lines = [
        "import bpy",
        "obj = bpy.data.objects[%r]" % name,
    ]
    for frame, loc in keyframes:
        if len(loc) != 3:
            raise ValueError("each keyframe location needs 3 numbers")
        x, y, z = (float(v) for v in loc)
        lines.append("obj.location = (%r, %r, %r)" % (x, y, z))
        lines.append("obj.keyframe_insert(data_path='location', frame=%d)"
                     % int(frame))
    return "\n".join(lines) + "\n"


def build_viewport_code():
    """Blender Python that renders the current viewport to a PNG file.

    The real project exposes this as the `look` tool / the addon's
    get_viewport_screenshot command; this snippet is the equivalent
    plain-bpy fallback (render the active camera to /tmp).
    """
    return (
        "import bpy\n"
        "bpy.context.scene.render.filepath = '/tmp/blender_bridge_view.png'\n"
        "bpy.ops.render.render(write_still=True)\n"
    )


def mcp_client_config(command="uvx", args=("mcp-for-blender",)):
    """The MCP client config entry that points an AI client at the server.

    Same shape Claude Desktop / Claude Code / Cursor expect under
    "mcpServers": {"blender": {...}}.
    """
    return {
        "mcpServers": {
            "blender": {"command": command, "args": list(args)}
        }
    }


# ------------------------------------------------------------------- client

class BlenderBridge:
    """Stub MCP client for Blender: builds correct payloads, fails politely.

    No method here pretends a connection exists. `connect()` tries the
    addon socket once (10 s timeout, matching the real server) and
    raises BlenderNotAvailable with install steps when Blender is
    absent — which is the expected outcome on this machine.
    """

    def __init__(self, host=DEFAULT_HOST, port=DEFAULT_PORT,
                 timeout=CONNECT_TIMEOUT_S):
        self.host = host
        self.port = int(port)
        self.timeout = float(timeout)
        self.sock = None

    # -- payloads (work with no Blender) -------------------------------
    def ping_command(self):
        return build_addon_command("ping")

    def scene_info_command(self):
        return build_addon_command("get_scene_info")

    def create_cube(self, name="Cube", location=(0.0, 0.0, 0.0), size=2.0):
        """MCP tools/call payload that asks Blender to create a cube."""
        return build_mcp_request(
            TOOL_EXECUTE_CODE,
            {"code": build_cube_code(name, location, size)})

    def animate_object(self, name, keyframes):
        """MCP tools/call payload that keyframes an object's location."""
        return build_mcp_request(
            TOOL_EXECUTE_CODE,
            {"code": build_animate_code(name, keyframes)})

    def look(self, view="viewport"):
        """MCP tools/call payload for the `look` tool (see the scene)."""
        return build_mcp_request(TOOL_LOOK, {"view": view})

    def capture_viewport(self):
        """Addon socket command payload for a viewport screenshot."""
        return build_addon_command("get_viewport_screenshot")

    def viewport_snapshot(self):
        """MCP tools/call payload that renders the viewport to a PNG.

        The plain-bpy fallback for the shot above: instead of asking
        the addon for a screenshot, it asks Blender (via
        execute_blender_code) to run :func:`build_viewport_code`,
        which renders the active camera to
        ``/tmp/blender_bridge_view.png``. Same picture, no addon
        screenshot command needed — useful when only execute_code is
        available. Wires in :func:`build_viewport_code`, which no
        caller used before (audit 2026-12-08).
        """
        return build_mcp_request(
            TOOL_EXECUTE_CODE,
            {"code": build_viewport_code()})

    # -- transport (needs a real Blender) ------------------------------
    @property
    def connected(self):
        return self.sock is not None

    def connect(self):
        """Try the addon socket once; raise BlenderNotAvailable if absent."""
        if self.sock is not None:
            return True
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(self.timeout)
        try:
            sock.connect((self.host, self.port))
        except (socket.timeout, ConnectionRefusedError, OSError) as exc:
            sock.close()
            raise _not_available(self.host, self.port, exc)
        sock.settimeout(RESPONSE_TIMEOUT_S)
        self.sock = sock
        return True

    def disconnect(self):
        if self.sock is not None:
            try:
                self.sock.close()
            finally:
                self.sock = None

    def send_addon_command(self, command_type, params=None):
        """Send one addon command and return the parsed JSON reply.

        Requires connect() first; raises BlenderNotAvailable when the
        server is absent, and RuntimeError on an error-status reply.
        """
        if self.sock is None:
            self.connect()
        command = build_addon_command(command_type, params)
        try:
            self.sock.sendall(json.dumps(command).encode("utf-8"))
            chunks = []
            while True:
                chunk = self.sock.recv(8192)
                if not chunk:
                    break
                chunks.append(chunk)
                try:
                    json.loads(b"".join(chunks).decode("utf-8"))
                    break  # complete JSON object received
                except json.JSONDecodeError:
                    continue
            reply = json.loads(b"".join(chunks).decode("utf-8"))
        except (OSError, ValueError) as exc:
            self.disconnect()
            raise _not_available(self.host, self.port, exc)
        if reply.get("status") == "error":
            raise RuntimeError("Blender error: %s"
                               % reply.get("message", "unknown error"))
        return reply.get("result", {})

    def execute_code(self, code):
        """Run Blender Python in the live Blender (needs a real server)."""
        return self.send_addon_command("execute_code", {"code": code})


def _self_test():
    # 1) Payload building + validation (no Blender needed).
    cube = BlenderBridge().create_cube("HeroCube", (1.0, 2.0, 0.5), 2.0)
    assert cube["jsonrpc"] == "2.0" and cube["method"] == "tools/call"
    assert cube["params"]["name"] == TOOL_EXECUTE_CODE
    assert "primitive_cube_add" in cube["params"]["arguments"]["code"]
    assert "HeroCube" in cube["params"]["arguments"]["code"]
    json.dumps(cube)  # must be JSON-serialisable

    anim = BlenderBridge().animate_object(
        "HeroCube", [(1, (0, 0, 0)), (24, (3, 0, 1)), (48, (0, 0, 0))])
    code = anim["params"]["arguments"]["code"]
    assert code.count("keyframe_insert") == 3
    assert "bpy.data.objects['HeroCube']" in code

    look = BlenderBridge().look("camera")
    assert look["params"]["name"] == TOOL_LOOK

    snap = BlenderBridge().viewport_snapshot()
    assert snap["jsonrpc"] == "2.0" and snap["method"] == "tools/call"
    assert snap["params"]["name"] == TOOL_EXECUTE_CODE
    snap_code = snap["params"]["arguments"]["code"]
    assert "bpy.ops.render.render(write_still=True)" in snap_code
    assert "/tmp/blender_bridge_view.png" in snap_code
    json.dumps(snap)  # must be JSON-serialisable
    # The snapshot payload must carry exactly the viewport snippet.
    assert snap_code == build_viewport_code()

    cmd = build_addon_command("get_scene_info")
    assert cmd == {"type": "get_scene_info", "params": {}}
    assert build_addon_command("ping") == {"type": "ping", "params": {}}
    cfg = mcp_client_config()
    assert cfg["mcpServers"]["blender"]["args"] == ["mcp-for-blender"]

    # Bad inputs are rejected, not silently shipped.
    for bad in (lambda: build_mcp_request("", {}),
                lambda: build_mcp_request("x", "not-a-dict"),
                lambda: build_addon_command(""),
                lambda: build_cube_code("", (0, 0, 0), 2.0),
                lambda: build_animate_code("Cube", [(1, (0, 0, 0))])):
        try:
            bad()
        except ValueError:
            pass
        else:
            raise AssertionError("bad input was not rejected: %r" % (bad,))

    # 2) Polite failure path (Blender is NOT installed on this machine):
    #    connect() must raise BlenderNotAvailable with install steps,
    #    and must NOT claim success.
    bridge = BlenderBridge()
    try:
        bridge.connect()
    except BlenderNotAvailable as exc:
        msg = str(exc)
        assert "not reachable" in msg and "localhost:9876" in msg
        assert "Install Blender" in msg
        print("polite failure OK: connect() raised BlenderNotAvailable")
        print("  first line: %s" % msg.splitlines()[0])
    else:
        raise AssertionError("connect() unexpectedly succeeded — "
                             "is a Blender addon server running?!")
    assert not bridge.connected

    print("blender_bridge self-test OK")
    print("  cube payload: %s" % json.dumps(cube["params"])[:160] + "...")
    print("  animate payload: %d keyframes, %d code lines"
          % (3, len(code.splitlines())))
    print("  mcp client config: %s" % json.dumps(cfg))
    return True


if __name__ == "__main__":
    _self_test()
