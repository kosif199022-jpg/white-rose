# Local TypeScript and Lua drawing layers

White Rose ships an aurora recipe in TypeScript and a river-lantern recipe in Lua.
The fixed workers output timed strokes and then use the same White Rose compositor as
the other drawing languages. They accept only an integer seed from the project.

Run `python -m white_rose.produce examples/language-layers/aurora-river-production.json aurora.mp4`
with FFmpeg/ffprobe, Node.js with native TypeScript stripping (proved with Node 24),
and Lua (`lua`, `lua5.4`, `lua5.3`, or Lua-based `texlua`; proved with LuaTeX's Lua 5.3).
Node executes the bundled erasable TypeScript directly; this is not a compiler or type checker
for user scripts. No dependency download or external repository is needed at runtime.

TypeScript and Lua were candidates in the pinned Living Pen [workforce inventory](workforce-173.json).
This implements two original White Rose recipes, not the full Living Pen implementations
or generic execution of those languages.
