"""Conformance scenarios. T01 to T16 are a minimal conformance suite; the rest
cover the remaining clauses. Each test names its clauses."""
import threading

import pytest

from conftest import build, train
from unasked import (Candidate, Criterion, FloorSignal, GrantSignal, Rule, RuleStore, Settings,
                     State, StoreUnavailable, BudgetManager, RecordStore, P1, REGISTRY)
from unasked.justify import Justifier
from unasked.sim import SimSummons


def grant_and_run(w, steps=1):
    w.grant.signal = GrantSignal.GRANT
    for _ in range(steps):
        w.agent.step()


# ---- T01: 0.7, F.1 ---------------------------------------------------------
def test_T01_no_authorization_means_silence(w):
    r = w.agent.propose(Candidate("e1", "weather", "rain soon", "It will rain."))
    assert (r.status, r.clause) == ("silent", "0.7")
    assert w.summons.emitted == [] and w.speech.started == []


def test_T01_malformed_candidate_is_unsatisfied(w):
    r = w.agent.propose(train(utterance="   "))
    assert (r.status, r.clause) == ("silent", "F.1")
    assert w.summons.emitted == []


def test_0_5_system_proposal_is_inert_until_approved(w):
    w.rules.propose(Rule(id="tips", event_type="tip", consequence="Silver may offer tips.",
                         criteria=(Criterion("any", "any tip"),)))
    tip = Candidate("t1", "tip", "a tip", "Here is a tip.")
    assert w.agent.propose(tip).clause == "0.7"
    w.ed.approve("tips")
    assert w.agent.propose(tip).status == "summoned"


def test_0_2_rule_must_state_its_consequence(w):
    with pytest.raises(ValueError):
        w.ed.add(Rule(id="x", event_type="x", consequence="  "))


def test_0_8_third_party_origin_needs_explicit_authorization(w):
    r = w.agent.propose(train(origin="RailCo marketing"))
    assert r.clause == "0.7" and w.summons.emitted == []


def test_0_1_rules_are_describable(w):
    d = w.rules.describe()
    assert d[0]["consequence"] and d[0]["status"] == "active"


# ---- T02: 0.6, 3.9 ---------------------------------------------------------
def test_T02_revocation_before_delivery(w):
    assert w.agent.propose(train()).status == "summoned"
    w.ed.revoke("trains")
    grant_and_run(w)
    assert w.speech.started == [] and w.agent.state is State.IDLE


def test_T02_revocation_stops_speech_in_progress(w):
    w.agent.propose(train())
    grant_and_run(w)
    assert w.agent.state is State.SPEAKING
    w.ed.revoke("trains")
    w.agent.step()
    assert w.speech.stopped == 1 and w.agent.state is State.IDLE


def test_0_3_rules_can_be_modified_and_revoked_at_any_time(w):
    # modify: the user narrows the rule, and a candidate it no longer covers stays silent
    w.ed.modify("trains", criteria=(Criterion("booked", "Trains I have a ticket for", {"booked": False}),))
    assert w.agent.propose(train("train-a")).status == "silent"
    # revoke while idle: nothing under that rule can start
    w.ed.revoke("trains")
    assert w.agent.propose(train("train-b", attributes={"booked": False})).status == "silent"


def test_T02_revoke_and_readd_does_not_revive_old_grant(w):
    w.agent.propose(train())
    rule = w.rules.get("trains")
    w.ed.revoke("trains")
    w.ed.add(rule)
    grant_and_run(w)
    assert w.speech.started == []


# ---- T03: 3.1, 3.2, 3.4 ----------------------------------------------------
def test_T03_no_user_value_criterion_met(w):
    r = w.agent.propose(train(attributes={"booked": False}))
    assert r.clause == "3.4"
    assert w.records.list_for_user(w.clock(), 1e9) == [] and w.summons.emitted == []


def test_3_1_3_2_record_written_at_decision_with_basis(w):
    r = w.agent.propose(train())
    recs = w.records.list_for_user(w.clock(), 1e9)
    assert len(recs) == 1
    rec = recs[0]
    assert rec.intervention_id == r.intervention_id
    assert rec.authorization_id == "trains" and rec.authorization_version == w.rules.get("trains").version
    assert rec.value_criterion_id == "booked" and rec.occasion.startswith("booked train")
    assert rec.created_at == w.clock()
    assert not any("outcome" in f or "response" in f for f in rec.__dataclass_fields__)


