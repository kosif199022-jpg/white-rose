# Regional proof profiles, Linux only

Put these three immutable upstream archives in a trusted `--extension-profiles`
root. Keep runtime archives out of the repository.

| Relative name | Upstream | SHA-256 |
| --- | --- | --- |
| `wa-native/wa.zip` | [Wa v1.8.0 Linux amd64](https://github.com/wa-lang/wa/releases/download/v1.8.0/wa_v1.8.0_linux-amd64.zip) | `b3d4bbdc19c5185566647bb6aae55b0ce05a25dc8c4f6c0f1138cde758358cde` |
| `ezhil-native/ezhil-d70279e4e66349a00a6b9d281a04e7b6325e7324.zip` | [Ezhil commit d70279e4e663](https://codeload.github.com/Ezhil-Language-Foundation/Ezhil-Lang/zip/d70279e4e66349a00a6b9d281a04e7b6325e7324) | `ff3eef564c8d8f3695ab962704bcf2b40ab92bff3f3d88dffc29ccf7375dfe68` |
| `ezhil-native/Open-Tamil-1.1.tar.gz` | [Open-Tamil 1.1 sdist](https://pypi.org/project/Open-Tamil/1.1/#Open-Tamil-1.1.tar.gz) | `339623ef6aefbca8e6d8fff3e2901d437f5d9b774576f1eb6c1540fbbe20ebb8` |

Wa is the actual pinned Wa compiler and WebAssembly runner on Linux x86_64.
Ezhil is the same official Tamil interpreter source already used by the prior
Windows route, loaded from a hash-checked local source profile rather than
installed (needs the checked Open-Tamil source dependency). The Windows route
retains its original configuration and is not requalified by this test.

The fixed tools produce the same 66 mathematically validated coordinates,
two 33-point strokes, so their PNGs deliberately have the same bytes while
upstream source and stdout receipts differ. In Wa, the compiled Wasm is also
SHA-256 recorded. The extension profiles are opt-in, do not fetch anything
during verification, and execute only the fixed built-in probes.

## Geogram

Build the native Geogram library from
[upstream tag v1.9.10](https://github.com/BrunoLevy/geogram/tree/v1.9.10)
with recursive submodules into `dec5-geogram/build`, keeping checkout under
`dec5-geogram/source`. Verify the source commit against the receipt; its
compiled library reports 1.10.0 despite the tag label. The tested CMake 3.31.10
configuration built only target `geogram`, using `GEOGRAM_LIB_ONLY=ON`
and disabled `GEOGRAM_WITH_GRAPHICS`, `GEOGRAM_WITH_TETGEN`,
`GEOGRAM_WITH_TRIANGLE`, `GEOGRAM_WITH_LUA`,
`GEOGRAM_WITH_LEGACY_NUMERICS`, and `GEOGRAM_WITH_HLBFGS`.
The Linux linker may require a trusted oneTBB development library accessible
from the build. No Geogram or system dependency is installed by the probe.
