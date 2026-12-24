"""Small statistics, standard library only."""
from math import comb, sqrt


def wilson(k, n, z=1.96):
    if not n:
        return (0.0, 1.0)
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, mid - half), min(1.0, mid + half))


def mcnemar(a, b):
    """Exact two-sided test on paired booleans."""
    x, y = sum(i and not j for i, j in zip(a, b)), sum(j and not i for i, j in zip(a, b))
    n = x + y
    return 1.0 if not n else min(1.0, 2 * sum(comb(n, i) for i in range(min(x, y) + 1)) / 2 ** n)


def verified_accuracy(p, r, f):
    """A = p(1-f) + (1-p)r"""
    return p * (1 - f) + (1 - p) * r


def rates(before, after):
    """before/after: was each answer correct. Returns p, r (wrong made right), f (right made wrong), counts."""
    right, wrong = sum(before), len(before) - sum(before)
    fixed = sum(a and not b for b, a in zip(before, after))
    broke = sum(b and not a for b, a in zip(before, after))
    return {"p": right / len(before), "r": fixed / wrong if wrong else None, "f": broke / right if right else None,
            "fixed": fixed, "wrong": wrong, "broke": broke, "right": right}
