# Check our claims yourself

Python 3.12. `pip install -r requirements.txt`, then `python -m unittest discover -s tests -t .`

## Without any key or download (saved replies)
| Claim | Command |
|---|---|
| Telugu check: 44 of 45 caught, 1 of 68 false alarms (single clips, held out) | `python -c "from unheard.web import evidence; print(evidence()['stats'])"` |
| Hindi and Tamil, settings unchanged | `python -c "from unheard.web import evidence; print(evidence()['languages'])"` |
| Demo page | `python -m unheard.web`, open http://127.0.0.1:8765 |

## Against the live models (needs your own OPENROUTER_API_KEY)
Download FLEURS dev audio and `dev.tsv` (https://huggingface.co/datasets/google/fleurs, CC BY 4.0) into
`data/real/fleurs` (Telugu), `data/real/fleurs_hi`, `data/real/fleurs_ta`, so that recordings are in `dev/`.

To repeat from scratch, move the matching file out of `results/` first; otherwise finished items are skipped.

    python -m unheard.voices --provider together
    python -m unheard.tailcheck
    python -m unheard.langs hi ta
    python -m unheard.guard --model openrouter:nvidia/nemotron-3-ultra-550b-a55b:free
    python -m unheard.judge --model ollama:llama3.2

`unheard.langs` stops once the key's total spend reaches $0.49. Hosted models change, so numbers can differ
from ours. Demo recordings of FLEURS clips need the download above.

## What we do not claim
One hosted Whisper, read sentences, small agent tests, invented grievances and people. See `REPORT.md`.
