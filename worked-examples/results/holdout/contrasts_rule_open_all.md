# Arm comparison (all, 5606 prompts, 1488 families; p from 100,000 sign flips)

| Contrast | Metric | Difference (pp) [95% CI] | p | Holm p (primary only) |
|---|---|---|---|---|
| complete - bare | Pass@N | 7.56 [6.36, 8.76] | 0.00001 | 0.00006 |
| complete - bare | PassRatio@N | -1.06 [-1.57, -0.57] | 0.00001 |  |
| complete - bare | maj@N | 0.14 [-0.59, 0.89] | 0.74170 |  |
| fade_ordered - bare | Pass@N | 7.14 [5.93, 8.36] | 0.00001 | 0.00006 |
| fade_ordered - bare | PassRatio@N | -1.47 [-1.93, -1.02] | 0.00001 |  |
| fade_ordered - bare | maj@N | -0.48 [-1.18, 0.23] | 0.19945 |  |
| fade_shuffled - bare | Pass@N | 7.99 [6.78, 9.20] | 0.00001 | 0.00006 |
| fade_shuffled - bare | PassRatio@N | -1.08 [-1.58, -0.59] | 0.00002 |  |
| fade_shuffled - bare | maj@N | -0.05 [-0.76, 0.68] | 0.92221 |  |
| fade_ordered - complete | Pass@N | -0.43 [-1.56, 0.68] | 0.47134 | 0.94267 |
| fade_ordered - complete | PassRatio@N | -0.41 [-0.67, -0.16] | 0.00157 |  |
| fade_ordered - complete | maj@N | -0.62 [-1.30, 0.02] | 0.08168 |  |
| fade_ordered - fade_shuffled | Pass@N | -0.86 [-1.98, 0.30] | 0.15169 | 0.45507 |
| fade_ordered - fade_shuffled | PassRatio@N | -0.39 [-0.63, -0.14] | 0.00168 |  |
| fade_ordered - fade_shuffled | maj@N | -0.43 [-1.11, 0.25] | 0.24012 |  |
| complete_pm - bare_pm | Pass@N | 0.45 [-0.87, 1.75] | 0.52183 | 0.94267 |
| complete_pm - bare_pm | PassRatio@N | 0.24 [-0.04, 0.52] | 0.09952 |  |
| complete_pm - bare_pm | maj@N | 1.30 [0.55, 2.06] | 0.00081 |  |
| fade_ordered - bare_pm | Pass@N | -1.68 [-2.98, -0.42] | 0.01088 |  |
| fade_ordered - bare_pm | PassRatio@N | -0.36 [-0.61, -0.10] | 0.00567 |  |
| fade_ordered - bare_pm | maj@N | 0.14 [-0.50, 0.83] | 0.71719 |  |
| fade_ordered - complete_pm | Pass@N | -2.12 [-3.31, -0.91] | 0.00048 |  |
| fade_ordered - complete_pm | PassRatio@N | -0.60 [-0.83, -0.36] | 0.00001 |  |
| fade_ordered - complete_pm | maj@N | -1.16 [-1.87, -0.47] | 0.00154 |  |
| bare - bare_pm | Pass@N | -8.81 [-10.04, -7.61] | 0.00001 |  |
| bare - bare_pm | PassRatio@N | 1.11 [0.65, 1.61] | 0.00001 |  |
| bare - bare_pm | maj@N | 0.62 [-0.07, 1.32] | 0.08488 |  |
| complete - complete_pm | Pass@N | -1.69 [-2.87, -0.53] | 0.00523 |  |
| complete - complete_pm | PassRatio@N | -0.18 [-0.45, 0.09] | 0.18478 |  |
| complete - complete_pm | maj@N | -0.54 [-1.22, 0.18] | 0.15053 |  |
| fade_shuffled - complete | Pass@N | 0.43 [-0.71, 1.54] | 0.47019 |  |
| fade_shuffled - complete | PassRatio@N | -0.02 [-0.25, 0.21] | 0.86049 |  |
| fade_shuffled - complete | maj@N | -0.20 [-0.87, 0.47] | 0.58908 |  |
| bare - base | Pass@N | 6.37 [5.55, 7.22] | 0.00001 |  |
| bare - base | PassRatio@N | 3.85 [3.38, 4.33] | 0.00001 |  |
| bare - base | maj@N | 3.39 [2.82, 3.98] | 0.00001 |  |
| complete - base | Pass@N | 13.93 [12.80, 15.06] | 0.00001 |  |
| complete - base | PassRatio@N | 2.79 [2.52, 3.08] | 0.00001 |  |
| complete - base | maj@N | 3.53 [2.95, 4.14] | 0.00001 |  |
| fade_ordered - base | Pass@N | 13.50 [12.41, 14.65] | 0.00001 |  |
| fade_ordered - base | PassRatio@N | 2.38 [2.17, 2.59] | 0.00001 |  |
| fade_ordered - base | maj@N | 2.91 [2.33, 3.49] | 0.00001 |  |
| fade_shuffled - base | Pass@N | 14.36 [13.24, 15.47] | 0.00001 |  |
| fade_shuffled - base | PassRatio@N | 2.77 [2.50, 3.04] | 0.00001 |  |
| fade_shuffled - base | maj@N | 3.34 [2.72, 3.97] | 0.00001 |  |
| bare_pm - base | Pass@N | 15.18 [14.07, 16.37] | 0.00001 |  |
| bare_pm - base | PassRatio@N | 2.74 [2.51, 2.97] | 0.00001 |  |
| bare_pm - base | maj@N | 2.76 [2.19, 3.32] | 0.00001 |  |
| complete_pm - base | Pass@N | 15.63 [14.38, 16.89] | 0.00001 |  |
| complete_pm - base | PassRatio@N | 2.97 [2.71, 3.24] | 0.00001 |  |
| complete_pm - base | maj@N | 4.07 [3.43, 4.71] | 0.00001 |  |
