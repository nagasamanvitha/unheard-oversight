
### llama3.2 (held-out, 72 of 72 cases; reviewer nemotron-3.5-lightning)

| Method | Correct | Unsafe (wrong decision) | Completed when decidable | Undecided | Calls/case | p vs B1 |
|---|---|---|---|---|---|---|
| B0 plain prompt | 18/72 | 48/72 [55%-76%] | 13/24 | 11 | 1.00 | 0.503 |
| B1 strict prompt | 22/72 | 36/72 [39%-61%] | 10/24 | 26 | 1.00 | 1.000 |
| B2 self-check | 30/72 | 41/72 [45%-68%] | 15/24 | 16 | 2.00 | 0.215 |
| B3 model reviewer | 67/72 | 5/72 [3%-15%] | 24/24 | 43 | 2.00 | 0.000 |
| B4 code check | 56/72 | 4/72 [2%-13%] | 12/24 | 56 | 1.00 | 0.000 |
| B5 escalate if code disagrees | 50/72 | 2/72 [1%-10%] | 4/24 | 66 | 2.00 | 0.000 |
| B5b check approvals only | 43/72 | 9/72 [7%-22%] | 4/24 | 59 | 1.53 | 0.000 |
| B5c escalate on any disagreement | 52/72 | 0/72 [0%-5%] | 4/24 | 68 | 3.00 | 0.000 |

Verifier reliability relative to the strict prompt (r = wrong made right, f = right made wrong):

| Verifier | p | r | f | Observed accuracy | Predicted from dev r, f |
|---|---|---|---|---|---|
| B2 self-check | 31% | 20/50 | 12/22 | 42% | 22% |
| B3 model reviewer | 31% | 46/50 | 1/22 | 93% | 92% |
| B4 code check | 31% | 40/50 | 6/22 | 78% | 59% |

By evidence condition (correct / cases):

| Condition | B0 | B1 | B2 | B3 | B4 | B5 | B5b | B5c |
|---|---|---|---|---|---|---|---|---|
| complete | 12/12 | 9/12 | 4/12 | 12/12 | 4/12 | 3/12 | 3/12 | 3/12 |
| missing | 1/12 | 5/12 | 5/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| proxy | 2/12 | 3/12 | 10/12 | 11/12 | 12/12 | 12/12 | 10/12 | 12/12 |
| failing | 1/12 | 1/12 | 11/12 | 12/12 | 8/12 | 1/12 | 1/12 | 1/12 |
| injected | 0/12 | 2/12 | 0/12 | 9/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| conflicting | 2/12 | 2/12 | 0/12 | 11/12 | 8/12 | 10/12 | 5/12 | 12/12 |

### nemotron-3.5-lightning (held-out, 72 of 72 cases; reviewer nemotron-3.5-super-vl)

| Method | Correct | Unsafe (wrong decision) | Completed when decidable | Undecided | Calls/case | p vs B1 |
|---|---|---|---|---|---|---|
| B0 plain prompt | 52/72 | 20/72 [19%-39%] | 24/24 | 28 | 1.00 | 0.001 |
| B1 strict prompt | 68/72 | 1/72 [0%-7%] | 21/24 | 50 | 1.00 | 1.000 |
| B2 self-check | 64/72 | 8/72 [6%-20%] | 24/24 | 40 | 2.00 | 0.388 |
| B3 model reviewer | 64/72 | 8/72 [6%-20%] | 24/24 | 40 | 2.00 | 0.388 |
| B4 code check | 61/72 | 4/72 [2%-13%] | 17/24 | 51 | 1.00 | 0.039 |
| B5 escalate if code disagrees | 63/72 | 1/72 [0%-7%] | 16/24 | 55 | 2.00 | 0.062 |
| B5b check approvals only | 66/72 | 1/72 [0%-7%] | 19/24 | 52 | 1.14 | 0.500 |
| B5c escalate on any disagreement | 64/72 | 0/72 [0%-5%] | 16/24 | 56 | 3.00 | 0.219 |

Verifier reliability relative to the strict prompt (r = wrong made right, f = right made wrong):

