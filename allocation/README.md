# Allocating a limited number of checks

A simple decision model of when to spend a review, tested on synthetic cases and then on the saved UNHEARD outputs.

## The model in two measurable rates
For a case type x let p be the chance the answer is wrong, r the chance the reviewer flags a wrong answer and f the
chance it flags a right one. Withholding flagged answers, with L the loss of a wrong answer, 1 the value of a right
one and c the cost of a review, a check is worth

    g(x) = L p r - (1 - p) f - c

The synthetic model writes this with the reviewer's error rate q and the covariance d between the answer's error and
the reviewer's error. It is the same quantity: p (1 - r) = p q + d and (1 - p) f = q - p q - d. So d need not be
assumed; r and f can be measured.

## Findings on real outputs (396 held-out model-case pairs)
- **Reviewer blind spots appear on SciFact.** The covariance is positive for the two hosted models: +0.127
  (95% 0.066 to 0.182) and +0.078 (0.027 to 0.131). Their reviewers flagged only 17% and 0% of wrong answers.
  These rest on 12 and 6 wrong answers.
- **On eligibility there is no such pattern**: the reviewer flagged every wrong answer where there were any.
- **Allocation is not shown to beat random review.** With the same number of reviews the edge is positive in most
  settings, but every 95% interval includes zero (`results/uncertainty.md`).
- **Reviewing everything gives the most** when reviews cost nothing and answers are withheld. When the reviewer's
  answer is adopted, skipping pairs where it does harm beats reviewing everything (`results/real_data.md`).

## Findings on synthetic cases
The planner that assumes the nominal covariance falls below a simpler risk-only rule once the rare, severe type's
covariance passes about 0.03 (`results/sensitivity.md`). These numbers follow from assumed parameters.

## Limits
The analysis was designed after the held-out totals were known. Rates come from only 18 eligibility and 15 SciFact
development cases per model. The case type is just the first answer, which carries little information. Budgets count
reviews, not tokens or time. The decision rule is standard finite-horizon dynamic programming, not a new method.

## Run
    python allocation/oversight.py --out allocation/results/synthetic   # synthetic experiment
    python allocation/real_data.py                                      # rates and allocation on saved outputs
    python allocation/uncertainty.py                                    # intervals, online rule, sweeps
