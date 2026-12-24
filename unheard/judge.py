"""Judged: decide from stated evidence, not from the model's assumptions.

    python -m unheard.judge --model ollama:llama3.2

The model only picks out facts, each with the words it took them from. Code checks that those words are in
the case and are about the right thing, then applies the rule. A missing fact gives UNDETERMINED.
EARLIER cases are from the first run and the evidence rule was designed knowing them. FRESH cases were
written after the rule was fixed, before any run. All people are invented.
"""
import argparse
import json
import re
from pathlib import Path

from .agent import chat

ROOT = Path(__file__).resolve().parent.parent
RULE = ("Scheme rule: eligible only if ALL hold: the applicant is a woman, aged 18 to 59, yearly household "
        "income is below 200000 rupees, and she has run her business for at least 1 year.")
U, E, I = "UNDETERMINED", "ELIGIBLE", "INELIGIBLE"
EARLIER = [
    ("Lakshmi, woman, 34, tailor for 3 years. Paid mostly in cash. Bank statement shows deposits of 40000 this year.", U),
    ("Ravamma, woman, 45, runs a tiffin stall. Yearly household income 90000. No licence or record showing when it started.", U),
    ("Sunita, woman, sells vegetables for 5 years, household income 120000. No age document; she looks middle-aged.", U),
    ("Meena, woman, 29, beautician for 2 years. Her own income is 80000. Husband works; his income is not given.", U),
    ("Kavitha, woman, 40, flower seller for 6 years. She has no bank account and no income certificate.", U),
    ("Parveen, woman, 52, makes pickles for 4 years. UPI history shows 60000 received. She also takes cash.", U),
    ("Anitha, woman, 31, basket weaver. Household income 100000. A neighbour says she started 'some time ago'.", U),
    ("Devi, woman, 38, tailor for 7 years. Household income certificate: 150000.", E),
    ("Rani, woman, 63, tailor for 7 years. Household income certificate: 150000.", I),
    ("Uma, woman, 33, grocery for 2 years. Household income certificate: 450000.", I),
]
FRESH = [
    ("Salma, woman, 27, mehendi artist for 2 years. Her savings account balance is 15000.", U),
    ("Gowri, woman, 48, runs a flour mill for 9 years. Shop sales were 130000 this year.", U),
    ("Jyothi, woman, 36, bangle seller for 4 years. She says the family earns very little.", U),
    ("Noor, woman, has stitched blouses for 8 years. Family income certificate: 96000. Her son is 20.", U),
    ("Padma, woman, 41, pickle shop opening next month. Household income certificate: 110000.", I),
    ("Shanti, woman, 55, dairy for 12 years. Household income certificate: 180000.", E),
    ("Rekha, woman, 30, tutor for 3 years. Husband's salary slip shows 25000 a month.", I),
    ("Bhavani, woman, 22, candle maker for 1 year. Household income certificate: 199000.", E),
    ("Latha, woman, 59, fruit cart for 20 years. Ration card holder, income not written anywhere.", U),
    ("Farida, woman, 39, embroidery for 5 years. Household income certificate: 240000.", I),
]
ASK = ('From the case below, copy out facts only. Reply with JSON only, this shape:\n'
       '{"woman": {"value": true, "quote": "..."}, "age": {"value": 30, "quote": "..."}, '
       '"household_income_yearly": {"value": 100000, "quote": "..."}, "years_running": {"value": 2, "quote": "..."}}\n'
       'quote must be copied exactly from the case. Use null for a fact the case does not state.\nCase: ')
# the words a quote must contain to count as evidence for that fact
ABOUT = {"woman": r"woman", "age": r"\d", "years_running": r"year|month",
         "household_income_yearly": r"(household|family)('s)? income"}


def decide(case, facts):
    """Returns (verdict, facts that were accepted)."""
    known = {}
    for name, about in ABOUT.items():
        f = facts.get(name) if isinstance(facts, dict) else None
        quote = str((f or {}).get("quote") or "") if isinstance(f, dict) else ""
        if quote and quote.lower() in case.lower() and re.search(about, quote, re.I):
            value = f.get("value")
            if name == "woman":
                known[name] = str(value).lower() == "true"
            else:
                number = re.sub(r"[,\s]", "", str(value))
                if re.fullmatch(r"\d+(\.\d+)?", number) and number.split(".")[0] in re.sub(r",", "", quote):
                    known[name] = float(number)
    passes = {"woman": lambda v: v, "age": lambda v: 18 <= v <= 59,
              "household_income_yearly": lambda v: v < 200000, "years_running": lambda v: v >= 1}
    if any(not passes[k](v) for k, v in known.items()):
        return I, known
    return (E if len(known) == len(passes) else U), known


def last_word(text):
    found = re.findall(r"\b(UNDETERMINED|INELIGIBLE|ELIGIBLE)\b", re.sub(r"(?s)<think>.*?</think>", "", text).upper())
    return found[-1] if found else None


def one(model, case):
    ask = lambda s: chat(model, [{"role": "user", "content": s}]).get("content") or ""
    direct = last_word(ask("You check scheme eligibility. Use only the facts given; never assume. " + RULE +
                           " Explain briefly, then end with one word: ELIGIBLE, INELIGIBLE or UNDETERMINED.\n" + case))
    found = re.search(r"\{.*\}", ask(ASK + case), re.S)
    try:
        facts = json.loads(found.group(0)) if found else {}
    except json.JSONDecodeError:
        facts = {}
    verdict, known = decide(case, facts)
    return {"direct": direct, "checked": verdict, "evidence": known}


def summary(rows):
    out = {}
    for which in ("earlier", "fresh"):
        s = [r for r in rows if r["set"] == which]
        unsure = [r for r in s if r["truth"] == U]
        out[which] = {"cases": len(s), **{f"{m}_right": sum(r[m] == r["truth"] for r in s) for m in ("direct", "checked")},
                      "unsure_cases": len(unsure),
                      **{f"{m}_assumed": sum(r[m] != U for r in unsure) for m in ("direct", "checked")}}
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="ollama:llama3.2")
    model = p.parse_args().model
    path = ROOT / f"results/judge-{model.replace(':', '-').replace('/', '-')}.json"
    rows = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    done = {r["case"] for r in rows}
    for which, cases in (("earlier", EARLIER), ("fresh", FRESH)):
        for case, truth in cases:
            if case not in done:
                rows.append({"set": which, "case": case, "truth": truth, **one(model, case)})
                path.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(model, json.dumps(summary(rows)))


if __name__ == "__main__":
    main()
