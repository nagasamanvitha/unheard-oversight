# Sensitivity of the synthetic model

Exact expected gain per 20-action episode.

## Budget (nominal parameters)

| Reviews B | Uniform | Risk-only | Nominal DP | Robust DP |
|---|---|---|---|---|
| 1 | 0.75 | 1.07 | 1.66 | 1.06 |
| 2 | 1.49 | 2.14 | 3.31 | 2.13 |
| 4 | 2.99 | 4.43 | 6.35 | 4.31 |
| 6 | 4.48 | 7.20 | 8.85 | 6.76 |
| 10 | 7.47 | 12.46 | 12.75 | 12.26 |
| 15 | 11.21 | 14.91 | 15.09 | 15.01 |
| 20 | 14.95 | 14.95 | 15.78 | 15.78 |

## Covariance of the rare/severe type (B = 6)

| delta | Uniform | Risk-only | Nominal DP | Robust DP |
|---|---|---|---|---|
| 0.000 | 4.48 | 7.20 | 8.85 | 6.76 |
| 0.012 | 4.14 | 6.84 | 7.84 | 6.50 |
| 0.024 | 3.80 | 6.48 | 6.83 | 6.25 |
| 0.036 | 3.46 | 6.12 | 5.82 | 5.99 |
| 0.048 | 3.12 | 5.76 | 4.82 | 5.74 |
| 0.060 | 2.77 | 5.40 | 3.81 | 5.48 |
| 0.072 | 2.43 | 5.04 | 2.80 | 5.23 |

## Cost of a missed error, all losses multiplied (B = 6, nominal)

| Multiplier | Uniform | Risk-only | Nominal DP | Robust DP |
|---|---|---|---|---|
| 0.1 | -0.60 | -0.26 | 0.06 | 0.00 |
| 0.25 | 0.25 | 0.99 | 1.45 | 0.91 |
| 0.5 | 1.66 | 3.06 | 3.91 | 2.86 |
| 1 | 4.48 | 7.20 | 8.85 | 6.76 |
| 2 | 10.13 | 15.48 | 18.72 | 14.55 |
| 5 | 27.07 | 40.33 | 48.37 | 37.64 |
