"""Regression tests: the event ledger, the limits of a signed link, and how adapter
failures are logged. Each test reproduces a defect that was fixed."""
import json
import os
import shutil

import pytest

import device as dev
from conftest import build, train
from fakehal import FakeHAL
from unasked import (Agent, BudgetManager, Criterion, DeviceLink, FloorSignal, GrantSignal,
                     LoopbackTransport, Rule, RuleStore, Settings, State, wire)

HERE = os.path.dirname(__file__)


# ---- The event ledger outlives record retention (2.3) ---------------------------
def test_ledger_outlives_record_retention():
    w = build(period=100.0)
    w.ed.set_settings(Settings(budget_size=3, budget_period_s=100.0, summons_expiry_s=8.0,
                               record_retention_s=60.0))
    assert w.agent.propose(train("E")).status == "summoned"
    w.clock.advance(9); w.agent.step()
    w.clock.advance(3600)                       # far beyond retention
    assert w.agent.propose(train("E")).clause == "2.3"
    assert len(w.summons.emitted) == 1


def test_ledger_survives_restart(tmp_path):
    p = str(tmp_path / "budget.json")
    s = Settings(budget_size=3, budget_period_s=100.0, summons_expiry_s=8.0, record_retention_s=60.0)
    rule = Rule(id="r", event_type="t", consequence="c")
    assert BudgetManager(p).charge("E", rule, s, 1000.0).ok
    assert BudgetManager(p).charge("E", rule, s, 999999.0).clause == "2.3"


# ---- A signed link authenticates, but cannot prove the rules were checked (S.1) --

def test_signed_link_authenticates_but_device_cannot_check_the_rules():
    """Documents a limit rather than a bug. Anyone holding the key can make the
    device KNOCK without any rule being consulted; the device cannot know. What
    the device does guarantee on its own: no speech without its own button."""
    key = b"0123456789abcdef-test-key"
    hal = FakeHAL()
    core = dev.DeviceCore(hal, key)
    core.handle(wire.sign(key, {"n": 1, "c": "summon", "iid": "rogue", "cat": "", "ttl": 8}))
    assert hal.summons == [None]                # knocked: no Silver rule was checked by anyone
    core.handle(wire.sign(key, {"n": 2, "c": "speak", "iid": "rogue", "clip": "train"}))
    assert hal.played == []                     # but it will not speak without the local grant


# ---- Adapter failures are logged as technical failures, not as the person --------
def events(w):
    return [e["event"] for e in w.events]


def test_floor_recogniser_failure_is_logged_as_technical_not_as_a_yield(w):
    w.agent.propose(train())
    w.grant.signal = GrantSignal.GRANT; w.agent.step()
    w.floor.poll = lambda: 1 / 0
    w.agent.step()
    assert w.speech.stopped == 1 and w.agent.state is State.IDLE      # behaviour unchanged: it stops
    assert "yield" not in events(w) and events(w)[-1] == "technical_failure"


def test_participant_stop_is_logged_as_a_yield(w):
    w.agent.propose(train())
    w.grant.signal = GrantSignal.GRANT; w.agent.step()
    w.floor.signal = FloorSignal.STOP; w.agent.step()
    assert events(w) == ["summons", "grant", "delivery_attempted", "yield"]


def test_output_failure_at_start_is_logged_as_technical(w):
    w.speech.start = lambda *a: 1 / 0
    w.agent.propose(train())
    w.grant.signal = GrantSignal.GRANT; w.agent.step()
    assert events(w) == ["summons", "grant", "technical_failure"]
    assert w.agent.state is State.IDLE


def test_output_failure_mid_speech_is_logged_as_technical(w):
    w.agent.propose(train())
    w.grant.signal = GrantSignal.GRANT; w.agent.step()
    w.speech.is_speaking = lambda: 1 / 0
    w.agent.step()
    assert events(w)[-1] == "technical_failure" and "spoken" not in events(w)


def test_summons_emission_failure_is_logged_as_technical():
    from unasked.sim import SimSummons
    w = build(summons=SimSummons(fail=True))
    assert w.agent.propose(train()).clause == "F.3"
    assert events(w) == ["technical_failure"]


