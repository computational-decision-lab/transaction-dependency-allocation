# Compact result files

- `baseline/` contains the 800-fixture analysis summaries and verification reports.
- `extensions/` contains the numerical reconstruction and mutation checks for the 780 size, arrival and precision fixtures. The related execution and replay reports are in this directory's parent.
- `v30_comparison/` records the first-template comparison using the same baseline fixture sets under Bitcoin Core v30.2 and v31.0.
- `fixed_rate/` records the paired 40-seed Chain and Star size comparison. `design.json` specifies the runs, `verification.json` contains the independent audit and paired intervals, and `official_replay_verification.json` records the official binary replay.
- `confirmed_blocks/` contains the acquisition provenance and descriptive results for 28 public Mainnet blocks. Raw blocks can be fetched from the public API.

The complete historical signed Regtest fixtures, full RPC captures and prior-version templates are retained in the research archive. The [reproduction guide](../../REPRODUCIBILITY.md) gives commands to generate a fresh Regtest realization, check published figures, and retrieve the public sample.
