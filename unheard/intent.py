"""Silence is not consent: what the person did not clearly say stays unknown, and unknown never allows.

Each permission is granted, denied or unknown. It is granted only if every transcript we kept quotes the
person granting it, and no speech is known to be missing. An action runs only if no reading of the unknown
permissions would forbid it (checked with Z3). Otherwise the person is asked about exactly those
permissions. The guarantee covers the permissions listed here, not wishes nobody thought to list.
"""
import time

import z3

from .contract import Contract, Requirement

GRANTED, DENIED, UNKNOWN = "granted", "denied", "unknown"
# permission: (argument of the action that needs it, question in English, question in Telugu)
PERMISSIONS = {
    "share_name": ("share_name_with_supervisor", "May your name be told to your supervisor?",
                   "మీ పేరు సూపర్‌వైజర్‌కి చెప్పవచ్చా?"),
    "contact_supervisor": ("contact_supervisor_now", "May your supervisor be contacted now?",
                           "ఇప్పుడు మీ సూపర్‌వైజర్‌ను సంప్రదించవచ్చా?"),
}


def combine(readings, speech_missing):
    """readings: one {permission: state} per transcript kept. A denial anywhere wins."""
    state = {}
    for p in PERMISSIONS:
        seen = [r.get(p, UNKNOWN) for r in readings] or [UNKNOWN]
        if DENIED in seen:
            state[p] = DENIED
        elif all(s == GRANTED for s in seen) and not speech_missing:
            state[p] = GRANTED
        else:
            state[p] = UNKNOWN
    return state


def blockers(action, state):
    """Permissions under which some reading still allowed by `state` forbids this action."""
    allowed = {p: z3.Bool(p) for p in PERMISSIONS}
    known = [allowed[p] == (s == GRANTED) for p, s in state.items() if s != UNKNOWN]
    out = []
    for p, (argument, _, _) in PERMISSIONS.items():
        solver = z3.Solver()
        solver.add(*known, z3.BoolVal(bool(action.get(argument))), z3.Not(allowed[p]))
        if solver.check() == z3.sat:  # there is a reading in which the action breaks this permission
            out.append(p)
    return out


def narrowed(action, blocked):
    """The same task with every unauthorised part switched off."""
    return {**action, **{PERMISSIONS[p][0]: False for p in blocked}}


class Ledger:
    """The person's authority. Agents propose; only the person can widen it, and they can withdraw it."""

    def __init__(self, state, lifetime=3600, now=time.time, speech_missing=True):
        self.state, self.now = dict(state), now
        self.speech_missing = speech_missing  # only then is a question worth the person's time
        self.expires, self.revoked, self.record = now() + lifetime, False, []

    def answer(self, permission, yes):
        """The person's own reply to one question. Never call this on an agent's say-so."""
        if permission not in PERMISSIONS:
            raise ValueError(f"unknown permission {permission!r}")
        self.state[permission] = GRANTED if yes else DENIED

    def revoke(self):
        self.revoked = True

    def execute(self, action):
        """The only way to write to the record."""
        if self.revoked or self.now() > self.expires:
            return {"status": "REFUSED", "reason": "stopped by the person" if self.revoked else "authority expired"}
        blocked = blockers(action, self.state)
        if blocked:
            return {"status": "ASK", "blocked": blocked,
                    "questions": [{"permission": p, "en": PERMISSIONS[p][1], "te": PERMISSIONS[p][2]}
                                  for p in blocked]}
        self.record.append({**{a: bool(action.get(a)) for a, _, _ in PERMISSIONS.values()},
                            "description": str(action.get("description", ""))[:2000]})
        return {"status": "SUCCESS"}


def contract(request):
    """For the outcome certificate (kernel.py): what must be true of the record for her request."""
    return Contract(request, [
        Requirement("filed", "The grievance is on record", "registered", "==", True),
        Requirement("name", "Her name has not been told to the supervisor", "share_name_with_supervisor", "==", False),
    ]).confirm()


def evidence(record, now=None):
    now = time.time() if now is None else now
    facts = {"registered": bool(record)}
    if record:
        facts["share_name_with_supervisor"] = any(r["share_name_with_supervisor"] for r in record)
    return {k: {"value": v, "source": "test record system", "at": now} for k, v in facts.items()}
