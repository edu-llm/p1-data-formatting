# Arm comparison (all, 1319 prompts, 1319 families)

| Arm | Pass@N | PassRatio@N | maj@N |
|---|---|---|---|
| bare | 5.99% | 2.71% | 2.96% |
| complete | 17.06% | 3.80% | 4.93% |
| fade_ordered | 13.50% | 2.05% | 2.65% |
| fade_shuffled | 17.89% | 3.31% | 4.70% |
| bare_pm | 13.57% | 2.05% | 2.50% |
| complete_pm | 19.41% | 3.43% | 4.93% |
| base | 3.71% | 0.56% | 1.52% |

| Contrast | Metric | Difference (pp) [95% CI] | p | Holm p (primary only) |
|---|---|---|---|---|
| complete - bare | Pass@N | 11.07 [8.72, 13.35] | 0.0000 | 0.0001 |
| complete - bare | PassRatio@N | 1.09 [0.19, 2.01] | 0.0173 |  |
| complete - bare | maj@N | 1.97 [0.45, 3.41] | 0.0094 |  |
| fade_ordered - bare | Pass@N | 7.51 [5.38, 9.63] | 0.0000 | 0.0001 |
| fade_ordered - bare | PassRatio@N | -0.66 [-1.42, 0.08] | 0.0892 |  |
| fade_ordered - bare | maj@N | -0.30 [-1.52, 0.91] | 0.7249 |  |
| fade_shuffled - bare | Pass@N | 11.90 [9.55, 14.25] | 0.0000 | 0.0001 |
| fade_shuffled - bare | PassRatio@N | 0.60 [-0.27, 1.39] | 0.1635 |  |
| fade_shuffled - bare | maj@N | 1.74 [0.30, 3.18] | 0.0239 |  |
| fade_ordered - complete | Pass@N | -3.56 [-6.07, -1.14] | 0.0063 | 0.0063 |
| fade_ordered - complete | PassRatio@N | -1.75 [-2.38, -1.13] | 0.0000 |  |
| fade_ordered - complete | maj@N | -2.27 [-3.64, -0.99] | 0.0015 |  |
| fade_ordered - fade_shuffled | Pass@N | -4.40 [-6.82, -1.97] | 0.0006 | 0.0012 |
| fade_ordered - fade_shuffled | PassRatio@N | -1.26 [-1.76, -0.76] | 0.0000 |  |
| fade_ordered - fade_shuffled | maj@N | -2.05 [-3.34, -0.68] | 0.0039 |  |
| complete_pm - bare_pm | Pass@N | 5.84 [3.18, 8.49] | 0.0000 | 0.0001 |
| complete_pm - bare_pm | PassRatio@N | 1.38 [0.86, 1.90] | 0.0000 |  |
| complete_pm - bare_pm | maj@N | 2.43 [1.06, 3.87] | 0.0012 |  |
| fade_ordered - bare_pm | Pass@N | -0.08 [-2.35, 2.35] | 1.0000 |  |
| fade_ordered - bare_pm | PassRatio@N | 0.00 [-0.40, 0.40] | 1.0000 |  |
| fade_ordered - bare_pm | maj@N | 0.15 [-0.99, 1.29] | 0.8953 |  |
| fade_ordered - complete_pm | Pass@N | -5.91 [-8.34, -3.56] | 0.0000 |  |
| fade_ordered - complete_pm | PassRatio@N | -1.38 [-1.85, -0.92] | 0.0000 |  |
| fade_ordered - complete_pm | maj@N | -2.27 [-3.64, -0.83] | 0.0023 |  |
| bare - bare_pm | Pass@N | -7.58 [-9.63, -5.46] | 0.0000 |  |
| bare - bare_pm | PassRatio@N | 0.66 [-0.06, 1.42] | 0.0834 |  |
| bare - bare_pm | maj@N | 0.45 [-0.76, 1.67] | 0.5391 |  |
| complete - complete_pm | Pass@N | -2.35 [-4.93, 0.23] | 0.0855 |  |
| complete - complete_pm | PassRatio@N | 0.37 [-0.26, 1.02] | 0.2736 |  |
| complete - complete_pm | maj@N | 0.00 [-1.44, 1.52] | 1.0000 |  |
| fade_shuffled - complete | Pass@N | 0.83 [-1.59, 3.34] | 0.5473 |  |
| fade_shuffled - complete | PassRatio@N | -0.49 [-1.09, 0.10] | 0.1120 |  |
| fade_shuffled - complete | maj@N | -0.23 [-1.67, 1.21] | 0.8391 |  |
| bare - base | Pass@N | 2.27 [0.61, 3.94] | 0.0077 |  |
| bare - base | PassRatio@N | 2.15 [1.47, 2.89] | 0.0000 |  |
| bare - base | maj@N | 1.44 [0.38, 2.58] | 0.0150 |  |
| complete - base | Pass@N | 13.34 [11.14, 15.54] | 0.0000 |  |
| complete - base | PassRatio@N | 3.24 [2.63, 3.88] | 0.0000 |  |
| complete - base | maj@N | 3.41 [2.12, 4.78] | 0.0000 |  |
| fade_ordered - base | Pass@N | 9.78 [7.73, 11.83] | 0.0000 |  |
| fade_ordered - base | PassRatio@N | 1.49 [1.16, 1.84] | 0.0000 |  |
| fade_ordered - base | maj@N | 1.14 [0.08, 2.20] | 0.0546 |  |
| fade_shuffled - base | Pass@N | 14.18 [11.98, 16.45] | 0.0000 |  |
| fade_shuffled - base | PassRatio@N | 2.75 [2.29, 3.24] | 0.0000 |  |
| fade_shuffled - base | maj@N | 3.18 [1.90, 4.47] | 0.0000 |  |
| bare_pm - base | Pass@N | 9.86 [7.88, 11.90] | 0.0000 |  |
| bare_pm - base | PassRatio@N | 1.49 [1.17, 1.84] | 0.0000 |  |
| bare_pm - base | maj@N | 0.99 [-0.08, 2.05] | 0.0997 |  |
| complete_pm - base | Pass@N | 15.69 [13.42, 18.12] | 0.0000 |  |
| complete_pm - base | PassRatio@N | 2.87 [2.44, 3.34] | 0.0000 |  |
| complete_pm - base | maj@N | 3.41 [2.12, 4.78] | 0.0000 |  |
