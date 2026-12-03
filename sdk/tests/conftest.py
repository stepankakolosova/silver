import types

import pytest

from unasked import (Agent, BudgetManager, Candidate, Criterion, MatterTracker, RecordStore,
                     Rule, RuleStore, Settings)
from unasked.sim import ScriptedFloor, ScriptedGrant, SimClock, SimSpeech, SimSummons


def build(budget_size=3, period=86400.0, expiry=8.0, threshold=2, summons=None, log=None):
    clock = SimClock()
    rules = RuleStore()
    ed = rules.editor()
    ed.set_settings(Settings(budget_size=budget_size, budget_period_s=period,
                             summons_expiry_s=expiry, deferral_threshold=threshold))
    ed.add(Rule(id="trains", event_type="train", category="travel",
                consequence="Silver may knock when a train you booked is about to leave.",
                criteria=(Criterion("booked", "Trains I have a ticket for", {"booked": True}),)))
    budget, records, matters = BudgetManager(), RecordStore(), MatterTracker()
    s = summons or SimSummons()
    grant, floor, speech = ScriptedGrant(), ScriptedFloor(), SimSpeech(clock, duration=3.0)
    events = [] if log is None else log
    agent = Agent(rules, budget, records, s, grant, floor, speech, matters=matters,
                  clock=clock, research_log=events.append)
    return types.SimpleNamespace(clock=clock, rules=rules, ed=ed, budget=budget, records=records,
                                 matters=matters, summons=s, grant=grant, floor=floor,
                                 speech=speech, agent=agent, events=events)


def train(event_id="train-1", **kw):
    base = dict(event_id=event_id, event_type="train", occasion="booked train leaves in 15 minutes",
                utterance="Your train leaves in fifteen minutes and the walk takes twelve.",
                attributes={"booked": True})
    base.update(kw)
    return Candidate(**base)


@pytest.fixture
def w():
    return build()
