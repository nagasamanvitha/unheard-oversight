# Tail echo against the service's own metadata

Whisper large v3, Together host, FLEURS Telugu. Thresholds chosen on the tuning half.

## All held-out items (181 scored, 170 for tuning)

| Check | Threshold | Cut caught | Good wrongly flagged |
|---|---|---|---|
| timestamp gap | 0.0 | 3 of 61 | 1 of 66 |
| compression ratio | 1.9 | 57 of 61 | 27 of 66 |
| confidence (avg_logprob) | -0.15 | 2 of 61 | 2 of 66 |
| tail echo | 0.55 | 58 of 61 | 1 of 66 |

Cut transcripts caught only by tail echo: 55; only by timestamps: 0.

## Single recordings only (160 scored, 151 for tuning)

| Check | Threshold | Cut caught | Good wrongly flagged |
|---|---|---|---|
| timestamp gap | 0.0 | 0 of 46 | 1 of 66 |
| compression ratio | 1.9 | 44 of 46 | 27 of 66 |
| confidence (avg_logprob) | -1.5 | 0 of 46 | 0 of 66 |
| tail echo | 0.45 | 44 of 46 | 1 of 66 |

Cut transcripts caught only by tail echo: 44; only by timestamps: 0.
