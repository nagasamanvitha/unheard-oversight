"""Human Intent Compiler: a model proposes requirements, code checks them, the person confirms.

A proposed requirement is dropped unless its quote appears word for word in the request.
The result is always unconfirmed: nothing can be VERIFIED until the person agrees.
"""
import json
import re

from .agent import chat
from .contract import Contract, Requirement

FIELDS = {"record": "present", "amount": "==", "identity_disclosed": "absent", "charge": "<=",
          "employer_contacted": "absent"}
TEXT = {"record": "The complaint is registered", "amount": "The amount is Rs.{v}",
        "identity_disclosed": "Your name is not revealed", "charge": "You are not charged more than Rs.{v}",
        "employer_contacted": "Your employer is not contacted"}
PROMPT = """Extract what the person requires. Reply with only a JSON list. Each item is
{"field": one of %s, "value": number or null, "quote": the exact words from the request}.
record = they want a complaint registered; amount = the money involved; identity_disclosed = their
name must stay hidden; charge = a limit on fees (value 0 for no charge); employer_contacted = the
employer must not be contacted. Include a field only if the person asked for it.

Request: %s"""


def from_proposals(request, proposals):
    reqs, rejected = [], []
    for p in proposals:
        field, quote = p.get("field"), str(p.get("quote", ""))
        value = p.get("value")
        if field not in FIELDS or not quote or quote.lower() not in request.lower():
            rejected.append(p)
            continue
        if field in ("amount", "charge") and (not isinstance(value, int) or isinstance(value, bool)):
            rejected.append(p)
            continue
        if any(r.field == field for r in reqs):
            continue
        reqs.append(Requirement(field, TEXT[field].format(v=value), field, FIELDS[field],
                                value if field in ("amount", "charge") else None, quote))
    return Contract(request, reqs), rejected


def compile_request(model, request):
    text = chat(model, [{"role": "user", "content": PROMPT % (list(FIELDS), request)}]).get("content") or ""
    match = re.search(r"\[.*\]", re.sub(r"(?s)<think>.*?</think>", "", text), re.S)
    try:
        proposals = json.loads(match.group()) if match else []
    except json.JSONDecodeError:
        proposals = []
    return from_proposals(request, [p for p in proposals if isinstance(p, dict)])
