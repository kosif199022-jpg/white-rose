# Native tldraw export (development only)

An isolated [tldraw 5.7.0](https://www.npmjs.com/package/tldraw/v/5.7.0) SDK maps a Living Pen frame into native polyline shapes via the editor API. The SDK creates the visible marks and exports the PNG via `Editor.toImageDataUrl`; browser Canvas fills the transparent export with the exact requested background color. Stroke RGB and widths are approximated with the SDK palette and size choices. This probe does not exercise full editor UI, arbitrary scenes, brushes, sync, or production deployment.

The SDK stays under its [own license](https://tldraw.dev/community/license). The probe uses the documented loopback development mode, and no traffic leaves the page: only its locally bundled scripts are provided. No license key is used and no SDK license checks are bypassed. This is not an authorization to use the SDK without a license in production.

Install in a separate copy of this profile with `npm ci --ignore-scripts`. Provide a compatible local Chromium executable, on PATH or at `PROFILE/chromium`. The proof used Playwright 1.49.1's Chromium Headless Shell 131.0.6778.33 build 1148 (SHA-256 `ca54e4dd0b4c7f8dd9b923df8f4fe6d21f703179592f4135d7821eef24558e2c`) and Node 24.22.3. The optional tests run offline:

```sh
LIVING_PEN_TLDRAW_PROFILE=/absolute/path/to/profile PYTHONPATH=engine \
  python -m unittest engine.test_living_pen_workforce_dec7_tldraw -v
```

The 96×96 PNG SHA-256 is `c75b8fdad97aa726547f47be250fcaebea0f7fd5114dda249014a78fb0d3868a`. The test checks image dimensions, exact clear-background color, mark coverage at expected points, deterministic repeat, and a vertical shift that must move those marks.
