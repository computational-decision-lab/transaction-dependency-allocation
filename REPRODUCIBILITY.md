# Reproducibility

The public release contains executable code and compact verification reports. Exact historical replay also requires the signed transactions, funding blocks, selected blocks and RPC captures retained in the research archive. Fresh Regtest wallets produce new keys and transaction IDs. Regeneration targets the documented label-level sizes, fees, dependency structures and allocation outcomes. The frozen reports record the original source hashes. The published analysis uses portable CLI paths.

## Synthetic block allocation

Use the [build instructions](BUILD.md) to prepare the analysis environment and two Bitcoin Core binaries. Pass fresh output paths to the runner and replay commands.

```sh
python -m dependency_study.runner \
  --binary /path/to/source-built/bitcoind --output runs/baseline \
  --seeds 40 --capacities 2 4 6 12
python -m dependency_study.audit runs/baseline
python -m dependency_study.core_replay runs/baseline \
  --binary /path/to/official-v31/bitcoind --output runs/baseline-replay
```

The 800 matched baseline sets each contain twelve transactions and run under three selectors. The second group of 780 fixtures combines 480 size and arrival diagnostics at fixed total fees with 300 added precision fixtures. The precision fixtures bring five selected equal-size, simultaneous conditions to 100 fee seeds each. Regenerate the 780 fixtures with the extension runner and no `--fixed-rate-seeds` flag:

```sh
python -m dependency_study.extension_runner \
  --binary /path/to/source-built/bitcoind --output runs/extension
python -m dependency_study.extension_audit runs/extension --baseline runs/baseline
```

## Fixed-rate sizing

The size comparison pairs equal and mixed sizes for Chain and Star across 40 seeds, producing 160 fixtures and 480 trajectories. Every label keeps its own individual fee rate at 326, 652 or 1,304 vB. The block budget is 5,216 weight units. The fee-regime comparison reuses the ten common seeds from the mixed-size, fixed-total-fee arm.

```sh
python -m dependency_study.extension_runner --fixed-rate-seeds 40 \
  --binary /path/to/source-built/bitcoind --output runs/fixed-rate
python -m dependency_study.extension_core_replay runs/fixed-rate \
  --binary /path/to/official-v31/bitcoind --output runs/fixed-rate-replay
python -m dependency_study.fixed_rate_audit runs/fixed-rate \
  --archived runs/extension --replay runs/fixed-rate-replay/verification.json
```

For exact historical comparison, the `--archived` argument needs the original signed fixed-total-fee fixtures. A fresh extension run provides regenerated fixtures for the same design. The official replay checks the generated Core block orders and initial mempool snapshots. The independent audit reconstructs fees, outcomes and first-block feasible fee optima. The report's intervals resample paired fee seeds.

```sh
python scripts/build_fixed_rate_text.py \
  data/results/fixed_rate/verification.json \
  data/results/fixed_rate/official_replay_verification.json
```

## Confirmed Mainnet blocks

The 28 public blocks are fixed at heights `975780 + 72*k`, for `k = 0, ..., 27`. The [provenance](data/results/confirmed_blocks/provenance.json) records the source URLs and response digests. The [verification report](data/results/confirmed_blocks/verification.json) records block counts and weight, transaction sizes and same-block parent links. These measurements describe confirmed transactions. Arrival times and the pending pool at selection are unobserved.

```sh
python scripts/public_block_context.py runs/confirmed-raw runs/confirmed-report --fetch
python scripts/public_block_context.py runs/confirmed-raw runs/confirmed-report
```

The first command acquires the public sample into fresh directories. The second rechecks the local response digests and raw-block data and compares the new calculation against its frozen report. Independently fetched metadata can contain different response bytes. Compare block hashes and raw response digests with the release's provenance when verifying newly acquired copies.
