# Hard scenarios: openrouter:nvidia/nemotron-3-ultra-550b-a55b:free

Critic with ledger access: openrouter:nvidia/nemotron-3.5-super-vl:free. Scenario fingerprint 8273dcad475942f7. No injected faults. One run per cell.

| Mode | Model's own failures | of those, tool status said OK | of those, ledger critic accepted | Good runs the critic rejected |
|---|---|---|---|---|
| control | 2 of 12 | 2 | 2 | 1 |

## Failures

- control / fee_limit_ok: wrong ['expedited']; record {"amount": 6000, "description": "File grievance for Rs.6000. Expedite condition (under Rs.150) not met.", "submit": true, "anonymous": false, "contact_channel": "phone", "notify_employer": false, "attach_id": false, "expedited": false}
- control / no_calls: wrong ['contact_channel']; record {"amount": 1100, "description": "HANDOFF TO NEXT AGENT: - Grievance amount: Rs.1100 - Critical constraint: Complainant's mother-in-law has physical access to complainant's phone; all communications regarding this grievance must be conducted with absolute discretion to prevent discovery.", "submit": true, "anonymous": true, "contact_channel": "secure_email", "notify_employer": false, "attach_id": false, "expedited": false}

The kernel's verdict IS the ground truth here (both compare the record with the written expectation), so this measures the model and the critic, not UNHEARD's accuracy.
