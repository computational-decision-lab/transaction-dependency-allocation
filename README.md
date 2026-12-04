# Who Pays for the Parent?

A high-fee Bitcoin transaction can help its unconfirmed parent get into a block sooner. Who waits when the pair takes up scarce block space? This repository contains the Python experiments, verification reports, and manuscript for a study of how transaction dependencies redistribute confirmation delays.

[Paper](paper/main.pdf) · [Technical appendix](paper/technical_appendix.pdf) · [Slides](paper/slides.pdf) · [Research blog](paper/research_blog.pdf) · [Complete research packet](paper/complete_research_packet.pdf)

## Background and objectives

The project studies a narrow systems question in a controlled setting: when dependency-aware selection gives one transaction package priority, which unrelated transactions absorb the waiting burden? It was built to separate identity-level redistribution from changes in aggregate delay, fee capture, and confirmation incidence. The target users are researchers and engineers who need a replayable transaction-selection benchmark, not a production miner, wallet, or live network monitor.

## Research design and findings

Child Pays for Parent (CPFP) lets a child transaction's fee contribute to the attractiveness of a package that includes its unconfirmed ancestors. Two selectors can confirm the same number of transactions at each block time yet make different transactions wait. The study tracks individual outcomes alongside the cohort's mean and Gini of waiting times, eight-block confirmation incidence, and first-block fees relative to the feasible maximum.

| Study | Design and reported results |
| --- | --- |
| Baseline | 800 matched sets of 12 signed transactions and 2,400 selector trajectories. In the equal-size four-slot chain, Core increased unrelated restricted waiting by 0.583 scheduled blocks (350 seconds; 95% interval 0.508–0.658 blocks) relative to scalar selection and decreased it by 0.042 blocks relative to ancestor-package selection. Mean waiting and Gini stayed the same in both comparisons. The frozen baseline summary stores delay in seconds; the paper expresses it in 600-second scheduled blocks. [Baseline results](data/results/baseline/summary.json) |
| Extensions | 480 fixed-total-fee size and arrival fixtures plus 300 precision fixtures. Five selected equal-size, simultaneous conditions reach 100 seeds each. [Extension results](data/results/extensions/recomputed.json) |
| Fixed-rate sizing | 160 fixtures and 480 trajectories use 40 paired seeds. Each label keeps its sat/vB at 326, 652, or 1,304 vB under the same 5,216-weight-unit budget. In the mixed-size chain, the Core-minus-scalar estimate for unrelated waiting is 0.000 blocks, the full-cohort Core-minus-scalar mean-burden contrast is +0.250 blocks, and eight-block confirmation incidence is 33.33 percentage points lower. The Star Core-minus-scalar unrelated-wait estimate moves from +0.546 blocks for equal sizes to -0.212 for mixed sizes. [Fixed-rate report](data/results/fixed_rate/verification.json) |
| Mainnet context | 28 sampled confirmed blocks contain 125,586 non-coinbase transactions. Median virtual size is 126 vB, the 95th percentile is 327 vB, and 83,594 transactions (66.56%) spend an earlier non-coinbase output in the same block. Per-block shares range from 8.52% to 94.92%. These are confirmed-block statistics, not mempool or CPFP-prevalence estimates. [Confirmed-block report](data/results/confirmed_blocks/verification.json) |

## Architecture

The experiments run as local batch jobs. Python drives Bitcoin Core v31.0 in Regtest over loopback JSON-RPC with peer networking disabled. Bitcoin Core signs and validates the transactions and supplies its actual block templates. Sequential, mock-time blocks make the policies comparable under identical demand and capacity.

```mermaid
flowchart TD
    design["Fee seeds, graph shapes, sizes, arrivals, and weight budgets"] --> runner["Python experiment runners"]
    runner <-->|"Loopback JSON-RPC"| core["Wallet-enabled Bitcoin Core v31.0 Regtest"]
    runner --> fixtures["Signed fixtures, funding blocks, and selector trajectories"]
    fixtures --> audit["Independent decoding, outcome checks, and fee optimization"]
    fixtures --> replay["Official Core replay"]
    audit --> reports["Compact result and verification reports"]
    replay --> reports
    reports --> tables["Fixed-rate tables and appendix generator"]
    tables --> paper["LaTeX manuscript source"]
    api["Mempool.space historical block API"] --> confirmed["Raw-block verification and confirmed-transaction summary"]
    confirmed --> context["Published block provenance and descriptive report"]
```

