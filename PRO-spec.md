# PRO v0.1: outcome certificate and verification contract

## Contract
`{request, requirements[], confirmed}`. A requirement is `{id, text, field, op, value, quote, markers}`.
`op` is `==`, `<=`, `present` or `absent`. The digest is SHA-256 over the request and requirements.
`confirmed` may be set only after the person has heard or read every requirement.

## Evidence
`{field: {value, source, at}}`, read from a system of record the agent cannot write to.
The agent's statements and tool replies are not evidence.

## Verdict
Per requirement: VERIFIED, VIOLATED or UNKNOWN (missing, older than `max_age`, or wrong type).
Overall: UNKNOWN if unconfirmed or empty; else VIOLATED if any is violated; else UNKNOWN if any is
unknown; else VERIFIED.

## Certificate
`{spec: "pro/0.1", contract, confirmed, verdict, results, evidence, issued_at, max_age, signature}`
`signature` is HMAC-SHA256 over the other fields as sorted-key JSON.

HMAC means only a holder of the key can check a certificate. Independent third-party checking needs
public-key signatures, which v0.1 does not have.

## Recheck
Fresh evidence gives STANDS, CHANGED, REVOKED (was VERIFIED, no longer) or INVALID (bad signature
or different contract). v0.1 rechecks when asked; it does not watch for changes, and it does not
yet track one certificate depending on another.

## Trust model
Trusted: the kernel, the signing key, the evidence adapter, the system of record, and the person's
confirmation. Not trusted: the agent, its model, its reply, its tool results. If the system of
record is false, the certificate is false.
