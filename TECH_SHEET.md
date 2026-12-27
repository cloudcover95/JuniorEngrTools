# JuniorEngrTools — Tech Sheet
<!-- adroit-equal: MIT where LICENSE present; loopback-only; goldend-osai-omega/1 -->
| Field | Value |
|---|---|
| Slot / plane / role | 8 / cad / shop |
| Pin / image | pin:live / full |
| Registry binding | `fea calculators bom inventory` |
| Protocol | `goldend-osai-omega/1` rate `0.05` bind `127.0.0.1` |
| Flags | mint/socket/fetch/model_pull/ue5_launch/ml_kem = false |
| Python files / test files | 88 / 4 |
| README bytes | 4597 |
| LICENSE file | present |
| Gaia modules | `core/gaia_receipt.py` |

## Run / test (verified 2026-12-26, pyarrow absent, numpy 1.26.4, pytest absent)
- Entry: package-qualified from repos/ parent, e.g.
  `from JuniorEngrTools.calculators.bolt_analysis import BoltAnalysisCalculator`
  (submodules use `..` relative imports; `calculators.bolt_analysis` from
  repo root fails: relative import beyond top-level package).
- Smoke: `cd repos && python3 -m unittest JuniorEngrTools.tests.test_entry_smoke -v`
  → 12 tests OK. Exact: bolt preload d12/proof276 = 15607.432303034093 N,
  stress 138.0 MPa; fatigue 310/5000 = 0.062; FEA fixed-free
  u=[0.0, 0.05] (F·L/(E·A)=1000·1000/(200000·100)); BOM in-memory, no write.
- Existing: `cd JuniorEngrTools && python3 -m unittest discover -s software -t .`
  → 7 tests OK. Note dual convention: `software/` uses absolute `software.*`
  imports (repo root on path), calculators/fea/inventory use relative
  (repos/ parent on path) — the two suites cannot share one invocation yet.
- py_compile OK on all changed files. No `02_Assets/` created by entry paths.
- Serve: loopback only; never 0.0.0.0. Transient self-check, kill after.

## Honest labels
- pyarrow optional everywhere on the entry chain (schema, brain, BOM):
  import succeeds absent; parquet write only via explicit `out_path=`
  (BOM) / explicit `log_path=` (brain measurer), never a default
  `./02_Assets/*.parquet`. Explicit-parquet branch untested here (pyarrow absent).
- FEA `beam_fea` is a single fixed-free axial element (node0 fixed);
  `supports` arg accepted, other support cases not implemented. Numpy
  optional (pure-python solve). MLX branch removed with the singular solve.
- `full_analysis` blackbox term nondeterministic (random fallback weights);
  `EngineeringLongHorizon.plan_project` returns `status: not_wired`
  (standards/BOM wiring never existed) — neither is a verified value.
- Other modules still import pyarrow unguarded (accounting, databases,
  monitoring, obsidian_port) — off the entry chain, untouched.
- Watts measured=false unless wall-measured on named host.
- I2_S internal gaia mapping (-1→10,0→00,+1→01 LSB-first); MS mapping only at GGUF/bitnetd export.
- No commits from automation; milestone pack/email deployment.
