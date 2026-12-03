"""Core data types. Clause numbers refer to the Silver Specification v0.8."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Mapping, Optional


class StoreUnavailable(Exception):
    """A rule, record or budget store cannot be read or written (F.2)."""


class Verdict(str, Enum):
    ELIGIBLE = "eligible"   # may request the floor; nothing more
    DEFERRED = "deferred"   # Rule 7: not yet. May re-enter later, no summons was issued
    SILENT = "silent"       # lifecycle terminated in silence


@dataclass(frozen=True)
class Candidate:
    """A possible reason to initiate (lifecycle stage 1). Produced outside the SDK.

    event_id    identity of the underlying event, used for 2.3. Supply the id of
                the originating thing (message id, calendar entry id), not a fresh
                id per attempt, otherwise 2.3 cannot work.
    event_type  class of event; matched against the user's rules (0.7).
    occasion    what occasioned the intervention, in plain words (3.2).
    utterance   the single utterance that would be delivered after a grant (1.5).
    origin      on whose behalf: "agent", or the name of another party (0.8, 1.2).
    attributes  facts the user's value criteria are matched against (3.4).
    matter_id   set only when the candidate concerns something people present are
                working out themselves (Rule 7). Distinct from event_id.
    expires_at  time after which the basis no longer holds (3.9).
    still_valid optional re-check called immediately before delivery (3.9).
    audio       clip name or PCM bytes for output devices that cannot synthesise.
    """

    event_id: str
    event_type: str
    occasion: str
    utterance: str
    origin: str = "agent"
    attributes: Mapping[str, Any] = field(default_factory=dict)
    matter_id: Optional[str] = None
    expires_at: Optional[float] = None
    still_valid: Optional[Callable[[], bool]] = None
    audio: Optional[Any] = None


@dataclass(frozen=True)
class Decision:
    """Outcome of justification. `clause` names the requirement that decided it."""

    verdict: Verdict
    clause: str
    detail: str = ""
    rule: Any = None
    criterion_id: Optional[str] = None


@dataclass(frozen=True)
class InterventionRecord:
    """The recorded basis required by 3.1 and 3.2.

    There is deliberately no field for how the user responded. 0.4, 2.4 and 6.9
    forbid learning from responses, and the outcome field is what would turn an
    audit log into a behavioural profile.
    """

    intervention_id: str
    event_id: str
    matter_id: Optional[str]
    authorization_id: str
    authorization_version: int
    occasion: str
    origin: str
    value_criterion_id: str
    value_basis: str
    created_at: float
    budget_period: int
    exception_id: Optional[str] = None


@dataclass(frozen=True)
class ProposalResult:
    """What `Agent.propose` reports back to the candidate generator.

    Only `status` and `clause` are returned. Whether the user later granted,
    refused or ignored the summons is never reported through this channel.
    """

    status: str            # "summoned" | "deferred" | "silent"
    clause: str
    intervention_id: Optional[str] = None
