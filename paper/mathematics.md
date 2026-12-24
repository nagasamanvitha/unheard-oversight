# UNHEARD: mathematics of added checks

Standard probability and decision theory, applied to the measurements in `report.md`. Nothing here is a new theorem.

## 1. Accuracy after a check
Let C mean the first answer is correct and C' the answer after checking is correct. Define p = P(C),
f = P(not C' | C) (a correct answer broken) and r = P(C' | not C) (a wrong answer fixed). By total probability

    P(C') = P(C' | C) P(C) + P(C' | not C) P(not C) = (1 - f) p + r (1 - p)

No independence assumption is used; r and f are conditionals on this population of cases.

## 2. Break-even
    P(C') - p = (1 - p) r - p f

A check helps only if r / f > p / (1 - p), the odds that the model was already right. At p = 0.9 a check must fix
wrong answers more than nine times as often, as a rate, as it breaks right ones.

## 3. Measured rates (second-model reviewer against the strict prompt)

| Task, answering model | p | Fixed r | Broke f | Net cases |
|---|---|---|---|---|
| Eligibility, Llama | 22/72 | 46/50 | 1/22 | +45 |
| Eligibility, Lightning | 68/72 | 4/4 | 8/68 | -4 |
| Eligibility, Super | 72/72 | undefined | 10/72 | -10 |
| SciFact, Llama | 31/60 | 18/29 | 6/31 | +12 |
| SciFact, Lightning | 48/60 | 2/12 | 2/48 | 0 |
| SciFact, Super | 54/60 | 0/6 | 7/54 | -7 |

Eligibility rows are the original reviewer prompt; `report.md` section 4.2 gives the equal-warning rerun.

## 4. Why measured rates may not transfer
Computed on the same cases, p, r and f reproduce the observed accuracy by construction, so they predict nothing.
With case types k of weight w_k,

    P(C') = sum_k w_k [ (1 - f_k) p_k + r_k (1 - p_k) ]

The pooled f averages f_k with weights proportional to w_k p_k, and the pooled r averages r_k with weights
proportional to w_k (1 - p_k). Changing the answering model or the mix of cases changes these weights, so pooled
rates need not carry over even if every f_k and r_k is unchanged.

## 5. Unequal costs and escalation
Let c_FA be the cost of a wrong approval, c_FR of a wrong refusal and c_E of sending a case to a person, and q the
probability that the applicant is eligible given what was observed. Expected costs are (1 - q) c_FA to approve,
q c_FR to refuse and c_E to escalate. Escalation is cheapest exactly when

    c_E / c_FR < q < 1 - c_E / c_FA

The interval is empty when c_E >= c_FA c_FR / (c_FA + c_FR): consulting a person then costs too much. This model
has two truths; extending it to the third outcome used here, undetermined, is open.

## 6. Statistics used
**Wilson 95% interval** for k successes in n trials, with ph = k/n and z = 1.96:

    ( ph + z^2/2n  +-  z sqrt( ph(1 - ph)/n + z^2/4n^2 ) ) / (1 + z^2/n)

**Exact McNemar test.** Methods are compared on the same cases. With b cases fixed and c broken, under no
difference b is Binomial(b + c, 1/2); the two-sided value is min(1, 2 P(X <= min(b, c))). Reported values are not
corrected for multiple comparisons.

## 7. Field permissions are not privacy
The permission gate enforces a predicate on a set of fields F. Privacy is a property of everything sent, including
free text T. If identity can be inferred from T, then "F is never violated" does not imply "identity is not
disclosed". Removing exact names cannot close this, because a role such as "the only woman on night shift"
identifies without a name. Sending no model-written text closes this channel, at the cost of the complaint's content.
