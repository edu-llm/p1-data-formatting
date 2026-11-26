# Arm comparison (all, 5606 prompts, 1488 families; p from 100,000 sign flips)

| Contrast | Metric | Difference (pp) [95% CI] | p | Holm p (primary only) |
|---|---|---|---|---|
| complete - bare | Pass@N | -5.35 [-6.17, -4.49] | 0.00001 | 0.00006 |
| complete - bare | PassRatio@N | -2.89 [-3.43, -2.36] | 0.00001 |  |
| complete - bare | maj@N | -3.03 [-3.67, -2.40] | 0.00001 |  |
| fade_ordered - bare | Pass@N | -4.16 [-5.07, -3.25] | 0.00001 | 0.00006 |
| fade_ordered - bare | PassRatio@N | -2.24 [-2.82, -1.68] | 0.00001 |  |
| fade_ordered - bare | maj@N | -2.30 [-2.98, -1.64] | 0.00001 |  |
| fade_shuffled - bare | Pass@N | -4.51 [-5.39, -3.65] | 0.00001 | 0.00006 |
| fade_shuffled - bare | PassRatio@N | -2.59 [-3.11, -2.07] | 0.00001 |  |
| fade_shuffled - bare | maj@N | -2.59 [-3.21, -1.97] | 0.00001 |  |
| fade_ordered - complete | Pass@N | 1.20 [0.57, 1.83] | 0.00017 | 0.00034 |
| fade_ordered - complete | PassRatio@N | 0.66 [0.28, 1.04] | 0.00072 |  |
| fade_ordered - complete | maj@N | 0.73 [0.27, 1.20] | 0.00216 |  |
| fade_ordered - fade_shuffled | Pass@N | 0.36 [-0.30, 0.99] | 0.31752 | 0.31752 |
| fade_ordered - fade_shuffled | PassRatio@N | 0.35 [-0.05, 0.75] | 0.08184 |  |
| fade_ordered - fade_shuffled | maj@N | 0.29 [-0.23, 0.77] | 0.29075 |  |
| complete_pm - bare_pm | Pass@N | -11.40 [-12.55, -10.24] | 0.00001 | 0.00006 |
| complete_pm - bare_pm | PassRatio@N | -1.46 [-1.78, -1.13] | 0.00001 |  |
| complete_pm - bare_pm | maj@N | -2.07 [-2.72, -1.42] | 0.00001 |  |
| fade_ordered - bare_pm | Pass@N | -14.15 [-15.28, -13.00] | 0.00001 |  |
| fade_ordered - bare_pm | PassRatio@N | -1.34 [-1.74, -0.93] | 0.00001 |  |
| fade_ordered - bare_pm | maj@N | -1.98 [-2.60, -1.34] | 0.00001 |  |
| fade_ordered - complete_pm | Pass@N | -2.75 [-3.63, -1.91] | 0.00001 |  |
| fade_ordered - complete_pm | PassRatio@N | 0.12 [-0.31, 0.55] | 0.58823 |  |
| fade_ordered - complete_pm | maj@N | 0.09 [-0.50, 0.67] | 0.81159 |  |
| bare - bare_pm | Pass@N | -9.99 [-11.24, -8.74] | 0.00001 |  |
| bare - bare_pm | PassRatio@N | 0.89 [0.41, 1.39] | 0.00037 |  |
| bare - bare_pm | maj@N | 0.32 [-0.43, 1.06] | 0.41404 |  |
| complete - complete_pm | Pass@N | -3.94 [-4.72, -3.17] | 0.00001 |  |
| complete - complete_pm | PassRatio@N | -0.53 [-0.87, -0.22] | 0.00095 |  |
| complete - complete_pm | maj@N | -0.64 [-1.12, -0.16] | 0.00951 |  |
| fade_shuffled - complete | Pass@N | 0.84 [0.34, 1.34] | 0.00158 |  |
| fade_shuffled - complete | PassRatio@N | 0.30 [0.04, 0.58] | 0.02942 |  |
| fade_shuffled - complete | maj@N | 0.45 [0.09, 0.84] | 0.02422 |  |
| bare - base | Pass@N | 3.26 [2.26, 4.27] | 0.00001 |  |
| bare - base | PassRatio@N | 3.21 [2.72, 3.76] | 0.00001 |  |
| bare - base | maj@N | 2.78 [2.09, 3.47] | 0.00001 |  |
| complete - base | Pass@N | -2.09 [-2.86, -1.33] | 0.00001 |  |
| complete - base | PassRatio@N | 0.32 [0.03, 0.63] | 0.03908 |  |
| complete - base | maj@N | -0.25 [-0.76, 0.23] | 0.36113 |  |
| fade_ordered - base | Pass@N | -0.89 [-1.70, -0.09] | 0.03565 |  |
| fade_ordered - base | PassRatio@N | 0.98 [0.58, 1.38] | 0.00002 |  |
| fade_ordered - base | maj@N | 0.48 [-0.07, 1.03] | 0.10060 |  |
| fade_shuffled - base | Pass@N | -1.25 [-2.05, -0.43] | 0.00263 |  |
| fade_shuffled - base | PassRatio@N | 0.62 [0.29, 0.97] | 0.00032 |  |
| fade_shuffled - base | maj@N | 0.20 [-0.36, 0.73] | 0.52005 |  |
| bare_pm - base | Pass@N | 13.25 [12.02, 14.52] | 0.00001 |  |
| bare_pm - base | PassRatio@N | 2.32 [2.05, 2.59] | 0.00001 |  |
| bare_pm - base | maj@N | 2.46 [1.80, 3.12] | 0.00001 |  |
| complete_pm - base | Pass@N | 1.86 [0.94, 2.79] | 0.00015 |  |
| complete_pm - base | PassRatio@N | 0.85 [0.53, 1.20] | 0.00001 |  |
| complete_pm - base | maj@N | 0.39 [-0.20, 0.97] | 0.20621 |  |
