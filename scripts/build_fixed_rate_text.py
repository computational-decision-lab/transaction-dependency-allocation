"""Generate manuscript, slides, and reader-facing results from verified sizing runs."""
import argparse
import json
from math import isfinite
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "paper/generated/dependency"
BLOG = ROOT / "paper/blog_research_blog.md"
APPENDIX = ROOT / "paper/fixed_rate_appendix.md"
GRAPHS = ("chain", "star")
COMPARATORS = {"scalar": "Scalar", "ancestor": "Ancestor package"}
COMPARISONS = {
    "equal_fixed_rate": "Equal sizes, fixed rates",
    "heterogeneous_fixed_rate": "Mixed sizes, fixed rates",
    "size_effect_fixed_rate": "Size effect at fixed rates",
    "heterogeneous_fixed_total_common": "Mixed sizes, fixed totals",
    "fixed_rate_minus_fixed_total_common": "Fixed rate minus fixed total",
}
METRIC_GROUPS = (
    ("Waiting and confirmations", (
        ("unrelated_burden", "Unrelated wait", 1, 3),
        ("mean_burden", "Mean wait", 1, 3),
        ("gini", "Gini", 1, 3),
        ("confirmation_incidence", "Confirmed (pp)", 100, 2),
    )),
    ("First-block allocation", (
        ("first_fee_sat", "Fees (sat)", 1, 0),
        ("first_fee_capture", "Fee capture (pp)", 100, 2),
        ("first_utilization", "Utilization (pp)", 100, 2),
        ("optimality_gap", "Fee gap (pp)", 100, 2),
    )),
)


def number(value, digits=3, signed=False):
    value = round(value, digits) or 0.0
    return f"{value:+.{digits}f}" if signed and value else f"{value:.{digits}f}"


def estimate_values(metric, scale=1, digits=3):
    return tuple(number(metric[key] * scale, digits, key == "mean")
                 for key in ("mean", "low", "high"))


def estimate_text(metric, scale=1, digits=3):
    mean, low, high = estimate_values(metric, scale, digits)
    return f"{mean} [{low}, {high}]".replace("-", "−")


def checked_interval(metric, n):
    if metric["n"] != n or not all(isfinite(metric[k]) for k in ("mean", "low", "high")):
        raise ValueError(f"Invalid interval for {n} seeds: {metric}")
    if metric["low"] > metric["high"]:
        raise ValueError(f"Reversed interval: {metric}")
    return metric


def markdown_table(headers, rows):
    return "\n".join("| " + " | ".join(row) + " |"
                     for row in [headers, ["---"] * len(headers), *rows])


