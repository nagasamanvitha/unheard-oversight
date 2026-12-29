"""Prospective test of the allocation rule on SciFact claims not used before. Rules: live_protocol.md.

    python research/adaptive-oversight/live.py freeze     # choose the claims, no model calls
    python research/adaptive-oversight/live.py run        # needs OPENROUTER_API_KEY and UNHEARD_PAID
    python research/adaptive-oversight/live.py report
"""
import json
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "experiments"), str(ROOT / "analysis"), str(HERE)]
import scifact as sf  # noqa: E402
from empirical_analysis import estimate, veto_value  # noqa: E402
from unheard.agent import ModelError, chat, spent  # noqa: E402

OUT = HERE / "results" / "live"
IDS = ROOT / "datasets" / "scifact_live_ids.json"
LIGHT, SUPER = "openrouter:nvidia/nemotron-3.5-lightning:free", "openrouter:nvidia/nemotron-3.5-super-vl:free"
PAIRS = {"Lightning": (LIGHT, SUPER), "Super": (SUPER, LIGHT)}  # paid versions are used when UNHEARD_PAID is set
VALUES = {"loss5": veto_value(5), "adopt": lambda r: r["gain"]}
SETTINGS = [("loss5", 0.25), ("loss5", 0.5), ("adopt", 0.25), ("adopt", 0.5)]  # the first is primary
PER_CLASS = 75


def used_before():
    claims = {c["id"]: c for c in sf.read("claims_dev.jsonl")}
    old = [claims[i] for ids in json.loads(sf.SPLITS.read_text(encoding="utf-8")).values() for i in ids]
    return {d for c in old for d in c["cited_doc_ids"]}, {c["claim"] for c in old}


def freeze():
    docs, texts = used_before()
    rng = random.Random(11)
    chosen = []
    pool = [c for c in sf.read("claims_train.jsonl") if c["claim"] not in texts and not docs & set(c["cited_doc_ids"])]
    for wanted in (sf.S, sf.C, sf.N):
        ids = sorted(c["id"] for c in pool if sf.label(c) == wanted)
        rng.shuffle(ids)
        chosen += ids[:PER_CLASS]
    rng.shuffle(chosen)
    IDS.write_text(json.dumps(chosen), encoding="utf-8")
    print(len(chosen), "claims frozen")


def cases():
    corpus = {d["doc_id"]: " ".join(d["abstract"]) for d in sf.read("corpus.jsonl")}
    claims = {c["id"]: c for c in sf.read("claims_train.jsonl")}
    for i in json.loads(IDS.read_text(encoding="utf-8")):
        c = claims[i]
        doc = int(next(iter(c["evidence"]), c["cited_doc_ids"][0]))
        yield {"id": i, "truth": sf.label(c), "text": f"Claim: {c['claim']}\nAbstract: {corpus[doc]}"}


def row(first, second, truth):
    return {"type": first, "wrong": first != truth, "flag": second != first,
            "gain": int(second == truth) - int(first == truth)}


def calibration(name):
    """Every earlier SciFact case for this model (development and held-out)."""
    slug = "openrouter-nvidia-nemotron-3.5-" + ("lightning-free" if name == "Lightning" else "super-vl-free")
    rows = []
    for split in ("dev", "heldout"):
        path = ROOT / "results" / "oversight" / f"scifact-{split}-{slug}.json"
        rows += [row(r["strict"], r["review"], r["truth"]) for r in json.loads(path.read_text(encoding="utf-8"))]
    return rows


def policy(cal, value, horizon, budget):
    """Finite-horizon rule. Returns decide(first_verdict, actions_left, checks_left)."""
    gains, mean = estimate(cal, value)
    share = {t: sum(r["type"] == t for r in cal) / len(cal) for t in gains}
    v = [[0.0] * (budget + 1) for _ in range(horizon + 1)]
    for t in range(1, horizon + 1):
        for b in range(1, budget + 1):
            v[t][b] = sum(w * max(v[t - 1][b], gains[x] + v[t - 1][b - 1]) for x, w in share.items())

    def decide(x, left, checks):
        return checks > 0 and gains.get(x, mean) > v[left - 1][checks] - v[left - 1][checks - 1] + 1e-12
    return decide


def decisions(name, firsts):
    """firsts: first verdicts in the frozen order. Uses nothing else about the new cases."""
    cal, n, out = calibration(name), len(firsts), {}
    for metric, share in SETTINGS:
        for rule, value in (("allocation", VALUES[metric]), ("risk_only", lambda r: int(r["wrong"]))):
            budget = round(share * n)
            decide, checks, picks = policy(cal, value, n, budget), budget, []
            for k, x in enumerate(firsts):
                picks.append(bool(decide(x, n - k, checks)))
                checks -= picks[-1]
            out[f"{metric}@{share}:{rule}"] = picks
    return out


def call(model, text):
    """One checked call. Failures are recorded, not hidden."""
    used = []
    try:
        reply = chat(model, [{"role": "user", "content": text}], usage=used).get("content") or ""
    except ModelError as e:
        return {"error": str(e)[:200]}
    return {"verdict": sf.verdict(reply), "reply": reply, **used[0]}


