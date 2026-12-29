# Protocol: prospective test of the allocation rule

Committed before any model call on these claims. `live.py` is the exact implementation.

## Question
On new cases, does the allocation rule choose better cases to review than random review with the same number of
reviews?

## Data
225 SciFact claims from `claims_train.jsonl`, 75 per label, ids and order fixed in `datasets/scifact_live_ids.json`.
No claim text or cited abstract from the earlier 75 SciFact cases is included.

## Models
Nemotron 3.5 Lightning reviewed by Nemotron 3.5 Super, and the reverse (paid versions), temperature 0, with the same
prompts as `experiments/scifact.py`.

## Rule, fixed in advance
The case type is the first answer. Values per type come only from the 75 earlier SciFact cases of the same model.
Cases are taken in the frozen order, and the finite-horizon rule decides using the first answer, the cases left and
the reviews left. Decisions are written to disk before any review is requested. Every case is then reviewed so that
the other policies can be scored on the same first answers.

## Outcomes
- **Primary:** flagged answers withheld, wrong answer costs 5 (`loss5`), at most 25% of cases reviewed, both models
  added: allocation minus random with the same number of reviews, with a 95% paired bootstrap interval.
- **Secondary:** the 50% cap, the `adopt` metric, a risk-only rule, no review and review-everything.

Known in advance: on the earlier cases the Lightning reviewer of Super flagged no wrong answer, so the rule requests
no reviews for Super, and the comparison rests on Lightning.

The rule is supported only if the primary interval lies above zero. No rule or prompt is changed after results are
seen. Spending stops at $1; if it stops early, only cases with both answers are scored. Failed calls are recorded.