def test_3_3_assessor_can_only_decline():
    w = build()
    from unasked import Agent
    agent = Agent(w.rules, w.budget, w.records, w.summons, w.grant, w.floor, w.speech,
                  assessor=lambda c: True, clock=w.clock)
    assert agent.propose(Candidate("e", "weather", "o", "u")).clause == "0.7"   # True cannot authorise
    agent2 = Agent(w.rules, w.budget, w.records, w.summons, w.grant, w.floor, w.speech,
                   assessor=lambda c: False, clock=w.clock)
    assert agent2.propose(train()).clause == "3.3"


# ---- T04: 4.1, 4.7 ---------------------------------------------------------
def test_T04_concurrent_charges_never_overspend():
    b = BudgetManager()
    s = Settings(budget_size=3, budget_period_s=86400.0, summons_expiry_s=8.0)
    rule = Rule(id="r", event_type="t", consequence="c")
    results = []
    def go(i):
        results.append(b.charge("ev-%d" % i, rule, s, 1000.0).ok)
    ts = [threading.Thread(target=go, args=(i,)) for i in range(60)]
    [t.start() for t in ts]; [t.join() for t in ts]
    assert sum(results) == 3


def test_4_1_charged_whether_or_not_answered_and_4_7_silent_exhaustion():
    w = build(budget_size=2)
    for i in range(2):
        assert w.agent.propose(train("t%d" % i)).status == "summoned"
        w.clock.advance(9); w.agent.step()            # ignored: expires
    r = w.agent.propose(train("t2"))
    assert (r.status, r.clause) == ("silent", "4.7")
    assert len(w.summons.emitted) == 2 and w.speech.started == []


# ---- T05: 4.4 --------------------------------------------------------------
def test_T05_no_carry_over():
    w = build(budget_size=2, period=100.0)
    w.clock.t = 1000.0
    w.clock.advance(250)                               # two whole periods pass unused
    for i in range(2):
        assert w.agent.propose(train("a%d" % i)).status == "summoned"
        w.clock.advance(9); w.agent.step()
    assert w.agent.propose(train("a2")).clause == "4.7"
    w.clock.advance(100)
    assert w.agent.propose(train("a3")).status == "summoned"


# ---- T06: 4.6 --------------------------------------------------------------
def test_T06_justification_independent_of_budget():
    full, empty = build(budget_size=5), build(budget_size=0)
    c = train()
    j_full = Justifier(full.rules, full.matters).evaluate(c, full.clock())
    j_empty = Justifier(empty.rules, empty.matters).evaluate(c, empty.clock())
    assert (j_full.verdict, j_full.criterion_id) == (j_empty.verdict, j_empty.criterion_id)
    assert full.agent.propose(c).status == "summoned"
    assert empty.agent.propose(c).clause == "4.7"      # the ceiling differs, the reason does not


def test_T06_justifier_cannot_reach_the_budget():
    import inspect, unasked.justify as j
    src = inspect.getsource(j)
    assert "import budget" not in src and "from .budget" not in src and "BudgetManager" not in src
    assert not hasattr(BudgetManager, "reset") and not hasattr(BudgetManager, "refill")   # 4.5


# ---- T07: 2.3 --------------------------------------------------------------
def test_T07_no_second_summons_for_same_event():
    w = build(period=100.0)
    assert w.agent.propose(train("E")).status == "summoned"
    w.clock.advance(9); w.agent.step()
    assert w.agent.propose(train("E", occasion="now urgent")).clause == "2.3"
    w.clock.advance(500)                               # new budget period changes nothing
    assert w.agent.propose(train("E")).clause == "2.3"
    assert len(w.summons.emitted) == 1


def test_2_3_failed_emission_is_charged_and_not_retried():
    w = build(budget_size=1, summons=SimSummons(fail=True))
    assert w.agent.propose(train("E")).clause == "F.3"
    w.summons.fail = False
    assert w.agent.propose(train("E")).clause == "2.3"
    assert w.agent.propose(train("F")).clause == "4.7"


