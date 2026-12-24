"""Multiplicity correction, uncertainty of net gains and power, from the saved calls.

    python analysis/significance.py      # writes analysis/significance.md

Family: every held-out comparison of a check (self, reviewer) with the strict prompt on the same cases:
3 models x 2 checks on eligibility (original prompts), the same after equal warnings, and on SciFact.
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results/oversight"
U = "UNDETERMINED"
MODELS = {"Llama": "ollama-llama3.2", "Lightning": "openrouter-nvidia-nemotron-3.5-lightning-free",
          "Super": "openrouter-nvidia-nemotron-3.5-super-vl-free"}
TASKS = {"Eligibility": "heldout-", "Eligibility, equal warnings": "followup-", "SciFact": "scifact-heldout-"}


def mcnemar(fixed, broken):
    n = fixed + broken
    return 1.0 if not n else min(1.0, 2 * sum(math.comb(n, i) for i in range(min(fixed, broken) + 1)) / 2 ** n)


def holm(pvalues):
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    out, running = [0.0] * len(pvalues), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvalues) - rank) * pvalues[i]))
        out[i] = running
    return out


def gain_interval(fixed, broken, n, z=1.96):
    """Interval for the paired accuracy difference, (fixed - broken) / n (normal approximation,
    with one pseudo-case added to each discordant cell so that zero counts do not give zero width)."""
    b, c, m = fixed + 1, broken + 1, n + 2
    diff = (b - c) / m
    half = z * math.sqrt((b + c - (b - c) ** 2 / m)) / m
    return diff - half, diff + half


def power(n, fix_rate, break_rate, alpha=0.05):
    """Exact power of the McNemar test when each case is fixed or broken with these probabilities."""
    d = fix_rate + break_rate
    total = 0.0
    for k in range(n + 1):
        weight = math.comb(n, k) * d ** k * (1 - d) ** (n - k)
        share = fix_rate / d
        reject = sum(math.comb(k, i) * share ** i * (1 - share) ** (k - i)
                     for i in range(k + 1) if mcnemar(i, k - i) < alpha)
        total += weight * reject
    return total


def compare():
    rows = []
    for task, prefix in TASKS.items():
        for model, slug in MODELS.items():
            data = json.loads((RES / f"{prefix}{slug}.json").read_text(encoding="utf-8"))
            for check in ("self", "review"):
                ok = lambda r, m: (r[m] or U) == r["truth"]
                fixed = sum(ok(r, check) and not ok(r, "strict") for r in data)
                broken = sum(ok(r, "strict") and not ok(r, check) for r in data)
                rows.append({"task": task, "model": model, "check": "self-check" if check == "self" else "reviewer",
                             "n": len(data), "fixed": fixed, "broken": broken, "p": mcnemar(fixed, broken)})
    for row, adjusted in zip(rows, holm([r["p"] for r in rows])):
        row["holm"] = adjusted
    return rows


def fmt(p):
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def main():
    rows = compare()
    lines = ["# Checks against the strict prompt, corrected for multiple comparisons", "",
             f"Exact McNemar test, Holm correction over all {len(rows)} comparisons.", "",
             "| Task | Model | Check | Fixed | Broken | Gain (95% interval), points | p | Holm p |",
             "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        low, high = gain_interval(r["fixed"], r["broken"], r["n"])
        lines.append(f"| {r['task']} | {r['model']} | {r['check']} | {r['fixed']} | {r['broken']} | "
                     f"{100 * (r['fixed'] - r['broken']) / r['n']:+.0f} ({100 * low:+.0f} to {100 * high:+.0f}) | "
                     f"{fmt(r['p'])} | {fmt(r['holm'])} |")
    lines += ["", "## Power: chance of detecting an effect at p < 0.05 (before correction)", "",
              "| Cases | Fixes 10%, breaks 0% | Fixes 15%, breaks 5% | Fixes 30%, breaks 5% |", "|---|---|---|---|"]
    for n in (60, 72, 200, 400):
        lines.append(f"| {n} | " + " | ".join(f"{power(n, a, b):.0%}" for a, b in ((.10, 0), (.15, .05), (.30, .05)))
                     + " |")
    text = "\n".join(lines) + "\n"
    (ROOT / "analysis/significance.md").write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
