"""Tests for blender_bridge. Run: python3 test_blender_bridge.py"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from blender_bridge import (
    BlenderBridge, BlenderNotAvailable, build_addon_command,
    build_animate_code, build_cube_code, build_mcp_request,
    build_viewport_code, mcp_client_config, TOOL_EXECUTE_CODE,
    TOOL_GET_SCENE_INFO, TOOL_LOOK,
)


def test_viewport_code_renders_to_png():
    code = build_viewport_code()
    assert code.startswith("import bpy\n")
    assert "bpy.ops.render.render(write_still=True)" in code
    assert "/tmp/blender_bridge_view.png" in code


def test_viewport_code_deterministic():
    assert build_viewport_code() == build_viewport_code()


def test_viewport_snapshot_payload_shape():
    snap = BlenderBridge().viewport_snapshot()
    assert snap["jsonrpc"] == "2.0"
    assert snap["method"] == "tools/call"
    assert snap["params"]["name"] == TOOL_EXECUTE_CODE
    assert snap["params"]["arguments"]["code"] == build_viewport_code()
    json.dumps(snap)  # must be JSON-serialisable


def test_viewport_snapshot_differs_from_look_and_cube():
    snap = BlenderBridge().viewport_snapshot()
    look = BlenderBridge().look("viewport")
    cube = BlenderBridge().create_cube("Cube")
    assert snap["params"]["name"] == TOOL_EXECUTE_CODE
    assert look["params"]["name"] == TOOL_LOOK
    assert snap["params"]["arguments"]["code"] != cube["params"]["arguments"]["code"]


def test_capture_viewport_is_addon_command():
    cmd = BlenderBridge().capture_viewport()
    assert cmd == {"type": "get_viewport_screenshot", "params": {}}


def test_cube_and_animate_payloads():
    cube = BlenderBridge().create_cube("Hero", (1.0, 0.0, 0.0), 2.0)
    assert "primitive_cube_add" in cube["params"]["arguments"]["code"]
    anim = BlenderBridge().animate_object(
        "Hero", [(1, (0, 0, 0)), (24, (1, 0, 0))])
    assert anim["params"]["arguments"]["code"].count("keyframe_insert") == 2


def test_mcp_request_validation():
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


def test_mcp_client_config_shape():
    cfg = mcp_client_config()
    assert cfg["mcpServers"]["blender"]["command"] == "uvx"
    assert cfg["mcpServers"]["blender"]["args"] == ["mcp-for-blender"]


def test_tool_name_constants():
    assert TOOL_EXECUTE_CODE == "execute_blender_code"
    assert TOOL_GET_SCENE_INFO == "get_scene_info"
    assert TOOL_LOOK == "look"


def test_connect_raises_politely_without_blender():
    bridge = BlenderBridge()
    try:
        bridge.connect()
    except BlenderNotAvailable as exc:
        msg = str(exc)
        assert "not reachable" in msg
        assert "localhost:9876" in msg
        assert "Install Blender" in msg
    else:
        raise AssertionError("connect() unexpectedly succeeded")
    assert not bridge.connected


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