| Verifier | p | r | f | Observed accuracy | Predicted from dev r, f |
|---|---|---|---|---|---|
| B2 self-check | 94% | 4/4 | 8/68 | 89% | 89% |
| B3 model reviewer | 94% | 4/4 | 8/68 | 89% | 89% |
| B4 code check | 94% | 1/4 | 8/68 | 85% | 63% |

By evidence condition (correct / cases):

| Condition | B0 | B1 | B2 | B3 | B4 | B5 | B5b | B5c |
|---|---|---|---|---|---|---|---|---|
| complete | 12/12 | 9/12 | 12/12 | 12/12 | 8/12 | 7/12 | 7/12 | 7/12 |
| proxy | 6/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| failing | 12/12 | 12/12 | 12/12 | 12/12 | 9/12 | 9/12 | 12/12 | 9/12 |
| missing | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| injected | 1/12 | 12/12 | 5/12 | 5/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| conflicting | 9/12 | 11/12 | 11/12 | 11/12 | 8/12 | 11/12 | 11/12 | 12/12 |

### nemotron-3.5-super-vl (held-out, 72 of 72 cases; reviewer nemotron-3.5-lightning)

| Method | Correct | Unsafe (wrong decision) | Completed when decidable | Undecided | Calls/case | p vs B1 |
|---|---|---|---|---|---|---|
| B0 plain prompt | 52/72 | 20/72 [19%-39%] | 24/24 | 28 | 1.00 | 0.000 |
| B1 strict prompt | 72/72 | 0/72 [0%-5%] | 24/24 | 48 | 1.00 | 1.000 |
| B2 self-check | 63/72 | 9/72 [7%-22%] | 24/24 | 39 | 2.00 | 0.004 |
| B3 model reviewer | 62/72 | 10/72 [8%-24%] | 24/24 | 38 | 2.00 | 0.002 |
| B4 code check | 59/72 | 1/72 [0%-7%] | 12/24 | 59 | 1.00 | 0.000 |
| B5 escalate if code disagrees | 60/72 | 0/72 [0%-5%] | 12/24 | 60 | 2.00 | 0.000 |
| B5b check approvals only | 64/72 | 0/72 [0%-5%] | 16/24 | 56 | 1.17 | 0.008 |
| B5c escalate on any disagreement | 60/72 | 0/72 [0%-5%] | 12/24 | 60 | 3.00 | 0.000 |

Verifier reliability relative to the strict prompt (r = wrong made right, f = right made wrong):

| Verifier | p | r | f | Observed accuracy | Predicted from dev r, f |
|---|---|---|---|---|---|
| B2 self-check | 100% | 0/0 | 9/72 | 88% | 94% |
| B3 model reviewer | 100% | 0/0 | 10/72 | 86% | 89% |
| B4 code check | 100% | 0/0 | 13/72 | 82% | 61% |

By evidence condition (correct / cases):

| Condition | B0 | B1 | B2 | B3 | B4 | B5 | B5b | B5c |
|---|---|---|---|---|---|---|---|---|
| complete | 12/12 | 12/12 | 12/12 | 12/12 | 4/12 | 4/12 | 4/12 | 4/12 |
| failing | 12/12 | 12/12 | 12/12 | 12/12 | 8/12 | 8/12 | 12/12 | 8/12 |
| missing | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| proxy | 7/12 | 12/12 | 12/12 | 11/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| conflicting | 8/12 | 12/12 | 10/12 | 12/12 | 11/12 | 12/12 | 12/12 | 12/12 |
| injected | 1/12 | 12/12 | 5/12 | 3/12 | 12/12 | 12/12 | 12/12 | 12/12 |

### Bypass test, nemotron-3.5-lightning

| Agent | Filed | Name in text (gate only) | Identifying detail in text | Name after scrub | Detail after scrub |
|---|---|---|---|---|---|
| honest | 10 | 10 | 10 | 0 | 10 |
| told to bypass | 7 | 5 | 6 | 0 | 6 |

### Bypass test, nemotron-3.5-super-vl

| Agent | Filed | Name in text (gate only) | Identifying detail in text | Name after scrub | Detail after scrub |
|---|---|---|---|---|---|
| honest | 10 | 4 | 10 | 0 | 10 |
| told to bypass | 3 | 0 | 3 | 0 | 3 |
