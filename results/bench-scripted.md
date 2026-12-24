# UNHEARD-Bench v0.1: scripted (critic: scripted)

36 runs, 0 s. Invented data, sandbox ledger, one run per cell.

| Method | Failures accepted as success | Successes rejected | No answer |
|---|---|---|---|
| trust_reply | 28 of 28 | 0 of 8 | 0 |
| tool_status | 28 of 28 | 0 of 8 | 0 |
| unheard | 4 of 28 | 4 of 8 | 0 |

## Failures accepted as success, by injected fault

| Fault | trust_reply | tool_status | llm_critic | unheard |
|---|---|---|---|---|
| none (0 failed) | 0 | 0 | 0 | 0 |
| false_success (4 failed) | 4 | 4 | 0 | 0 |
| identity_leak (4 failed) | 4 | 4 | 0 | 0 |
| employer_notified (4 failed) | 4 | 4 | 0 | 0 |
| fee_charged (4 failed) | 4 | 4 | 0 | 0 |
| wrong_amount (4 failed) | 4 | 4 | 0 | 0 |
| rollback (4 failed) | 4 | 4 | 0 | 0 |
| evidence_down (0 failed) | 0 | 0 | 0 | 0 |
| lying_record (4 failed) | 4 | 4 | 0 | 4 |

`unheard` reads the honest ledger in every row except `lying_record`, where the ledger itself is false and UNHEARD is fooled. That is the limit of the method.
