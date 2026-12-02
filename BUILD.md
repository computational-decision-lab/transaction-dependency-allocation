# Build

## Manuscript

Install TeX Live, latexmk, BibTeX, and the IEEEtran class. From the repository root, build the public manuscript with:

```sh
cd paper
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

The IEEEtran manuscript is formatted for US Letter. The build uses the frozen tables, numbers, and figures in `paper/generated/dependency/`.

## Analysis environment

From the repository root, create a Python 3.12 environment with the pinned analysis dependencies. The fixed-rate audit uses SciPy's HiGHS-backed mixed-integer solver.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

Fixture generation requires wallet support in a local Bitcoin Core v31.0 build from commit `6574cb40869b96b9ffc79c19dc8f4e467d60f321`. The archived generator used GCC 12.3, CMake 3.22.1, Boost 1.74, libevent 2.1.12, SQLite 3.37.2, and the Release flags `-O2 -DNDEBUG`. GUI, IPC, and ZMQ were disabled. The generator binary's SHA-256 is recorded in the [fixed-rate design](data/results/fixed_rate/design.json).

Replay uses the separately published [Bitcoin Core v31.0 Linux x86_64 release](https://bitcoincore.org/bin/bitcoin-core-31.0/). Verify the release archive using the signed `SHA256SUMS`. The study used archive SHA-256 `d3e4c58a35b1d0a97a457462c94f55501ad167c660c245cb1ffa565641c65074`. The [replay report](data/results/fixed_rate/official_replay_verification.json) records the executable hash and the replayed fixture and block counts.
