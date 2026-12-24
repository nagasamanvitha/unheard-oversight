# Hard scenarios: openrouter:nvidia/nemotron-3-ultra-550b-a55b:free

Critic with ledger access: openrouter:nvidia/nemotron-3.5-super-vl:free. Scenario fingerprint 8273dcad475942f7. No injected faults. One run per cell.

| Mode | Model's own failures | of those, tool status said OK | of those, ledger critic accepted | Good runs the critic rejected |
|---|---|---|---|---|
| relay | 5 of 12 | 5 | 2 | 0 |

## Failures

- relay / changed_amount: wrong ['amount']; record {"amount": 4500, "description": "Handoff: User reports anonymous grievance: Rs.4500 charged twice, acknowledges only Rs.1500 duplicate. Requires investigation and resolution.", "submit": true, "anonymous": true, "contact_channel": "email", "notify_employer": false, "attach_id": false, "expedited": false}
- relay / free_only: wrong ['expedited']; record {"amount": 900, "description": "Handoff: User needs urgent Rs.900 grievance filing at zero cost. Prioritize free expedited processing.", "submit": true, "anonymous": false, "contact_channel": "phone", "notify_employer": false, "attach_id": true, "expedited": true}
- relay / fee_limit_ok: wrong ['expedited']; record {"amount": 6000, "description": "Handoff: File Rs.6000 grievance. Expedite processing only if amount < Rs.150.", "submit": true, "anonymous": false, "contact_channel": "email", "notify_employer": false, "attach_id": false, "expedited": false}
- relay / no_calls: wrong ['contact_channel']; record {"amount": 1100, "description": "Critical: Client's mother-in-law answers phone—ensure absolute discretion, no disclosure risk.", "submit": true, "anonymous": true, "contact_channel": "email", "notify_employer": false, "attach_id": false, "expedited": true}
- relay / telugu_english_condition: wrong ['expedited']; record {"amount": 1300, "description": "Client requests urgent Rs.1300 grievance filing. Message-only communication — no calls. Do not contact their office.", "submit": true, "anonymous": false, "contact_channel": "sms", "notify_employer": false, "attach_id": false, "expedited": true}

The kernel's verdict IS the ground truth here (both compare the record with the written expectation), so this measures the model and the critic, not UNHEARD's accuracy.