def test_blind_grant_recogniser_is_not_logged_as_no_response(w):
    """If the recogniser was failing during the whole summons, the SDK cannot
    know whether the person answered. That is not 'no response'."""
    w.agent.propose(train())
    w.grant.poll = lambda: 1 / 0
    w.agent.step()
    w.clock.advance(9); w.agent.step()
    assert events(w) == ["summons", "technical_failure"]
    assert w.speech.started == []


def test_partly_blind_grant_recogniser_is_not_logged_as_silence(w):
    """Some polls of the grant recogniser failed (for example a page in a background tab). The SDK
    could not hear an answer for part of the wait, so the expiry is a technical
    failure, not the person's silence. Nothing is spoken either way."""
    w.agent.propose(train())
    ok = {"n": 0}
    def flaky():
        ok["n"] += 1
        if ok["n"] % 10 == 0:
            raise ConnectionError("page not polling")
        return GrantSignal.NONE
    w.grant.poll = flaky
    for _ in range(40):
        w.agent.step(); w.clock.advance(0.25)
    w.clock.advance(9); w.agent.step()
    assert events(w) == ["summons", "technical_failure"]
    assert "failed on" in w.events[-1]["detail"]
    assert w.speech.started == []


def test_clean_expiry_is_still_silence(w):
    w.agent.propose(train())
    for _ in range(10):
        w.agent.step(); w.clock.advance(0.25)
    w.clock.advance(9); w.agent.step()
    assert events(w) == ["summons", "expiry"]


def test_revocation_is_logged_as_revocation_not_as_refusal_or_expiry(w):
    w.agent.propose(train())
    w.ed.revoke("trains"); w.agent.step()
    assert events(w) == ["summons", "revoked"]
    w2 = build()
    w2.agent.propose(train())
    w2.grant.signal = GrantSignal.GRANT; w2.agent.step()
    w2.ed.revoke("trains"); w2.agent.step()
    assert events(w2) == ["summons", "grant", "delivery_attempted", "revoked"]


def test_lapsed_basis_is_logged_as_lapsed(w):
    w.agent.propose(train(expires_at=w.clock() + 5))
    w.clock.advance(6)
    w.grant.signal = GrantSignal.GRANT; w.agent.step()
    assert events(w) == ["summons", "grant", "lapsed"]


def test_completed_delivery_sequence(w):
    w.agent.propose(train())
    w.grant.signal = GrantSignal.GRANT; w.agent.step()
    w.clock.advance(3.1); w.agent.step()
    assert events(w) == ["summons", "grant", "delivery_attempted", "spoken"]


def test_host_and_device_expire_independently_and_late_grant_is_dead():
    key = b"0123456789abcdef-test-key"
    w = build(expiry=7.5)                        # device ttl is rounded up to 8
    hal = FakeHAL()
    core = dev.DeviceCore(hal, key)
    link = DeviceLink(LoopbackTransport(core), key, clock=w.clock)
    agent = Agent(w.rules, w.budget, w.records, link.summons, link.grant, link.floor, link.speech, clock=w.clock)
    agent.propose(train(audio="train"))
    hal.t += 7.8; w.clock.advance(7.8)
    agent.step()                                  # host expired; device still inside its own window
    assert agent.state is State.IDLE and core.state == dev.SUMMONED
    hal.grant = True; core.tick()                 # late press on the device
    agent.step()
    assert hal.played == []                       # no speech: the host never sends it
    hal.t += 20; core.tick()
    assert core.state == dev.IDLE


# ---- Numeric ranges in user criteria -------------------------------------------
def test_criterion_numeric_range():
    from unasked import Criterion
    c = Criterion("soon", "within half an hour", {"minutes_until": {"min": 0, "max": 30}})
    assert c.matches({"minutes_until": 0}) and c.matches({"minutes_until": 30})
    assert not c.matches({"minutes_until": 31}) and not c.matches({"minutes_until": -1})
    assert not c.matches({"minutes_until": "10"}) and not c.matches({"minutes_until": True})
    assert not c.matches({}) and not Criterion("x", "", {"n": {"about": 5}}).matches({"n": 5})
    assert not Criterion("x", "", {"n": {}}).matches({"n": 5})
