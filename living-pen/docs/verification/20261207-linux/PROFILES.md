# 2026-12-07 Living Pen workforce verification

The tested checkout combines the previous verification branch with the
December 7 main snapshot. These opt-in profiles validate bounded fixed
inputs. They do not install anything on the host and do not qualify every
feature of an upstream tool.

| Probe | Profile under `--extension-profiles` | Proof |
| --- | --- | --- |
| [WDAS SeExpr v3.0.1](SEEXPR.md) | `dec7-seexpr/` | The native expression engine computes 66 independently checked samples, then Living Pen renders them. |
| [TIC-80 v1.4.1](tic80-native/README.md) | `tic80-native/` | A Living Pen stroke is rendered using the console's native pixel primitives. |
| [BASIC-256 2.3.2](dec7-basic256/README.md) | `dec7-basic256-wasm/` | The official WASM interpreter computes 49 checked Bézier samples in Chromium. The known shutdown abort is recorded after completion; the desktop binary is not verified. |
| [tldraw 5.7.0](tldraw-native/README.md) | `tldraw-native/` | The browser editor exports a native line shape as PNG under localhost development terms. |

```sh
PYTHONPATH=engine python engine/rose.py pen workforce-verify \
  --only SeExpr --only TIC-80 --only tldraw --only BASIC-256 \
  --extension-profiles /path/to/pre-provisioned-profiles \
  --out /tmp/pen-dec7 --approve-run --approve-write --require-all
```

The [current ledger](current-linux.csv) has exactly 173 candidates.
The [receipt](receipt.json) separates the current Linux run from earlier
evidence and from research-only entries. A missing runtime today is not
recorded as a new failure if earlier evidence exists, and it is not counted
as a current pass. No profiles' installed packages or user account data are
committed.
