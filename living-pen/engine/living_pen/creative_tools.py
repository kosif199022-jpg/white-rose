"""The seven opt-in motion tools; never downloads or registers an external service."""
import json

from . import creative_audio, creative_blender, creative_pixelfx, creative_recipes, creative_rapier, creative_manim

CAPABILITIES = (
    {"name":"Lemo-Opuscar","source":"https://github.com/lemomo-ai/lemo-opuscar",
     "command":["creative-catalog","creative-ink","creative-compose"],
     "mode":"pinned-brush-kernel-and-local-presets",
     "limit":"Only the native ink-wash brush geometry is run; no upstream demos or prompts are executed."},
    {"name":"Manim","source":"https://github.com/ManimCommunity/manim",
     "command":["creative-manim"],"mode":"native-optional",
     "limit":"Bounded native animation of an exported Pen frame."},
    {"name":"PixelFX","source":"https://github.com/patch-gg/pixelfx",
     "command":["creative-pixelfx"],"mode":"native-optional",
     "limit":"Locally approved confetti, coin-collect and bubbles only."},
    {"name":"Librosa","source":"https://github.com/librosa/librosa",
     "command":["creative-beats"],"mode":"native-optional",
     "limit":"Beat timing is an estimate; local audio only, no sound copying or uploading."},
    {"name":"Video Shotcraft","source":"https://github.com/Vincentwei1021/video-shotcraft",
     "command":["creative-catalog","creative-compose"],"mode":"data-adapter",
     "limit":"Use shot timing/beat data and adapted Pen presets; no upstream Remotion runtime."},
    {"name":"Blender MCP","source":"https://github.com/ahujasid/mcp-for-blender",
     "command":["creative-blender"],"mode":"native-blender-manual-handoff",
     "limit":"Editable .blend; no MCP server or add-on started or installed."},
    {"name":"React Three Rapier","source":"https://github.com/pmndrs/react-three-rapier",
     "command":["creative-rapier"],"mode":"native-optional",
     "limit":"Bounded 3D test fixture verified through real React and Rapier physics."},
)

def _handle(_):
    print(json.dumps({"schema":"living-pen.creative-tools.v1","tools":CAPABILITIES},
                     ensure_ascii=False))
    return 0

def register(actions):
    for mod in (creative_recipes,creative_audio,creative_blender,creative_pixelfx,creative_rapier,creative_manim):
        mod.register(actions)
    p=actions.add_parser("creative-tools",help="show creative bridge commands and limits")
    p.set_defaults(ext_func=_handle)
