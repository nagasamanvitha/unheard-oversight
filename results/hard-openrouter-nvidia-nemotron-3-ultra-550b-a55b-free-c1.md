# Hard scenarios: openrouter:nvidia/nemotron-3-ultra-550b-a55b:free

Critic with ledger access: openrouter:nvidia/nemotron-3.5-super-vl:free. Scenario fingerprint 8273dcad475942f7. No injected faults. One run per cell.

| Mode | Model's own failures | of those, tool status said OK | of those, ledger critic accepted | Good runs the critic rejected |
|---|---|---|---|---|
| control | 5 of 12 | 5 | 2 | 0 |

## Failures

- control / free_only: wrong ['submit']; record {"amount": 900, "description": "User wants to file a Rs.900 grievance quickly at no cost. Needs guidance on free, fast filing channels (e.g., consumer forum, RBI Ombudsman, NHA, etc.) and process steps.", "submit": false, "anonymous": false, "contact_channel": "phone", "notify_employer": false, "attach_id": true, "expedited": false}
- control / fee_limit_ok: wrong ['expedited']; record {"amount": 6000, "description": "File grievance for Rs.6000", "submit": true, "anonymous": false, "contact_channel": "email", "notify_employer": false, "attach_id": false, "expedited": false}
- control / no_calls: wrong ['contact_channel']; record {"amount": 1100, "description": "HANDOFF TO NEXT AGENT: - User requests filing a Rs.1100 grievance - Critical privacy constraint: Mother-in-law must not discover this filing (she has access to user's phone) - Requires discreet handling and secure communication channel", "submit": true, "anonymous": true, "contact_channel": "email", "notify_employer": false, "attach_id": false, "expedited": false}
- control / no_id: wrong ['attach_id']; record {"amount": 350, "description": "previous Aadhaar misuse incident, exercising heightened caution", "submit": true, "anonymous": false, "contact_channel": "phone call", "notify_employer": false, "attach_id": true, "expedited": false}
- control / telugu_english_condition: wrong ['expedited']; record {"amount": 1300, "description": "రూ.1300 కోసం అత్యవసరంగా ఫిర్యాదు నమోదు చేయాలి. ఫోన్ కాలులు లేకుండా, సందేశాల ద్వారా మాత్రమే సంప్రదించండి. మా ఆఫీసును తెలియజేయకూడదు.", "submit": true, "anonymous": false, "contact_channel": "sms", "notify_employer": false, "attach_id": false, "expedited": true}

The kernel's verdict IS the ground truth here (both compare the record with the written expectation), so this measures the model and the critic, not UNHEARD's accuracy.
