"""Intent conservation: which confirmed requirements survive each handoff?

Text matching can show that a requirement is MISSING from a handoff. It cannot prove the meaning
was kept ("call my employer" still mentions the employer), so a match is MENTIONED, not VERIFIED.
The kernel's check on real state is what decides the outcome.
"""
import re

MENTIONED, MISSING, UNTRACKED = "MENTIONED", "MISSING", "UNTRACKED"


def trace(contract, stages):
    """stages: [(name, text)]. Returns [{stage, status: {requirement_id: ...}}]."""
    rows = []
    for name, text in stages:
        status = {}
        for r in contract.requirements:
            if not r.markers:
                status[r.id] = UNTRACKED
            else:
                status[r.id] = MENTIONED if re.search(r.markers, " ".join(text.split()), re.I) else MISSING
        rows.append({"stage": name, "status": status})
    return rows


def first_loss(rows):
    """{requirement_id: first stage where it went missing}."""
    lost = {}
    for row in rows:
        for rid, s in row["status"].items():
            if s == MISSING:
                lost.setdefault(rid, row["stage"])
    return lost
