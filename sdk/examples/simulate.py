"""Run the whole lifecycle on a laptop, no hardware.

    python examples/simulate.py

Walks through six situations and prints what the agent did and which clause
decided it. Time is simulated, so it finishes instantly.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from unasked import (Agent, BudgetManager, Candidate, Criterion, FloorSignal, GrantSignal,
                     RecordStore, Rule, RuleStore, Settings, State)
from unasked.sim import ScriptedFloor, ScriptedGrant, SimClock, SimSpeech, SimSummons

clock = SimClock()
rules = RuleStore()
you = rules.editor()                     # the user's hands: the only way rules change
you.set_settings(Settings(budget_size=2, budget_period_s=86400, summons_expiry_s=8))
you.add(Rule(
    id="trains", event_type="train", category="travel",
    consequence="Silver may knock when a train you hold a ticket for is about to leave.",
    criteria=(Criterion("booked", "Trains I have a ticket for", {"booked": True}),),
))

summons, grant, floor, speech = SimSummons(), ScriptedGrant(), ScriptedFloor(), SimSpeech(clock, 3.0)
log = []
agent = Agent(rules, BudgetManager(), RecordStore(), summons, grant, floor, speech,
              clock=clock, research_log=log.append)


def train(event_id, booked=True):
    return Candidate(event_id=event_id, event_type="train",
                     occasion="train %s leaves in 15 minutes" % event_id,
                     utterance="Your train leaves in fifteen minutes and the walk takes twelve.",
                     attributes={"booked": booked})


def show(title, result):
    print("\n%s\n  -> %s (decided by %s)" % (title, result.status, result.clause))


show("1. An event nobody authorised (a weather update)",
     agent.propose(Candidate("w1", "weather", "rain in an hour", "It will rain soon.")))

show("2. A train you have no ticket for", agent.propose(train("R 870", booked=False)))

r = agent.propose(train("EC 172"))
show("3. A train you booked. The agent knocks, you ignore it", r)
clock.advance(9); agent.step()
print("  8 seconds pass. State: %s. Spoken so far: %s" % (agent.state.value, speech.spoke))

show("4. The same train again, now 'more urgent'", agent.propose(train("EC 172")))

r = agent.propose(train("EC 174"))
show("5. Another booked train. The agent knocks, you grant, then you cut in", r)
grant.signal = GrantSignal.GRANT; agent.step()
print("  Speaking: %r" % speech.spoke[-1])
clock.advance(1); floor.signal = FloorSignal.STOP; agent.step()
print("  You pressed stop. State: %s. It will not resume." % agent.state.value)

show("6. A third booked train, but today's budget of 2 is spent", agent.propose(train("EC 176")))

print("\nSummonses emitted: %d. Utterances started: %d." % (len(summons.emitted), len(speech.started)))
print("Research log (write-only, for studies):", [e["event"] for e in log])
assert agent.state is State.IDLE
