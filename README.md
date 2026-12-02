# Who Pays for the Parent?

A high-fee child can help its parent win space in a Bitcoin block. Which transaction waits as a result? This study compares how three selection policies allocate scarce block space using the same signed transactions. In the equal-size four-slot chain, the identity of the transactions that wait changes even though the cohort's mean delay and Gini do not.

The study includes 800 matched baseline sets, a comparison of actual Core v30.2 and v31.0 initial templates, 780 size, arrival and precision fixtures, and 160 additional fixtures that vary transaction sizes while holding each label's fee rate fixed. A separate sample of 28 confirmed Mainnet blocks describes transaction sizes and same-block dependencies.

## Read the study

- [Paper](paper/main.pdf) and [editable source](paper/main.tex)
- [Slides](paper/slides.pdf), [research blog](paper/research_blog.pdf), and [technical appendix](paper/technical_appendix.pdf)
- [Complete research packet](paper/complete_research_packet.pdf)

## Check the evidence

The source and compact result files support rebuilding the paper and checking its reported numbers. The [build instructions](BUILD.md) and [reproduction guide](REPRODUCIBILITY.md) describe how to regenerate and replay the Regtest fixtures and retrieve the public block sample. The complete historical signed Regtest fixtures, RPC captures, and prior-version templates remain in the research archive. The linked bucket serves as a data index.

[File inventory](CONTENTS.md) · [Data index](https://huggingface.co/buckets/computational-decision-lab/transaction-dependency-allocation) · [Data and upstream material terms](DATA_LICENSE.md)

Reference release tag `v2026.12.02`.
