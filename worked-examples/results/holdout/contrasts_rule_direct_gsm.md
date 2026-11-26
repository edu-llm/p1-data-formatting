# Arm comparison (gsm, 3247 prompts, 742 families; p from 100,000 sign flips)

| Contrast | Metric | Difference (pp) [95% CI] | p | Holm p (primary only) |
|---|---|---|---|---|
| complete - bare | Pass@N | -7.18 [-8.44, -5.92] | 0.00001 | 0.00006 |
| complete - bare | PassRatio@N | -4.14 [-4.96, -3.30] | 0.00001 |  |
| complete - bare | maj@N | -4.28 [-5.19, -3.34] | 0.00001 |  |
| fade_ordered - bare | Pass@N | -6.22 [-7.59, -4.90] | 0.00001 | 0.00006 |
| fade_ordered - bare | PassRatio@N | -3.45 [-4.35, -2.57] | 0.00001 |  |
| fade_ordered - bare | maj@N | -3.54 [-4.59, -2.54] | 0.00001 |  |
| fade_shuffled - bare | Pass@N | -6.87 [-8.14, -5.67] | 0.00001 | 0.00006 |
| fade_shuffled - bare | PassRatio@N | -4.14 [-4.88, -3.36] | 0.00001 |  |
| fade_shuffled - bare | maj@N | -4.22 [-5.12, -3.33] | 0.00001 |  |
| fade_ordered - complete | Pass@N | 0.95 [0.06, 1.84] | 0.04029 | 0.08058 |
| fade_ordered - complete | PassRatio@N | 0.70 [0.15, 1.29] | 0.01969 |  |
| fade_ordered - complete | maj@N | 0.74 [0.06, 1.42] | 0.04362 |  |
| fade_ordered - fade_shuffled | Pass@N | 0.65 [-0.25, 1.54] | 0.17541 | 0.17541 |
| fade_ordered - fade_shuffled | PassRatio@N | 0.70 [0.13, 1.28] | 0.01622 |  |
| fade_ordered - fade_shuffled | maj@N | 0.68 [0.03, 1.35] | 0.05689 |  |
| complete_pm - bare_pm | Pass@N | -15.00 [-16.51, -13.51] | 0.00001 | 0.00006 |
| complete_pm - bare_pm | PassRatio@N | -2.18 [-2.58, -1.74] | 0.00001 |  |
| complete_pm - bare_pm | maj@N | -2.65 [-3.50, -1.78] | 0.00001 |  |
| fade_ordered - bare_pm | Pass@N | -16.60 [-18.18, -15.03] | 0.00001 |  |
| fade_ordered - bare_pm | PassRatio@N | -1.49 [-2.09, -0.85] | 0.00001 |  |
| fade_ordered - bare_pm | maj@N | -2.13 [-2.99, -1.26] | 0.00001 |  |
| fade_ordered - complete_pm | Pass@N | -1.60 [-2.73, -0.53] | 0.00434 |  |
| fade_ordered - complete_pm | PassRatio@N | 0.69 [0.06, 1.33] | 0.03640 |  |
| fade_ordered - complete_pm | maj@N | 0.52 [-0.28, 1.35] | 0.24197 |  |
| bare - bare_pm | Pass@N | -10.38 [-12.15, -8.57] | 0.00001 |  |
| bare - bare_pm | PassRatio@N | 1.95 [1.20, 2.70] | 0.00001 |  |
| bare - bare_pm | maj@N | 1.42 [0.40, 2.45] | 0.00869 |  |
| complete - complete_pm | Pass@N | -2.56 [-3.54, -1.64] | 0.00001 |  |
| complete - complete_pm | PassRatio@N | -0.01 [-0.43, 0.41] | 0.97225 |  |
| complete - complete_pm | maj@N | -0.22 [-0.86, 0.37] | 0.56731 |  |
| fade_shuffled - complete | Pass@N | 0.31 [-0.37, 0.98] | 0.41964 |  |
| fade_shuffled - complete | PassRatio@N | 0.00 [-0.34, 0.35] | 1.00000 |  |
| fade_shuffled - complete | maj@N | 0.06 [-0.37, 0.50] | 0.89036 |  |
| bare - base | Pass@N | 6.56 [5.27, 7.82] | 0.00001 |  |
| bare - base | PassRatio@N | 5.08 [4.36, 5.81] | 0.00001 |  |
| bare - base | maj@N | 5.14 [4.24, 6.03] | 0.00001 |  |
| complete - base | Pass@N | -0.62 [-1.46, 0.25] | 0.19208 |  |
| complete - base | PassRatio@N | 0.94 [0.56, 1.34] | 0.00001 |  |
| complete - base | maj@N | 0.86 [0.37, 1.39] | 0.00128 |  |
| fade_ordered - base | Pass@N | 0.34 [-0.61, 1.29] | 0.52711 |  |
| fade_ordered - base | PassRatio@N | 1.64 [1.09, 2.26] | 0.00001 |  |
| fade_ordered - base | maj@N | 1.60 [0.98, 2.27] | 0.00001 |  |
| fade_shuffled - base | Pass@N | -0.31 [-1.20, 0.62] | 0.54956 |  |
| fade_shuffled - base | PassRatio@N | 0.94 [0.56, 1.35] | 0.00001 |  |
| fade_shuffled - base | maj@N | 0.92 [0.43, 1.45] | 0.00086 |  |
| bare_pm - base | Pass@N | 16.94 [15.42, 18.49] | 0.00001 |  |
| bare_pm - base | PassRatio@N | 3.13 [2.82, 3.45] | 0.00001 |  |
| bare_pm - base | maj@N | 3.73 [2.98, 4.51] | 0.00001 |  |
| complete_pm - base | Pass@N | 1.94 [0.89, 3.05] | 0.00057 |  |
| complete_pm - base | PassRatio@N | 0.95 [0.62, 1.33] | 0.00001 |  |
| complete_pm - base | maj@N | 1.08 [0.50, 1.71] | 0.00040 |  |