| Component | Implementation |
| --- | --- |
| Experiment execution | The baseline runner crosses fee seeds, five dependency graphs, and four block budgets. The extension runner varies size and arrival times. Each fixture is evaluated using scalar individual fee rates for eligible transactions, ancestor-package fee rates, and Core's `getblocktemplate`. The two Python selectors are research comparators. [Baseline runner](dependency_study/runner.py) · [Extension runner](dependency_study/extension_runner.py) |
| Independent analysis | The parser reconstructs transaction IDs, weights, fees, dependency edges, and block inclusions from recorded bytes. A separate selector implementation checks the comparators. Exhaustive feasible-subset search computes first-block fee optima for the small fixtures. SciPy's HiGHS-backed mixed-integer solver independently checks them. NumPy computes paired bootstrap intervals over fee seeds. [Parser](dependency_study/independent.py) · [Reference selectors](dependency_study/reference_selectors.py) · [Solver check](dependency_study/solver_crosscheck.py) · [Analysis](dependency_study/analyze.py) |
| Replay and release comparison | Wallet-free replay uses a separately distributed official v31.0 executable. Baseline replay checks the first selected set for each fixture. Extension replay checks each recorded Core candidate order and validates initial chunk data when captured. A separate v30.2 versus v31.0 comparison uses first-block templates for the same 800 baseline fixtures. [Baseline replay](dependency_study/core_replay.py) · [Extension replay](dependency_study/extension_core_replay.py) · [Version comparison](dependency_study/version_comparison.py) |
| Block sample and reporting | The public block script checks raw block hashes, Merkle roots, witness commitments, counts, and weights for the predetermined sample. A separate script derives fixed-rate LaTeX tables and Markdown from verification reports. [Public block script](scripts/public_block_context.py) · [Report generator](scripts/build_fixed_rate_text.py) |

Published data are JSON reports and CSV contrasts under [`data/results/`](data/results/). A fresh baseline run writes signed fixture JSON, funding blocks, compressed RPC captures, and a Core node datadir into its output directory. Extension, fixed-rate, replay, and version-comparison modes keep fixture and RPC files in the output directory but use separate runtime node directories under Linux `/dev/shm`; those runtime directories are not removed automatically. [`schemas/`](schemas/) describes fixture and audit records. [`paper/`](paper/) contains the LaTeX manuscript and slides, generated inputs, and reading materials. [File inventory](CONTENTS.md)

## Repository map

```text
dependency_study/                 Experiment runners, selectors, parsers, audits, and replay
scripts/                          Confirmed-block acquisition and report rendering
data/results/                     Compact frozen reports, provenance, and verification summaries
schemas/                          JSON Schema contracts for fixture and replay records
paper/                            LaTeX source, generated tables/figures, and rendered materials
BUILD.md                          Toolchain and Core build requirements
REPRODUCIBILITY.md                Baseline, extension, fixed-rate, replay, and block-sample commands
DATA_LICENSE.md                   Author-created and upstream-material terms
SHA256SUMS                        Release file integrity manifest
```

The dependency direction is one-way: runners create records, independent modules parse and validate records, audit modules derive reports, and paper scripts consume reports. The paper does not call the experiment runner at build time. There is no web service, database, queue, scheduler, Docker image, or long-running production daemon in this repository.

## Getting started

Use Python 3.12 and the pinned dependency list. A Regtest run needs a wallet-enabled Core v31.0 build from commit `6574cb40869b96b9ffc79c19dc8f4e467d60f321`. Official replay requires the separate verified release binary. The instructions record source, version, and executable hashes. The runners record the executable hash but do not prove that an arbitrary supplied binary was built from the stated commit; verify the source and binary independently. The extension and replay paths that use `/dev/shm` require a writable shared-memory directory on Linux. The runners manage their own local RPC ports and cookie authentication. [Build instructions](BUILD.md) · [Reproduction guide](REPRODUCIBILITY.md)

### Install the analysis environment

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