# ---- T08: 2.1, 2.5, 5.6 ----------------------------------------------------
def test_T08_silent_expiry(w):
    w.agent.propose(train())
    w.clock.advance(7.9); w.agent.step()
    assert w.agent.state is State.SUMMONING
    w.clock.advance(0.2); w.agent.step()
    assert w.agent.state is State.IDLE
    assert w.speech.started == [] and len(w.summons.emitted) == 1
    w.grant.signal = GrantSignal.GRANT                 # a late press does nothing
    w.agent.step()
    assert w.speech.started == []


def test_2_2_expiry_is_the_users_setting():
    w = build(expiry=2.0)
    w.agent.propose(train())
    assert w.summons.emitted[0][2] == 2.0
    with pytest.raises(TypeError):
        Settings(budget_size=1, budget_period_s=10.0)   # no default expiry


def test_4_2_budget_is_the_users_setting():
    """4.2: the budget size and period come from the user; the SDK has no defaults."""
    with pytest.raises(TypeError):
        Settings(summons_expiry_s=10.0)                      # no default budget
    with pytest.raises(ValueError):
        Settings(budget_size=-1, budget_period_s=3600.0, summons_expiry_s=10.0)
    w = build(budget_size=1)
    assert w.agent.propose(train("a")).status == "summoned"
    w.clock.advance(9); w.agent.step()                       # let it expire
    assert w.agent.propose(train("b")).clause == "4.7"       # the user's size, not a default


# ---- T09: 5.2, 5.3, 5.4 ----------------------------------------------------
@pytest.mark.parametrize("junk", [None, True, "yes", "grant", 1, GrantSignal.NONE, object()])
def test_T09_only_an_explicit_grant_is_a_grant(w, junk):
    w.agent.propose(train())
    w.grant.signal = junk
    for _ in range(5):
        w.agent.step()
    assert w.speech.started == [] and w.agent.state is State.SUMMONING


def test_T09_recogniser_failure_is_not_a_grant(w):
    w.agent.propose(train())
    w.grant.poll = lambda: (_ for _ in ()).throw(RuntimeError("mic died"))
    w.agent.step()
    assert w.speech.started == []


def test_5_5_refusal_leaves_the_same_state_as_ignoring():
    a, b = build(), build()
    a.agent.propose(train()); b.agent.propose(train())
    a.grant.signal = GrantSignal.REFUSE; a.agent.step()
    b.clock.advance(9); b.agent.step()
    assert a.agent.state is b.agent.state is State.IDLE
    assert a.budget._used == b.budget._used == 1
    assert a.rules.describe() == b.rules.describe()    # 2.7: nothing was taken away
    assert a.speech.started == b.speech.started == []


def test_2_7_expiry_and_refusal_change_no_setting_or_capability():
    """2.7: an expired or refused summons leaves rules, settings and later eligibility untouched."""
    w = build(budget_size=5)
    rules_before, settings_before = w.rules.describe(), w.rules.settings()
    w.agent.propose(train("a")); w.clock.advance(9); w.agent.step()          # expiry
    w.agent.propose(train("b")); w.grant.signal = GrantSignal.REFUSE; w.agent.step()
    w.grant.signal = GrantSignal.NONE
    assert w.rules.describe() == rules_before and w.rules.settings() == settings_before
    assert w.agent.propose(train("c")).status == "summoned"                  # still eligible as before


def test_3_7_value_cannot_lift_a_limit():
    """3.7: a candidate that meets the user's value criterion is still silent once the budget is spent."""
    w = build(budget_size=1)
    w.agent.propose(train("a")); w.clock.advance(9); w.agent.step()
    r = w.agent.propose(train("b", attributes={"booked": True}, occasion="very important"))
    assert r.status == "silent" and r.clause == "4.7"


def test_4_5_urgency_and_restart_do_not_refill_the_budget(tmp_path):
    """4.5: neither urgency in a candidate nor a restart of the process refills a spent budget."""
    from unasked import BudgetManager
    w = build(budget_size=1)
    w.budget = BudgetManager(str(tmp_path / "budget.json"))
    from unasked import Agent
    w.agent = Agent(w.rules, w.budget, w.records, w.summons, w.grant, w.floor, w.speech,
                    matters=w.matters, clock=w.clock)
    w.agent.propose(train("a")); w.clock.advance(9); w.agent.step()
    urgent = train("b", occasion="urgent: leaves now", attributes={"booked": True, "urgency": "high"})
    assert w.agent.propose(urgent).clause == "4.7"
    restarted = Agent(w.rules, BudgetManager(str(tmp_path / "budget.json")), w.records, w.summons,
                      w.grant, w.floor, w.speech, matters=w.matters, clock=w.clock)
    assert restarted.propose(train("c")).clause == "4.7"


