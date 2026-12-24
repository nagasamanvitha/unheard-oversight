"""The Human Intent Contract: what the person asked for, as typed checks they have confirmed."""
import hashlib
import json
from dataclasses import asdict, dataclass, field

OPS = ("==", "<=", "present", "absent")


@dataclass(frozen=True)
class Requirement:
    id: str
    text: str          # read back to the person in plain words
    field: str         # field of the authoritative state, e.g. "identity_disclosed"
    op: str            # one of OPS
    value: object = None
    quote: str = ""    # the person's own words this came from
    markers: str = ""  # regex: does a later handoff still mention it?

    def __post_init__(self):
        if self.op not in OPS:
            raise ValueError(f"unknown operator {self.op!r}")


@dataclass
class Contract:
    request: str
    requirements: list = field(default_factory=list)
    confirmed: bool = False

    def digest(self):
        body = {"request": self.request, "requirements": [asdict(r) for r in self.requirements]}
        return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

    def confirm(self):
        """Call only after the person has heard or read every requirement and agreed."""
        if not self.requirements:
            raise ValueError("an empty contract cannot be confirmed")
        self.confirmed = True
        return self

    def read_back(self):
        return "\n".join(f"{i}. {r.text}" for i, r in enumerate(self.requirements, 1))
