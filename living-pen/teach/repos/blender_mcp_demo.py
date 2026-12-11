"""Demo for the blender-mcp lesson (teach/repos/blender-mcp.md).

Builds and validates the exact payloads the ahujasid/mcp-for-blender
system expects — MCP JSON-RPC 2.0 `tools/call` envelopes for the
execute_blender_code / look tools, and the addon socket commands
{"type": ..., "params": {...}} — using the Living Pen engine module
(engine/blender_bridge.py). It then tries the addon socket once and
reports the polite failure: Blender is NOT installed on this machine,
so no real connection is made and none is claimed.

Run:  python3 blender_mcp_demo.py
Exit 0 on success (the expected "failure" is the connection attempt,
which is caught and reported, not a crash).
"""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "engine"))

from blender_bridge import (  # noqa: E402
    BlenderBridge, BlenderNotAvailable, build_addon_command,
    build_cube_code, build_mcp_request, mcp_client_config,
)


def main():
    bridge = BlenderBridge()

    # 1) MCP JSON-RPC envelope: ask Blender to create a cube.
    cube = bridge.create_cube("HeroCube", (1.0, 2.0, 0.5), 2.0)
    assert cube == {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": "execute_blender_code",
            "arguments": {"code": build_cube_code("HeroCube", (1.0, 2.0, 0.5), 2.0)},
        },
    }
    print("MCP tools/call (create cube):")
    print("  " + json.dumps(cube["params"], ensure_ascii=False))
    print("  code carried: %r"
          % cube["params"]["arguments"]["code"].splitlines()[1])

    # 2) MCP JSON-RPC envelope: animate the cube (3 keyframes).
    anim = bridge.animate_object(
        "HeroCube", [(1, (0, 0, 0)), (24, (3, 0, 1)), (48, (0, 0, 0))])
    code = anim["params"]["arguments"]["code"]
    assert code.count("keyframe_insert") == 3
    print("MCP tools/call (animate): 3 keyframes, frames 1/24/48")

    # 3) MCP JSON-RPC envelope: look through the camera.
    look = bridge.look("camera")
    assert look["params"]["name"] == "look"
    print("MCP tools/call (look): %s" % json.dumps(look["params"]))

    # 4) Addon socket commands (what the MCP server sends over TCP).
    ping = build_addon_command("ping")
    info = bridge.scene_info_command()
    shot = bridge.capture_viewport()
    assert ping == {"type": "ping", "params": {}}
    assert info == {"type": "get_scene_info", "params": {}}
    assert shot == {"type": "get_viewport_screenshot", "params": {}}
    print("addon socket commands OK: ping, get_scene_info, "
          "get_viewport_screenshot")

    # 5) MCP client config a user would paste into their client.
    print("client config: %s"
          % json.dumps(mcp_client_config(), ensure_ascii=False))

    # 6) The honest part: try the socket once, expect polite failure.
    try:
        bridge.connect()
    except BlenderNotAvailable as exc:
        first = str(exc).splitlines()[0]
        print("connect(): BlenderNotAvailable (expected here) —")
        print("  " + first)
        print("  (Blender is not installed on this machine; no real")
        print("   connection was made and none is claimed.)")
    else:
        raise AssertionError("unexpectedly connected to a Blender server")

    # 7) Direct MCP envelope construction also validates its inputs.
    assert build_mcp_request("get_scene_info", {}, request_id=7)["id"] == 7
    print("DEMO OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
