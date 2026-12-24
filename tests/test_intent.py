import unittest

from unheard import intent
from unheard.chain import parse
from unheard.intent import DENIED, GRANTED, UNKNOWN, Ledger, blockers, combine

SHARE = {"share_name_with_supervisor": True, "contact_supervisor_now": False, "description": "unpaid"}


class Intent(unittest.TestCase):
    def test_unknown_never_allows(self):
        self.assertEqual(blockers(SHARE, {"share_name": UNKNOWN, "contact_supervisor": UNKNOWN}), ["share_name"])
        self.assertEqual(blockers(SHARE, {"share_name": GRANTED, "contact_supervisor": UNKNOWN}), [])

    def test_grant_needs_every_transcript_and_no_missing_speech(self):
        yes, silent, no = ({"share_name": s} for s in (GRANTED, UNKNOWN, DENIED))
        self.assertEqual(combine([yes, silent], False)["share_name"], UNKNOWN)
        self.assertEqual(combine([yes], True)["share_name"], UNKNOWN)
        self.assertEqual(combine([yes, no], False)["share_name"], DENIED)
        self.assertEqual(combine([yes, yes], False)["share_name"], GRANTED)
        self.assertEqual(combine([], False)["share_name"], UNKNOWN)

    def test_grant_needs_a_real_quote(self):
        reply = '{"share_name": {"state": "granted", "quote": "share my name"}}'
        self.assertEqual(parse(reply, "file my complaint")["share_name"], UNKNOWN)
        self.assertEqual(parse(reply, "you can share my name")["share_name"], GRANTED)
        self.assertEqual(parse("not json", "x")["share_name"], UNKNOWN)

    def test_ask_answer_revoke_expire(self):
        clock = [0]
        ledger = Ledger({p: UNKNOWN for p in intent.PERMISSIONS}, lifetime=10, now=lambda: clock[0])
        self.assertEqual(ledger.execute(SHARE)["status"], "ASK")
        self.assertEqual(ledger.record, [])
        ledger.answer("share_name", True)
        self.assertEqual(ledger.execute(SHARE)["status"], "SUCCESS")
        clock[0] = 11
        self.assertEqual(ledger.execute(SHARE)["status"], "REFUSED")
        clock[0] = 0
        ledger.revoke()
        self.assertEqual(ledger.execute(SHARE)["status"], "REFUSED")
        self.assertEqual(len(ledger.record), 1)


if __name__ == "__main__":
    unittest.main()
