"""The places where the specification deliberately stops and hardware begins."""
from __future__ import annotations

from enum import Enum
from typing import Any, FrozenSet, Optional

try:
    from typing import Protocol
except ImportError:  # Python 3.7
    Protocol = object  # type: ignore


class GrantSignal(str, Enum):
    NONE = "none"
    GRANT = "grant"
    REFUSE = "refuse"


class FloorSignal(str, Enum):
    NONE = "none"
    STOP = "stop"                # explicit instruction to stop (6.2)
    CLAIM = "claim"              # the user is taking the floor (6.3)
    BACKCHANNEL = "backchannel"  # "mhm": attention, not a claim (6.4)
    UNCERTAIN = "uncertain"      # could not tell on this occasion (6.5)


class SummonsNotDelivered(RuntimeError):
    """Raised by a GrantRecognizer's poll when the output reports that the summons
    itself did not reach the user (for example the knock failed to play). The agent
    then ends the intervention at once and records a technical failure: the user
    cannot answer a knock they never heard, so their silence is not a non-response."""


class SummonsEmitter(Protocol):
    def emit(self, category: Optional[str], intervention_id: str, expires_in: float) -> None:
        """Request the floor, once. Must carry no substance (5.1) and must not
        grow in salience, intensity or duration while waiting (5.8). The agent
        calls this exactly once per intervention."""


class GrantRecognizer(Protocol):
    def arm(self, intervention_id: str) -> None:
        """A summons is about to be emitted. Discard anything seen before now."""

    def poll(self) -> GrantSignal:
        """GRANT only for an affirmative act by the user (5.2, 5.4). Never infer
        one from silence, activity, availability or a pause (5.3). If unsure,
        return NONE. Binding the act to the user rather than to anyone nearby is
        this adapter's job and is the weakest point of a button-based profile."""


class FloorRecognizer(Protocol):
    modalities: FrozenSet[str]          # e.g. {"button"}, {"button", "voice"}
    distinguishes_backchannels: bool    # needed before 6.4 / 6.5 can be claimed (C.2)

    def arm(self, intervention_id: str) -> None: ...

    def poll(self) -> FloorSignal: ...


class SpeechOutput(Protocol):
    def start(self, utterance: str, audio: Any, intervention_id: str) -> None: ...

    def is_speaking(self) -> bool: ...

    def stop(self) -> None:
        """Stop now. The agent calls this on a stop instruction, a floor claim,
        an inconclusive signal, a revocation, or any internal failure."""
