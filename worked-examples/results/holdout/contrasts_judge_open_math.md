# Arm comparison (math, 2359 prompts, 746 families; p from 100,000 sign flips)

| Contrast | Metric | Difference (pp) [95% CI] | p | Holm p (primary only) |
|---|---|---|---|---|
| complete - bare | Pass@N | 5.93 [4.48, 7.43] | 0.00001 | 0.00006 |
| complete - bare | PassRatio@N | 0.02 [-0.41, 0.43] | 0.94368 |  |
| complete - bare | maj@N | 0.47 [-0.38, 1.26] | 0.30957 |  |
| fade_ordered - bare | Pass@N | 6.06 [4.43, 7.70] | 0.00001 | 0.00006 |
| fade_ordered - bare | PassRatio@N | 0.08 [-0.36, 0.50] | 0.72118 |  |
| fade_ordered - bare | maj@N | 0.76 [-0.09, 1.63] | 0.10131 |  |
| fade_shuffled - bare | Pass@N | 6.06 [4.54, 7.64] | 0.00001 | 0.00006 |
| fade_shuffled - bare | PassRatio@N | 0.09 [-0.37, 0.52] | 0.70511 |  |
| fade_shuffled - bare | maj@N | 0.68 [-0.09, 1.45] | 0.10885 |  |
| fade_ordered - complete | Pass@N | 0.13 [-1.39, 1.65] | 0.91209 | 1.00000 |
| fade_ordered - complete | PassRatio@N | 0.06 [-0.21, 0.34] | 0.67733 |  |
| fade_ordered - complete | maj@N | 0.30 [-0.59, 1.18] | 0.56179 |  |
| fade_ordered - fade_shuffled | Pass@N | 0.00 [-1.46, 1.44] | 1.00000 | 1.00000 |
| fade_ordered - fade_shuffled | PassRatio@N | -0.01 [-0.26, 0.26] | 1.00000 |  |
| fade_ordered - fade_shuffled | maj@N | 0.08 [-0.72, 0.89] | 0.91951 |  |
| complete_pm - bare_pm | Pass@N | 0.34 [-1.25, 1.92] | 0.71285 | 1.00000 |
| complete_pm - bare_pm | PassRatio@N | 0.17 [-0.15, 0.48] | 0.27703 |  |
| complete_pm - bare_pm | maj@N | 0.89 [-0.04, 1.86] | 0.07377 |  |
| fade_ordered - bare_pm | Pass@N | -0.51 [-2.19, 1.19] | 0.58420 |  |
| fade_ordered - bare_pm | PassRatio@N | -0.12 [-0.41, 0.18] | 0.44989 |  |
| fade_ordered - bare_pm | maj@N | 0.30 [-0.59, 1.20] | 0.57091 |  |
| fade_ordered - complete_pm | Pass@N | -0.85 [-2.39, 0.68] | 0.31106 |  |
| fade_ordered - complete_pm | PassRatio@N | -0.30 [-0.57, -0.02] | 0.04739 |  |
| fade_ordered - complete_pm | maj@N | -0.59 [-1.51, 0.34] | 0.24493 |  |
| bare - bare_pm | Pass@N | -6.57 [-8.17, -5.06] | 0.00001 |  |
| bare - bare_pm | PassRatio@N | -0.21 [-0.63, 0.23] | 0.35421 |  |
| bare - bare_pm | maj@N | -0.47 [-1.27, 0.34] | 0.29951 |  |
| complete - complete_pm | Pass@N | -0.97 [-2.47, 0.55] | 0.23008 |  |
| complete - complete_pm | PassRatio@N | -0.36 [-0.66, -0.07] | 0.01822 |  |
| complete - complete_pm | maj@N | -0.89 [-1.76, -0.04] | 0.06240 |  |
| fade_shuffled - complete | Pass@N | 0.13 [-1.33, 1.57] | 0.90949 |  |
| fade_shuffled - complete | PassRatio@N | 0.07 [-0.19, 0.33] | 0.63028 |  |
| fade_shuffled - complete | maj@N | 0.21 [-0.59, 1.03] | 0.67953 |  |
| bare - base | Pass@N | 1.57 [0.34, 2.81] | 0.01461 |  |
| bare - base | PassRatio@N | 1.25 [0.81, 1.70] | 0.00001 |  |
| bare - base | maj@N | 0.47 [-0.30, 1.23] | 0.27390 |  |
| complete - base | Pass@N | 7.50 [6.07, 8.99] | 0.00001 |  |
| complete - base | PassRatio@N | 1.27 [1.03, 1.51] | 0.00001 |  |
| complete - base | maj@N | 0.93 [0.21, 1.67] | 0.01716 |  |
| fade_ordered - base | Pass@N | 7.63 [6.17, 9.08] | 0.00001 |  |
| fade_ordered - base | PassRatio@N | 1.33 [1.08, 1.59] | 0.00001 |  |
| fade_ordered - base | maj@N | 1.23 [0.46, 2.04] | 0.00304 |  |
| fade_shuffled - base | Pass@N | 7.63 [6.15, 9.13] | 0.00001 |  |
| fade_shuffled - base | PassRatio@N | 1.34 [1.08, 1.61] | 0.00001 |  |
| fade_shuffled - base | maj@N | 1.14 [0.43, 1.87] | 0.00237 |  |
| bare_pm - base | Pass@N | 8.14 [6.53, 9.81] | 0.00001 |  |
| bare_pm - base | PassRatio@N | 1.45 [1.17, 1.74] | 0.00001 |  |
| bare_pm - base | maj@N | 0.93 [0.17, 1.73] | 0.02668 |  |
| complete_pm - base | Pass@N | 8.48 [6.96, 9.95] | 0.00001 |  |
| complete_pm - base | PassRatio@N | 1.63 [1.34, 1.93] | 0.00001 |  |
| complete_pm - base | maj@N | 1.82 [1.02, 2.65] | 0.00003 |  |
