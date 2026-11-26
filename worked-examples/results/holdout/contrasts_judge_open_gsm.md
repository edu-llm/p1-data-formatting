# Arm comparison (gsm, 3247 prompts, 742 families; p from 100,000 sign flips)

| Contrast | Metric | Difference (pp) [95% CI] | p | Holm p (primary only) |
|---|---|---|---|---|
| complete - bare | Pass@N | 10.53 [8.66, 12.39] | 0.00001 | 0.00006 |
| complete - bare | PassRatio@N | -1.52 [-2.32, -0.73] | 0.00026 |  |
| complete - bare | maj@N | -0.12 [-1.26, 1.05] | 0.87331 |  |
| fade_ordered - bare | Pass@N | 9.24 [7.44, 11.07] | 0.00001 | 0.00006 |
| fade_ordered - bare | PassRatio@N | -2.43 [-3.18, -1.72] | 0.00001 |  |
| fade_ordered - bare | maj@N | -1.57 [-2.63, -0.53] | 0.00386 |  |
| fade_shuffled - bare | Pass@N | 10.38 [8.52, 12.18] | 0.00001 | 0.00006 |
| fade_shuffled - bare | PassRatio@N | -1.74 [-2.52, -0.95] | 0.00003 |  |
| fade_shuffled - bare | maj@N | -0.68 [-1.82, 0.44] | 0.26218 |  |
| fade_ordered - complete | Pass@N | -1.29 [-2.93, 0.37] | 0.13729 | 0.33744 |
| fade_ordered - complete | PassRatio@N | -0.92 [-1.32, -0.53] | 0.00001 |  |
| fade_ordered - complete | maj@N | -1.45 [-2.45, -0.46] | 0.00563 |  |
| fade_ordered - fade_shuffled | Pass@N | -1.14 [-2.79, 0.52] | 0.19071 | 0.33744 |
| fade_ordered - fade_shuffled | PassRatio@N | -0.69 [-1.06, -0.33] | 0.00043 |  |
| fade_ordered - fade_shuffled | maj@N | -0.89 [-1.91, 0.12] | 0.09566 |  |
| complete_pm - bare_pm | Pass@N | 1.60 [-0.37, 3.49] | 0.11248 | 0.33744 |
| complete_pm - bare_pm | PassRatio@N | 0.54 [0.12, 0.97] | 0.01588 |  |
| complete_pm - bare_pm | maj@N | 1.66 [0.59, 2.74] | 0.00417 |  |
| fade_ordered - bare_pm | Pass@N | -0.95 [-2.79, 0.96] | 0.32878 |  |
| fade_ordered - bare_pm | PassRatio@N | -0.23 [-0.60, 0.14] | 0.22615 |  |
| fade_ordered - bare_pm | maj@N | 0.12 [-0.86, 1.07] | 0.84911 |  |
| fade_ordered - complete_pm | Pass@N | -2.56 [-4.19, -0.83] | 0.00361 |  |
| fade_ordered - complete_pm | PassRatio@N | -0.77 [-1.14, -0.40] | 0.00003 |  |
| fade_ordered - complete_pm | maj@N | -1.54 [-2.55, -0.43] | 0.00438 |  |
| bare - bare_pm | Pass@N | -10.19 [-11.93, -8.41] | 0.00001 |  |
| bare - bare_pm | PassRatio@N | 2.20 [1.46, 2.95] | 0.00001 |  |
| bare - bare_pm | maj@N | 1.69 [0.65, 2.72] | 0.00146 |  |
| complete - complete_pm | Pass@N | -1.26 [-2.95, 0.53] | 0.16876 |  |
| complete - complete_pm | PassRatio@N | 0.15 [-0.26, 0.57] | 0.50386 |  |
| complete - complete_pm | maj@N | -0.09 [-1.12, 0.96] | 0.90822 |  |
| fade_shuffled - complete | Pass@N | -0.15 [-1.82, 1.47] | 0.88366 |  |
| fade_shuffled - complete | PassRatio@N | -0.23 [-0.58, 0.12] | 0.21236 |  |
| fade_shuffled - complete | maj@N | -0.55 [-1.49, 0.40] | 0.28554 |  |
| bare - base | Pass@N | 4.59 [3.17, 5.97] | 0.00001 |  |
| bare - base | PassRatio@N | 4.99 [4.23, 5.72] | 0.00001 |  |
| bare - base | maj@N | 4.03 [3.11, 4.97] | 0.00001 |  |
| complete - base | Pass@N | 15.12 [13.32, 16.84] | 0.00001 |  |
| complete - base | PassRatio@N | 3.47 [3.02, 3.93] | 0.00001 |  |
| complete - base | maj@N | 3.91 [2.97, 4.95] | 0.00001 |  |
| fade_ordered - base | Pass@N | 13.83 [12.20, 15.46] | 0.00001 |  |
| fade_ordered - base | PassRatio@N | 2.56 [2.23, 2.88] | 0.00001 |  |
| fade_ordered - base | maj@N | 2.46 [1.60, 3.38] | 0.00001 |  |
| fade_shuffled - base | Pass@N | 14.97 [13.27, 16.71] | 0.00001 |  |
| fade_shuffled - base | PassRatio@N | 3.25 [2.81, 3.70] | 0.00001 |  |
| fade_shuffled - base | maj@N | 3.36 [2.35, 4.39] | 0.00001 |  |
| bare_pm - base | Pass@N | 14.78 [13.18, 16.42] | 0.00001 |  |
| bare_pm - base | PassRatio@N | 2.79 [2.49, 3.10] | 0.00001 |  |
| bare_pm - base | maj@N | 2.34 [1.54, 3.18] | 0.00001 |  |
| complete_pm - base | Pass@N | 16.38 [14.53, 18.29] | 0.00001 |  |
| complete_pm - base | PassRatio@N | 3.33 [2.93, 3.74] | 0.00001 |  |
| complete_pm - base | maj@N | 4.00 [3.03, 5.04] | 0.00001 |  |
