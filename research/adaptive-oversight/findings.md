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
- **Reviewing everything scores highest on the withheld-answer metrics** (`loss1`, `loss5`, `loss20`) when reviews
  cost nothing. When the reviewer's answer is adopted, skipping pairs where it does harm gives more correct answers
  than reviewing everything (`results/real_data.md`).

## Prospective test on 225 unused claims
Protocol committed before any call (`live_protocol.md`); 900 paid calls, $0.248 (`results/live/report.md`).

- **Primary outcome: not supported.** At a 25% cap with a wrong answer costing 5, allocation scored +25 against
  +12.9 for random review with the same number of reviews: +12.1 (95% interval -3.2 to +31.8).
- **Secondary:** when the reviewer's answer is adopted, allocation beat random at both caps (+3.3 and +4.8 correct
  answers, intervals above zero). These are secondary outcomes, not corrected for multiple comparisons, and a
  risk-only rule did better.
- **Reviewer blind spots recurred:** the reviewers flagged 11 of 43 and 4 of 36 wrong answers.
- **Review everything** scored highest on the primary metric (+49).
- **Empty replies:** 23 of 900 calls hit the 4,000-token limit with no answer and were read as NOT_ENOUGH, as the
  parser does elsewhere. Dropping those cases (a check added after seeing results) leaves the primary interval
  including zero (+14.4, -1.8 to +32.9).

## Findings on synthetic cases
The planner that assumes the nominal covariance falls below a simpler risk-only rule once the rare, severe type's
covariance passes about 0.03 (`results/sensitivity.md`). These numbers follow from assumed parameters.

## Limits
The first real-output analysis was designed after the held-out totals were known. Rates come from only 18 eligibility and 15 SciFact
development cases per model. The case type is just the first answer, which carries little information. Budgets count
reviews, not tokens or time. The decision rule is standard finite-horizon dynamic programming, not a new method.

## Run
    python research/adaptive-oversight/simulation.py              # synthetic experiment
    python research/adaptive-oversight/empirical_analysis.py      # rates and allocation on saved outputs
    python research/adaptive-oversight/uncertainty.py             # intervals, online rule, sweeps
    python research/adaptive-oversight/live.py report            # prospective test (needs the SciFact data)
