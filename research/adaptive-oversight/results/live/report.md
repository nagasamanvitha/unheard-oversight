# Prospective test on unused SciFact claims

Protocol: `../../live_protocol.md`.

## Calls

| Model under review | cases with both answers | input tokens | output tokens | median seconds | failed attempts |
|---|---|---|---|---|---|
| Lightning | 225 of 225 | 217193 | 387665 | 1.6 | 0 |
| Super | 225 of 225 | 217039 | 475102 | 1.9 | 0 |

Total recorded cost: $0.248.

## Reviewer on the new claims

| Model under review | first answer wrong | reviewer flags wrong | reviewer flags right |
|---|---|---|---|
| Lightning | 43 of 225 | 11 of 43 | 3 of 182 |
| Super | 36 of 225 | 4 of 36 | 23 of 189 |

## Policies (both models added together)

`loss5`: flagged answers are withheld, stopping a wrong one scores +5, blocking a right one -1. `adopt`: the reviewer's answer replaces the first; the score is extra correct answers. Higher is better. No review scores 0.

| Metric, cap | rule | reviews | score | random, same reviews | difference (95% bootstrap) | review all |
|---|---|---|---|---|---|---|
| loss5, 25% | allocation | 56 | +25 | +12.9 | +12.1 (-3.2 to +31.8) | +49 |
| loss5, 25% | risk_only | 112 | +25 | +12.2 | +12.8 (-3.4 to +33.6) | +49 |
| loss5, 50% | allocation | 108 | +39 | +25.0 | +14.0 (-1.4 to +30.7) | +49 |
| loss5, 50% | risk_only | 224 | +38 | +24.4 | +13.6 (-5.8 to +33.6) | +49 |
| adopt, 25% | allocation | 56 | +5 | +1.7 | +3.3 (+0.3 to +7.3) | -12 |
| adopt, 25% | risk_only | 112 | +5 | -3.0 | +8.0 (+4.2 to +12.7) | -12 |
| adopt, 50% | allocation | 102 | +8 | +3.2 | +4.8 (+1.5 to +8.5) | -12 |
| adopt, 50% | risk_only | 224 | +6 | -6.0 | +12.0 (+6.0 to +18.4) | -12 |
