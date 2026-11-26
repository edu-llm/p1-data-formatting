# Arm comparison (all, 5606 prompts, 1488 families; p from 100,000 sign flips)

| Contrast | Metric | Difference (pp) [95% CI] | p | Holm p (primary only) |
|---|---|---|---|---|
| complete - bare | Pass@N | 8.60 [7.38, 9.81] | 0.00001 | 0.00006 |
| complete - bare | PassRatio@N | -0.87 [-1.38, -0.37] | 0.00059 |  |
| complete - bare | maj@N | 0.12 [-0.61, 0.87] | 0.78026 |  |
| fade_ordered - bare | Pass@N | 7.90 [6.68, 9.14] | 0.00001 | 0.00006 |
| fade_ordered - bare | PassRatio@N | -1.37 [-1.83, -0.92] | 0.00001 |  |
| fade_ordered - bare | maj@N | -0.59 [-1.28, 0.12] | 0.11661 |  |
| fade_shuffled - bare | Pass@N | 8.56 [7.32, 9.79] | 0.00001 | 0.00006 |
| fade_shuffled - bare | PassRatio@N | -0.97 [-1.47, -0.48] | 0.00021 |  |
| fade_shuffled - bare | maj@N | -0.11 [-0.83, 0.64] | 0.80909 |  |
| fade_ordered - complete | Pass@N | -0.70 [-1.83, 0.47] | 0.25040 | 0.50079 |
| fade_ordered - complete | PassRatio@N | -0.50 [-0.77, -0.24] | 0.00020 |  |
| fade_ordered - complete | maj@N | -0.71 [-1.40, -0.05] | 0.04719 |  |
| fade_ordered - fade_shuffled | Pass@N | -0.66 [-1.77, 0.52] | 0.27218 | 0.50079 |
| fade_ordered - fade_shuffled | PassRatio@N | -0.40 [-0.64, -0.15] | 0.00147 |  |
| fade_ordered - fade_shuffled | maj@N | -0.48 [-1.17, 0.20] | 0.18304 |  |
| complete_pm - bare_pm | Pass@N | 1.07 [-0.25, 2.37] | 0.11473 | 0.34419 |
| complete_pm - bare_pm | PassRatio@N | 0.38 [0.10, 0.66] | 0.00768 |  |
| complete_pm - bare_pm | maj@N | 1.34 [0.60, 2.10] | 0.00056 |  |
| fade_ordered - bare_pm | Pass@N | -0.77 [-2.06, 0.52] | 0.25404 |  |
| fade_ordered - bare_pm | PassRatio@N | -0.19 [-0.44, 0.06] | 0.14421 |  |
| fade_ordered - bare_pm | maj@N | 0.20 [-0.45, 0.88] | 0.60361 |  |
| fade_ordered - complete_pm | Pass@N | -1.84 [-3.01, -0.64] | 0.00271 |  |
| fade_ordered - complete_pm | PassRatio@N | -0.57 [-0.81, -0.33] | 0.00001 |  |
| fade_ordered - complete_pm | maj@N | -1.14 [-1.85, -0.45] | 0.00200 |  |
| bare - bare_pm | Pass@N | -8.67 [-9.87, -7.48] | 0.00001 |  |
| bare - bare_pm | PassRatio@N | 1.19 [0.72, 1.67] | 0.00001 |  |
| bare - bare_pm | maj@N | 0.78 [0.07, 1.48] | 0.02944 |  |
| complete - complete_pm | Pass@N | -1.14 [-2.34, 0.05] | 0.06491 |  |
| complete - complete_pm | PassRatio@N | -0.07 [-0.34, 0.21] | 0.64299 |  |
| complete - complete_pm | maj@N | -0.43 [-1.13, 0.29] | 0.25846 |  |
| fade_shuffled - complete | Pass@N | -0.04 [-1.21, 1.11] | 0.97488 |  |
| fade_shuffled - complete | PassRatio@N | -0.10 [-0.33, 0.13] | 0.39680 |  |
| fade_shuffled - complete | maj@N | -0.23 [-0.88, 0.41] | 0.51913 |  |
| bare - base | Pass@N | 3.32 [2.36, 4.29] | 0.00001 |  |
| bare - base | PassRatio@N | 3.41 [2.95, 3.90] | 0.00001 |  |
| bare - base | maj@N | 2.53 [1.90, 3.16] | 0.00001 |  |
| complete - base | Pass@N | 11.92 [10.72, 13.08] | 0.00001 |  |
| complete - base | PassRatio@N | 2.54 [2.26, 2.84] | 0.00001 |  |
| complete - base | maj@N | 2.66 [2.02, 3.33] | 0.00001 |  |
| fade_ordered - base | Pass@N | 11.22 [10.05, 12.39] | 0.00001 |  |
| fade_ordered - base | PassRatio@N | 2.04 [1.83, 2.25] | 0.00001 |  |
| fade_ordered - base | maj@N | 1.94 [1.33, 2.56] | 0.00001 |  |
| fade_shuffled - base | Pass@N | 11.88 [10.71, 13.09] | 0.00001 |  |
| fade_shuffled - base | PassRatio@N | 2.44 [2.16, 2.73] | 0.00001 |  |
| fade_shuffled - base | maj@N | 2.43 [1.78, 3.08] | 0.00001 |  |
| bare_pm - base | Pass@N | 11.99 [10.87, 13.14] | 0.00001 |  |
| bare_pm - base | PassRatio@N | 2.23 [2.01, 2.45] | 0.00001 |  |
| bare_pm - base | maj@N | 1.75 [1.17, 2.34] | 0.00001 |  |
| complete_pm - base | Pass@N | 13.06 [11.79, 14.34] | 0.00001 |  |
| complete_pm - base | PassRatio@N | 2.61 [2.35, 2.87] | 0.00001 |  |
| complete_pm - base | maj@N | 3.09 [2.40, 3.80] | 0.00001 |  |
