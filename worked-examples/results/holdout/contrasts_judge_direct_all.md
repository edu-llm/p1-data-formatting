# Arm comparison (all, 5606 prompts, 1488 families; p from 100,000 sign flips)

| Contrast | Metric | Difference (pp) [95% CI] | p | Holm p (primary only) |
|---|---|---|---|---|
| complete - bare | Pass@N | -4.64 [-5.51, -3.75] | 0.00001 | 0.00006 |
| complete - bare | PassRatio@N | -2.74 [-3.28, -2.19] | 0.00001 |  |
| complete - bare | maj@N | -2.59 [-3.22, -1.94] | 0.00001 |  |
| fade_ordered - bare | Pass@N | -3.32 [-4.27, -2.39] | 0.00001 | 0.00006 |
| fade_ordered - bare | PassRatio@N | -2.05 [-2.63, -1.48] | 0.00001 |  |
| fade_ordered - bare | maj@N | -1.84 [-2.52, -1.15] | 0.00001 |  |
| fade_shuffled - bare | Pass@N | -3.96 [-4.88, -3.05] | 0.00001 | 0.00006 |
| fade_shuffled - bare | PassRatio@N | -2.48 [-3.01, -1.95] | 0.00001 |  |
| fade_shuffled - bare | maj@N | -2.37 [-3.01, -1.74] | 0.00001 |  |
| fade_ordered - complete | Pass@N | 1.32 [0.61, 2.00] | 0.00016 | 0.00032 |
| fade_ordered - complete | PassRatio@N | 0.69 [0.29, 1.10] | 0.00064 |  |
| fade_ordered - complete | maj@N | 0.75 [0.23, 1.30] | 0.00705 |  |
| fade_ordered - fade_shuffled | Pass@N | 0.64 [-0.09, 1.34] | 0.09146 | 0.09146 |
| fade_ordered - fade_shuffled | PassRatio@N | 0.43 [0.01, 0.86] | 0.04031 |  |
| fade_ordered - fade_shuffled | maj@N | 0.54 [-0.02, 1.08] | 0.05999 |  |
| complete_pm - bare_pm | Pass@N | -10.85 [-12.01, -9.67] | 0.00001 | 0.00006 |
| complete_pm - bare_pm | PassRatio@N | -1.37 [-1.69, -1.04] | 0.00001 |  |
| complete_pm - bare_pm | maj@N | -1.75 [-2.41, -1.08] | 0.00001 |  |
| fade_ordered - bare_pm | Pass@N | -13.31 [-14.45, -12.18] | 0.00001 |  |
| fade_ordered - bare_pm | PassRatio@N | -1.13 [-1.54, -0.71] | 0.00001 |  |
| fade_ordered - bare_pm | maj@N | -1.48 [-2.12, -0.83] | 0.00002 |  |
| fade_ordered - complete_pm | Pass@N | -2.46 [-3.39, -1.56] | 0.00001 |  |
| fade_ordered - complete_pm | PassRatio@N | 0.24 [-0.18, 0.68] | 0.28894 |  |
| fade_ordered - complete_pm | maj@N | 0.27 [-0.34, 0.90] | 0.43779 |  |
| bare - bare_pm | Pass@N | -9.99 [-11.23, -8.76] | 0.00001 |  |
| bare - bare_pm | PassRatio@N | 0.92 [0.43, 1.42] | 0.00029 |  |
| bare - bare_pm | maj@N | 0.36 [-0.40, 1.10] | 0.36196 |  |
| complete - complete_pm | Pass@N | -3.78 [-4.61, -2.96] | 0.00001 |  |
| complete - complete_pm | PassRatio@N | -0.45 [-0.79, -0.12] | 0.00752 |  |
| complete - complete_pm | maj@N | -0.48 [-0.98, 0.02] | 0.07008 |  |
| fade_shuffled - complete | Pass@N | 0.68 [0.11, 1.25] | 0.02221 |  |
| fade_shuffled - complete | PassRatio@N | 0.25 [-0.03, 0.55] | 0.08295 |  |
| fade_shuffled - complete | maj@N | 0.21 [-0.20, 0.64] | 0.35417 |  |
| bare - base | Pass@N | 1.39 [0.34, 2.42] | 0.01071 |  |
| bare - base | PassRatio@N | 3.05 [2.56, 3.56] | 0.00001 |  |
| bare - base | maj@N | 2.57 [1.85, 3.25] | 0.00001 |  |
| complete - base | Pass@N | -3.25 [-4.06, -2.43] | 0.00001 |  |
| complete - base | PassRatio@N | 0.31 [0.03, 0.61] | 0.03619 |  |
| complete - base | maj@N | -0.02 [-0.50, 0.45] | 1.00000 |  |
| fade_ordered - base | Pass@N | -1.93 [-2.76, -1.09] | 0.00001 |  |
| fade_ordered - base | PassRatio@N | 1.00 [0.63, 1.39] | 0.00001 |  |
| fade_ordered - base | maj@N | 0.73 [0.18, 1.28] | 0.01122 |  |
| fade_shuffled - base | Pass@N | -2.57 [-3.43, -1.70] | 0.00001 |  |
| fade_shuffled - base | PassRatio@N | 0.57 [0.25, 0.91] | 0.00031 |  |
| fade_shuffled - base | maj@N | 0.20 [-0.32, 0.72] | 0.51216 |  |
| bare_pm - base | Pass@N | 11.38 [10.18, 12.60] | 0.00001 |  |
| bare_pm - base | PassRatio@N | 2.13 [1.88, 2.38] | 0.00001 |  |
| bare_pm - base | maj@N | 2.21 [1.62, 2.82] | 0.00001 |  |
| complete_pm - base | Pass@N | 0.54 [-0.43, 1.50] | 0.29467 |  |
| complete_pm - base | PassRatio@N | 0.76 [0.47, 1.07] | 0.00001 |  |
| complete_pm - base | maj@N | 0.46 [-0.11, 1.02] | 0.12291 |  |
