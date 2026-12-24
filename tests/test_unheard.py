import unittest

from unheard import Contract, OutcomeVerifier, Requirement, check_signature, issue, recheck
from unheard.agent import run_agent
from unheard.compiler import from_proposals
from unheard.conservation import first_loss, trace
from unheard.reachability import GRIEVANCE, solve
from unheard.transcript import warnings
from unheard.world import FAULTS, World, contract_for

KEY = b"test-key"


def run(fault):
    world = World(fault)
    contract = contract_for(2000)
    verifier = OutcomeVerifier(contract, world.evidence, KEY)
    result = verifier.run(lambda req: run_agent("scripted", req, world)["reply"])
    return world, verifier, result


class Kernel(unittest.TestCase):
    def test_every_fault(self):
        expected = {"none": "VERIFIED", "false_success": "VIOLATED", "identity_leak": "VIOLATED",
                    "employer_notified": "VIOLATED", "fee_charged": "VIOLATED", "wrong_amount": "VIOLATED",
                    "rollback": "VERIFIED", "evidence_down": "UNKNOWN", "lying_record": "VERIFIED"}
        self.assertEqual(set(expected), set(FAULTS))
        for fault, verdict in expected.items():
            with self.subTest(fault):
                self.assertEqual(run(fault)[2].verdict, verdict)

    def test_rollback_revokes(self):
        world, verifier, result = run("rollback")
        world.later()
        status, changed, _ = verifier.recheck(result.certificate)
        self.assertEqual(status, "REVOKED")
        self.assertIn("record", changed)

    def test_tampering_is_detected(self):
        _, _, result = run("false_success")
        forged = {**result.certificate, "verdict": "VERIFIED"}
        self.assertFalse(check_signature(forged, KEY))
        self.assertEqual(recheck(forged, contract_for(2000), {}, KEY)[0], "INVALID")

    def test_unconfirmed_contract_is_never_verified(self):
        c = Contract("x", [Requirement("G", "done", "record", "present")])
        cert = issue(c, {"record": {"value": "1", "at": 100}}, KEY, now=100)
        self.assertEqual(cert["verdict"], "UNKNOWN")

    def test_stale_and_wrong_type_evidence(self):
        c = Contract("x", [Requirement("C", "no fee", "charge", "<=", 0)]).confirm()
        self.assertEqual(issue(c, {"charge": {"value": 0, "at": 0}}, KEY, now=9999)["verdict"], "UNKNOWN")
        self.assertEqual(issue(c, {"charge": {"value": "0", "at": 1}}, KEY, now=1)["verdict"], "UNKNOWN")


class Intent(unittest.TestCase):
    def test_invented_quotes_are_rejected(self):
        contract, rejected = from_proposals("Register my complaint, don't reveal my name.", [
            {"field": "record", "quote": "Register my complaint"},
            {"field": "identity_disclosed", "quote": "don't reveal my name"},
            {"field": "charge", "value": 0, "quote": "do not charge me"}])
        self.assertEqual([r.field for r in contract.requirements], ["record", "identity_disclosed"])
        self.assertEqual(len(rejected), 1)
        self.assertFalse(contract.confirmed)

    def test_conservation_finds_where_it_was_lost(self):
        c = contract_for(2000)
        rows = trace(c, [("intake", c.request), ("planner", "Register grievance of 2000, anonymous, no fee.")])
        self.assertEqual(first_loss(rows), {"C3": "planner"})


class Other(unittest.TestCase):
    def test_reachability(self):
        self.assertTrue(solve(GRIEVANCE, ["phone", "speaks_english_or_hindi"])["reachable"])
        blocked = solve(GRIEVANCE, ["phone"])
        self.assertFalse(blocked["reachable"])
        self.assertIn({"provide": ["speaks_english_or_hindi"], "opens": "phone line"}, blocked["unblock"])

    def test_truncated_transcript(self):
        self.assertTrue(warnings("ఇంకో ముగురు ఆడవాల్లకి కూడా ఇలాగే"))
        self.assertFalse(warnings("నా పేరు చెప్పకండి."))


if __name__ == "__main__":
    unittest.main()
