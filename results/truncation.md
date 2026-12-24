# Silent truncation in Telugu speech-to-text

STT: whisper-large-v3 on Groq. Speech: computer-generated (edge-tts). Invented complaints.
Truncated = transcript under 85% of the spoken text's length.

| Clips | Truncated | Privacy request judged missing from transcript |
|---|---|---|
| normal (16) | 16 | 13 |
| fast+noise (7) | 1 | 1 |

The punctuation check in `transcript.py` flagged 17 of 17 truncated transcripts and 0 of 6 complete ones. It was designed after looking at these clips, so it needs new clips to be trusted.

Not established: the cause, whether human speech behaves the same, other STT services, and that the audio files hold the whole sentence (listen to them).

| Clip | Length kept | Flagged |
|---|---|---|
| 01_woman.wav | 65% | yes |
| 01_man.wav | 66% | yes |
| 01_woman_fast_noisy.wav | 97% | no |
| 02_woman.wav | 70% | yes |
| 02_man.wav | 71% | yes |
| 02_woman_fast_noisy.wav | 97% | no |
| 03_woman.wav | 63% | yes |
| 03_man.wav | 63% | yes |
| 03_woman_fast_noisy.wav | 96% | no |
| 04_woman.wav | 76% | yes |
| 04_man.wav | 75% | yes |
| 04_woman_fast_noisy.wav | 93% | no |
| 05_woman.wav | 66% | yes |
| 05_man.wav | 66% | yes |
| 05_woman_fast_noisy.wav | 65% | yes |
| 06_woman.wav | 64% | yes |
| 06_man.wav | 65% | yes |
| 06_woman_fast_noisy.wav | 95% | no |
| 07_woman.wav | 72% | yes |
| 07_man.wav | 72% | yes |
| 07_woman_fast_noisy.wav | 95% | no |
| 08_woman.wav | 63% | yes |
| 08_man.wav | 59% | yes |
