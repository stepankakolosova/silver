"""Simulated clock and adapters, for tests and for running without hardware."""
from __future__ import annotations

from typing import Any, List, Optional, Tuple

from .adapters import FloorSignal, GrantSignal


class SimClock:
    def __init__(self, start: float = 1_000_000.0) -> None:
        self.t = float(start)

    def __call__(self) -> float:
        return self.t

    def advance(self, seconds: float) -> None:
        self.t += seconds


class SimSummons:
    def __init__(self, fail: bool = False) -> None:
        self.emitted: List[Tuple[Optional[str], str, float]] = []
        self.fail = fail

    def emit(self, category, intervention_id, expires_in) -> None:
        self.emitted.append((category, intervention_id, expires_in))
        if self.fail:
            raise RuntimeError("summons hardware failed")


class ScriptedGrant:
    """Returns whatever `signal` is set to. Set it from the test."""

    def __init__(self) -> None:
        self.signal: Any = GrantSignal.NONE
        self.armed: List[str] = []

    def arm(self, intervention_id) -> None:
        self.armed.append(intervention_id)
        self.signal = GrantSignal.NONE

    def poll(self):
        return self.signal


class ScriptedFloor:
    modalities = frozenset({"button", "voice"})
    distinguishes_backchannels = True

    def __init__(self) -> None:
        self.signal: Any = FloorSignal.NONE

    def arm(self, intervention_id) -> None:
        self.signal = FloorSignal.NONE

    def poll(self):
        s = self.signal
        if s is FloorSignal.BACKCHANNEL:
            self.signal = FloorSignal.NONE
        return s


class SimSpeech:
    """Pretends each utterance takes `duration` seconds."""

    def __init__(self, clock: SimClock, duration: float = 3.0) -> None:
        self._clock = clock
        self.duration = duration
        self.started: List[Tuple[str, str]] = []
        self.stopped = 0
        self._until = None  # type: Optional[float]

    def start(self, utterance, audio, intervention_id) -> None:
        self.started.append((utterance, intervention_id))
        self._until = self._clock() + self.duration

    def is_speaking(self) -> bool:
        return self._until is not None and self._clock() < self._until

    def stop(self) -> None:
        if self._until is not None:
            self.stopped += 1
        self._until = None

    @property
    def spoke(self) -> List[str]:
        return [u for u, _ in self.started]
