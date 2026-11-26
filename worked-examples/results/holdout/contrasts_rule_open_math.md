# Arm comparison (math, 2359 prompts, 746 families; p from 100,000 sign flips)

| Contrast | Metric | Difference (pp) [95% CI] | p | Holm p (primary only) |
|---|---|---|---|---|
| complete - bare | Pass@N | 4.54 [3.11, 5.97] | 0.00001 | 0.00006 |
| complete - bare | PassRatio@N | -0.17 [-0.62, 0.25] | 0.47193 |  |
| complete - bare | maj@N | 0.68 [-0.17, 1.48] | 0.13721 |  |
| fade_ordered - bare | Pass@N | 5.60 [4.03, 7.14] | 0.00001 | 0.00006 |
| fade_ordered - bare | PassRatio@N | 0.05 [-0.39, 0.46] | 0.82830 |  |
| fade_ordered - bare | maj@N | 1.10 [0.21, 1.97] | 0.01639 |  |
| fade_shuffled - bare | Pass@N | 5.34 [3.82, 6.87] | 0.00001 | 0.00006 |
| fade_shuffled - bare | PassRatio@N | -0.01 [-0.46, 0.42] | 1.00000 |  |
| fade_shuffled - bare | maj@N | 0.89 [0.13, 1.63] | 0.02779 |  |
| fade_ordered - complete | Pass@N | 1.06 [-0.39, 2.51] | 0.16090 | 0.48270 |
| fade_ordered - complete | PassRatio@N | 0.22 [-0.05, 0.50] | 0.12048 |  |
| fade_ordered - complete | maj@N | 0.42 [-0.50, 1.32] | 0.39820 |  |
| fade_ordered - fade_shuffled | Pass@N | 0.25 [-1.21, 1.73] | 0.77611 | 1.00000 |
| fade_ordered - fade_shuffled | PassRatio@N | 0.06 [-0.19, 0.32] | 0.68297 |  |
| fade_ordered - fade_shuffled | maj@N | 0.21 [-0.59, 1.02] | 0.68352 |  |
| complete_pm - bare_pm | Pass@N | -0.13 [-1.74, 1.46] | 0.91562 | 1.00000 |
| complete_pm - bare_pm | PassRatio@N | 0.05 [-0.27, 0.36] | 0.78991 |  |
| complete_pm - bare_pm | maj@N | 1.10 [0.13, 2.10] | 0.03014 |  |
| fade_ordered - bare_pm | Pass@N | -0.89 [-2.51, 0.77] | 0.30947 |  |
| fade_ordered - bare_pm | PassRatio@N | -0.21 [-0.50, 0.09] | 0.18052 |  |
| fade_ordered - bare_pm | maj@N | 0.47 [-0.42, 1.36] | 0.34083 |  |
| fade_ordered - complete_pm | Pass@N | -0.76 [-2.24, 0.72] | 0.34469 |  |
| fade_ordered - complete_pm | PassRatio@N | -0.26 [-0.53, 0.01] | 0.07250 |  |
| fade_ordered - complete_pm | maj@N | -0.64 [-1.58, 0.31] | 0.22210 |  |
| bare - bare_pm | Pass@N | -6.49 [-8.06, -4.93] | 0.00001 |  |
| bare - bare_pm | PassRatio@N | -0.26 [-0.68, 0.16] | 0.22483 |  |
| bare - bare_pm | maj@N | -0.64 [-1.44, 0.13] | 0.14448 |  |
| complete - complete_pm | Pass@N | -1.82 [-3.25, -0.34] | 0.01807 |  |
| complete - complete_pm | PassRatio@N | -0.48 [-0.79, -0.18] | 0.00154 |  |
| complete - complete_pm | maj@N | -1.06 [-1.99, -0.13] | 0.03525 |  |
| fade_shuffled - complete | Pass@N | 0.81 [-0.69, 2.28] | 0.30516 |  |
| fade_shuffled - complete | PassRatio@N | 0.16 [-0.10, 0.43] | 0.22840 |  |
| fade_shuffled - complete | maj@N | 0.21 [-0.59, 1.04] | 0.68308 |  |
| bare - base | Pass@N | 3.43 [2.34, 4.59] | 0.00001 |  |
| bare - base | PassRatio@N | 1.49 [1.06, 1.95] | 0.00001 |  |
| bare - base | maj@N | 0.89 [0.21, 1.57] | 0.01288 |  |
| complete - base | Pass@N | 7.97 [6.61, 9.39] | 0.00001 |  |
| complete - base | PassRatio@N | 1.32 [1.09, 1.57] | 0.00001 |  |
| complete - base | maj@N | 1.57 [0.88, 2.29] | 0.00003 |  |
| fade_ordered - base | Pass@N | 9.03 [7.59, 10.46] | 0.00001 |  |
| fade_ordered - base | PassRatio@N | 1.55 [1.28, 1.83] | 0.00001 |  |
| fade_ordered - base | maj@N | 1.99 [1.20, 2.84] | 0.00002 |  |
| fade_shuffled - base | Pass@N | 8.77 [7.29, 10.28] | 0.00001 |  |
| fade_shuffled - base | PassRatio@N | 1.49 [1.23, 1.77] | 0.00001 |  |
| fade_shuffled - base | maj@N | 1.78 [0.98, 2.60] | 0.00001 |  |
| bare_pm - base | Pass@N | 9.92 [8.30, 11.57] | 0.00001 |  |
| bare_pm - base | PassRatio@N | 1.76 [1.45, 2.09] | 0.00001 |  |
| bare_pm - base | maj@N | 1.53 [0.81, 2.31] | 0.00014 |  |
| complete_pm - base | Pass@N | 9.79 [8.30, 11.34] | 0.00001 |  |
| complete_pm - base | PassRatio@N | 1.81 [1.49, 2.13] | 0.00001 |  |
| complete_pm - base | maj@N | 2.63 [1.81, 3.51] | 0.00001 |  |
