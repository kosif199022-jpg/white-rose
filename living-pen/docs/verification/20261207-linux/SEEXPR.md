# WDAS SeExpr 3.0.1 (native CPU interpreter)

Use the [WDAS upstream release](https://github.com/wdas/SeExpr/tree/v3.0.1)
at commit `6b0fc581bd2284aa5593eb19762795a6847049a7`, not a compatible fork.
The test compiles a fixed C++ harness against its native library. The
expression language computes two 33-point curves. An independent quadratic
Bézier oracle validates every point before the Living Pen renderer produces
the PNG. No plugins or user expressions are loaded.

Provision an isolated profile; no system install is needed. Put the official
checkout in `dec7-seexpr/source` and build into `dec7-seexpr/build`. The
validated toolchain used GCC 14, CMake 3.31.10, and these Debian amd64
packages extracted without executing package scripts:

| package | SHA-256 |
| --- | --- |
| bison_3.8.2+dfsg-1+b2_amd64.deb | ce6eb1f7aad18850e32d223a68f54bcbe756d74f138c8ec5460ad9d220f4d335 |
| flex_2.6.4-8.2+b4_amd64.deb | 75f963765232c356d0a2fb70e780dfa9de2425aca036ec60eefb7fc98a2c905b |
| m4_1.4.19-8_amd64.deb | 221b3e224708c1da2a1a88b6824380593579b2254ae7d914afa14cbd5d343334 |

Use the extracted `usr/bin` on PATH, `BISON_PKGDATADIR` pointing to
`usr/share/bison` under the extraction directory, and `M4` pointing to the
extracted `m4`. From the profile directory:

```sh
cmake -S source -B build -DENABLE_LLVM_BACKEND=OFF -DENABLE_QT5=OFF \
  -DUSE_PYTHON=OFF -DBUILD_UTILS=OFF -DBUILD_DEMOS=OFF -DBUILD_DOC=OFF \
  -DBUILD_TESTS=OFF
cmake --build build --target SeExpr2 -j4
```

Generated parser files are build output. Compilation paths and compiler
versions can change the shared library's digest; the receipt records the
binary used, geometry, and PNG hashes separately. This only verifies the
fixed procedural-geometry workflow, not the full expression language or
GUI.
