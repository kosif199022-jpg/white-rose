import unittest
from white_rose import blendermcp

CONFIG = {"host": "127.0.0.1", "port": 9876,
          "tools": ["get_scene_info", "get_viewport_screenshot"],
          "scene_backup": True}

def bundle(**over):
    data = {"film": {"name": "scene"}, "licence": "GPL-3.0-or-later DO-NOT-EMBED",
            "source": {"link_mode": "optional-external"},
            "config": dict(CONFIG), "status": "completed",
            "accepted": []}
    data.update(over)
    return data

class BlendermcpTests(unittest.TestCase):
    def test_contract_compiles(self):
        out = blendermcp.blendermcp_compile(CONFIG)
        self.assertEqual(out["host"], "127.0.0.1")
        self.assertTrue(out["sha256"])
        self.assertEqual(len(out["health_steps"]), 5)
    def test_remote_host_refused(self):
        with self.assertRaises(ValueError):
            blendermcp.blendermcp_compile(dict(CONFIG, host="192.168.1.5"))
    def test_free_code_needs_declaration(self):
        with self.assertRaises(ValueError):
            blendermcp.blendermcp_compile(
                dict(CONFIG, tools=["execute_blender_code"]))
        out = blendermcp.blendermcp_compile(
            dict(CONFIG, tools=["execute_blender_code"],
                 allow_free_code=True))
        self.assertTrue(out["allow_free_code"])
    def test_unknown_tool_refused(self):
        with self.assertRaises(ValueError):
            blendermcp.blendermcp_compile(dict(CONFIG, tools=["rm_rf"]))
    def test_embed_link_mode_blocks(self):
        report = blendermcp.HANDLERS["film.blendermcp"](
            bundle(source={"link_mode": "model-only"}))
        self.assertFalse(report["ok"])
    def test_handler_ships_contract(self):
        report = blendermcp.HANDLERS["film.blendermcp"](bundle())
        self.assertTrue(report["ok"], report["text"])
    def test_probe_closed_port_honest(self):
        result = blendermcp.blendermcp_probe(port=19876, timeout=0.2)
        self.assertFalse(result["answering"])
    def test_coverage_six(self):
        self.assertEqual(blendermcp.blendermcp_coverage()["enforced"], 6)

if __name__ == "__main__":
    unittest.main()
