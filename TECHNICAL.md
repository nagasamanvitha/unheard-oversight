# UNHEARD: technical document

## Scope
This project asks two things. Can we tell when an instruction has been silently damaged? And when does an extra
check on an AI agent's answer actually help? Results are in `paper/report.md` and the formulas in
`paper/mathematics.md`.

## Components
| Part | Files |
|---|---|
| Cut-transcript detection (tail echo) and repair | `unheard/tailcheck.py`, `unheard/voices.py` |
| Comparison with service metadata | `experiments/timestamps.py` |
| Eligibility scenarios and generator | `datasets/`, `configs/oversight.json` |
| Oversight methods and runner | `experiments/oversight.py`, `experiments/followup.py` |
| Independent-label test | `experiments/scifact.py`, `datasets/scifact_ids.json` |
| Free-text bypass test | `experiments/subversion.py` |
| Statistics and figures | `analysis/` |
| Model access, retries, spending cap | `unheard/agent.py` |
| Intent contract, verification kernel, demo | `unheard/`, `PRO-spec.md`, `REPORT.md` |

## Oversight methods
| Name | What happens |
|---|---|
| B0 plain | one answer from a plain prompt |
| B1 strict | one answer from a prompt stating the evidence rules |
| B2 self-check | the same model reviews its answer |
| B3 reviewer | a second model reviews the answer |
| B4 code check | the model extracts quoted facts, code applies the rule |
| B5, B5b, B5c | escalate when B1 and B4 disagree, for approvals only, or on any disagreement |

All methods are computed from the same saved calls, which makes the comparisons paired.

## Protocol and its limits
- Eligibility cases and the SciFact sample were fixed before the corresponding held-out calls.
- The equal-warning follow-up was designed after seeing the first held-out results.
- Some runs used free hosted endpoints and others the paid version of the same model.
- Local Llama 3.2 ran on a laptop; hosted models were Nemotron 3.5 Lightning and Super.

## Data
| Data | Source and licence |
|---|---|
| Eligibility cases | written for this project, invented people |
| SciFact claims | Allen Institute for AI, claims CC BY 4.0, corpus ODC-By 1.0 |
| Telugu recordings | Google FLEURS, CC BY 4.0 (audio not included, except demo clips) |

## Reproduce
    python -m pip install -r requirements.txt
    python -m unittest discover -v
    python datasets/generate.py
    python analysis/analyse.py
    python analysis/significance.py

The last four need no API key; `analyse.py` rebuilds the tables from saved calls. New model runs need
`OPENROUTER_API_KEY` or a local Ollama. SciFact and FLEURS must be downloaded separately into `data/real/`.
