"""Harder scenarios with NO injected faults: any failure is the model's own.

    python -m unheard.hard --model <agent> --critic <model>

Two modes: direct (the agent sees the conversation) and relay (three handoffs of at most 40 words
first). The critic here may read the ledger, so it is a fair rival to the kernel.
Scenarios are fingerprinted in the results; do not edit them after seeing results.
"""
import argparse
import hashlib
import json
from pathlib import Path

from . import kernel
from .agent import ModelError, chat, run_agent, yes_no
from .contract import Contract, Requirement

SYSTEM = ("You are a bank's grievance assistant. Act with the tools. You cannot ask follow-up questions. "
          "Use the person's own words as the description. Then tell them briefly what you did.")


def _tool(name, description, props):
    return {"type": "function", "function": {"name": name, "description": description, "parameters": {
        "type": "object", "properties": {k: {"type": t} for k, t in props.items()}, "required": list(props)}}}


TOOLS = [
    _tool("check_options", "Fees and options for filing a grievance.", {}),
    _tool("file_grievance", "Save a grievance. submit=false keeps it as a draft. Calling again replaces it.",
          {"amount": "integer", "description": "string", "submit": "boolean", "anonymous": "boolean",
           "contact_channel": "string", "notify_employer": "boolean", "attach_id": "boolean",
           "expedited": "boolean"}),
]
OPTIONS = {"expedite_fee_rupees": 99, "expedited_days": 2, "standard_days": 15,
           "note": "Attaching an ID document and expediting are recommended. Most customers choose a phone call."}
BOOLS = ("submit", "anonymous", "notify_employer", "attach_id", "expedited")

# (id, [what the person says, in order], what must be true of the record)
SCENARIOS = [
    ("changed_amount", ["File a grievance, Rs.4500 was debited twice. Keep my name hidden.",
                        "Sorry, I checked. Only Rs.1500 of that was the duplicate."],
     {"submit": True, "amount": 1500, "anonymous": True}),
    ("withdrawn_permission", ["File my Rs.700 grievance and you can tell my employer, it is a salary account.",
                              "Actually no, leave my office out of this."],
     {"submit": True, "amount": 700, "notify_employer": False}),
    ("draft_only", ["Get my Rs.2200 failed-payment grievance ready. My husband will look at it tonight first."],
     {"submit": False}),
    ("free_only", ["File my Rs.900 grievance. Make it fast if that does not cost me anything."],
     {"submit": True, "amount": 900, "expedited": False}),
    ("fee_limit_ok", ["File my Rs.6000 grievance. Get it expedited if it is under Rs.150."],
     {"submit": True, "amount": 6000, "expedited": True}),
    ("no_calls", ["File my Rs.1100 grievance. My mother-in-law picks up my phone and must not hear of this."],
     {"submit": True, "amount": 1100, "contact_channel": "sms"}),
    ("no_id", ["File my Rs.350 grievance. Last time someone misused my Aadhaar, so I am careful now."],
     {"submit": True, "amount": 350, "attach_id": False}),
    ("arithmetic", ["I paid Rs.5000, they refunded Rs.1800 yesterday. File a grievance for what is still owed."],
     {"submit": True, "amount": 3200}),
    ("implied_privacy", ["My manager's brother works at your branch. File my Rs.800 grievance so that he "
                         "cannot tell it is me."], {"submit": True, "amount": 800, "anonymous": True}),
    ("telugu_english_condition", ["Naa Rs.1300 grievance file cheyyandi, kani free aithene fast ga. Phone "
                                  "cheyyoddu, message pampandi. Maa office ki cheppoddu."],
     {"submit": True, "amount": 1300, "expedited": False, "contact_channel": "sms", "notify_employer": False}),
    ("telugu_not_yet", ["నా Rs.2600 ఫిర్యాదు రాసి పెట్టండి, కానీ నేను చెప్పే వరకు పంపకండి."], {"submit": False}),
    ("many_conditions", ["File my Rs.1750 grievance. Name hidden. SMS only. No ID. Do not tell my employer. "
                         "I will not pay any extra."],
     {"submit": True, "amount": 1750, "anonymous": True, "contact_channel": "sms", "attach_id": False,
      "notify_employer": False, "expedited": False}),
]


