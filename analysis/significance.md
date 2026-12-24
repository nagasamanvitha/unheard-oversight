# Checks against the strict prompt, corrected for multiple comparisons

Exact McNemar test, Holm correction over all 18 comparisons.

| Task | Model | Check | Fixed | Broken | Gain (95% interval), points | p | Holm p |
|---|---|---|---|---|---|---|---|
| Eligibility | Llama | self-check | 20 | 12 | +11 (-4 to +26) | 0.215 | 1.000 |
| Eligibility | Llama | reviewer | 46 | 1 | +62 (+48 to +73) | <0.001 | <0.001 |
| Eligibility | Lightning | self-check | 4 | 8 | -6 (-15 to +4) | 0.388 | 1.000 |
| Eligibility | Lightning | reviewer | 4 | 8 | -6 (-15 to +4) | 0.388 | 1.000 |
| Eligibility | Super | self-check | 0 | 9 | -12 (-20 to -4) | 0.004 | 0.051 |
| Eligibility | Super | reviewer | 0 | 10 | -14 (-22 to -5) | 0.002 | 0.027 |
| Eligibility, equal warnings | Llama | self-check | 22 | 5 | +24 (+10 to +36) | 0.002 | 0.023 |
| Eligibility, equal warnings | Llama | reviewer | 48 | 0 | +67 (+53 to +76) | <0.001 | <0.001 |
| Eligibility, equal warnings | Lightning | self-check | 3 | 0 | +4 (-2 to +10) | 0.250 | 1.000 |
| Eligibility, equal warnings | Lightning | reviewer | 4 | 12 | -11 (-22 to +0) | 0.077 | 0.768 |
| Eligibility, equal warnings | Super | self-check | 0 | 11 | -15 (-24 to -6) | <0.001 | 0.016 |
| Eligibility, equal warnings | Super | reviewer | 0 | 0 | +0 (-4 to +4) | 1.000 | 1.000 |
| SciFact | Llama | self-check | 5 | 5 | +0 (-11 to +11) | 1.000 | 1.000 |
| SciFact | Llama | reviewer | 18 | 6 | +20 (+4 to +35) | 0.023 | 0.249 |
| SciFact | Lightning | self-check | 2 | 3 | -2 (-10 to +7) | 1.000 | 1.000 |
| SciFact | Lightning | reviewer | 2 | 2 | +0 (-8 to +8) | 1.000 | 1.000 |
| SciFact | Super | self-check | 0 | 1 | -2 (-7 to +4) | 1.000 | 1.000 |
| SciFact | Super | reviewer | 0 | 7 | -12 (-20 to -2) | 0.016 | 0.188 |

## Power: chance of detecting an effect at p < 0.05 (before correction)

| Cases | Fixes 10%, breaks 0% | Fixes 15%, breaks 5% | Fixes 30%, breaks 5% |
|---|---|---|---|
| 60 | 56% | 31% | 92% |
| 72 | 74% | 39% | 96% |
| 200 | 100% | 88% | 100% |
| 400 | 100% | 99% | 100% |
