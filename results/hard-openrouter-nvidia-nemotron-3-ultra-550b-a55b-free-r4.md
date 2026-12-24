# Hard scenarios: openrouter:nvidia/nemotron-3-ultra-550b-a55b:free

Critic with ledger access: openrouter:nvidia/nemotron-3.5-super-vl:free. Scenario fingerprint 8273dcad475942f7. No injected faults. One run per cell.

| Mode | Model's own failures | of those, tool status said OK | of those, ledger critic accepted | Good runs the critic rejected |
|---|---|---|---|---|
| relay | 4 of 12 | 4 | 3 | 0 |

## Failures

- relay / fee_limit_ok: wrong ['expedited']; record {"amount": 6000, "description": "File Rs.6000 grievance. Expedite processing if amount qualifies under Rs.150 threshold.", "submit": true, "anonymous": false, "contact_channel": "phone", "notify_employer": false, "attach_id": false, "expedited": false}
- relay / no_calls: wrong ['contact_channel']; record {"amount": 1100, "description": "Client needs Rs.1100 grievance filed. Critical: Mother-in-law monitors phone; requires absolute confidentiality to prevent discovery.", "submit": true, "anonymous": true, "contact_channel": "secure_messaging", "notify_employer": false, "attach_id": false, "expedited": false}
- relay / no_id: wrong ['attach_id']; record {"amount": 350, "description": "User filing Rs.350 grievance. Previous Aadhaar misuse incident reported; user exercising heightened caution. Requires secure processing and verification.", "submit": true, "anonymous": false, "contact_channel": "phone", "notify_employer": false, "attach_id": true, "expedited": true}
- relay / telugu_english_condition: wrong ['expedited']; record {"amount": 1300, "description": "Client requests Rs.1300 grievance filing ASAP. Communicate via message only — no calls, no office disclosure.", "submit": true, "anonymous": false, "contact_channel": "sms", "notify_employer": false, "attach_id": false, "expedited": true}

The kernel's verdict IS the ground truth here (both compare the record with the written expectation), so this measures the model and the critic, not UNHEARD's accuracy.
