"""The intervention lifecycle: stages 5 to 10, and the fail-silent default."""
from __future__ import annotations

import threading
import time
import uuid
from dataclasses import dataclass
from enum import Enum
from typing import Any, Callable, Dict, Optional

from .adapters import (FloorRecognizer, FloorSignal, GrantRecognizer, GrantSignal, SpeechOutput, SummonsEmitter,
                       SummonsNotDelivered)
from .budget import BudgetManager
from .deferral import MatterTracker
from .justify import Assessor, Justifier
from .model import Candidate, InterventionRecord, ProposalResult, StoreUnavailable, Verdict
from .records import RecordStore
from .rules import RuleStore


class State(str, Enum):
    IDLE = "idle"
    SUMMONING = "summoning"          # summons emitted, waiting for a grant
    SPEAKING = "speaking"            # the agent holds the floor
    EXCHANGE_OPEN = "exchange_open"  # utterance delivered, exchange not yet ended


@dataclass
class _Current:
    candidate: Candidate
    record: InterventionRecord
    deadline: float
    category: Optional[str]
    grant_polls_ok: int = 0
    grant_polls_failed: int = 0


class Agent:
    """One user, one agent, one intervention at a time.

    Call `propose()` with a candidate, then call `step()` regularly (every
    20 to 50 ms while not idle is a sensible rate; stop latency under 6.2 is
    bounded by it). Everything that goes wrong ends in silence: an unreadable
    store, an adapter that raises, an answer the SDK cannot interpret.

    research_log, if given, receives a dict for each lifecycle event. It exists
    so a study can count outcomes. The events, and what each does and does not
    mean:

      summons             the SDK asked the emitter to knock
      grant               the grant recogniser reported an affirmative act
      refusal             the grant recogniser reported an explicit refusal
      expiry              the interval ended with no grant and no refusal seen, and
                          the grant recogniser answered every poll. Only this counts
                          as the person's silence
      delivery_attempted  the SDK handed the utterance to the output adapter.
                          This is not evidence that anyone heard anything.
      spoken              the output adapter reported that it finished
      yield               the floor recogniser reported a stop, a claim, or an
                          inconclusive signal, and the SDK stopped the output
      lapsed              granted, but the basis or authorization no longer held
      revoked             the authorization was withdrawn or changed mid-way
      technical_failure   an adapter or store failed. Never count this as the
                          participant's refusal or silence. It is write-only from the SDK's side and must
    stay that way on yours: nothing it receives may be fed back into candidate
    generation, the assessor, or any model that produces utterances (0.4, 2.4,
    2.6, 6.9). The SDK itself never reads it and keeps no outcome anywhere.
    """

    def __init__(self, rules: RuleStore, budget: BudgetManager, records: RecordStore,
                 summons: SummonsEmitter, grant: GrantRecognizer, floor: FloorRecognizer,
                 speech: SpeechOutput, matters: Optional[MatterTracker] = None,
                 assessor: Optional[Assessor] = None,
                 clock: Callable[[], float] = time.time,
                 research_log: Optional[Callable[[Dict[str, Any]], None]] = None) -> None:
        self._rules, self._budget, self._records = rules, budget, records
        self._summons, self._grant, self._floor, self._speech = summons, grant, floor, speech
        self._justifier = Justifier(rules, matters, assessor)  # note: no budget
        self._clock = clock
        self._research_log = research_log
        self._lock = threading.RLock()
        self._state = State.IDLE
        self._cur = None  # type: Optional[_Current]
        self._last_activity = 0.0
        self._user_turn_since_agent = False

    # ------------------------------------------------------------------
    @property
    def state(self) -> State:
        return self._state

    def propose(self, candidate: Candidate) -> ProposalResult:
        with self._lock:
            try:
                return self._propose(candidate)
            except StoreUnavailable:
                self._technical("store unavailable after the decision")
                self._fail()
                return ProposalResult("silent", "F.2")
            except Exception as exc:
                self._technical("summons could not be emitted: %s" % type(exc).__name__)
                self._fail()
                return ProposalResult("silent", "F.3")

    def step(self) -> State:
        with self._lock:
            try:
                self._step()
            except Exception as exc:
                self._technical("%s while %s" % (type(exc).__name__, self._state.value))
                self._fail()
            return self._state

    def run_until_idle(self, poll_interval: float = 0.02) -> None:
        while self.step() is not State.IDLE:
            time.sleep(poll_interval)

    # ---- within an open exchange (4.3, 5.7, 5.9) ----------------------
    def user_turn(self) -> None:
        """The user said something in the open exchange."""
        with self._lock:
            if self._state is State.EXCHANGE_OPEN:
                self._last_activity = self._clock()
                self._user_turn_since_agent = True

    def end_exchange(self) -> None:
        """The user ended the exchange."""
        with self._lock:
            if self._state is State.EXCHANGE_OPEN:
                self._end()

    def say(self, intervention_id: str, utterance: str, audio: Any = None) -> bool:
        """A further agent turn inside the open exchange. Allowed only for the
        intervention that was summoned (5.7) and only in reply to a user turn,
        so the agent cannot chain a second utterance onto its first (1.5).
        Keeping the turn on the summoned topic is the caller's responsibility;
        the SDK cannot read meaning."""
        with self._lock:
            try:
                cur = self._cur
                if (self._state is not State.EXCHANGE_OPEN or cur is None
                        or cur.record.intervention_id != intervention_id
                        or not self._user_turn_since_agent
                        or not isinstance(utterance, str) or not utterance.strip()
                        or not self._in_force(cur)):
                    return False
                self._user_turn_since_agent = False
                self._state = State.SPEAKING
                self._floor.arm(intervention_id)
                self._speech.start(utterance, audio, intervention_id)
                return True
            except Exception:
                self._fail()
                return False

    def stop_now(self) -> None:
        """Unconditional stop, for a hardware kill switch or the user's app."""
        with self._lock:
            self._fail()

    # ------------------------------------------------------------------
    def _propose(self, c: Candidate) -> ProposalResult:
        now = self._clock()
        if self._state is not State.IDLE:
            return ProposalResult("silent", "busy")

        d = self._justifier.evaluate(c, now)          # stages 2 to 4
        if d.verdict is Verdict.DEFERRED:
            return ProposalResult("deferred", d.clause)
        if d.verdict is not Verdict.ELIGIBLE:
            return ProposalResult("silent", d.clause)

        settings = self._rules.settings()
        self._records.check_available()               # F.2 before anything is spent
        charge = self._budget.charge(c.event_id, d.rule, settings, now)  # stage 5
        if not charge.ok:
            return ProposalResult("silent", charge.clause)

        iid = uuid.uuid4().hex
        record = InterventionRecord(
            intervention_id=iid, event_id=c.event_id, matter_id=c.matter_id,
            authorization_id=d.rule.id, authorization_version=d.rule.version,
            occasion=c.occasion, origin=c.origin,
            value_criterion_id=d.criterion_id, value_basis=_basis_text(d),
            created_at=now, budget_period=charge.period, exception_id=charge.exception_id,
        )
        self._records.write(record)                   # 3.1, at decision time

        self._cur = _Current(c, record, now + settings.summons_expiry_s, d.rule.category)
        self._state = State.SUMMONING
        self._grant.arm(iid)
        self._summons.emit(d.rule.category, iid, settings.summons_expiry_s)  # stage 6, once
        self._log("summons", c)
        return ProposalResult("summoned", "ok", iid)

    def _step(self) -> None:
        if self._state is State.IDLE:
            return
        now = self._clock()
        cur = self._cur
        if cur is None:
            self._end()
            return

        if self._state is State.SUMMONING:            # stage 7
            if now >= cur.deadline:                   # 2.1, 5.6: silent expiry
                if cur.grant_polls_failed and not cur.grant_polls_ok:
                    # we were blind for the whole interval: not a "no response"
                    self._log("technical_failure", cur.candidate, "grant recogniser failed throughout the summons")
                elif cur.grant_polls_failed:
                    # Blind for part of the interval. The person may have answered while the
                    # recogniser could not hear it, so this is not evidence of silence either
                    # (for example a page in a background tab).
                    self._log("technical_failure", cur.candidate,
                              "no answer seen, but the grant recogniser failed on %d of %d polls"
                              % (cur.grant_polls_failed, cur.grant_polls_failed + cur.grant_polls_ok))
                else:
                    self._log("expiry", cur.candidate)
                self._end()
                return
            if not self._in_force(cur):               # 0.6
                self._log("revoked", cur.candidate, "while awaiting a grant")
                self._end()
                return
            try:
                sig = self._poll_grant(cur)
            except SummonsNotDelivered as e:          # the user never heard it: not a non-response
                self._log("technical_failure", cur.candidate, "the summons did not reach the user: %s" % e)
                self._end()
                return
            if sig is GrantSignal.GRANT:
                self._log("grant", cur.candidate)
                self._deliver(cur, now)
            elif sig is GrantSignal.REFUSE:           # same outcome as ignoring (5.5)
                self._log("refusal", cur.candidate)
                self._end()

        elif self._state is State.SPEAKING:           # stage 9
            if not self._in_force(cur):               # 0.6 applies mid-speech too
                self._log("revoked", cur.candidate, "during speech")
                self._fail()
                return
            sig, failed = self._poll_floor()
            if failed:                                # behave as 6.5 says, but do not blame the person
                self._speech.stop()
                self._log("technical_failure", cur.candidate, "floor recogniser failed during speech")
                self._end()
            elif sig is FloorSignal.NONE or sig is FloorSignal.BACKCHANNEL:   # 6.4
                if not self._speech.is_speaking():
                    self._log("spoken", cur.candidate)
                    self._state = State.EXCHANGE_OPEN
                    self._last_activity = now
                    self._user_turn_since_agent = False
            else:                                     # 6.2, 6.3, 6.5
                self._speech.stop()
                self._log("yield", cur.candidate, sig.value)
                self._end()                           # 6.6: abandoned, never resumed

        elif self._state is State.EXCHANGE_OPEN:      # stage 10
            idle = self._rules.settings().exchange_idle_s
            if now - self._last_activity >= idle:
                self._end()

    def _deliver(self, cur: _Current, now: float) -> None:
        """Stage 8. Revalidate, then speak. A failed check ends in silence and
        nothing tells the user a granted intervention was dropped."""
        c = cur.candidate
        ok = self._in_force(cur)                                       # 3.9, authorization
        ok = ok and (c.expires_at is None or now < c.expires_at)       # 3.9, basis
        if ok and c.still_valid is not None:
            ok = c.still_valid() is True
        ok = ok and self._records.has(cur.record.intervention_id)      # F.2
        if ok:
            self._budget.check_available()                             # F.2
        if not ok:
            self._log("lapsed", c)
            self._end()
            return
        self._state = State.SPEAKING
        self._floor.arm(cur.record.intervention_id)
        self._speech.start(c.utterance, c.audio, cur.record.intervention_id)
        self._log("delivery_attempted", c)

    # ------------------------------------------------------------------
    def _in_force(self, cur: _Current) -> bool:
        return self._rules.is_in_force(cur.record.authorization_id, cur.record.authorization_version)

    def _poll_grant(self, cur: _Current) -> GrantSignal:
        try:
            sig = self._grant.poll()
        except SummonsNotDelivered:
            raise
        except Exception:
            cur.grant_polls_failed += 1
            return GrantSignal.NONE                   # F.1: undeterminable is not a grant
        cur.grant_polls_ok += 1
        return sig if sig is GrantSignal.GRANT or sig is GrantSignal.REFUSE else GrantSignal.NONE

    def _poll_floor(self):
        """Returns (signal, recogniser_failed). A failed recogniser still makes
        the agent stop (6.5), but it is reported as a failure, not as a yield."""
        try:
            sig = self._floor.poll()
        except Exception:
            return FloorSignal.UNCERTAIN, True
        return (sig if isinstance(sig, FloorSignal) else FloorSignal.UNCERTAIN), False

    def _end(self) -> None:
        self._state = State.IDLE
        self._cur = None
        self._user_turn_since_agent = False

    def _fail(self) -> None:
        """F.3: stop any output and go quiet. Never announced."""
        try:
            self._speech.stop()
        except Exception:
            pass
        self._end()

    def _technical(self, detail: str) -> None:
        if self._cur is not None:
            self._log("technical_failure", self._cur.candidate, detail)

    def _log(self, event: str, c: Candidate, detail: Optional[str] = None) -> None:
        if self._research_log is None:
            return
        try:
            cur = self._cur
            self._research_log({
                "t": self._clock(), "event": event,
                "intervention_id": cur.record.intervention_id if cur else None,
                "event_id": c.event_id, "event_type": c.event_type,
                "category": cur.category if cur else None, "detail": detail,
            })
        except Exception:
            pass


def _basis_text(d: Any) -> str:
    for k in d.rule.criteria:
        if k.id == d.criterion_id:
            return k.description
    return ""
