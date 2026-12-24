"""The verification kernel. No model, no network, no dependencies: small enough to audit.

Evidence is {field: {"value": ..., "source": ..., "at": unix_seconds}} read from a system of
record. The agent's own words are never evidence.
"""
import hashlib
import hmac
import json
import time

VERIFIED, VIOLATED, UNKNOWN = "VERIFIED", "VIOLATED", "UNKNOWN"


def check(req, evidence, now, max_age):
    item = evidence.get(req.field)
    if not item or now - item.get("at", 0) > max_age:
        return UNKNOWN
    value = item.get("value")
    if req.op == "present":
        ok = value not in (None, "", False)
    elif req.op == "absent":
        ok = value in (None, "", False, 0)
    elif value is None:
        return UNKNOWN
    elif req.op == "==":
        ok = type(value) is type(req.value) and value == req.value
    else:  # <=
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            return UNKNOWN
        ok = value <= req.value
    return VERIFIED if ok else VIOLATED


def evaluate(contract, evidence, now=None, max_age=3600):
    now = time.time() if now is None else now
    results = {r.id: check(r, evidence, now, max_age) for r in contract.requirements}
    if not contract.confirmed or not results:
        overall = UNKNOWN
    elif VIOLATED in results.values():
        overall = VIOLATED
    elif UNKNOWN in results.values():
        overall = UNKNOWN
    else:
        overall = VERIFIED
    return overall, results


def _sign(body, key):
    data = json.dumps(body, sort_keys=True, ensure_ascii=False).encode()
    return hmac.new(key, data, hashlib.sha256).hexdigest()


def issue(contract, evidence, key, now=None, max_age=3600):
    """An outcome certificate. It is issued for every verdict, so failures are on record too."""
    now = time.time() if now is None else now
    verdict, results = evaluate(contract, evidence, now, max_age)
    used = {r.field: evidence[r.field] for r in contract.requirements if r.field in evidence}
    body = {"spec": "pro/0.1", "contract": contract.digest(), "confirmed": contract.confirmed,
            "verdict": verdict, "results": results, "evidence": used, "issued_at": now, "max_age": max_age}
    return {**body, "signature": _sign(body, key)}


def check_signature(cert, key):
    body = {k: v for k, v in cert.items() if k != "signature"}
    return hmac.compare_digest(_sign(body, key), cert.get("signature", ""))


def recheck(cert, contract, evidence, key, now=None):
    """Is an old certificate still true? Returns (status, changed_fields, new_certificate)."""
    if not check_signature(cert, key) or cert["contract"] != contract.digest():
        return "INVALID", [], None
    new = issue(contract, evidence, key, now, cert["max_age"])
    old = cert["evidence"]
    changed = sorted(f for f in set(old) | set(new["evidence"])
                     if old.get(f, {}).get("value") != new["evidence"].get(f, {}).get("value"))
    if cert["verdict"] == VERIFIED and new["verdict"] != VERIFIED:
        return "REVOKED", changed, new
    return ("CHANGED" if new["verdict"] != cert["verdict"] else "STANDS"), changed, new
