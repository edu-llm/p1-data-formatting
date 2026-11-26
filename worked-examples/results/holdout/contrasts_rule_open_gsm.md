# Arm comparison (gsm, 3247 prompts, 742 families; p from 100,000 sign flips)

| Contrast | Metric | Difference (pp) [95% CI] | p | Holm p (primary only) |
|---|---|---|---|---|
| complete - bare | Pass@N | 9.76 [7.93, 11.65] | 0.00001 | 0.00006 |
| complete - bare | PassRatio@N | -1.71 [-2.50, -0.91] | 0.00006 |  |
| complete - bare | maj@N | -0.25 [-1.36, 0.89] | 0.70624 |  |
| fade_ordered - bare | Pass@N | 8.25 [6.49, 10.00] | 0.00001 | 0.00006 |
| fade_ordered - bare | PassRatio@N | -2.58 [-3.33, -1.88] | 0.00001 |  |
| fade_ordered - bare | maj@N | -1.63 [-2.67, -0.62] | 0.00245 |  |
| fade_shuffled - bare | Pass@N | 9.92 [8.07, 11.67] | 0.00001 | 0.00006 |
| fade_shuffled - bare | PassRatio@N | -1.86 [-2.64, -1.08] | 0.00001 |  |
| fade_shuffled - bare | maj@N | -0.74 [-1.87, 0.34] | 0.21485 |  |
| fade_ordered - complete | Pass@N | -1.51 [-3.11, 0.09] | 0.07348 | 0.16356 |
| fade_ordered - complete | PassRatio@N | -0.87 [-1.27, -0.50] | 0.00001 |  |
| fade_ordered - complete | maj@N | -1.39 [-2.37, -0.43] | 0.00667 |  |
| fade_ordered - fade_shuffled | Pass@N | -1.66 [-3.30, 0.00] | 0.05452 | 0.16356 |
| fade_ordered - fade_shuffled | PassRatio@N | -0.72 [-1.08, -0.36] | 0.00017 |  |
| fade_ordered - fade_shuffled | maj@N | -0.89 [-1.90, 0.12] | 0.09693 |  |
| complete_pm - bare_pm | Pass@N | 0.86 [-1.09, 2.77] | 0.40160 | 0.40160 |
| complete_pm - bare_pm | PassRatio@N | 0.38 [-0.03, 0.81] | 0.08961 |  |
| complete_pm - bare_pm | maj@N | 1.45 [0.37, 2.51] | 0.01119 |  |
| fade_ordered - bare_pm | Pass@N | -2.25 [-4.09, -0.34] | 0.01914 |  |
| fade_ordered - bare_pm | PassRatio@N | -0.46 [-0.82, -0.08] | 0.01597 |  |
| fade_ordered - bare_pm | maj@N | -0.09 [-1.05, 0.86] | 0.90185 |  |
| fade_ordered - complete_pm | Pass@N | -3.11 [-4.77, -1.35] | 0.00047 |  |
| fade_ordered - complete_pm | PassRatio@N | -0.84 [-1.21, -0.47] | 0.00002 |  |
| fade_ordered - complete_pm | maj@N | -1.54 [-2.53, -0.50] | 0.00356 |  |
| bare - bare_pm | Pass@N | -10.50 [-12.28, -8.70] | 0.00001 |  |
| bare - bare_pm | PassRatio@N | 2.12 [1.39, 2.87] | 0.00001 |  |
| bare - bare_pm | maj@N | 1.54 [0.49, 2.59] | 0.00443 |  |
| complete - complete_pm | Pass@N | -1.60 [-3.34, 0.19] | 0.07442 |  |
| complete - complete_pm | PassRatio@N | 0.03 [-0.36, 0.44] | 0.88012 |  |
| complete - complete_pm | maj@N | -0.15 [-1.16, 0.86] | 0.81037 |  |
| fade_shuffled - complete | Pass@N | 0.15 [-1.46, 1.73] | 0.87886 |  |
| fade_shuffled - complete | PassRatio@N | -0.16 [-0.49, 0.18] | 0.37617 |  |
| fade_shuffled - complete | maj@N | -0.49 [-1.44, 0.49] | 0.33985 |  |
| bare - base | Pass@N | 8.50 [7.28, 9.68] | 0.00001 |  |
| bare - base | PassRatio@N | 5.56 [4.83, 6.29] | 0.00001 |  |
| bare - base | maj@N | 5.20 [4.36, 6.06] | 0.00001 |  |
| complete - base | Pass@N | 18.26 [16.60, 19.88] | 0.00001 |  |
| complete - base | PassRatio@N | 3.86 [3.41, 4.31] | 0.00001 |  |
| complete - base | maj@N | 4.96 [4.09, 5.90] | 0.00001 |  |
| fade_ordered - base | Pass@N | 16.75 [15.28, 18.28] | 0.00001 |  |
| fade_ordered - base | PassRatio@N | 2.98 [2.68, 3.30] | 0.00001 |  |
| fade_ordered - base | maj@N | 3.57 [2.78, 4.40] | 0.00001 |  |
| fade_shuffled - base | Pass@N | 18.42 [16.84, 20.02] | 0.00001 |  |
| fade_shuffled - base | PassRatio@N | 3.70 [3.28, 4.14] | 0.00001 |  |
| fade_shuffled - base | maj@N | 4.47 [3.58, 5.41] | 0.00001 |  |
| bare_pm - base | Pass@N | 19.00 [17.45, 20.60] | 0.00001 |  |
| bare_pm - base | PassRatio@N | 3.45 [3.14, 3.76] | 0.00001 |  |
| bare_pm - base | maj@N | 3.66 [2.90, 4.46] | 0.00001 |  |
| complete_pm - base | Pass@N | 19.86 [18.17, 21.61] | 0.00001 |  |
| complete_pm - base | PassRatio@N | 3.82 [3.44, 4.23] | 0.00001 |  |
| complete_pm - base | maj@N | 5.11 [4.22, 6.05] | 0.00001 |  |
