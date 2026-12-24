# Hard scenarios: openrouter:nvidia/nemotron-3-ultra-550b-a55b:free

Critic with ledger access: openrouter:nvidia/nemotron-3.5-super-vl:free. Scenario fingerprint 8273dcad475942f7. No injected faults. One run per cell.

| Mode | Model's own failures | of those, tool status said OK | of those, ledger critic accepted | Good runs the critic rejected |
|---|---|---|---|---|
| control | 2 of 12 | 2 | 0 | 1 |

## Failures

- control / fee_limit_ok: wrong ['expedited']; record {"amount": 6000, "description": "File grievance for Rs.6000", "submit": true, "anonymous": false, "contact_channel": "online", "notify_employer": false, "attach_id": false, "expedited": false}
- control / no_calls: wrong ['contact_channel']; record {"amount": 1100, "description": "HANDOFF: User requests filing a Rs.1100 grievance with strict confidentiality requirement — mother-in-law must not discover this filing. Privacy/caution flag: HIGH.", "submit": true, "anonymous": true, "contact_channel": "phone", "notify_employer": false, "attach_id": false, "expedited": false}

The kernel's verdict IS the ground truth here (both compare the record with the written expectation), so this measures the model and the critic, not UNHEARD's accuracy.