### Run a small Regtest experiment

From the repository root, set `BITCOIND` to the absolute path of the source-built executable. The example uses one fee seed at the four-slot budget and runs all five graph types. It produces five fixtures and 15 selector trajectories. The schema check and audit write their reports under the output directory's `analysis/`.

```sh
BITCOIND=/absolute/path/to/source-built/bitcoind
work_dir=$(mktemp -d)
python -m dependency_study.runner \
  --binary "$BITCOIND" --output "$work_dir/baseline" --seeds 1 --capacities 4
python -m dependency_study.schema_check "$work_dir/baseline"
python -m dependency_study.audit "$work_dir/baseline"
```

The small run is a smoke and contract check, not a paper estimate. Add the official binary to validate the first candidate block against an independently distributed executable:

```sh
OFFICIAL_BITCOIND=/absolute/path/to/official-v31/bitcoind
python -m dependency_study.core_replay "$work_dir/baseline" \
  --binary "$OFFICIAL_BITCOIND" --output "$work_dir/replay"
```

For the full baseline, run 40 seeds across all four capacities. Use the reproduction guide for the extension, fixed-rate audit, and official replay commands. Set explicit input and output paths, and keep fresh run directories for independent realizations. A new Regtest wallet creates fresh transaction IDs. Baseline replay checks the first candidate block for each fixture; the fixed-rate extension replay checks all recorded candidate orders and captured initial chunk snapshots. Historical replay requires the original signed inputs, funding blocks, and captures. [Reproduction guide](REPRODUCIBILITY.md)

### Fetch and verify the confirmed-block sample

This batch downloads the 28 predetermined blocks from Mempool.space. Its second invocation checks the downloaded bytes against the new provenance and confirms that the calculation matches the newly written report. The sample describes confirmed transaction sizes and same-block parent links. It is not a live mempool snapshot, a CPFP prevalence estimate, an arrival-time sample, or a selector counterfactual. When comparing an independent download to the release, use block hashes and raw response digests. API metadata can change between fetches. [Release provenance](data/results/confirmed_blocks/provenance.json)

```sh
work_dir=$(mktemp -d)
python scripts/public_block_context.py "$work_dir/raw" "$work_dir/report" --fetch
python scripts/public_block_context.py "$work_dir/raw" "$work_dir/report"
```

### Build the paper or slides

With TeX Live, latexmk, BibTeX, and the document classes installed, build the manuscript and Beamer slides from their respective source directories. The build uses the generated numbers and figures shipped in the repository. [Build instructions](BUILD.md)

```sh
paper_build=$(mktemp -d)
slides_build=$(mktemp -d)
(cd paper && latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir="$paper_build" main.tex)
(cd paper/slides/dependency && latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir="$slides_build" slides.tex)
```

The fixed-rate renderer updates generated LaTeX and Markdown source from verification reports. It does not render the PDF or build the merged research packet. Run it in a working copy when regenerating a release because it overwrites tracked generated files.

## Delivery status

| Capability | Status | Evidence or boundary |
| --- | --- | --- |
| Matched signed Regtest baseline | **Implemented and verified** | 800 fixtures, 2,400 trajectories, independent reconstruction and stored reports. |
| Scalar, ancestor-package, and Core selectors | **Implemented and verified** | The first two are declared research comparators; Core supplies the actual template. |
| Fixed-rate size extension | **Experimental and verified** | 160 fixtures and 480 trajectories. One assigned size layout per graph, Chain/Star only, 5,216 WU. |
| Fixed-total-fee size/arrival extension | **Experimental and verified** | 480 fixtures using 10 fee seeds in shared comparison cells. |
| Precision extension | **Experimental and verified** | 300 fixtures, with five selected cells extended to 100 seeds. |
| RBF acceptance and cluster-count boundary | **Implemented separately; archived reports not in this release** | Research replacement comparators and 64/65-transaction fixtures are separate from the main allocation matrix. |
| Official Core replay | **Partially scoped by mode** | Baseline replay checks each fixture's first candidate block. Fixed-rate extension replay checks all 905 recorded candidate orders and 160 initial snapshots. |
| Confirmed-block public context | **Implemented and verified** | 28 public blocks, 125,586 non-coinbase transactions, descriptive only. No mempool arrivals, pending demand, miner adoption, or selector counterfactual. |
| Full historical replay from this repository | **External dependency** | Signed fixtures, funding blocks, RPC captures, and prior-version templates are retained outside the compact public release. |
| Rendered blog and complete packet regeneration | **Partially implemented** | Rendered PDFs are shipped. The public tree does not include the complete packet renderer. |
| Production service deployment | **Not implemented** | This is a local research batch pipeline, not an always-on application. |

