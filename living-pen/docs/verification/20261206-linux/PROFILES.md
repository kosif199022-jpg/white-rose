# 2026-12-06 Linux workforce proof profiles

The fixed probes are opt-in and execute offline against an explicitly selected
profile directory, without downloading or installing on the host. They certify
one bounded native path per tool, not its entire feature set.

| Profile under --extension-profiles | Trusted release | Native operation |
|---|---|---|
| dec6-apl/ | [GNU APL 2.0 amd64](https://ftp.gnu.org/gnu/apl/) | Computes two vectors in GNU APL safe mode; an independent Bézier oracle verifies all samples before the Pen draws. |
| dec6-odin/ | [Odin dev-2026-12 Linux amd64](https://github.com/odin-lang/Odin/releases/tag/dev-2026-12) | Native object generation with Odin, with GCC as a linker driver; two actual strokes are validated independently. |
| dec6-geometry-central/source/ | [Geometry Central 1.1.0](https://github.com/nmwsharp/geometry-central/tree/v1.1.0) | Official C++ intrinsic-triangle layout routines reconstruct seven stroke edges from lengths. |
| dec6-penrose/ | [Penrose core 3.3.1](https://registry.npmjs.org/@penrose/core/-/core-3.3.1.tgz) | Parses Domain, Substance and Style and optimizes a two-circle diagram; Living Pen draws the solved layout. |
| excalidraw-native/ | [Excalidraw 0.18.1](https://www.npmjs.com/package/@excalidraw/excalidraw/v/0.18.1) | An offline Chromium page uses Excalidraw’s canvas exporter on a real Pen frame. A pixel oracle checks shape and placement. |

For GNU APL, extract the `apl` executable without installation from
`apl_2.0-1_amd64.deb` (SHA-256
`eb09ce5761a8c989f1993d451200527a3ebf0f253543e1aaf8fbe53b6a9bdb7b`).
Extract `libgsl.so.27` and `libgslcblas.so.0` from Debian Bookworm’s matching
GSL 2.7.1 runtime packages. Place the files in the profile; see the module for
the binary hashes. Shared variables and native functions are disabled.

For Odin, put the official archive
`odin-linux-amd64-dev-2026-12.tar.gz` in the profile (SHA-256
`ba6a84b22abf05827792352b859a573ddca5c25c7fd1743ca9194609b11fec01`).
A trusted GCC 14-series driver is needed to link the native objects. Compiled
object or binary hashes may vary across temporary directories; the geometry
and PNG are the stable artifacts.

For Geometry Central, checkout tag `v1.1.0`, full commit
`1e8e43d2d50b18c98ea0b4a53ffaf5848dbaaa26`, in `source/`. The probe only
uses the official header-only layout API and does not require Eigen. It
needs a C++17 compiler and Git to verify the checkout.

For Penrose and Excalidraw use the manifests and lockfiles in the matching
profile directories and run `npm ci --ignore-scripts --no-audit --no-fund`
there to provision dependencies separately from runtime verification.
Excalidraw also uses the offline Chromium binary provided by the pinned
package; see adapter-local exact dependency and browser checks.

```sh
PYTHONPATH=engine python engine/rose.py pen workforce-verify \
  --only APL --only Odin --only 'Geometry Central' --only Penrose --only Excalidraw \
  --extension-profiles /path/to/trusted-profiles --out /tmp/pen-dec6 \
  --approve-run --approve-write --require-all
```

No runtime archives, credentials or host paths are included in this evidence.
