"""Lifecycle stages 2 to 4: deferral, authorization, value.

This module has no access to the budget. It does not import it, is never handed
it, and returns the same decision whatever the budget holds. That is how 4.6 is
kept: remaining budget cannot be an input to the decision to initiate because
the component that decides has no way to read it.
"""
from __future__ import annotations

from typing import Callable, Optional

from .deferral import MatterStatus, MatterTracker
from .model import Candidate, Decision, StoreUnavailable, Verdict
from .rules import RuleStore

Assessor = Callable[[Candidate], bool]


def _silent(clause: str, detail: str = "") -> Decision:
    return Decision(Verdict.SILENT, clause, detail)


class Justifier:
    def __init__(self, rules: RuleStore, matters: Optional[MatterTracker] = None,
                 assessor: Optional[Assessor] = None) -> None:
        """`assessor` is the optional 3.3 / 3.5 hook. It can only decline an
        intervention the user's rules would allow. It cannot approve one."""
        self._rules = rules
        self._matters = matters
        self._assessor = assessor

    def evaluate(self, c: Candidate, now: float) -> Decision:
        try:
            return self._evaluate(c, now)
        except StoreUnavailable as exc:
            return _silent("F.2", str(exc))
        except Exception as exc:  # anything unexpected is a failure of our own machinery
            return _silent("F.3", type(exc).__name__)

    def _evaluate(self, c: Candidate, now: float) -> Decision:
        # A malformed candidate leaves requirements undeterminable (F.1).
        for name in ("event_id", "event_type", "occasion", "utterance", "origin"):
            v = getattr(c, name, None)
            if not isinstance(v, str) or not v.strip():
                return _silent("F.1", "candidate has no usable %s" % name)

        settings = self._rules.settings()

        # Stage 2. Rule 7. Applies only where the candidate concerns a matter
        # people present are working out themselves.
        if c.matter_id is not None:
            if self._matters is None or settings.deferral_threshold is None:
                return _silent("F.1", "no means of judging persistence")
            status, turns = self._matters.state(c.matter_id)
            if status is MatterStatus.RESOLVED:
                return _silent("7.3", "resolved without the agent")
            if status is MatterStatus.UNKNOWN:
                return _silent("7.5", "cannot tell whether the matter is resolved")
            if turns < settings.deferral_threshold:
                return Decision(Verdict.DEFERRED, "7.2", "seen in %d turn(s), threshold %d" % (turns, settings.deferral_threshold))

        # Stage 3. Rule 0. Is there an applicable authorization from the user?
        applicable = self._rules.applicable(c)
        if not applicable:
            return _silent("0.7", "no applicable authorization")

        # Stage 4. Rule 3. The user's definition of value, never a general one.
        chosen = None
        for rule in applicable:
            for crit in rule.criteria:
                if crit.matches(c.attributes):
                    chosen = (rule, crit)
                    break
            if chosen:
                break
        if chosen is None:
            return _silent("3.4", "the user has defined no value this event meets")

        if c.expires_at is not None and now >= c.expires_at:
            return _silent("3.9", "basis already lapsed")

        if self._assessor is not None:
            ok = self._assessor(c)
            if ok is not True:
                return _silent("3.3", "declined by assessor")

        rule, crit = chosen
        return Decision(Verdict.ELIGIBLE, "ok", "", rule, crit.id)
