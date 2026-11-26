# Arm comparison (all, 1667 prompts, 1667 families)

| Arm | Pass@N | PassRatio@N | maj@N |
|---|---|---|---|
| bare | 51.47% | 33.59% | 36.53% |
| complete | 29.69% | 9.14% | 13.62% |
| fade_ordered | 19.92% | 3.39% | 4.38% |
| fade_shuffled | 28.25% | 6.76% | 10.20% |
| bare_pm | 13.62% | 2.11% | 2.64% |
| complete_pm | 19.20% | 3.52% | 5.52% |
| base | 2.58% | 0.33% | 0.66% |

| Contrast | Metric | Difference (pp) [95% CI] | p | Holm p (primary only) |
|---|---|---|---|---|
| complete - bare | Pass@N | -21.78 [-24.90, -18.60] | 0.0000 | 0.0001 |
| complete - bare | PassRatio@N | -24.45 [-26.49, -22.32] | 0.0000 |  |
| complete - bare | maj@N | -22.92 [-25.79, -20.16] | 0.0000 |  |
| fade_ordered - bare | Pass@N | -31.55 [-34.67, -28.55] | 0.0000 | 0.0001 |
| fade_ordered - bare | PassRatio@N | -30.20 [-32.24, -28.25] | 0.0000 |  |
| fade_ordered - bare | maj@N | -32.15 [-34.67, -29.69] | 0.0000 |  |
| fade_shuffled - bare | Pass@N | -23.22 [-26.27, -20.10] | 0.0000 | 0.0001 |
| fade_shuffled - bare | PassRatio@N | -26.82 [-28.89, -24.83] | 0.0000 |  |
| fade_shuffled - bare | maj@N | -26.33 [-28.97, -23.76] | 0.0000 |  |
| fade_ordered - complete | Pass@N | -9.78 [-12.48, -7.08] | 0.0000 | 0.0001 |
| fade_ordered - complete | PassRatio@N | -5.75 [-6.64, -4.87] | 0.0000 |  |
| fade_ordered - complete | maj@N | -9.24 [-11.04, -7.50] | 0.0000 |  |
| fade_ordered - fade_shuffled | Pass@N | -8.34 [-10.92, -5.82] | 0.0000 | 0.0001 |
| fade_ordered - fade_shuffled | PassRatio@N | -3.37 [-4.05, -2.71] | 0.0000 |  |
| fade_ordered - fade_shuffled | maj@N | -5.82 [-7.44, -4.26] | 0.0000 |  |
| complete_pm - bare_pm | Pass@N | 5.58 [3.36, 7.86] | 0.0000 | 0.0001 |
| complete_pm - bare_pm | PassRatio@N | 1.41 [0.93, 1.92] | 0.0000 |  |
| complete_pm - bare_pm | maj@N | 2.88 [1.56, 4.20] | 0.0000 |  |
| fade_ordered - bare_pm | Pass@N | 6.30 [3.90, 8.64] | 0.0000 |  |
| fade_ordered - bare_pm | PassRatio@N | 1.27 [0.80, 1.75] | 0.0000 |  |
| fade_ordered - bare_pm | maj@N | 1.74 [0.48, 2.94] | 0.0084 |  |
| fade_ordered - complete_pm | Pass@N | 0.72 [-1.50, 3.06] | 0.5744 |  |
| fade_ordered - complete_pm | PassRatio@N | -0.13 [-0.58, 0.31] | 0.5756 |  |
| fade_ordered - complete_pm | maj@N | -1.14 [-2.52, 0.24] | 0.1252 |  |
| bare - bare_pm | Pass@N | 37.85 [34.97, 40.73] | 0.0000 |  |
| bare - bare_pm | PassRatio@N | 31.47 [29.51, 33.44] | 0.0000 |  |
| bare - bare_pm | maj@N | 33.89 [31.55, 36.23] | 0.0000 |  |
| complete - complete_pm | Pass@N | 10.50 [7.80, 13.08] | 0.0000 |  |
| complete - complete_pm | PassRatio@N | 5.62 [4.72, 6.51] | 0.0000 |  |
| complete - complete_pm | maj@N | 8.10 [6.30, 9.96] | 0.0000 |  |
| fade_shuffled - complete | Pass@N | -1.44 [-4.02, 1.08] | 0.2859 |  |
| fade_shuffled - complete | PassRatio@N | -2.38 [-3.24, -1.55] | 0.0000 |  |
| fade_shuffled - complete | maj@N | -3.42 [-5.28, -1.56] | 0.0004 |  |
| bare - base | Pass@N | 48.89 [46.43, 51.35] | 0.0000 |  |
| bare - base | PassRatio@N | 33.26 [31.31, 35.23] | 0.0000 |  |
| bare - base | maj@N | 35.87 [33.59, 38.27] | 0.0000 |  |
| complete - base | Pass@N | 27.11 [24.84, 29.45] | 0.0000 |  |
| complete - base | PassRatio@N | 8.81 [7.90, 9.79] | 0.0000 |  |
| complete - base | maj@N | 12.96 [11.28, 14.70] | 0.0000 |  |
| fade_ordered - base | Pass@N | 17.34 [15.42, 19.38] | 0.0000 |  |
| fade_ordered - base | PassRatio@N | 3.06 [2.66, 3.46] | 0.0000 |  |
| fade_ordered - base | maj@N | 3.72 [2.70, 4.74] | 0.0000 |  |
| fade_shuffled - base | Pass@N | 25.67 [23.46, 27.90] | 0.0000 |  |
| fade_shuffled - base | PassRatio@N | 6.43 [5.74, 7.16] | 0.0000 |  |
| fade_shuffled - base | maj@N | 9.54 [8.04, 11.10] | 0.0000 |  |
| bare_pm - base | Pass@N | 11.04 [9.36, 12.78] | 0.0000 |  |
| bare_pm - base | PassRatio@N | 1.78 [1.49, 2.07] | 0.0000 |  |
| bare_pm - base | maj@N | 1.98 [1.14, 2.88] | 0.0000 |  |
| complete_pm - base | Pass@N | 16.62 [14.70, 18.66] | 0.0000 |  |
| complete_pm - base | PassRatio@N | 3.19 [2.78, 3.64] | 0.0000 |  |
| complete_pm - base | maj@N | 4.86 [3.78, 6.06] | 0.0000 |  |
