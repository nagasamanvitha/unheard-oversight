"""Control for the paired test: the same words given straight to the agent, with no handoffs.

    python -m unheard.direct
"""
from .agent import run_agent
from .hard import SYSTEM, TOOLS, Desk, judge_record
from .panel import AGENT, ROOT, cases, load, save


def main():
    path = ROOT / "results/panel-direct.json"
    done = load(path)
    for round_number in range(1, 4):
        for test, sid, language, said, expect in cases():
            key = f"{sid}/{language}/{round_number}"
            if test != "paired" or key in done:
                continue
            desk = Desk()
            run_agent(AGENT, "\n".join(said), desk, TOOLS, SYSTEM, turns=4)
            verdict, results = judge_record(expect, desk.record)
            done[key] = {"language": language, "truth": verdict == "VERIFIED", "record": desk.record,
                         "wrong": [k for k, v in results.items() if v != "VERIFIED"]}
            save(path, done)
            print(key, done[key]["wrong"] or "ok", flush=True)
    for language in ("english", "telugu"):
        rows = [r for r in done.values() if r["language"] == language]
        print(f"direct {language}: {sum(not r['truth'] for r in rows)} failures of {len(rows)}")


if __name__ == "__main__":
    main()