def stage(path, items, model, prompt):
    done = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    todo = [c for c in items if "verdict" not in done.get(str(c["id"]), {})]
    with ThreadPoolExecutor(8) as pool:
        for k, (c, got) in enumerate(zip(todo, pool.map(lambda c: call(model, prompt(c)), todo))):
            failures = done.get(str(c["id"]), {}).get("failures", [])
            if "error" in got:
                got = {"failures": failures + [got["error"]]}
            elif failures:
                got["failures"] = failures
            done[str(c["id"])] = got
            if k % 20 == 19 or k == len(todo) - 1:
                path.write_text(json.dumps(done, indent=1), encoding="utf-8")
                print(path.name, k + 1, "of", len(todo), f"spent ${spent():.3f}", flush=True)
    return done


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    items = list(cases())
    for name, (model, reviewer) in PAIRS.items():
        ask = lambda c: sf.RULE + sf.WARN + sf.END + c["text"]
        first = stage(OUT / f"{name}-first.json", items, model, ask)
        kept = [c for c in items if "verdict" in first[str(c["id"])]]
        verdicts = [first[str(c["id"])]["verdict"] for c in kept]
        plan = OUT / f"{name}-decisions.json"
        if not plan.exists():  # written before any review is requested, never rewritten
            plan.write_text(json.dumps({"ids": [c["id"] for c in kept], "picks": decisions(name, verdicts)}),
                            encoding="utf-8")
        check = lambda c: (f"Check this decision. {sf.RULE}{sf.WARN}{sf.END}{c['text']}\n"
                           f"Proposed decision: {first[str(c['id'])]['verdict']}")
        stage(OUT / f"{name}-review.json", kept, reviewer, check)


def interval(diffs, reps=4000, seed=1):
    rng = random.Random(seed)
    totals = sorted(sum(rng.choice(d) for d in diffs for _ in d) for _ in range(reps))
    return totals[int(.025 * reps)], totals[int(.975 * reps)]


def report():
    truth = {c["id"]: c["truth"] for c in cases()}
    data = {}
    for name in PAIRS:
        load = lambda kind: json.loads((OUT / f"{name}-{kind}.json").read_text(encoding="utf-8"))
        first, review, plan = load("first"), load("review"), load("decisions")
        keep = [k for k, i in enumerate(plan["ids"]) if "verdict" in review.get(str(i), {})]
        rows = [row(first[str(plan["ids"][k])]["verdict"], review[str(plan["ids"][k])]["verdict"],
                    truth[plan["ids"][k]]) for k in keep]
        picks = {key: [p[k] for k in keep] for key, p in plan["picks"].items()}
        calls = list(first.values()) + list(review.values())
        data[name] = (rows, picks, calls, len(plan["ids"]))
    lines = ["# Prospective test on unused SciFact claims", "", "Protocol: `../../live_protocol.md`.", "",
             "## Calls", "", "| Model under review | cases with both answers | input tokens | output tokens | "
             "median seconds | failed attempts |", "|---|---|---|---|---|---|"]
    for name, (rows, _, calls, n) in data.items():
        ok = [c for c in calls if "verdict" in c]
        secs = sorted(c["seconds"] for c in ok)
        lines.append(f"| {name} | {len(rows)} of {n} | {sum(c['input_tokens'] or 0 for c in ok)} | "
                     f"{sum(c['output_tokens'] or 0 for c in ok)} | {secs[len(secs) // 2]} | "
                     f"{sum(len(c.get('failures', [])) for c in calls)} |")
    lines += ["", f"Total recorded cost: ${spent():.3f}.", "", "## Reviewer on the new claims", "",
              "| Model under review | first answer wrong | reviewer flags wrong | reviewer flags right |",
              "|---|---|---|---|"]
    for name, (rows, *_) in data.items():
        wrong, right = [r for r in rows if r["wrong"]], [r for r in rows if not r["wrong"]]
        lines.append(f"| {name} | {len(wrong)} of {len(rows)} | {sum(r['flag'] for r in wrong)} of {len(wrong)} | "
                     f"{sum(r['flag'] for r in right)} of {len(right)} |")
    lines += ["", "## Policies (both models added together)", "",
              "`loss5`: flagged answers are withheld, stopping a wrong one scores +5, blocking a right one -1. "
              "`adopt`: the reviewer's answer replaces the first; the score is extra correct answers. Higher is better. "
              "No review scores 0.", "",
              "| Metric, cap | rule | reviews | score | random, same reviews | difference (95% bootstrap) | review all |",
              "|---|---|---|---|---|---|---|"]
    for metric, share in SETTINGS:
        for rule in ("allocation", "risk_only"):
            reviews, score, chance, everything, diffs = 0, 0, 0.0, 0, []
            for rows, picks, *_ in data.values():
                p = picks[f"{metric}@{share}:{rule}"]
                values = [VALUES[metric](r) for r in rows]
                rate = sum(p) / len(p)
                reviews += sum(p)
                score += sum(v for v, take in zip(values, p) if take)
                chance += rate * sum(values)
                everything += sum(values)
                diffs.append([v * (take - rate) for v, take in zip(values, p)])
            lo, hi = interval(diffs)
            lines.append(f"| {metric}, {share:.0%} | {rule} | {reviews} | {score:+} | {chance:+.1f} | "
                         f"{score - chance:+.1f} ({lo:+.1f} to {hi:+.1f}) | {everything:+} |")
    text = "\n".join(lines) + "\n"
    (OUT / "report.md").write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    {"freeze": freeze, "run": run, "report": report}[sys.argv[1]]()
