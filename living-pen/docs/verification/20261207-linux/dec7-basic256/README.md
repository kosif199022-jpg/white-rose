# BASIC-256 2.3.2 interpreter, Linux amd64 Chromium host

The pinned official BASIC-256 WebAssembly interpreter calculates 49 cubic Bézier
points. Independent de Casteljau interpolation validates every point before the
actual Living Pen engine writes a 256×256 PNG. HTTP resources are served from a
fixed local allowlist via Playwright interception; no external requests, user
programs, or desktop settings are needed. This is not a desktop Linux or
Windows binary qualification.

The desktop v2.3.2 tarball verified correctly but shipped only a Qt XCB plugin;
matching Qt 6.11.1 offscreen let the binary report a version, but the silent
program segfaulted after socket failures on this sandbox. The official WASM
bundle executes the whole fixture including its terminal marker; Emscripten then
reports a specific Qt browser teardown abort. Both the terminal marker and the
analytical geometry checks are mandatory. Unexpected exceptions are rejected.

Trusted optional profile setup (from Linux x86_64, no host packages installed):
1. Create a directory `dec7-basic256-wasm` under `--extension-profiles`.
2. Download [official BASIC256-WASM.zip](https://github.com/uglymike17/basic256/releases/download/v2.3.2/BASIC256-WASM.zip),
   check SHA-256 `3df883e0fc152c47a050bbadc38b1f7221fd404af0bbf25b4b0b161c5e1b2942`,
   and extract `basic256.js`, `qtloader.js`, and `basic256.wasm` into that directory.
3. Install `playwright-core@1.49.1` into the profile with lifecycle scripts disabled.
   Provide `chromium` there as a link to the Playwright build 1148 x86-64
   Chromium Headless Shell executable (`ca54e4dd0b4c7f8dd9b923df8f4fe6d21f703179592f4135d7821eef24558e2c`).
4. From the repository root with Node on PATH:
   `PYTHONPATH=engine LIVING_PEN_TEST_BASIC256=/path/to/profiles python -m unittest discover -s engine -p 'test_living_pen_workforce_dec7_basic256.py'`.