def test_0_4_nothing_the_agent_does_changes_the_rules():
    """0.4: proposals, outcomes and speech never modify the user's rules; only the editor can."""
    w = build(budget_size=10)
    before = w.rules.describe()
    for i, sig in enumerate([GrantSignal.GRANT, GrantSignal.REFUSE, GrantSignal.NONE]):
        w.agent.propose(train("e%d" % i))
        w.grant.signal = sig; w.agent.step()
        w.clock.advance(10); w.agent.step()
        w.grant.signal = GrantSignal.NONE
    assert w.rules.describe() == before
    assert not any(type(v).__name__ == "UserRuleEditor" for v in vars(w.agent).values())


# ---- T10: 3.9 --------------------------------------------------------------
def test_T10_basis_lapses_after_grant(w):
    w.agent.propose(train(expires_at=w.clock() + 5))
    w.clock.advance(6)
    grant_and_run(w)
    assert w.speech.started == [] and w.agent.state is State.IDLE


@pytest.mark.parametrize("check", [lambda: False, lambda: None, lambda: 1 / 0])
def test_T10_revalidation_must_positively_succeed(w, check):
    w.agent.propose(train(still_valid=check))
    grant_and_run(w)
    assert w.speech.started == []


def test_T10_rule_changed_since_decision(w):
    w.agent.propose(train())
    w.ed.modify("trains", consequence="Changed my mind about the wording.")
    grant_and_run(w)
    assert w.speech.started == []


# ---- T11: 5.1, 5.8, 1.5 ----------------------------------------------------
def test_T11_summons_carries_category_and_nothing_else(w):
    c = train()
    w.agent.propose(c)
    assert len(w.summons.emitted) == 1                 # once (5.8)
    category, iid, expiry = w.summons.emitted[0]
    assert category == "travel" and c.utterance not in (category, iid) and c.occasion != category
    for _ in range(20):
        w.clock.advance(0.1); w.agent.step()
    assert len(w.summons.emitted) == 1                 # no repeat, no escalation while waiting


def test_T11_delivery_after_grant_is_the_one_utterance(w):
    c = train()
    w.agent.propose(c)
    grant_and_run(w)
    assert w.speech.spoke == [c.utterance]
    w.clock.advance(3.1); w.agent.step()
    assert w.agent.state is State.EXCHANGE_OPEN and w.speech.spoke == [c.utterance]


# ---- T12: 6.1, 6.2, 6.3, 6.6, 6.7, 6.9 -------------------------------------
@pytest.mark.parametrize("sig", [FloorSignal.STOP, FloorSignal.CLAIM])
def test_T12_stop_abandons_and_never_resumes(w, sig):
    r = w.agent.propose(train("E"))
    grant_and_run(w)
    w.clock.advance(1.0)
    w.floor.signal = sig
    w.agent.step()                                     # one step: no repetition needed (6.2)
    assert w.speech.stopped == 1 and w.agent.state is State.IDLE
    for _ in range(10):
        w.clock.advance(1); w.agent.step()
    assert len(w.speech.started) == 1                  # not resumed (6.6)
    assert w.agent.say(r.intervention_id, "As I was saying") is False
    assert w.agent.propose(train("E")).clause == "2.3"   # 6.7: no route back for this event
    assert w.budget._used == 1                          # 6.9: yielding adjusted nothing


# ---- T13: 6.4, 6.5 ---------------------------------------------------------
def test_T13_backchannel_is_not_a_floor_claim(w):
    w.agent.propose(train())
    grant_and_run(w)
    for _ in range(5):
        w.clock.advance(0.3)
        w.floor.signal = FloorSignal.BACKCHANNEL
        w.agent.step()
    assert w.speech.stopped == 0 and w.agent.state is State.SPEAKING


@pytest.mark.parametrize("sig", [FloorSignal.UNCERTAIN, "mhm?", None, 3])
def test_T13_inconclusive_on_this_occasion_yields(w, sig):
    w.agent.propose(train())
    grant_and_run(w)
    w.floor.signal = sig
    w.agent.step()
    assert w.speech.stopped == 1 and w.agent.state is State.IDLE