def render_appendix(n, contrasts, core_cells, replay):
    paragraphs = [
        "# Fixed-Rate Sizing Results",
        f"The four-unit, simultaneous-arrival Chain and Star experiments use {n} paired fee seeds. "
        "We assign each label 326, 652, or 1,304 vB in the mixed-size arm and multiply its integer "
        "baseline fee by the same 1×, 2×, or 4× size factor. The fixed-total-fee comparisons use the first "
        "ten seeds and the same mixed sizes. The official release reproduces every Core candidate order "
        f"across {replay['blocks']:,} blocks and all {replay['initial_mempool_snapshots']:,} initial snapshots.",
        "Each entry is a mean with a descriptive 95% seed-paired bootstrap interval. Policy contrasts "
        "subtract the named comparator from Core. Size effects subtract the equal-size policy contrast. "
        "Fee regime effects subtract the fixed-total policy contrast at the same sizes. Waits are in "
        "scheduled blocks and censored at eight blocks. Percentage-point contrasts are marked pp.",
    ]
    for topology in GRAPHS:
        paragraphs.append(f"## {topology.title()}")
        for comparator, label in COMPARATORS.items():
            paragraphs.append(f"### Core minus {label.lower()}")
            for group, metrics in METRIC_GROUPS:
                rows = []
                for key, name in COMPARISONS.items():
                    cell = contrasts[topology, comparator, key]
                    rows.append([name, *(estimate_text(cell[metric], scale, digits)
                                         for metric, _, scale, digits in metrics)])
                paragraphs += [f"**{group}**", markdown_table(["Comparison", *(m[1] for m in metrics)], rows)]
            counts = contrasts[topology, comparator, "size_effect_fixed_rate"]["confirmations_per_block"]
            paragraphs.append("Size effect on the Core-minus-comparator confirmation count by block. "
                              "Unmined scheduled blocks contribute zero confirmations.")
            paragraphs.append(markdown_table(["Scheduled block", "Change in confirmation count"],
                                             [[str(i), estimate_text(item, digits=2)]
                                              for i, item in enumerate(counts, 1)]))
        paragraphs.append(f"### {topology.title()} initial Core dependency premiums")
        equal = core_cells[topology, "equal"]["dependency_premium_sat_vb"]
        mixed = core_cells[topology, "heterogeneous"]["dependency_premium_sat_vb"]
        paragraphs.append("Premiums are the initial chunk's weighted fee rate minus the label's own fee rate, "
                          "in sat/vB. Label 0 is the shared parent and labels 6–11 are unrelated.")
        paragraphs.append(markdown_table(["Label", "Equal sizes", "Mixed sizes"],
                                         [[str(i), estimate_text(equal[str(i)]), estimate_text(mixed[str(i)])]
                                          for i in range(12)]))
    return "\n\n".join(paragraphs) + "\n"


