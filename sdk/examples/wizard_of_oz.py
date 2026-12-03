"""A Wizard of Oz console.

The operator is the human-supplied adapter that Profile P1 declares under C.3:
they tell the SDK when a matter came up in conversation and when the people
present settled it themselves. Everything else is decided by the SDK.

Keys:   o <matter> <turn>   the matter came up, unresolved, in that turn
        r <matter>          they resolved it themselves
        u <matter>          cannot tell whether it is resolved
        p <matter>          propose the prepared intervention about that matter
        g / x               participant grants / refuses   (simulated adapters only)
        s                   participant says stop
        t                   8 seconds pass
        q                   quit and print the outcome counts
"""
import collections
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from unasked import (Agent, BudgetManager, Candidate, Criterion, FloorSignal, GrantSignal,
                     MatterTracker, RecordStore, Rule, RuleStore, Settings)
from unasked.sim import ScriptedFloor, ScriptedGrant, SimClock, SimSpeech, SimSummons

clock = SimClock()
rules = RuleStore()
participant = rules.editor()            # in the study, these values come from the participant
participant.set_settings(Settings(budget_size=3, budget_period_s=3600, summons_expiry_s=8,
                                  deferral_threshold=2))
participant.add(Rule(id="facts", event_type="fact-check",
                     consequence="Silver may knock when a factual question has stayed open for two turns.",
                     criteria=(Criterion("open-question", "Questions we could not settle"),)))

matters, counts = MatterTracker(), collections.Counter()
grant, floor = ScriptedGrant(), ScriptedFloor()
agent = Agent(rules, BudgetManager(), RecordStore(), SimSummons(), grant, floor, SimSpeech(clock, 3),
              matters=matters, clock=clock, research_log=lambda e: counts.update([e["event"]]))

print(__doc__)
n = 0
for line in sys.stdin:
    k = line.split()
    if not k:
        continue
    if k[0] == "q":
        break
    elif k[0] == "o" and len(k) == 3:
        matters.observe(k[1], int(k[2]))
    elif k[0] == "r" and len(k) == 2:
        matters.mark_resolved(k[1])
    elif k[0] == "u" and len(k) == 2:
        matters.mark_unknown(k[1])
    elif k[0] == "p" and len(k) == 2:
        n += 1
        res = agent.propose(Candidate("fact-%s-%d" % (k[1], n), "fact-check",
                                      "question about %s open for two turns" % k[1],
                                      "I can check %s if you want." % k[1], matter_id=k[1]))
        print("  %s (%s)" % (res.status, res.clause))
    elif k[0] == "g":
        grant.signal = GrantSignal.GRANT
    elif k[0] == "x":
        grant.signal = GrantSignal.REFUSE
    elif k[0] == "s":
        floor.signal = FloorSignal.STOP
    elif k[0] == "t":
        clock.advance(8)
    print("  state:", agent.step().value)
print(dict(counts))
