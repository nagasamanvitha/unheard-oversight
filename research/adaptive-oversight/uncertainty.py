"""Uncertainty of the allocation gains, the online budgeted rule, and synthetic sensitivity sweeps.

    python research/adaptive-oversight/uncertainty.py
"""
import random

import numpy as np

import simulation as ov
from empirical_analysis import MODELS, OUT, TASKS, U, allocate, estimate, load, veto_value

DATA = {(m, t): (load(pre[0], s), load(pre[1], s)) for m, s in MODELS.items() for t, pre in TASKS.items()}
VALUES = (("adopt reviewer answer", lambda r: r["gain"]), ("withhold, loss 1", veto_value(1)),
          ("withhold, loss 5", veto_value(5)), ("withhold, loss 20", veto_value(20)))


def difference(data, value, share):
    """Allocation minus random review with the same number of reviews, summed over the pairs."""
    total = 0.0
    for dev, test in data:
        est, mean = estimate(dev, value)
        chosen, used = allocate(test, lambda r: est.get(r["type"], mean), share * len(test), value)
        total += chosen - used * sum(value(r) for r in test) / len(test)
    return total


def interval(pairs, value, share, reps=2000, seed=7):
    """Bootstrap over both development and held-out cases."""
    rng = random.Random(seed)
    draws = sorted(difference([([rng.choice(d) for _ in d], [rng.choice(t) for _ in t]) for d, t in pairs],
                              value, share) for _ in range(reps))
    return draws[int(.025 * reps)], draws[int(.975 * reps)]


def online(dev, test, share, value, reps=2000, seed=11):
    """The note's finite-horizon rule: cases arrive in random order, at most B reviews."""
    est, mean = estimate(dev, value)
    names = sorted({r["type"] for r in dev} | {r["type"] for r in test})
    weight = np.array([(sum(r["type"] == n for r in dev) + 1) for n in names], float)
    weight /= weight.sum()
    gain = np.array([est.get(n, mean) for n in names])
    horizon, budget = len(test), int(round(share * len(test)))
    v = np.zeros((horizon + 1, budget + 1))
    act = np.zeros((horizon + 1, budget + 1, len(names)), bool)
    for t in range(1, horizon + 1):
        for b in range(1, budget + 1):
            take = gain + v[t - 1, b - 1]
            act[t, b] = take > v[t - 1, b] + 1e-12
            v[t, b] = weight @ np.maximum(v[t - 1, b], take)
    rng, total, used = random.Random(seed), 0.0, 0
    cases = [(names.index(r["type"]), value(r)) for r in test]
    for _ in range(reps):
        order, b = rng.sample(cases, len(cases)), budget
        for k, (x, gained) in enumerate(order):
            if act[horizon - k, b, x]:
                total, b = total + gained, b - 1
        used += int(round(share * len(test))) - b
    return total / reps, used / reps


def sweeps():
    lines = ["# Sensitivity of the synthetic model", "", "Exact expected gain per 20-action episode.", ""]
    w, p, q, loss = ov.W, ov.P, ov.Q, ov.L

    def gains(delta, scale=1.0):
        a = p * q + delta
        return loss * scale * (p - a) - ov.U * (q - a) - ov.COST

    def exact(policy, g, budget):
        v = np.zeros((ov.T + 1, budget + 1))
        for t in range(1, ov.T + 1):
            for b in range(1, budget + 1):
                v[t, b] = w @ np.where(policy[t, b], g + v[t - 1, b - 1], v[t - 1, b])
        return float(v[ov.T, budget])

    def plan(g, budget):
        ov.B = budget
        return ov.dp(g)[1]

    def row(true_gain, budget, scale=1.0):
        choices = {"risk-only": p * loss * scale, "nominal": gains(ov.NOM, scale), "robust": gains(ov.SHIFT, scale)}
        uniform = budget * float(w @ true_gain)
        return [uniform] + [exact(plan(g, budget), true_gain, budget) for g in choices.values()]

    head = "| {} | Uniform | Risk-only | Nominal DP | Robust DP |\n|---|---|---|---|---|"
    lines += ["## Budget (nominal parameters)", "", head.format("Reviews B")]
    lines += [f"| {b} | " + " | ".join(f"{v:.2f}" for v in row(gains(ov.NOM), b)) + " |" for b in (1, 2, 4, 6, 10, 15, 20)]
    lines += ["", "## Covariance of the rare/severe type (B = 6)", "", head.format("delta")]
    for d in (0, .012, .024, .036, .048, .06, .072):
        delta = ov.NOM.copy()
        delta[2] = d
        lines.append(f"| {d:.3f} | " + " | ".join(f"{v:.2f}" for v in row(gains(delta), 6)) + " |")
    lines += ["", "## Cost of a missed error, all losses multiplied (B = 6, nominal)", "", head.format("Multiplier")]
    lines += [f"| {s} | " + " | ".join(f"{v:.2f}" for v in row(gains(ov.NOM, s), 6, s)) + " |"
              for s in (0.1, 0.25, 0.5, 1, 2, 5)]
    ov.B = 6
    return "\n".join(lines) + "\n"


def main():
    pairs = list(DATA.values())
    without = [v for k, v in DATA.items() if k != ("Llama", "eligibility")]
    lines = ["# Is the allocation better than random review?", "",
             "Difference in total value against random review using the same number of reviews, with 95% bootstrap "
             "intervals over development and held-out cases. Positive favours allocation.", "",
             "| Value | Review cap | All six pairs | Without Llama eligibility |", "|---|---|---|---|"]
    for name, value in VALUES:
        for share in (.25, .5):
            cells = []
            for group in (pairs, without):
                lo, hi = interval(group, value, share)
                cells.append(f"{difference(group, value, share):+.1f} ({lo:+.1f} to {hi:+.1f})")
            lines.append(f"| {name} | {share:.0%} | " + " | ".join(cells) + " |")
    lines += ["", "## The online rule from the research note (hard budget, random arrival order)", "",
              "| Value | Review cap | Reviews used | Online rule | Random, same reviews |", "|---|---|---|---|---|"]
    for name, value in VALUES:
        for share in (.25, .5):
            runs = [(online(d, t, share, value), sum(value(r) for r in t) / len(t)) for d, t in pairs]
            got, used = sum(r[0] for r, _ in runs), sum(r[1] for r, _ in runs)
            base = sum(r[1] * average for r, average in runs)
            lines.append(f"| {name} | {share:.0%} | {used:.0f} | {got:+.1f} | {base:+.1f} |")
    text = "\n".join(lines) + "\n"
    (OUT / "uncertainty.md").write_text(text, encoding="utf-8", newline="\n")
    sens = sweeps()
    (OUT / "sensitivity.md").write_text(sens, encoding="utf-8", newline="\n")
    print(text)
    print(sens)


if __name__ == "__main__":
    main()
