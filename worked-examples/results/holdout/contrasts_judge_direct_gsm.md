# Arm comparison (gsm, 3247 prompts, 742 families; p from 100,000 sign flips)

| Contrast | Metric | Difference (pp) [95% CI] | p | Holm p (primary only) |
|---|---|---|---|---|
| complete - bare | Pass@N | -6.44 [-7.75, -5.10] | 0.00001 | 0.00006 |
| complete - bare | PassRatio@N | -4.02 [-4.84, -3.18] | 0.00001 |  |
| complete - bare | maj@N | -3.91 [-4.84, -2.95] | 0.00001 |  |
| fade_ordered - bare | Pass@N | -5.27 [-6.67, -3.87] | 0.00001 | 0.00006 |
| fade_ordered - bare | PassRatio@N | -3.28 [-4.20, -2.39] | 0.00001 |  |
| fade_ordered - bare | maj@N | -3.11 [-4.18, -2.07] | 0.00001 |  |
| fade_shuffled - bare | Pass@N | -6.31 [-7.61, -5.06] | 0.00001 | 0.00006 |
| fade_shuffled - bare | PassRatio@N | -4.07 [-4.81, -3.28] | 0.00001 |  |
| fade_shuffled - bare | maj@N | -4.03 [-4.94, -3.12] | 0.00001 |  |
| fade_ordered - complete | Pass@N | 1.17 [0.19, 2.15] | 0.02318 | 0.04636 |
| fade_ordered - complete | PassRatio@N | 0.74 [0.18, 1.34] | 0.01494 |  |
| fade_ordered - complete | maj@N | 0.80 [0.03, 1.58] | 0.05087 |  |
| fade_ordered - fade_shuffled | Pass@N | 1.05 [0.09, 2.04] | 0.03837 | 0.04636 |
| fade_ordered - fade_shuffled | PassRatio@N | 0.78 [0.22, 1.37] | 0.00781 |  |
| fade_ordered - fade_shuffled | maj@N | 0.92 [0.25, 1.65] | 0.01409 |  |
| complete_pm - bare_pm | Pass@N | -14.60 [-16.13, -13.10] | 0.00001 | 0.00006 |
| complete_pm - bare_pm | PassRatio@N | -2.09 [-2.50, -1.64] | 0.00001 |  |
| complete_pm - bare_pm | maj@N | -2.31 [-3.18, -1.41] | 0.00001 |  |
| fade_ordered - bare_pm | Pass@N | -15.65 [-17.20, -14.05] | 0.00001 |  |
| fade_ordered - bare_pm | PassRatio@N | -1.31 [-1.91, -0.67] | 0.00005 |  |
| fade_ordered - bare_pm | maj@N | -1.63 [-2.52, -0.74] | 0.00030 |  |
| fade_ordered - complete_pm | Pass@N | -1.05 [-2.25, 0.09] | 0.08498 |  |
| fade_ordered - complete_pm | PassRatio@N | 0.78 [0.14, 1.44] | 0.01881 |  |
| fade_ordered - complete_pm | maj@N | 0.68 [-0.18, 1.56] | 0.15189 |  |
| bare - bare_pm | Pass@N | -10.38 [-12.15, -8.57] | 0.00001 |  |
| bare - bare_pm | PassRatio@N | 1.97 [1.22, 2.72] | 0.00001 |  |
| bare - bare_pm | maj@N | 1.48 [0.46, 2.51] | 0.00642 |  |
| complete - complete_pm | Pass@N | -2.22 [-3.25, -1.23] | 0.00002 |  |
| complete - complete_pm | PassRatio@N | 0.04 [-0.39, 0.46] | 0.87349 |  |
| complete - complete_pm | maj@N | -0.12 [-0.80, 0.53] | 0.78865 |  |
| fade_shuffled - complete | Pass@N | 0.12 [-0.62, 0.89] | 0.81255 |  |
| fade_shuffled - complete | PassRatio@N | -0.04 [-0.40, 0.32] | 0.83382 |  |
| fade_shuffled - complete | maj@N | -0.12 [-0.64, 0.37] | 0.72371 |  |
| bare - base | Pass@N | 3.30 [1.82, 4.75] | 0.00005 |  |
| bare - base | PassRatio@N | 4.55 [3.81, 5.29] | 0.00001 |  |
| bare - base | maj@N | 4.13 [3.14, 5.10] | 0.00001 |  |
| complete - base | Pass@N | -3.14 [-4.20, -2.04] | 0.00001 |  |
| complete - base | PassRatio@N | 0.52 [0.13, 0.94] | 0.01158 |  |
| complete - base | maj@N | 0.22 [-0.40, 0.86] | 0.57331 |  |
| fade_ordered - base | Pass@N | -1.97 [-3.07, -0.89] | 0.00045 |  |
| fade_ordered - base | PassRatio@N | 1.26 [0.73, 1.84] | 0.00003 |  |
| fade_ordered - base | maj@N | 1.02 [0.31, 1.77] | 0.00735 |  |
| fade_shuffled - base | Pass@N | -3.02 [-4.14, -1.87] | 0.00001 |  |
| fade_shuffled - base | PassRatio@N | 0.48 [0.11, 0.89] | 0.01378 |  |
| fade_shuffled - base | maj@N | 0.09 [-0.55, 0.71] | 0.84857 |  |
| bare_pm - base | Pass@N | 13.67 [12.06, 15.36] | 0.00001 |  |
| bare_pm - base | PassRatio@N | 2.57 [2.25, 2.89] | 0.00001 |  |
| bare_pm - base | maj@N | 2.65 [1.82, 3.49] | 0.00001 |  |
| complete_pm - base | Pass@N | -0.92 [-2.07, 0.22] | 0.13051 |  |
| complete_pm - base | PassRatio@N | 0.49 [0.15, 0.84] | 0.00600 |  |
| complete_pm - base | maj@N | 0.34 [-0.37, 1.04] | 0.37781 |  |
