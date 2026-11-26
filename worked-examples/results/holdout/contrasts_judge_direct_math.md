# Arm comparison (math, 2359 prompts, 746 families; p from 100,000 sign flips)

| Contrast | Metric | Difference (pp) [95% CI] | p | Holm p (primary only) |
|---|---|---|---|---|
| complete - bare | Pass@N | -2.16 [-3.26, -1.12] | 0.00015 | 0.00075 |
| complete - bare | PassRatio@N | -0.96 [-1.55, -0.40] | 0.00121 |  |
| complete - bare | maj@N | -0.76 [-1.54, 0.00] | 0.06592 |  |
| fade_ordered - bare | Pass@N | -0.64 [-1.77, 0.54] | 0.30687 | 0.82031 |
| fade_ordered - bare | PassRatio@N | -0.34 [-0.91, 0.19] | 0.21196 |  |
| fade_ordered - bare | maj@N | -0.08 [-0.84, 0.64] | 0.91278 |  |
| fade_shuffled - bare | Pass@N | -0.72 [-1.87, 0.47] | 0.27344 | 0.82031 |
| fade_shuffled - bare | PassRatio@N | -0.30 [-0.89, 0.30] | 0.34204 |  |
| fade_shuffled - bare | maj@N | -0.08 [-0.93, 0.73] | 0.92164 |  |
| fade_ordered - complete | Pass@N | 1.53 [0.59, 2.49] | 0.00166 | 0.00664 |
| fade_ordered - complete | PassRatio@N | 0.62 [0.13, 1.11] | 0.01376 |  |
| fade_ordered - complete | maj@N | 0.68 [0.00, 1.39] | 0.07688 |  |
| fade_ordered - fade_shuffled | Pass@N | 0.08 [-1.06, 1.19] | 0.93940 | 0.93940 |
| fade_ordered - fade_shuffled | PassRatio@N | -0.04 [-0.63, 0.53] | 0.90093 |  |
| fade_ordered - fade_shuffled | maj@N | 0.00 [-0.85, 0.80] | 1.00000 |  |
| complete_pm - bare_pm | Pass@N | -5.68 [-7.44, -3.89] | 0.00001 | 0.00006 |
| complete_pm - bare_pm | PassRatio@N | -0.39 [-0.88, 0.15] | 0.14476 |  |
| complete_pm - bare_pm | maj@N | -0.97 [-1.96, 0.04] | 0.06535 |  |
| fade_ordered - bare_pm | Pass@N | -10.09 [-11.80, -8.41] | 0.00001 |  |
| fade_ordered - bare_pm | PassRatio@N | -0.88 [-1.36, -0.40] | 0.00026 |  |
| fade_ordered - bare_pm | maj@N | -1.27 [-2.19, -0.34] | 0.00868 |  |
| fade_ordered - complete_pm | Pass@N | -4.41 [-5.84, -2.99] | 0.00001 |  |
| fade_ordered - complete_pm | PassRatio@N | -0.49 [-1.05, 0.05] | 0.08169 |  |
| fade_ordered - complete_pm | maj@N | -0.30 [-1.18, 0.56] | 0.56474 |  |
| bare - bare_pm | Pass@N | -9.45 [-11.12, -7.85] | 0.00001 |  |
| bare - bare_pm | PassRatio@N | -0.54 [-1.04, -0.02] | 0.03952 |  |
| bare - bare_pm | maj@N | -1.19 [-2.16, -0.21] | 0.02025 |  |
| complete - complete_pm | Pass@N | -5.93 [-7.30, -4.61] | 0.00001 |  |
| complete - complete_pm | PassRatio@N | -1.11 [-1.64, -0.61] | 0.00001 |  |
| complete - complete_pm | maj@N | -0.97 [-1.73, -0.25] | 0.01590 |  |
| fade_shuffled - complete | Pass@N | 1.44 [0.62, 2.27] | 0.00119 |  |
| fade_shuffled - complete | PassRatio@N | 0.66 [0.22, 1.14] | 0.00415 |  |
| fade_shuffled - complete | maj@N | 0.68 [0.04, 1.37] | 0.06686 |  |
| bare - base | Pass@N | -1.23 [-2.64, 0.21] | 0.10326 |  |
| bare - base | PassRatio@N | 0.99 [0.45, 1.52] | 0.00017 |  |
| bare - base | maj@N | 0.42 [-0.47, 1.32] | 0.41648 |  |
| complete - base | Pass@N | -3.39 [-4.59, -2.23] | 0.00001 |  |
| complete - base | PassRatio@N | 0.02 [-0.36, 0.44] | 0.93890 |  |
| complete - base | maj@N | -0.34 [-1.06, 0.38] | 0.41832 |  |
| fade_ordered - base | Pass@N | -1.87 [-3.13, -0.55] | 0.00674 |  |
| fade_ordered - base | PassRatio@N | 0.64 [0.20, 1.12] | 0.00648 |  |
| fade_ordered - base | maj@N | 0.34 [-0.51, 1.16] | 0.49126 |  |
| fade_shuffled - base | Pass@N | -1.95 [-3.32, -0.56] | 0.00590 |  |
| fade_shuffled - base | PassRatio@N | 0.68 [0.17, 1.29] | 0.01457 |  |
| fade_shuffled - base | maj@N | 0.34 [-0.55, 1.27] | 0.52478 |  |
| bare_pm - base | Pass@N | 8.22 [6.47, 10.01] | 0.00001 |  |
| bare_pm - base | PassRatio@N | 1.53 [1.16, 1.89] | 0.00001 |  |
| bare_pm - base | maj@N | 1.61 [0.67, 2.54] | 0.00103 |  |
| complete_pm - base | Pass@N | 2.54 [0.91, 4.21] | 0.00277 |  |
| complete_pm - base | PassRatio@N | 1.13 [0.65, 1.69] | 0.00002 |  |
| complete_pm - base | maj@N | 0.64 [-0.30, 1.60] | 0.22625 |  |