def update_blog(n, contrasts):
    def outcome(topology, comparison):
        return estimate_text(contrasts[topology, "scalar", comparison]["unrelated_burden"])

    text = BLOG.read_text(encoding="utf-8")
    start, end = "### What changes at fixed sat/vB", "### Transaction sizes after confirmation"
    prefix, marker, rest = text.partition(start)
    _, end_marker, suffix = rest.partition(end)
    if not marker or not end_marker:
        raise ValueError("Cannot locate the blog's fixed-rate results section")
    chain_mixed = contrasts["chain", "scalar", "heterogeneous_fixed_rate"]
    mean = estimate_text(chain_mixed["mean_burden"])
    incidence = estimate_text(chain_mixed["confirmation_incidence"], scale=100, digits=2)
    paragraphs = [
        start,
        f"Across {n} paired seeds, the Core-minus-scalar contrast for unrelated waiting changes by "
        f"{outcome('chain', 'size_effect_fixed_rate')} blocks for the chain and "
        f"{outcome('star', 'size_effect_fixed_rate')} blocks for the star when sizes vary at fixed rates. "
        "Brackets give descriptive 95% paired-bootstrap intervals. Larger transactions change what fits "
        "in 5,216 weight units and how individual rates contribute to the weighted package rate.",
        "At mixed sizes and fixed rates, the chain's unrelated contrast is "
        f"{outcome('chain', 'heterogeneous_fixed_rate')} blocks. For the whole chain fixture, the mean "
        f"waiting contrast is {mean} blocks and the confirmation share differs by {incidence} percentage "
        "points over eight blocks. Unrelated waiting and cohort performance can move separately.",
        "The earlier heterogeneous experiment held total fees fixed. Its four-unit chain estimate was "
        f"{outcome('chain', 'heterogeneous_fixed_total_common')} blocks across ten seeds. Pairing those ten "
        "seeds at the same heterogeneous sizes yields a fixed-rate minus fixed-total change of "
        f"{outcome('chain', 'fixed_rate_minus_fixed_total_common')} blocks. That fee-regime contrast concerns "
        "the same sizes. The primary size contrast holds the fee rate of each label fixed.",
        "The staged-arrival experiment measures waiting from each label's own arrival. In its fixed-total-fee "
        "chain under two-batch arrivals, the equal-size contrast was +0.317 blocks and the heterogeneous "
        "contrast was −0.683 blocks. Both scale and individual fee rates change in that comparison.",
    ]
    return prefix + "\n\n".join(paragraphs) + "\n\n" + end_marker + suffix


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audit", type=Path)
    parser.add_argument("replay", type=Path)
    args = parser.parse_args()
    audit = json.loads(args.audit.read_text())
    replay = json.loads(args.replay.read_text())
    fixtures = audit["fixtures"]
    n = fixtures // 4
    if (audit["status"] != "passed" or replay["status"] != "passed" or n not in (10, 40)
            or fixtures != 4 * n or audit["new_trajectories"] != 3 * fixtures
            or replay["fixtures"] != fixtures or replay["raw_transaction_acceptances"] != 12 * fixtures
            or replay["initial_mempool_snapshots"] != fixtures or not replay["all_candidate_orders_match"]):
        raise ValueError("Size experiment requires complete audit and official replay")

    contrasts = {(row["topology"], row["comparator"], row["comparison"]): row["metrics"]
                 for row in audit["contrasts"]}
    core_cells = {(row["topology"], row["size"]): row["metrics"] for row in audit["core_cells"]}
    if len(contrasts) != len(audit["contrasts"]) or len(core_cells) != len(audit["core_cells"]):
        raise ValueError("Report contains duplicate treatment cells")
    for (topology, comparator, comparison), cell in contrasts.items():
        sample_size = 10 if comparison.endswith("_common") else n
        for _, metrics in METRIC_GROUPS:
            for metric, _, _, _ in metrics:
                checked_interval(cell[metric], sample_size)
        counts = cell["confirmations_per_block"]
        if len(counts) != 8:
            raise ValueError(f"Invalid follow-up for {topology}, {comparator}, {comparison}")
        for count in counts:
            checked_interval(count, sample_size)

    macros = {
        "DependencyFixedRateSeeds": n,
        "DependencyFixedRateFixtures": fixtures,
        "DependencyFixedRateTrajectories": audit["new_trajectories"],
        "DependencyFixedRateReplayBlocks": replay["blocks"],
    }
    rows = []
    for topology in GRAPHS:
        for comparator, label in COMPARATORS.items():
            prefix = f"DependencyFixed{topology.title()}{comparator.title()}"
            cells = []
            for comparison in COMPARISONS:
                metric = contrasts[topology, comparator, comparison]["unrelated_burden"]
                mean, low, high = estimate_values(metric)
                cells.append(rf"\estcell{{{mean}}}{{{low}}}{{{high}}}")
                if comparison == "size_effect_fixed_rate":
                    macros[prefix + "SizeEffect"] = mean
                    macros[prefix + "SizeEffectCI"] = f"[{low}, {high}]"
            rows.append(" & ".join([topology.title(), label, *cells]) + r" \\")
    chain_mixed = contrasts["chain", "scalar", "heterogeneous_fixed_rate"]
    for key, metric, scale, digits in (
        ("Unrelated", "unrelated_burden", 1, 3),
        ("Mean", "mean_burden", 1, 3),
        ("Confirmation", "confirmation_incidence", 100, 2),
    ):
        macros["DependencyFixedChainMixed" + key] = number(chain_mixed[metric]["mean"] * scale, digits, signed=True)
    for topology in GRAPHS:
        for size in ("equal", "heterogeneous"):
            for label in range(12):
                checked_interval(core_cells[topology, size]["dependency_premium_sat_vb"][str(label)], n)
    blog = update_blog(n, contrasts)
    appendix = render_appendix(n, contrasts, core_cells, replay)
    (OUT / "fixed_rate_numbers.tex").write_text(
        "".join(rf"\newcommand{{\{name}}}{{{value}}}" + "\n" for name, value in macros.items()))
    (OUT / "fixed_rate_table.tex").write_text("\n".join(rows) + "\n\\bottomrule\n")
    BLOG.write_text(blog, encoding="utf-8")
    APPENDIX.write_text(appendix, encoding="utf-8")
    print(f"Generated paper, slides and appendix text for {n} verified paired seeds ({fixtures} fixtures)")


if __name__ == "__main__":
    main()
