# Native wave 2 — seven reusable animation workers

Original bounded programs for Janet (dust), Dart (light grade), mruby (fish fin), Raku (impact dust), Zig (foam), C (dodge) and C++ (pounce). C/C++ compile to WASM using Zig's C/C++ front ends and execute in Node. No substitution by Python; the teacher renderer consumes their numeric results. Explicit trusted runtime paths can be supplied for installed tools not on PATH. No installation or automatic execution of external manifests.

Run from engine/:
```
python rose.py pen native-wave2 list
python rose.py pen native-wave2 dust --runtime janet=PATH_TO_JANET --out dust.json --approve-write
python rose.py pen native-wave2 scene --receipts SEVEN_RECEIPTS.json --frame 36 --out scene.json --approve-write
python rose.py pen teacher scene.json --out scene.png --approve-write
python -m unittest test_native_wave2 test_kosif_fusion_bridge
```

The combined receipts JSON is a mapping from lesson names to native result objects. Each worker emits a bounded curve and program/runtime/curve digests. C and C++ also record WASM and consumer digests. These receipts are local execution records, not independently signed attestation. Never execute untrusted runtime overrides. The scene is an original schematic, not cinematic character quality.

On the owner's Windows machine (2026-12-03), all seven workers executed successfully at 72 samples each; all 72 plans compiled, one 480x640 frame was rendered with the existing native qalam renderer; individual geometry ablations changed all seven channels. Six wave-2 tests and eight existing bridge tests passed. The 107-entry curriculum now identifies seven additional executable lessons, separate from the previous five. Neither this study nor prior qualification proves full 107-engine film participation. Other source repositories and private Red Rose features remain subject to review and integration. No private assets or runtime binaries committed.