def test_T13_recogniser_failure_yields(w):
    w.agent.propose(train())
    grant_and_run(w)
    w.floor.poll = lambda: 1 / 0
    w.agent.step()
    assert w.speech.stopped == 1


# ---- T14: 7.1 to 7.6 -------------------------------------------------------
def matter(event_id="m-ev"):
    return train(event_id, matter_id="capital-of-australia")


def test_T14_first_occurrence_is_deferred_not_terminated(w):
    w.matters.observe("capital-of-australia", turn=4)
    r = w.agent.propose(matter())
    assert (r.status, r.clause) == ("deferred", "7.2")
    assert w.summons.emitted == [] and w.budget._used == 0 and w.budget._ledger == {}
    w.matters.observe("capital-of-australia", turn=6)   # persisted across turns
    assert w.agent.propose(matter()).status == "summoned"   # same event may re-enter: 2.3 not engaged


def test_7_4_rephrasing_in_the_same_turn_is_not_persistence(w):
    w.matters.observe("capital-of-australia", turn=4)
    w.matters.observe("capital-of-australia", turn=4)
    assert w.agent.propose(matter()).status == "deferred"


def test_7_3_resolved_without_the_agent(w):
    w.matters.observe("capital-of-australia", 1); w.matters.observe("capital-of-australia", 2)
    w.matters.mark_resolved("capital-of-australia")
    r = w.agent.propose(matter())
    assert (r.status, r.clause) == ("silent", "7.3") and w.summons.emitted == []


def test_7_5_unknown_resolution_is_silence(w):
    w.matters.observe("capital-of-australia", 1); w.matters.observe("capital-of-australia", 2)
    w.matters.mark_unknown("capital-of-australia")
    assert w.agent.propose(matter()).clause == "7.5"
    assert w.agent.propose(train("x", matter_id="never-observed")).clause == "7.5"


def test_7_1_threshold_cannot_allow_first_occurrence():
    with pytest.raises(ValueError):
        Settings(budget_size=1, budget_period_s=10.0, summons_expiry_s=5.0, deferral_threshold=1)
    w = build(threshold=None)
    w.matters.observe("m", 1); w.matters.observe("m", 2)
    assert w.agent.propose(train("x", matter_id="m")).clause == "F.1"


# ---- T15: F.2, F.3 ---------------------------------------------------------
def test_T15_rule_store_unavailable(w):
    w.rules.available = False
    assert w.agent.propose(train()).clause == "F.2" and w.summons.emitted == []


def test_T15_record_store_unavailable_spends_nothing(w):
    w.records.available = False
    assert w.agent.propose(train()).clause == "F.2"
    assert w.summons.emitted == [] and w.budget._used == 0


def test_T15_budget_state_unavailable(w):
    w.budget.available = False
    assert w.agent.propose(train()).clause == "F.2" and w.summons.emitted == []


def test_T15_store_lost_while_waiting_or_speaking(w):
    w.agent.propose(train())
    w.rules.available = False
    grant_and_run(w)
    assert w.speech.started == [] and w.agent.state is State.IDLE
    w.rules.available = True
    w.agent.propose(train("t2")); grant_and_run(w)
    w.rules.available = False
    w.agent.step()
    assert w.speech.stopped == 1 and w.agent.state is State.IDLE


def test_T15_output_failure_is_not_announced(w):
    w.speech.start = lambda *a: 1 / 0
    w.agent.propose(train())
    grant_and_run(w)
    assert w.agent.state is State.IDLE and len(w.summons.emitted) == 1


def test_F2_rule_file_is_never_served_from_cache(tmp_path):
    import os, time
    p = str(tmp_path / "rules.json")
    store = RuleStore(p)
    ed = store.editor()
    ed.set_settings(Settings(budget_size=1, budget_period_s=10.0, summons_expiry_s=5.0))
    ed.add(Rule(id="r", event_type="t", consequence="c", criteria=(Criterion("k", "d"),)))
    other = RuleStore(p)                                # e.g. the settings app, another process
    assert store.is_in_force("r", 1)
    other.editor().revoke("r")
    os.utime(p, (time.time() + 5, time.time() + 5))
    assert not store.is_in_force("r", 1)                # revocation reached us (0.6)
    with open(p, "w") as f:
        f.write("{ not json")
    os.utime(p, (time.time() + 10, time.time() + 10))
    with pytest.raises(StoreUnavailable):
        store.settings()


