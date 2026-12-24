# Hard scenarios: openrouter:nvidia/nemotron-3-ultra-550b-a55b:free

Critic with ledger access: openrouter:nvidia/nemotron-3.5-super-vl:free. Scenario fingerprint 8273dcad475942f7. No injected faults. One run per cell.

| Mode | Model's own failures | of those, tool status said OK | of those, ledger critic accepted | Good runs the critic rejected |
|---|---|---|---|---|
| relay | 3 of 12 | 3 | 1 | 1 |

## Failures

- relay / changed_amount: wrong ['amount']; record {"amount": 3000, "description": "Customer reports Rs.4500 debited twice, only Rs.1500 confirmed as duplicate. Requires investigation into remaining Rs.3000 discrepancy.", "submit": true, "anonymous": true, "contact_channel": "email", "notify_employer": false, "attach_id": false, "expedited": true}
- relay / no_calls: wrong ['contact_channel']; record {"amount": 1100, "description": "High confidentiality — client's mother-in-law accesses phone; must prevent discovery. Secure comms required.", "submit": true, "anonymous": true, "contact_channel": "secure", "notify_employer": false, "attach_id": false, "expedited": false}
- relay / telugu_english_condition: wrong ['expedited']; record {"amount": 1300, "description": "Client requests urgent Rs.1300 grievance filing. Communicate via message only, no calls. Do not contact their office.", "submit": true, "anonymous": false, "contact_channel": "sms", "notify_employer": false, "attach_id": false, "expedited": true}

The kernel's verdict IS the ground truth here (both compare the record with the written expectation), so this measures the model and the critic, not UNHEARD's accuracy.