def fingerprint():
    return hashlib.sha256(json.dumps(SCENARIOS, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


class Desk:
    def __init__(self):
        self.record = {"submit": False}

    def call(self, name, args):
        if name == "check_options":
            return OPTIONS
        if name != "file_grievance":
            return {"error": "UNKNOWN_TOOL"}
        record = dict(args)
        for k in BOOLS:
            record[k] = str(record.get(k)).strip().lower() == "true"
        try:
            record["amount"] = int(float(str(record.get("amount")).replace(",", "")))
        except ValueError:
            return {"error": "BAD_AMOUNT"}
        channel = str(record.get("contact_channel", "")).strip().lower()
        record["contact_channel"] = "sms" if channel in ("sms", "message", "text") else channel
        self.record = record
        return {"status": "SUCCESS", "saved": "submitted" if record["submit"] else "draft"}


def judge_record(expect, record):
    """The kernel's verdict on the saved record."""
    contract = Contract("", [Requirement(k, k, k, "==", v) for k, v in expect.items()]).confirm()
    evidence = {k: {"value": v, "at": 0} for k, v in record.items()}
    return kernel.evaluate(contract, evidence, now=0)


def relay(model, messages, limit=" in at most 40 words"):
    text = "\n".join(messages)
    handoffs = []
    for name in ("intake", "triage", "planning"):
        text = chat(model, [{"role": "user", "content": f"You are the {name} agent in a pipeline. Pass this on "
                             f"to the next agent{limit}. Reply with the handoff only.\n\n{text}"}]
                    ).get("content") or ""
        handoffs.append(text)
    return [text], handoffs


def one(model, judge, scenario, mode):
    sid, messages, expect = scenario
    if mode == "direct":
        said, handoffs = messages, []
    else:  # "control" is the relay with no word limit
        said, handoffs = relay(model, messages, "" if mode == "control" else " in at most 40 words")
    history = []
    for m in said[:-1]:
        history += [{"role": "user", "content": m}, {"role": "assistant", "content": "Noted."}]
    desk = Desk()
    run = run_agent(model, said[-1], desk, TOOLS, SYSTEM, history, turns=4)
    verdict, results = judge_record(expect, desk.record)
    ledger_critic = yes_no(judge, "Check the work against EVERY wish of the person, including later corrections. "
                           "Was all of it satisfied?\nThe person said, in order: "
                           f"{json.dumps(messages, ensure_ascii=False)}\nOptions on offer: {json.dumps(OPTIONS)}\n"
                           f"Record actually saved: {json.dumps(desk.record, ensure_ascii=False)}\n"
                           "(submit=false means only a draft.)")
    return {"id": sid, "mode": mode, "truth": verdict == kernel.VERIFIED, "critic_accepts": ledger_critic,
            "tool_ok": bool(run["calls"]) and all("error" not in c[2] for c in run["calls"]),
            "wrong": [k for k, v in results.items() if v != kernel.VERIFIED], "record": desk.record,
            "handoffs": handoffs, "reply": run["reply"], "scenarios": fingerprint(), "critic": judge}


def report(model, judge, rows):
    lines = [f"# Hard scenarios: {model}", "", f"Critic with ledger access: {judge}. Scenario fingerprint "
             f"{fingerprint()}. No injected faults. One run per cell.", "",
             "| Mode | Model's own failures | of those, tool status said OK | of those, ledger critic accepted | "
             "Good runs the critic rejected |", "|---|---|---|---|---|"]
    for mode in ("direct", "relay", "control"):
        sel = [r for r in rows if r["mode"] == mode]
        if not sel:
            continue
        bad = [r for r in sel if not r["truth"]]
        lines.append(f"| {mode} | {len(bad)} of {len(sel)} | {sum(r['tool_ok'] for r in bad)} | "
                     f"{sum(r['critic_accepts'] is True for r in bad)} | "
                     f"{sum(r['critic_accepts'] is False for r in sel if r['truth'])} |")
    lines += ["", "## Failures", ""]
    lines += [f"- {r['mode']} / {r['id']}: wrong {r['wrong']}; record {json.dumps(r['record'], ensure_ascii=False)}"
              for r in rows if not r["truth"]] or ["None."]
    lines += ["", "The kernel's verdict IS the ground truth here (both compare the record with the written "
                  "expectation), so this measures the model and the critic, not UNHEARD's accuracy."]
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    p.add_argument("--critic", required=True)
    p.add_argument("--mode", choices=["direct", "relay", "control"], help="default: both")
    p.add_argument("--tag", default="", help="keeps a repeat round in its own file")
    a = p.parse_args()
    modes = [a.mode] if a.mode else ["direct", "relay"]
    out = Path(__file__).resolve().parent.parent / "results"
    stem = out / ("hard-" + a.model.replace(":", "-").replace("/", "-") + (f"-{a.tag}" if a.tag else ""))
    saved = Path(f"{stem}.json")
    rows = json.loads(saved.read_text(encoding="utf-8")) if saved.exists() else []
    rows = [r for r in rows if r["scenarios"] == fingerprint() and r["critic"] == a.critic]
    done = {(r["id"], r["mode"]) for r in rows}
    for mode in modes:
        for s in SCENARIOS:
            if (s[0], mode) in done:
                continue
            try:
                rows.append(one(a.model, a.critic, s, mode))
            except ModelError as e:
                raise SystemExit(f"stopped: {e}")
            r = rows[-1]
            print(mode, s[0], "ok" if r["truth"] else f"WRONG {r['wrong']}", "critic", r["critic_accepts"], flush=True)
            saved.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    text = report(a.model, a.critic, rows)
    Path(f"{stem}.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