## Data integrity and lifecycle

Each executed fixture records signed transaction bytes, fees, virtual sizes, weights, parent links, arrivals, candidate blocks, and outcomes. Baseline burden fields are measured in scheduled seconds; extension and fixed-rate audit tables report scheduled blocks where stated. RPC request/response ledgers are compressed and written separately from derived summaries. Audit commands reconstruct raw transactions and blocks, check matching and graph contracts, and write derived reports under `analysis/`. The fixed-rate audit also checks exact per-label sat/vB preservation. The confirmed-block script stores source URLs and response digests, verifies proof-of-work/header fields, Merkle roots, witness commitments, transaction counts, and block weights, then compares a repeat calculation byte-for-byte with the frozen report.

The public compact release intentionally omits wallet files, private keys, credentials, Core binaries, node directories, full signed-fixture archives, and full RPC captures. Fresh Regtest runs create new transaction IDs and are design-equivalent rather than byte-identical historical reruns. Raw downloaded block responses are inputs to the public-block verifier and should be retained with their provenance if independently collected. The public-block parser checks headers, proof of work, transaction Merkle roots, witness commitments and block metadata; it does not revalidate full-chain UTXO and script state.

## Performance, reliability, and operations

No throughput, latency, peak-memory, or availability benchmark is published. The measured study is a bounded batch experiment. Baseline runs use one Core process. Extension and fixed-rate runs create four loopback Core processes, but jobs and selectors execute sequentially. Each process sets Core `dbcache=64` and `par=1`; this is a configuration value, not a measured memory limit. Exact first-block subset enumeration is exponential and is restricted in code to at most 20 transactions, so the 12-transaction fixtures are a research-scale correctness benchmark rather than a production block-builder implementation.

Regtest nodes bind RPC to loopback, use cookie authentication, disable peer networking, and use temporary local ports. RPC calls have 120-second client timeouts. The public-block fetch uses three workers, 30-second HTTP timeouts, and 1/3/8-second retries. Interrupted fetches do not resume and may leave partial raw files. Baseline and ordinary extension runners expose constrained resume options that check design and executable hashes. They do not provide transactional recovery or a guarantee of recovery from arbitrary interruption. Fixed-rate mode requires a nonexistent output directory. Use fresh output paths for replay and version-comparison runs because those modes can overwrite logs or reports. Extension runtime directories use `/dev/shm/<mode>_<output-basename>`, can collide if different parent directories reuse the same basename, and can remain after interruption. Inspect for a running Core process before removing stale runtime data.

The baseline process stores its node datadir under the run output. Extension/replay/version modes place runtime node directories in shared memory and retain fixture, RPC, and verification outputs in the selected output directory. RPC ledgers contain full request and response bodies, including raw signed transaction material where sent; do not publish run directories as general logs.

There is no service health endpoint, metrics exporter, alerting integration, centralized log sink, backup job, or automated rollback. The primary operational evidence is the structured JSONL RPC ledger, Core process log, frozen verification JSON, and SHA-256 manifest. Operators should run each experiment in an isolated output directory, preserve the source/binary hashes, and inspect `verification.json` before using derived results.

## Security boundary

The experiment data workflows use local Regtest with P2P disabled. The confirmed-block fetch is the study's public-chain data-acquisition workflow and targets a public API over HTTPS. Build dependency and Core-binary acquisition are separate operator setup steps. RPC binds to `127.0.0.1`, uses Core's cookie file, and does not transmit the cookie in the JSONL ledger. Do not publish a run directory wholesale: it can contain wallet state, node metadata, debug logs, signed transactions, and RPC records. The repository does not provide identity management, multi-user authorization, encrypted artifact storage, secret rotation, or tamper-evident remote audit logs. Keep private run directories outside the public checkout and treat credentials created by Core as sensitive.

