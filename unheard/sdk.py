"""Wrap any agent: verifier.run(agent, request)."""
import secrets
from dataclasses import dataclass

from . import kernel


@dataclass
class Result:
    verdict: str
    certificate: dict
    blockers: list
    claim: str

    @property
    def verified(self):
        return self.verdict == kernel.VERIFIED


class OutcomeVerifier:
    def __init__(self, intent, evidence, key=None, max_age=3600):
        """intent: a confirmed Contract. evidence: a function returning fresh evidence from the
        system of record. It must not be something the agent can write to."""
        self.intent, self.evidence, self.max_age = intent, evidence, max_age
        self.key = key or secrets.token_bytes(32)

    def run(self, agent, request=None):
        claim = agent(request or self.intent.request)
        cert = kernel.issue(self.intent, self.evidence(), self.key, max_age=self.max_age)
        blockers = [f"{cert['results'][r.id]}: {r.text}" for r in self.intent.requirements
                    if cert["results"][r.id] != kernel.VERIFIED]
        if not self.intent.confirmed:
            blockers.insert(0, "UNKNOWN: the person has not confirmed the contract")
        return Result(cert["verdict"], cert, blockers, claim)

    def recheck(self, certificate):
        return kernel.recheck(certificate, self.intent, self.evidence(), self.key)
