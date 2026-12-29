# UNHEARD: when does an extra check on an AI agent help?

An AI system acting for you can drop or override what you asked and still look like it succeeded. This repository
tests two safeguards: catching instructions that speech-to-text silently cuts off, and checking a model's answers.

## Results
| Finding | Measurement |
|---|---|
| Re-transcribing the end of a recording finds cut Telugu transcripts that timestamps miss | 58/61 against 3/61; 1/66 false alarms; 54 unclear recordings excluded |
| A stronger reviewer helps a small model | eligibility 22/72 to 67/72 (survives correction for 18 comparisons); SciFact 31/60 to 43/60 (does not) |
| Added checks can hurt stronger models, depending on checker and task | eligibility self-check: 72/72 to 61/72; SciFact reviewer: 54/60 to 47/60 (does not survive correction) |
| Field permissions do not protect identity in free text | name written into the description in 10/10 and 4/10 runs |

The samples are small and most scenarios were written for this project. These are measurements of known ideas, not
new methods.

## Read
- [Report](paper/report.pdf)
- [Technical document](paper/technical.pdf)
- [Mathematics](paper/mathematics.pdf)
- [Significance and power](analysis/significance.md)
- [Adaptive oversight: math and tests on real outputs](research/adaptive-oversight/README.md)
- [Raw outputs](results/) and [analysis tables](analysis/summary.md)
- [Earlier work and demo notes](REPORT.md)

---

## The verification tool and demo

> **Known gap:** the permission check covers two yes/no fields, not the free-text description. An agent can put the worker's identity in that text. Earlier "nothing forbidden reached the record" results mean the two fields only. See `analysis/summary.md`, bypass test.

> Experiments and how to rerun them: REPORT.md. Dependencies: `pip install -r requirements.txt`. Audio under data/real is not included.

> The demo (`python -m unheard.web`) now shows only real recordings and saved service replies. The
> sandbox lab described below is kept in `backup/demo-with-sandbox/` and is not part of it.

Don't trust the claim. Check the outcome.

UNHEARD compares what an AI agent did with what the person asked for, using a confirmed intent
contract and the system of record. The agent's own report counts for nothing. Python standard
library only; all data is invented.

```
python -m unittest discover -s tests -t .
python -m unheard.truncation
python -m unheard.bench --model ollama:llama3.2
python -m unheard.web
```

For Groq models set `GROQ_API_KEY` in your terminal. Never put the key in a file here.

```python
from unheard import OutcomeVerifier
verifier = OutcomeVerifier(intent=confirmed_contract, evidence=read_system_of_record)
result = verifier.run(agent, request)      # agent: any function str -> str
print(result.verdict, result.blockers)
```

| Part | File |
|---|---|
| Intent compiler (model proposes, quotes are checked, person confirms) | `unheard/compiler.py` |
| Verification kernel and certificates | `unheard/kernel.py`, `PRO-spec.md` |
| Intent conservation across handoffs | `unheard/conservation.py` |
| Reachability and blocker certificates | `unheard/reachability.py` |
| Silent-truncation check | `unheard/transcript.py` |
| Fault-injecting sandbox and benchmark | `unheard/world.py`, `unheard/bench.py` |
| Break Any Agent page | `unheard/web.py` |

Findings, related work and limits: [REPORT.md](REPORT.md).

## Research extension: when does oversight help?

    python -m pip install -r requirements.txt
    python -m unittest discover -v
    python datasets/generate.py              # rebuilds the frozen scenarios exactly
    python experiments/oversight.py --model ollama:llama3.2 --reviewer ollama:llama3.2 --split dev
    python analysis/analyse.py               # tables and plots from the saved calls, no key needed

Hosted models need `OPENROUTER_API_KEY`. Runs resume where they stopped. Layout: `datasets/` frozen cases,
`configs/` frozen settings, `experiments/` runners, `analysis/` statistics, `results/oversight/` raw outputs,
`paper/` the report. Tested with Python 3.12 on Windows.

### Further experiments
    python experiments/followup.py --model <model>     # checkers with the same warnings as the strict prompt
    python experiments/scifact.py --model <model> --reviewer <model> --split heldout
    python experiments/timestamps.py                   # tail echo against service timestamps
`UNHEARD_PAID=<dollars>` uses the billed version of hosted models and stops at that spend.