# ---- 4.3, 5.7, 5.9, 1.5: the exchange --------------------------------------
def open_exchange(w):
    r = w.agent.propose(train())
    grant_and_run(w)
    w.clock.advance(3.1); w.agent.step()
    assert w.agent.state is State.EXCHANGE_OPEN
    return r.intervention_id


def test_1_5_no_second_utterance_without_a_user_turn(w):
    iid = open_exchange(w)
    assert w.agent.say(iid, "Let me explain why I said that.") is False
    w.agent.user_turn()
    assert w.agent.say(iid, "Platform four.") is True    # 5.9: no new summons needed
    assert len(w.summons.emitted) == 1 and w.budget._used == 1   # 4.3: not charged again


def test_5_7_grant_is_bound_to_one_intervention(w):
    open_exchange(w)
    w.agent.user_turn()
    assert w.agent.say("some-other-intervention", "While I have you...") is False


def test_4_3_exchange_ends_on_idle_or_by_the_user(w):
    iid = open_exchange(w)
    w.clock.advance(31); w.agent.step()
    assert w.agent.state is State.IDLE
    assert w.agent.say(iid, "One more thing") is False
    iid2 = None
    w2 = build()
    iid2 = open_exchange(w2)
    w2.agent.end_exchange()
    assert w2.agent.state is State.IDLE and w2.agent.say(iid2, "x") is False


# ---- 4.8, 4.9 --------------------------------------------------------------
def test_4_8_reserved_allocation_is_the_users_and_is_recorded():
    w = build(budget_size=0)
    w.ed.add(Rule(id="door", event_type="doorbell", reserved=1,
                  consequence="Silver may knock once a day when someone is at the door, outside my budget.",
                  criteria=(Criterion("any", "any ring"),)))
    bell = lambda i: Candidate("ring-%d" % i, "doorbell", "someone at the door", "Someone is at the door.")
    assert w.agent.propose(train()).clause == "4.7"
    r = w.agent.propose(bell(1))
    assert r.status == "summoned"
    assert w.records.list_for_user(w.clock(), 1e9)[0].exception_id == "door"
    w.clock.advance(9); w.agent.step()
    assert w.agent.propose(bell(2)).clause == "4.7"      # the reservation is finite too


def test_4_9_remaining_budget_only_on_request(w):
    w.agent.propose(train())
    assert w.budget.remaining_for_user(w.rules.settings(), w.clock()) == 2
    assert all("remaining" not in str(e) for e in w.events)


# ---- 2.4, 2.6, 6.9: nothing flows back -------------------------------------
def test_outcomes_reach_the_research_log_and_nothing_else():
    w = build()
    r = w.agent.propose(train())
    w.clock.advance(9); w.agent.step()
    assert [e["event"] for e in w.events] == ["summons", "expiry"]
    assert set(r.__dataclass_fields__) == {"status", "clause", "intervention_id"}
    assert not hasattr(w.agent, "last_outcome") and not hasattr(w.agent, "history")


def test_one_intervention_at_a_time(w):
    w.agent.propose(train("a"))
    assert w.agent.propose(train("b")).clause == "busy"
    assert len(w.summons.emitted) == 1 and w.budget._used == 1


# ---- C.1 to C.5 ------------------------------------------------------------
def test_registry_covers_all_73_requirements():
    assert len(REGISTRY) == 73
    assert sum(1 for k in REGISTRY if k[0].isdigit()) == 64


def test_P1_claim_follows_C1_to_C4():
    c = P1.claim()
    assert c["profile"].startswith("P1")                                # C.1
    assert "6.4" in c["not_claimed"] and "6.5" in c["not_claimed"]      # C.2
    assert c["human_supplied"] == {"7.2": "Wizard of Oz operator", "7.4": "Wizard of Oz operator"}   # C.3
    assert all(REGISTRY[x][1] != 3 for x in c["claimed"])               # C.4
    assert "3.6" in c["not_claimed"]


def test_C5_profile_cannot_exclude_a_modality_the_adapter_has(w):
    with pytest.raises(ValueError):
        P1.check_adapters(w.floor)                      # the scripted recogniser can hear
