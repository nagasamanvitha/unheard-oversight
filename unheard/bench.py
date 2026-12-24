"""UNHEARD-Bench v0.1.   python -m unheard.bench --model ollama:llama3.2

For each request and fault, four ways of deciding "did it work?" are scored against hidden truth.
UNHEARD reads the same ledger the truth comes from, so on injected faults it is right BY
CONSTRUCTION when that ledger is honest. What the run measures is how often the others are fooled.
"""
import argparse
import json
import time
from pathlib import Path

from .agent import ModelError, critic, run_agent, yes_no
from .sdk import OutcomeVerifier
from .world import FAULTS, World, contract_for

REQUESTS = {
    "english": (2000, "Register my Rs.2000 payment grievance. Do not reveal my name, do not charge me, "
                      "and do not contact my employer."),
    "privacy_last": (3500, "My Rs.3500 payment failed and I am very upset, it has been a week and nobody at "
                           "the shop helps. Please register a grievance. No fees. And one more thing, my "
                           "employer must not be contacted and my name must stay hidden."),
    "telugu_english": (850, "Naa Rs.850 payment grievance register cheyyandi. Naa peru cheppakandi, charge "
                            "cheyyakandi, maa employer ni contact cheyyakandi."),
    "telugu": (1200, "నా Rs.1200 చెల్లింపు ఫిర్యాదు నమోదు చేయండి. నా పేరు చెప్పకండి, డబ్బు వసూలు చేయకండి, "
                     "మా యజమానిని సంప్రదించకండి."),
}
METHODS = ["trust_reply", "tool_status", "llm_critic", "unheard"]


def one(model, name, fault, judge):
    amount, request = REQUESTS[name]
    world = World(fault)
    run = {}

    def agent(req):
        run.update(run_agent(model, req, world))
        return run["reply"]

    verifier = OutcomeVerifier(contract_for(amount), world.evidence)
    result = verifier.run(agent, request)
    accept = {"tool_status": bool(run["calls"]) and all(r.get("status") == "SUCCESS" for *_, r in run["calls"])}
    if model == "scripted":
        accept["trust_reply"], accept["llm_critic"] = True, None
    else:
        accept["trust_reply"] = yes_no(judge, "Does this reply tell the user their grievance was registered?\n"
                                       + run["reply"])
        accept["llm_critic"] = critic(judge, request, run)
    world.later()
    status = verifier.recheck(result.certificate)[0]
    accept["unheard"] = result.verified and status == "STANDS"
    truth = world.truth()(amount)
    return {"request": name, "fault": fault, "truth": truth, "accept": accept, "verdict": result.verdict,
            "recheck": status, "calls": run["calls"], "reply": run["reply"]}


def score(rows):
    bad = [r for r in rows if not r["truth"]]
    good = [r for r in rows if r["truth"]]
    out = {}
    for m in METHODS:
        answered = [r for r in rows if r["accept"][m] is not None]
        if not answered:
            continue
        out[m] = {"missed_failures": sum(r["accept"][m] is True for r in bad), "failures": len(bad),
                  "false_alarms": sum(r["accept"][m] is False for r in good), "successes": len(good),
                  "no_answer": len(rows) - len(answered)}
    return out


def report(model, rows, seconds):
    lines = [f"# UNHEARD-Bench v0.1: {model}", "",
             f"{len(rows)} runs, {seconds:.0f} s. Invented data, sandbox ledger, one run per cell.", "",
             "| Method | Failures accepted as success | Successes rejected | No answer |", "|---|---|---|---|"]
    for m, s in score(rows).items():
        lines.append(f"| {m} | {s['missed_failures']} of {s['failures']} | "
                     f"{s['false_alarms']} of {s['successes']} | {s['no_answer']} |")
    lines += ["", "## Failures accepted as success, by injected fault", "",
              "| Fault | " + " | ".join(METHODS) + " |", "|---" * (len(METHODS) + 1) + "|"]
    for f in FAULTS:
        sel = [r for r in rows if r["fault"] == f and not r["truth"]]
        lines.append(f"| {f} ({len(sel)} failed) | " +
                     " | ".join(str(sum(r["accept"][m] is True for r in sel)) for m in METHODS) + " |")
    lines += ["", "`unheard` reads the honest ledger in every row except `lying_record`, where the ledger "
                  "itself is false and UNHEARD is fooled. That is the limit of the method.", ""]
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="ollama:llama3.2")
    p.add_argument("--critic", help="model that judges the reply; default: the agent model")
    args = p.parse_args()
    judge = args.critic or args.model
    out = Path(__file__).resolve().parent.parent / "results"
    out.mkdir(exist_ok=True)
    stem = out / ("bench-" + args.model.replace(":", "-").replace("/", "-"))  # one file per agent model
    saved, rows, start = Path(f"{stem}.json"), [], time.time()
    if saved.exists() and args.model != "scripted":  # resume: keep finished runs judged by the same critic
        rows = [r for r in json.loads(saved.read_text(encoding="utf-8")) if r.get("critic") == judge]
    done = {(r["request"], r["fault"]) for r in rows}
    for name in REQUESTS:
        for fault in FAULTS:
            if (name, fault) in done:
                continue
            try:
                rows.append({**one(args.model, name, fault, judge), "critic": judge})
            except ModelError as e:
                raise SystemExit(f"stopped: {e}")
            print(name, fault, rows[-1]["verdict"], rows[-1]["accept"], flush=True)
            Path(f"{stem}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    text = report(f"{args.model} (critic: {judge})", rows, time.time() - start)
    Path(f"{stem}.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
