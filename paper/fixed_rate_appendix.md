# Fixed-Rate Sizing Results

The four-unit, simultaneous-arrival Chain and Star experiments use 40 paired fee seeds. We assign each label 326, 652, or 1,304 vB in the mixed-size arm and multiply its integer baseline fee by the same 1×, 2×, or 4× size factor. The fixed-total-fee comparisons use the first ten seeds and the same mixed sizes. The official release reproduces every Core candidate order across 905 blocks and all 160 initial snapshots.

Each entry is a mean with a descriptive 95% seed-paired bootstrap interval. Policy contrasts subtract the named comparator from Core. Size effects subtract the equal-size policy contrast. Fee regime effects subtract the fixed-total policy contrast at the same sizes. Waits are in scheduled blocks and censored at eight blocks. Percentage-point contrasts are marked pp.

## Chain

### Core minus scalar

**Waiting and confirmations**

| Comparison | Unrelated wait | Mean wait | Gini | Confirmed (pp) |
| --- | --- | --- | --- | --- |
| Equal sizes, fixed rates | +0.583 [0.508, 0.658] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 [0.00, 0.00] |
| Mixed sizes, fixed rates | 0.000 [0.000, 0.000] | +0.250 [0.250, 0.250] | +0.008 [0.008, 0.008] | −33.33 [−33.33, −33.33] |
| Size effect at fixed rates | −0.583 [−0.658, −0.508] | +0.250 [0.250, 0.250] | +0.008 [0.008, 0.008] | −33.33 [−33.33, −33.33] |
| Mixed sizes, fixed totals | −0.150 [−0.300, 0.000] | +0.275 [0.250, 0.300] | +0.009 [0.007, 0.011] | −33.33 [−33.33, −33.33] |
| Fixed rate minus fixed total | +0.150 [0.000, 0.300] | −0.025 [−0.050, 0.000] | 0.000 [−0.002, 0.002] | 0.00 [0.00, 0.00] |

**First-block allocation**

