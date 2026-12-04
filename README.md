# Who Pays for the Parent?

[Paper](paper/main.pdf) · [Technical appendix](paper/technical_appendix.pdf) · [Slides](paper/slides.pdf) · [Research blog](paper/research_blog.pdf) · [Complete research packet](paper/complete_research_packet.pdf)

## S. Situation

A Bitcoin transaction can spend an output from an unconfirmed parent. With Child Pays for Parent (CPFP), a high-fee child can make its package attractive enough for a block builder to include both transactions sooner. When block space is scarce, that can delay other transactions. For a cohort that arrives together, two selectors can yield identical mean and Gini of waiting times and still delay different transactions. This occurs when they confirm the same number of transactions at each block time through the same observation horizon.

## T. Task

Measure which transactions wait, how much time they spend unconfirmed within eight scheduled blocks, and how much of the feasible first-block fee total each selector collects. Compare three policies on the same signed transactions, with the same weight budgets and block schedule. To study size, scale each label's fee in proportion to its virtual size so its sat/vB stays fixed. Use the earlier fixed-total-fee runs to compare fee treatments at the same mixed sizes on 10 common seeds. [Paper](paper/main.pdf) · [Experiment design](data/results/fixed_rate/design.json)

## A. Action

This is a Python 3.12 research pipeline. The runners use loopback JSON-RPC to drive a wallet-enabled, source-built Bitcoin Core v31.0 node in Regtest with peer networking disabled. Fixture generation and official-binary replay use separate executables with recorded hashes. The analysis uses NumPy for seed-paired bootstrap intervals and SciPy/HiGHS to cross-check the exact fee optimum. The paper builds from LaTeX with frozen tables and figures. [Build instructions](BUILD.md)

| Stage | What the code does | Entry points |
| --- | --- | --- |
| Generate and execute | Sign matched 12-transaction dependency graphs and schedule arrivals and blocks. Compare individual fee-rate selection, ancestor-package selection, and Core's actual `getblocktemplate`. Validate resulting blocks in Core and record the selected transaction IDs. | [Baseline runner](dependency_study/runner.py), [extension runner](dependency_study/extension_runner.py) |
| Reconstruct and audit | Parse archived transaction and block bytes to recover fees, weights, dependencies, and confirmations. Independently validate comparator results, verify the fixed-rate pairs, and cross-check exhaustive first-block fee optima with a mixed-integer solver. | [Independent parser](dependency_study/independent.py), [fixed-rate audit](dependency_study/fixed_rate_audit.py), [solver cross-check](dependency_study/solver_crosscheck.py) |
| Replay and compare versions | Replay the verified inputs with the independently distributed Core v31.0 binary. Compare v30.2 and v31.0 on initial templates for the original 800 fixtures. | [Baseline replay](dependency_study/core_replay.py), [extension replay](dependency_study/extension_core_replay.py), [version comparison](dependency_study/version_comparison.py) |
| Describe confirmed blocks | Fetch a fixed Mainnet sample from Mempool.space, verify raw blocks, and summarize transaction sizes and same-block dependencies. | [Public block script](scripts/public_block_context.py), [sample provenance](data/results/confirmed_blocks/provenance.json) |
| Render the results | Convert verified fixed-rate reports into LaTeX tables and values, the technical appendix, and the blog's sizing section. | [Report generator](scripts/build_fixed_rate_text.py), [manuscript source](paper/main.tex) |

## R. Result

- **Baseline.** 800 matched fixtures produced 2,400 selector trajectories. In the equal-size four-slot chain, Core increased unrelated restricted waiting by 0.583 blocks relative to scalar selection and decreased it by 0.042 blocks relative to ancestor-package selection. The cohort's mean and Gini stayed the same in both comparisons. [Baseline results](data/results/baseline/summary.json)
- **Extensions.** 780 fixtures covered size, arrival timing, and precision checks. The fixed-rate sizing study added 160 fixtures and 480 trajectories across 40 paired seeds. With mixed sizes, the chain's Core-minus-scalar estimate for unrelated waiting fell to 0.000 blocks, while the full-cohort mean rose by 0.250 blocks and eight-block confirmation fell by 33.33 percentage points. The star's Core-minus-scalar estimate for unrelated waiting moved from +0.546 to -0.212 blocks. The official replay matched 905 candidate block orders and 160 initial snapshots. [Extension results](data/results/extensions/recomputed.json) · [Fixed-rate verification](data/results/fixed_rate/verification.json) · [Official replay](data/results/fixed_rate/official_replay_verification.json)
- **Mainnet context.** The 28 sampled blocks contain 125,586 non-coinbase transactions. Their median virtual size was 126 vB and their 95th percentile was 327 vB. [Confirmed-block verification](data/results/confirmed_blocks/verification.json)

## T. Takeaways

An unchanged average can hide a change in who waits. The comparison policy, transaction sizes, and dependency graph determine what the experiment measures. The fixed-rate size results apply to the assigned Chain and Star layouts under a 5,216-weight-unit budget. The Mainnet sample describes confirmed inclusions. Arrival times, pending demand, and alternative selection outcomes are unobserved in that sample.

**Start here.** From the repository root, run `sha256sum -c SHA256SUMS` to verify the published files. The repository includes code, buildable paper source, and compact verification reports. Fresh Regtest runs reproduce the documented design. Exact historical replay requires the original signed transactions, funding blocks, and RPC captures held in the research archive. The Hugging Face bucket serves as the data index. [Build](BUILD.md) · [Reproduce the study](REPRODUCIBILITY.md) · [File inventory](CONTENTS.md) · [Data index](https://huggingface.co/buckets/computational-decision-lab/transaction-dependency-allocation) · [Usage terms](DATA_LICENSE.md)

[Reference release v2026.12.02](https://github.com/computational-decision-lab/transaction-dependency-allocation/tree/v2026.12.02)
