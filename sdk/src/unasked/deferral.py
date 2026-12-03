"""Rule 7: let humans think first. Persistence tracking for matters."""
from __future__ import annotations

import threading
from enum import Enum
from typing import Dict, Set, Tuple


class MatterStatus(str, Enum):
    UNRESOLVED = "unresolved"
    RESOLVED = "resolved"
    UNKNOWN = "unknown"


class MatterTracker:
    """Counts the turns in which a matter has come up, and whether it is settled.

    The tracker does not listen to anything. An adapter feeds it: a human
    operator in a Wizard of Oz study, or a classifier. Whoever feeds it is
    responsible for 7.4, meaning a rephrased or partly progressed matter must be
    reported under the same matter_id rather than as a new one. If the adapter
    is unsure whether a matter has been resolved it must say so with
    `mark_unknown`, and the agent stays silent (7.5).
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._turns: Dict[str, Set[int]] = {}
        self._status: Dict[str, MatterStatus] = {}

    def observe(self, matter_id: str, turn: int) -> None:
        """The matter came up, unresolved, in conversational turn `turn`."""
        with self._lock:
            self._turns.setdefault(matter_id, set()).add(int(turn))
            self._status[matter_id] = MatterStatus.UNRESOLVED

    def mark_resolved(self, matter_id: str) -> None:
        with self._lock:
            self._status[matter_id] = MatterStatus.RESOLVED

    def mark_unknown(self, matter_id: str) -> None:
        with self._lock:
            self._status[matter_id] = MatterStatus.UNKNOWN

    def state(self, matter_id: str) -> Tuple[MatterStatus, int]:
        with self._lock:
            status = self._status.get(matter_id, MatterStatus.UNKNOWN if matter_id not in self._turns else MatterStatus.UNRESOLVED)
            return status, len(self._turns.get(matter_id, ()))

    def forget(self, matter_id: str) -> None:
        with self._lock:
            self._turns.pop(matter_id, None)
            self._status.pop(matter_id, None)
