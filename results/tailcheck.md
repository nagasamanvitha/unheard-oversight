# Catching and repairing cut transcripts

Whisper large v3 on the Together host, FLEURS Telugu. Settings chosen on 170 items, scored on the other 181 (no sentence in both).

| Check (needs no reference text) | Cut transcripts caught | Good ones wrongly flagged | Unclear ones flagged |
|---|---|---|---|
| ends without punctuation (old check) | 60 of 60 | 50 of 68 | 49 of 53 |
| ends in a broken character | 28 of 60 | 2 of 68 | 19 of 53 |
| under 9.5 characters per second | 45 of 60 | 8 of 68 | 15 of 53 |
| tail echo error over 0.55 | 58 of 60 | 1 of 68 | 29 of 53 |
| tail echo OR broken character | 59 of 60 | 3 of 68 | 33 of 53 |

## Repair: transcribe short pieces split at pauses (same held-out half)

| | Lost the end | Median character error |
|---|---|---|
| Whole recording | 60 of 181 | 29% |
| Short pieces | 1 of 181 | 24% |

Cut = under 85% of the reference length and the ending absent. Good = at least 95% and the ending present. The rest are unclear. The tail check costs one extra short request.
