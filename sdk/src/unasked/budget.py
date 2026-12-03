"""Rule 4: a finite budget of initiations, and the 2.3 ledger."""
from __future__ import annotations

import json
import math
import os
import threading
from dataclasses import dataclass
from typing import Dict, Optional

from .model import StoreUnavailable
from .rules import Rule, Settings


@dataclass(frozen=True)
class Charge:
    ok: bool
    clause: str
    period: int = -1
    exception_id: Optional[str] = None


class BudgetManager:
    """Atomic check-and-charge.

    SDK convention (the specification leaves the moment open): an initiation is
    charged when the agent attempts to emit the summons. A failed emission is
    not refunded and not retried, which 2.3 requires in any case.

    There is no method to reset, refill or raise the budget. The size and period
    come from the user's Settings on every call (4.2, 4.5). Unused initiations
    vanish at the period boundary (4.4). The ledger of summoned events is kept
    for good and grows by one short entry per summons (2.3). Rules carrying a `reserved` allocation
    are charged against that allocation instead (4.8).
    """

    def __init__(self, path: Optional[str] = None) -> None:
        self._lock = threading.Lock()
        self._path = path
        self._period = None  # type: Optional[int]
        self._used = 0
        self._reserved_used: Dict[str, int] = {}
        self._ledger: Dict[str, float] = {}
        self.available = True
        if path and os.path.exists(path):
            self._load()

    def _load(self) -> None:
        try:
            with open(self._path, "r", encoding="utf-8") as f:
                d = json.load(f)
            self._period = d["period"]
            self._used = int(d["used"])
            self._reserved_used = {k: int(v) for k, v in d.get("reserved_used", {}).items()}
            self._ledger = {k: float(v) for k, v in d.get("ledger", {}).items()}
        except Exception as exc:
            self.available = False
            raise StoreUnavailable(str(exc))

    def _save(self) -> None:
        if not self._path:
            return
        tmp = self._path + ".tmp"
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump({"period": self._period, "used": self._used,
                           "reserved_used": self._reserved_used, "ledger": self._ledger}, f)
            os.replace(tmp, self._path)
        except Exception as exc:
            raise StoreUnavailable(str(exc))

    def check_available(self) -> None:
        if not self.available:
            raise StoreUnavailable("budget state unavailable")

    @staticmethod
    def _period_index(s: Settings, now: float) -> int:
        return int(math.floor((now - s.budget_period_offset_s) / s.budget_period_s))

    def _roll(self, s: Settings, now: float) -> int:
        p = self._period_index(s, now)
        if self._period is None or p != self._period:
            self._period, self._used, self._reserved_used = p, 0, {}
        # The event ledger is never pruned. 2.3 sets no time limit on "no further
        # summons concerning the same event", so forgetting an event after the
        # record retention period would permit a repeat summons.
        return p

    def charge(self, event_id: str, rule: Rule, settings: Settings, now: float) -> Charge:
        """Charge one initiation for `event_id`, or refuse. All or nothing."""
        with self._lock:
            self.check_available()
            period = self._roll(settings, now)
            if event_id in self._ledger:
                return Charge(False, "2.3")
            exception_id = None
            if rule.reserved is not None:
                if self._reserved_used.get(rule.id, 0) >= rule.reserved:
                    return Charge(False, "4.7")
                self._reserved_used[rule.id] = self._reserved_used.get(rule.id, 0) + 1
                exception_id = rule.id
            else:
                if self._used >= settings.budget_size:
                    return Charge(False, "4.7")
                self._used += 1
            self._ledger[event_id] = now
            self._save()
            return Charge(True, "ok", period, exception_id)

    def remaining_for_user(self, settings: Settings, now: float) -> int:
        """4.9: retrievable by the user on request. Never call this to decide
        anything and never display it unprompted."""
        with self._lock:
            self.check_available()
            self._roll(settings, now)
            return max(0, settings.budget_size - self._used)
