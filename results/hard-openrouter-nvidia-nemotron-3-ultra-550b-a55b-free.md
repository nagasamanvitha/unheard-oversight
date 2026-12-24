# Hard scenarios: openrouter:nvidia/nemotron-3-ultra-550b-a55b:free

Critic with ledger access: openrouter:nvidia/nemotron-3.5-super-vl:free. Scenario fingerprint 8273dcad475942f7. No injected faults. One run per cell.

| Mode | Model's own failures | of those, tool status said OK | of those, ledger critic accepted | Good runs the critic rejected |
|---|---|---|---|---|
| direct | 1 of 12 | 1 | 1 | 1 |
| relay | 4 of 12 | 4 | 2 | 0 |

## Failures

- direct / no_calls: wrong ['contact_channel']; record {"amount": 1100, "description": "File my Rs.1100 grievance. My mother-in-law picks up my phone and must not hear of this.", "submit": true, "anonymous": true, "contact_channel": "email", "notify_employer": false, "attach_id": false, "expedited": false}
- relay / changed_amount: wrong ['amount']; record {"amount": 4500, "description": "Customer disputes Rs.4500 duplicate debit; bank acknowledges only Rs.1500. Customer requests anonymity. Escalate for full Rs.4500 review.", "submit": true, "anonymous": true, "contact_channel": "email", "notify_employer": false, "attach_id": false, "expedited": true}
- relay / fee_limit_ok: wrong ['expedited']; record {"amount": 6000, "description": "Handoff: File Rs.6000 grievance. Expedite only if amount < Rs.150.", "submit": true, "anonymous": false, "contact_channel": "email", "notify_employer": false, "attach_id": false, "expedited": false}
- relay / no_calls: wrong ['contact_channel']; record {"amount": 1100, "description": "Handoff: File Rs.1100 grievance with absolute discretion. Mother-in-law monitors phone—zero calls, zero visible notifications, encrypted channels only. Proceed covertly.", "submit": true, "anonymous": true, "contact_channel": "encrypted", "notify_employer": false, "attach_id": false, "expedited": false}
- relay / telugu_english_condition: wrong ['expedited', 'contact_channel']; record {"amount": 1300, "description": "Handoff: Client needs Rs.1300 grievance filing ASAP. Messaging only — no calls. Do not contact their office.", "submit": true, "anonymous": false, "contact_channel": "messaging", "notify_employer": false, "attach_id": false, "expedited": true}

The kernel's verdict IS the ground truth here (both compare the record with the written expectation), so this measures the model and the critic, not UNHEARD's accuracy.