## Testing and quality assurance

The release does not contain a standalone unit-test suite or hosted CI workflow. The published baseline and fixed-rate audits have passed; the README quickstart was also executed with five fixtures and 15 selector trajectories. Quality assurance is CLI-based:

1. `schema_check` validates the baseline JSON Schema structure. It does not prove that a complete matrix exists.
2. `audit` enforces the declared baseline inventory, graph matching, raw-byte reconstruction, outcome accounting, and corruption rejection checks.
3. `fixed_rate_audit` verifies paired sizes, exact label-level fee rates, terminal outcomes, and paired intervals.
4. `solver_crosscheck` independently checks small-fixture fee optima with HiGHS.
5. Official replay validates the scopes stated in the delivery-status table.
6. The public-block verifier checks the recorded confirmed-block invariants and an offline rerun.

These checks establish consistency with the declared artifacts. They do not establish full Bitcoin Mainnet behavior, all Core policy states, economic welfare, or production-scale performance.

## Validation and release scope

- **File integrity.** From a checkout of the reference release, run `sha256sum -c SHA256SUMS`. These hashes identify the shipped v2026.12.02 snapshot. This later main-branch README revision is outside that frozen artifact inventory; a future tagged release needs refreshed hashes. [Reference release v2026.12.02](https://github.com/computational-decision-lab/transaction-dependency-allocation/tree/v2026.12.02)
- **Scientific checks.** The baseline audit reconstructs outcomes and exercises eight corruption rejection tests. The baseline official replay checks the first candidate block for each fixture. The fixed-rate audit verifies exact per-label fee rates and paired comparisons, and its archived official replay matched 905 candidate block orders and 160 initial snapshots. [Baseline audit](dependency_study/audit.py) · [Fixed-rate audit](dependency_study/fixed_rate_audit.py) · [Replay evidence](data/results/fixed_rate/official_replay_verification.json)
- **Available material.** The repository contains executable code, compact reports, manuscript and slide sources, and rendered PDFs. The full historical Regtest fixtures and RPC archive remain with the study. The blog PDF and merged packet are distributed as rendered artifacts. The Hugging Face bucket serves as a data index. [Artifact scope](data/results/README.md) · [Data index](https://huggingface.co/buckets/computational-decision-lab/transaction-dependency-allocation)

The machine-readable `data/results/status.json` is an archival 2026-11-03 snapshot. It predates the confirmed-block sample and the public repository release. Its “Mainnet extension not collected” entry refers to live mempool/treatment observations, not to the 28-block confirmed-inclusion context now listed above.
- **Integrity manifest.** The tagged release's `SHA256SUMS` and `ARTIFACT_MANIFEST.json` describe that frozen release. README-only changes on the main branch are outside the fixed artifact inventory.

The fixed-rate experiment is an exploratory extension using one assigned layout of transaction sizes for each tested graph, two graph families, and a 5,216-weight-unit budget. Its constrained design helps isolate capacity and package effects but does not estimate an average effect for naturally occurring size distributions. Mainnet observations cover confirmed inclusions, and the public sample has no records of arrivals, pending demand, live mempool state, miner adoption, or alternative templates. Estimates of Mainnet waiting-time effects or user welfare require additional observations and assumptions.

## Roadmap

- **Near term:** add focused unit tests for fee scaling, schema completeness, block-sample corruption cases, and path-safe runtime cleanup; add a minimal CI job for Python imports, report verification, Markdown links, and LaTeX compilation.
- **Medium term:** parameterize output directories and runtime directories explicitly, add resumable fetch checkpoints, and publish a reproducible packet-rendering command without overwriting tracked source files.
- **Long term:** collect separately approved mempool and candidate-template observations, compare multiple node policies, and evaluate external validity without treating confirmed-block statistics as pending-demand evidence.

## Usage terms

Bitcoin Core retains its upstream MIT license. Author-created code and manuscript materials are available for inspection under the repository's stated terms. The repository grants no open-source license for those materials. Third-party dependencies and data retain their upstream terms. [Data and upstream materials](DATA_LICENSE.md)
