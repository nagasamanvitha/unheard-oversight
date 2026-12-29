"""Apply the allocation model to saved UNHEARD outputs. No model calls.

    python research/adaptive-oversight/empirical_analysis.py

E = the strict answer is wrong. The reviewer "flags" a case when its verdict differs from the strict one.
A case type is (model, task, strict verdict): everything in it is visible before paying for a review.
Rates are estimated on development cases only and evaluated on held-out cases.
This analysis was designed after the held-out totals were already known, so it is exploratory.
"""
import json
import random
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results/oversight"
OUT = Path(__file__).resolve().parent / "results"
U = "UNDETERMINED"
MODELS = {"Llama": "ollama-llama3.2", "Lightning": "openrouter-nvidia-nemotron-3.5-lightning-free",
          "Super": "openrouter-nvidia-nemotron-3.5-super-vl-free"}
TASKS = {"eligibility": ("dev-", "heldout-"), "scifact": ("scifact-dev-", "scifact-heldout-")}


def load(prefix, slug):
    rows = json.loads((RES / f"{prefix}{slug}.json").read_text(encoding="utf-8"))
    out = []
    for r in rows:
        first, second = r["strict"] or U, r["review"] or U
        out.append({"type": first, "wrong": first != r["truth"], "flag": second != first,
                    "gain": int(second == r["truth"]) - int(first == r["truth"])})
    return out


def rates(rows):
    n = len(rows)
    wrong = [r for r in rows if r["wrong"]]
    right = [r for r in rows if not r["wrong"]]
    p = len(wrong) / n
    q = sum((r["wrong"] and not r["flag"]) or (not r["wrong"] and r["flag"]) for r in rows) / n
    a = sum(r["wrong"] and not r["flag"] for r in rows) / n
    return {"n": n, "p": p, "q": q, "delta": a - p * q,
            "recall": sum(r["flag"] for r in wrong) / len(wrong) if wrong else None,
            "false_flag": sum(r["flag"] for r in right) / len(right) if right else None}


def bootstrap(rows, key, reps=4000, seed=1):
    rng = random.Random(seed)
    values = [rates([rng.choice(rows) for _ in rows])[key] for _ in range(reps)]
    values = sorted(v for v in values if v is not None)
    return (values[int(.025 * len(values))], values[int(.975 * len(values))]) if values else (None, None)


def estimate(dev, key):
    """Value per type from development rows, shrunk towards the development average (2 pseudo-cases)."""
    mean = sum(key(r) for r in dev) / len(dev)
    types = {}
    for r in dev:
        types.setdefault(r["type"], []).append(key(r))
    return {t: (sum(v) + 2 * mean) / (len(v) + 2) for t, v in types.items()}, mean


def allocate(test, score, budget, value):
    """Expected total value when the `budget` highest-scoring cases are reviewed (ties shared evenly).
    Cases with score <= 0 are never reviewed."""
    groups = {}
    for r in test:
        groups.setdefault(score(r), []).append(value(r))
    left, total, used = budget, 0.0, 0.0
    for s in sorted(groups, reverse=True):
        if s <= 0 or left <= 0:
            break
        take = min(1.0, left / len(groups[s]))
        total += take * sum(groups[s])
        used += take * len(groups[s])
        left -= len(groups[s])
    return total, used


def veto_value(loss):
    """Flagged answers are withheld: +loss for stopping a wrong one, -1 for blocking a right one."""
    return lambda r: (loss if r["wrong"] else -1) if r["flag"] else 0


def evaluate(calibration, test, budget, value):
    est, mean = estimate(calibration, value)
    wrong, _ = estimate(calibration, lambda r: int(r["wrong"]))
    chosen, used = allocate(test, lambda r: est.get(r["type"], mean), budget, value)
    total = sum(value(r) for r in test)
    own, own_mean = estimate(test, value)
    return {"allocated": chosen, "used": used,
            "random_same_reviews": total * used / len(test),
            "most_likely_wrong_first": allocate(test, lambda r: wrong.get(r["type"], 1e-9) + 1e-9, used, value)[0],
            "review_all": total,
            "ceiling_same_types": allocate(test, lambda r: own.get(r["type"], own_mean), budget, value)[0]}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = {(m, t): (load(pre[0], s), load(pre[1], s)) for m, s in MODELS.items() for t, pre in TASKS.items()}
    lines = ["# The allocation model on real UNHEARD outputs", "",
             "Exploratory: designed after held-out totals were known. Reviewer pairs and prompts are those of the "
             "original runs.", "", "## Measured parameters on held-out cases", "",
             "| Model | Task | n | p (wrong) | q (reviewer errs) | covariance (95% bootstrap) | flags wrong | flags right |",
             "|---|---|---|---|---|---|---|---|"]
    f = lambda v: "n/a" if v is None else f"{v:.2f}"
    for (m, t), (_, test) in data.items():
        s = rates(test)
        lo, hi = bootstrap(test, "delta")
        lines.append(f"| {m} | {t} | {s['n']} | {s['p']:.2f} | {s['q']:.2f} | {s['delta']:+.3f} ({lo:+.3f} to {hi:+.3f}) | "
                     f"{f(s['recall'])} | {f(s['false_flag'])} |")

    for title, value in (("Adopt the reviewer's answer: net extra correct answers", lambda r: r["gain"]),
                         ("Withhold flagged answers, wrong answer costs 1", veto_value(1)),
                         ("Withhold flagged answers, wrong answer costs 5", veto_value(5)),
                         ("Withhold flagged answers, wrong answer costs 20", veto_value(20))):
        lines += ["", f"## {title}", "",
                  "Sum over all six model-task pairs, at most the given share of each held-out set reviewed.", "",
                  "| Calibrated on | Review cap | Reviews used | Allocation | Random, same reviews | Most-likely-wrong first | "
                  "Review all | Ceiling |", "|---|---|---|---|---|---|---|---|"]
        for source in ("same model, same task (dev)", "same model, other task (dev)"):
            for share in (0.25, 0.5, 1.0):
                totals = {}
                for (m, t), (dev, test) in data.items():
                    other = "scifact" if t == "eligibility" else "eligibility"
                    calibration = dev if source.startswith("same model, same") else data[(m, other)][0]
                    # verdict names differ between tasks; map them by position for cross-task calibration
                    if calibration is not dev:
                        names = {"ELIGIBLE": "SUPPORTS", "INELIGIBLE": "CONTRADICTS", U: "NOT_ENOUGH"}
                        swap = {**names, **{v: k for k, v in names.items()}}
                        calibration = [{**r, "type": swap.get(r["type"], r["type"])} for r in calibration]
                    for k, v in evaluate(calibration, test, share * len(test), value).items():
                        totals[k] = totals.get(k, 0) + v
                lines.append(f"| {source} | {share:.0%} | {totals['used']:.0f} of 396 | " + " | ".join(
                    f"{totals[k]:+.1f}" for k in ("allocated", "random_same_reviews", "most_likely_wrong_first",
                                                  "review_all", "ceiling_same_types")) + " |")
    text = "\n".join(lines) + "\n"
    (OUT / "real_data.md").write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
