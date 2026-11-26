# Arm comparison (math, 2359 prompts, 746 families; p from 100,000 sign flips)

| Contrast | Metric | Difference (pp) [95% CI] | p | Holm p (primary only) |
|---|---|---|---|---|
| complete - bare | Pass@N | -2.84 [-3.94, -1.83] | 0.00001 | 0.00006 |
| complete - bare | PassRatio@N | -1.17 [-1.74, -0.65] | 0.00003 |  |
| complete - bare | maj@N | -1.31 [-2.06, -0.59] | 0.00055 |  |
| fade_ordered - bare | Pass@N | -1.31 [-2.40, -0.21] | 0.02152 | 0.06456 |
| fade_ordered - bare | PassRatio@N | -0.57 [-1.11, -0.06] | 0.03259 |  |
| fade_ordered - bare | maj@N | -0.59 [-1.34, 0.13] | 0.14313 |  |
| fade_shuffled - bare | Pass@N | -1.27 [-2.35, -0.17] | 0.02935 | 0.06456 |
| fade_shuffled - bare | PassRatio@N | -0.46 [-1.02, 0.11] | 0.12337 |  |
| fade_shuffled - bare | maj@N | -0.34 [-1.13, 0.46] | 0.46092 |  |
| fade_ordered - complete | Pass@N | 1.53 [0.68, 2.42] | 0.00066 | 0.00264 |
| fade_ordered - complete | PassRatio@N | 0.60 [0.19, 1.02] | 0.00528 |  |
| fade_ordered - complete | maj@N | 0.72 [0.17, 1.28] | 0.01812 |  |
| fade_ordered - fade_shuffled | Pass@N | -0.04 [-1.06, 0.93] | 1.00000 | 1.00000 |
| fade_ordered - fade_shuffled | PassRatio@N | -0.12 [-0.66, 0.39] | 0.67990 |  |
| fade_ordered - fade_shuffled | maj@N | -0.25 [-1.01, 0.46] | 0.57514 |  |
| complete_pm - bare_pm | Pass@N | -6.44 [-8.16, -4.67] | 0.00001 | 0.00006 |
| complete_pm - bare_pm | PassRatio@N | -0.48 [-0.98, 0.06] | 0.06930 |  |
| complete_pm - bare_pm | maj@N | -1.27 [-2.25, -0.30] | 0.01301 |  |
| fade_ordered - bare_pm | Pass@N | -10.77 [-12.50, -9.09] | 0.00001 |  |
| fade_ordered - bare_pm | PassRatio@N | -1.13 [-1.58, -0.67] | 0.00001 |  |
| fade_ordered - bare_pm | maj@N | -1.78 [-2.64, -0.92] | 0.00007 |  |
| fade_ordered - complete_pm | Pass@N | -4.32 [-5.72, -2.97] | 0.00001 |  |
| fade_ordered - complete_pm | PassRatio@N | -0.65 [-1.20, -0.14] | 0.01584 |  |
| fade_ordered - complete_pm | maj@N | -0.51 [-1.32, 0.29] | 0.25825 |  |
| bare - bare_pm | Pass@N | -9.45 [-11.10, -7.85] | 0.00001 |  |
| bare - bare_pm | PassRatio@N | -0.56 [-1.06, -0.04] | 0.03123 |  |
| bare - bare_pm | maj@N | -1.19 [-2.16, -0.21] | 0.02025 |  |
| complete - complete_pm | Pass@N | -5.85 [-7.20, -4.53] | 0.00001 |  |
| complete - complete_pm | PassRatio@N | -1.25 [-1.78, -0.77] | 0.00001 |  |
| complete - complete_pm | maj@N | -1.23 [-1.98, -0.55] | 0.00073 |  |
| fade_shuffled - complete | Pass@N | 1.57 [0.84, 2.35] | 0.00010 |  |
| fade_shuffled - complete | PassRatio@N | 0.72 [0.32, 1.14] | 0.00053 |  |
| fade_shuffled - complete | maj@N | 0.97 [0.38, 1.63] | 0.00341 |  |
| bare - base | Pass@N | -1.27 [-2.85, 0.25] | 0.12666 |  |
| bare - base | PassRatio@N | 0.64 [0.03, 1.26] | 0.04429 |  |
| bare - base | maj@N | -0.47 [-1.59, 0.58] | 0.43609 |  |
| complete - base | Pass@N | -4.11 [-5.49, -2.77] | 0.00001 |  |
| complete - base | PassRatio@N | -0.53 [-0.99, -0.08] | 0.02381 |  |
| complete - base | maj@N | -1.78 [-2.75, -0.89] | 0.00021 |  |
| fade_ordered - base | Pass@N | -2.59 [-4.01, -1.18] | 0.00035 |  |
| fade_ordered - base | PassRatio@N | 0.07 [-0.42, 0.57] | 0.80429 |  |
| fade_ordered - base | maj@N | -1.06 [-2.08, -0.13] | 0.03499 |  |
| fade_shuffled - base | Pass@N | -2.54 [-3.99, -1.11] | 0.00058 |  |
| fade_shuffled - base | PassRatio@N | 0.19 [-0.40, 0.82] | 0.56333 |  |
| fade_shuffled - base | maj@N | -0.81 [-1.89, 0.21] | 0.15447 |  |
| bare_pm - base | Pass@N | 8.18 [6.11, 10.32] | 0.00001 |  |
| bare_pm - base | PassRatio@N | 1.20 [0.70, 1.68] | 0.00002 |  |
| bare_pm - base | maj@N | 0.72 [-0.47, 1.83] | 0.24896 |  |
| complete_pm - base | Pass@N | 1.74 [0.00, 3.49] | 0.05785 |  |
| complete_pm - base | PassRatio@N | 0.72 [0.14, 1.37] | 0.02250 |  |
| complete_pm - base | maj@N | -0.55 [-1.65, 0.56] | 0.36584 |  |