| Comparison | Fees (sat) | Fee capture (pp) | Utilization (pp) | Fee gap (pp) |
| --- | --- | --- | --- | --- |
| Equal sizes, fixed rates | +8370 [5178, 11913] | +7.15 [4.41, 10.17] | 0.00 [0.00, 0.00] | −7.15 [−10.17, −4.41] |
| Mixed sizes, fixed rates | 0 [0, 0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| Size effect at fixed rates | −8370 [−11913, −5178] | −7.15 [−10.17, −4.41] | 0.00 [0.00, 0.00] | +7.15 [4.41, 10.17] |
| Mixed sizes, fixed totals | 0 [0, 0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| Fixed rate minus fixed total | 0 [0, 0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |

Size effect on the Core-minus-comparator confirmation count by block. Unmined scheduled blocks contribute zero confirmations.

| Scheduled block | Change in confirmation count |
| --- | --- |
| 1 | 0.00 [0.00, 0.00] |
| 2 | 0.00 [0.00, 0.00] |
| 3 | 0.00 [0.00, 0.00] |
| 4 | 0.00 [0.00, 0.00] |
| 5 | 0.00 [0.00, 0.00] |
| 6 | −1.00 [−1.00, −1.00] |
| 7 | −1.00 [−1.00, −1.00] |
| 8 | −2.00 [−2.00, −2.00] |

### Core minus ancestor package

**Waiting and confirmations**

| Comparison | Unrelated wait | Mean wait | Gini | Confirmed (pp) |
| --- | --- | --- | --- | --- |
| Equal sizes, fixed rates | −0.042 [−0.079, −0.008] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 [0.00, 0.00] |
| Mixed sizes, fixed rates | 0.000 [0.000, 0.000] | +0.250 [0.250, 0.250] | +0.008 [0.008, 0.008] | −33.33 [−33.33, −33.33] |
| Size effect at fixed rates | +0.042 [0.008, 0.079] | +0.250 [0.250, 0.250] | +0.008 [0.008, 0.008] | −33.33 [−33.33, −33.33] |
| Mixed sizes, fixed totals | −0.150 [−0.300, 0.000] | +0.275 [0.250, 0.300] | +0.009 [0.007, 0.011] | −33.33 [−33.33, −33.33] |
| Fixed rate minus fixed total | +0.150 [0.000, 0.300] | −0.025 [−0.050, 0.000] | 0.000 [−0.002, 0.002] | 0.00 [0.00, 0.00] |

**First-block allocation**

| Comparison | Fees (sat) | Fee capture (pp) | Utilization (pp) | Fee gap (pp) |
| --- | --- | --- | --- | --- |
| Equal sizes, fixed rates | −1457 [−2865, −350] | −1.17 [−2.30, −0.28] | 0.00 [0.00, 0.00] | +1.17 [0.28, 2.30] |
| Mixed sizes, fixed rates | 0 [0, 0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| Size effect at fixed rates | +1457 [350, 2865] | +1.17 [0.28, 2.30] | 0.00 [0.00, 0.00] | −1.17 [−2.30, −0.28] |
| Mixed sizes, fixed totals | 0 [0, 0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| Fixed rate minus fixed total | 0 [0, 0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |

Size effect on the Core-minus-comparator confirmation count by block. Unmined scheduled blocks contribute zero confirmations.

| Scheduled block | Change in confirmation count |
| --- | --- |
| 1 | 0.00 [0.00, 0.00] |
| 2 | 0.00 [0.00, 0.00] |
| 3 | 0.00 [0.00, 0.00] |
| 4 | 0.00 [0.00, 0.00] |
| 5 | 0.00 [0.00, 0.00] |
| 6 | −1.00 [−1.00, −1.00] |
| 7 | −1.00 [−1.00, −1.00] |
| 8 | −2.00 [−2.00, −2.00] |

### Chain initial Core dependency premiums

Premiums are the initial chunk's weighted fee rate minus the label's own fee rate, in sat/vB. Label 0 is the shared parent and labels 6–11 are unrelated.

| Label | Equal sizes | Mixed sizes |
| --- | --- | --- |
| 0 | +86.598 [85.300, 87.955] | +134.062 [132.682, 135.442] |
| 1 | −80.980 [−82.828, −78.958] | −33.516 [−33.861, −33.171] |
| 2 | +6.408 [1.276, 11.915] | +6.859 [4.117, 9.984] |
| 3 | −12.026 [−16.689, −7.851] | −13.718 [−19.968, −8.234] |
| 4 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| 5 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| 6 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| 7 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| 8 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| 9 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| 10 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| 11 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |

## Star

### Core minus scalar

**Waiting and confirmations**

| Comparison | Unrelated wait | Mean wait | Gini | Confirmed (pp) |
| --- | --- | --- | --- | --- |
| Equal sizes, fixed rates | +0.546 [0.429, 0.667] | +0.333 [0.067, 0.600] | +0.018 [0.004, 0.033] | −6.25 [−11.25, −1.25] |
| Mixed sizes, fixed rates | −0.212 [−0.300, −0.129] | +1.421 [1.375, 1.469] | +0.019 [0.015, 0.022] | −50.00 [−50.00, −50.00] |
| Size effect at fixed rates | −0.758 [−0.917, −0.604] | +1.087 [0.783, 1.338] | 0.000 [−0.016, 0.014] | −43.75 [−48.75, −38.75] |
| Mixed sizes, fixed totals | +0.133 [−0.267, 0.583] | +0.892 [0.367, 1.392] | +0.011 [0.003, 0.020] | −30.00 [−45.00, −15.00] |
| Fixed rate minus fixed total | −0.417 [−0.900, 0.000] | +0.558 [0.042, 1.108] | +0.008 [−0.002, 0.018] | −20.00 [−35.00, −5.00] |

**First-block allocation**

| Comparison | Fees (sat) | Fee capture (pp) | Utilization (pp) | Fee gap (pp) |
| --- | --- | --- | --- | --- |
| Equal sizes, fixed rates | +13910 [8428, 19848] | +11.68 [7.04, 16.76] | 0.00 [0.00, 0.00] | −11.68 [−16.76, −7.04] |
| Mixed sizes, fixed rates | 0 [0, 0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |
| Size effect at fixed rates | −13910 [−19848, −8428] | −11.68 [−16.76, −7.04] | 0.00 [0.00, 0.00] | +11.68 [7.04, 16.76] |
| Mixed sizes, fixed totals | +3518 [0, 8405] | +6.33 [0.00, 16.20] | 0.00 [0.00, 0.00] | −6.33 [−16.20, 0.00] |
| Fixed rate minus fixed total | −3518 [−8405, 0] | −6.33 [−16.20, 0.00] | 0.00 [0.00, 0.00] | +6.33 [0.00, 16.20] |

Size effect on the Core-minus-comparator confirmation count by block. Unmined scheduled blocks contribute zero confirmations.

| Scheduled block | Change in confirmation count |
| --- | --- |
| 1 | 0.00 [0.00, 0.00] |
| 2 | +0.15 [−0.10, 0.40] |
| 3 | −0.20 [−0.65, 0.30] |
| 4 | −1.25 [−1.52, −0.95] |
| 5 | −1.20 [−1.32, −1.07] |
| 6 | −1.60 [−1.75, −1.45] |
| 7 | −1.15 [−1.27, −1.05] |
| 8 | 0.00 [0.00, 0.00] |

### Core minus ancestor package

**Waiting and confirmations**

| Comparison | Unrelated wait | Mean wait | Gini | Confirmed (pp) |
| --- | --- | --- | --- | --- |
| Equal sizes, fixed rates | −0.192 [−0.312, −0.083] | +0.333 [0.067, 0.600] | +0.018 [0.004, 0.033] | −6.25 [−11.25, −1.25] |
| Mixed sizes, fixed rates | −1.142 [−1.363, −0.933] | +1.417 [1.348, 1.485] | +0.011 [0.007, 0.015] | −50.00 [−50.00, −50.00] |
| Size effect at fixed rates | −0.950 [−1.150, −0.762] | +1.083 [0.765, 1.350] | −0.008 [−0.025, 0.006] | −43.75 [−48.75, −38.75] |
| Mixed sizes, fixed totals | −0.667 [−1.050, −0.300] | +1.017 [0.483, 1.533] | −0.008 [−0.013, −0.002] | −30.00 [−45.00, −15.00] |
| Fixed rate minus fixed total | −0.350 [−0.900, 0.133] | +0.442 [−0.050, 0.950] | +0.021 [0.012, 0.030] | −20.00 [−35.00, −5.00] |

**First-block allocation**

| Comparison | Fees (sat) | Fee capture (pp) | Utilization (pp) | Fee gap (pp) |
| --- | --- | --- | --- | --- |
| Equal sizes, fixed rates | −6140 [−10124, −2352] | −4.84 [−8.06, −1.80] | 0.00 [0.00, 0.00] | +4.84 [1.80, 8.06] |
| Mixed sizes, fixed rates | −2484 [−5050, −464] | −2.13 [−4.31, −0.43] | 0.00 [0.00, 0.00] | +2.13 [0.43, 4.31] |
| Size effect at fixed rates | +3656 [−645, 7997] | +2.71 [−0.77, 6.22] | 0.00 [0.00, 0.00] | −2.71 [−6.22, 0.77] |
| Mixed sizes, fixed totals | −1401 [−4203, 0] | −2.00 [−6.00, 0.00] | 0.00 [0.00, 0.00] | +2.00 [0.00, 6.00] |
| Fixed rate minus fixed total | +1401 [0, 4203] | +2.00 [0.00, 6.00] | 0.00 [0.00, 0.00] | −2.00 [−6.00, 0.00] |

Size effect on the Core-minus-comparator confirmation count by block. Unmined scheduled blocks contribute zero confirmations.

| Scheduled block | Change in confirmation count |
| --- | --- |
| 1 | 0.00 [0.00, 0.00] |
| 2 | −0.10 [−0.38, 0.17] |
| 3 | −0.30 [−0.85, 0.35] |
| 4 | −0.60 [−0.88, −0.33] |
| 5 | −1.43 [−1.65, −1.23] |
| 6 | −1.40 [−1.57, −1.23] |
| 7 | −1.43 [−1.62, −1.25] |
| 8 | 0.00 [0.00, 0.00] |

### Star initial Core dependency premiums

Premiums are the initial chunk's weighted fee rate minus the label's own fee rate, in sat/vB. Label 0 is the shared parent and labels 6–11 are unrelated.

| Label | Equal sizes | Mixed sizes |
| --- | --- | --- |
| 0 | +89.923 [88.244, 91.671] | +134.062 [132.682, 135.442] |
| 1 | −77.655 [−79.705, −75.520] | −33.516 [−33.861, −33.171] |
| 2 | −2.750 [−4.526, −1.215] | 0.000 [0.000, 0.000] |
| 3 | −3.850 [−5.901, −2.026] | 0.000 [0.000, 0.000] |
| 4 | −2.927 [−4.730, −1.419] | 0.000 [0.000, 0.000] |
| 5 | −2.740 [−4.690, −1.146] | 0.000 [0.000, 0.000] |
| 6 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| 7 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| 8 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| 9 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| 10 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| 11 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
