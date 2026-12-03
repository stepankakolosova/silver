# unasked

A reference implementation of the **Silver Specification v0.8**, a behavioural
conformance specification for proactive AI: systems that speak to a person who
has not asked them to.

`unasked` is the part that stands between "the agent has something to say" and
"the agent says it". You hand it a candidate. It decides whether the agent may
ask for the person's attention, asks once, waits for a grant, and holds the
agent to the rules afterwards. If anything is unclear or broken, it stays silent.

It does not generate candidates, synthesise speech or understand conversation.
Those are yours. It is the gate, not the agent.

## Status

Version 1.0.0. The public API is listed in `docs/API.md` and will not change
incompatibly before 2.0.0. Written against the Silver Specification v0.8
(73 requirements).

- Run `pytest` to check the test suite yourself.
- `docs/TRACEABILITY.md` maps every requirement to the tests that exercise it.
  Requirements without a test say why (most concern the content of an utterance,
  which code cannot judge).
- The SDK was used in a moderated pilot study with three participants.
- The device link (`DeviceLink`) is experimental and has been tested only against
  a simulated device.

Passing tests show the software does what the requirements say. They do not show
that the requirements protect anyone's autonomy. That is a research question.

## Try it

    pip install -e .            # or just run from the folder, there are no dependencies
    python examples/simulate.py
    pip install pytest && pytest

## The shape of it

    candidate source        (yours: a calendar, a model, a person in a Wizard of Oz study)
          |
          v
      Justifier             stages 2 to 4: Rule 7 deferral, Rule 0 authorization, Rule 3 value
          |                 has no access to the budget (4.6)
          v
      BudgetManager         stage 5: one atomic charge per event, never twice (4.1, 2.3)
          |
          v
        Agent               stages 6 to 10: summons, grant or expiry, revalidation,
          |                 one utterance, yielding, the exchange boundary
          v
       adapters             summons emitter, grant recogniser, floor recogniser, speech output
          |
          v
      your hardware         or a worn output device over a signed link (S.1), experimental

Two stores sit beside this: `RuleStore`, which only the user can change, and
`RecordStore`, which holds the recorded basis of each intervention for the user
to read.

## Minimal use

```python
from unasked import (Agent, BudgetManager, Candidate, Criterion, RecordStore,
                     Rule, RuleStore, Settings)

rules = RuleStore("rules.json")
you = rules.editor()                      # give this object to your settings UI and nothing else
you.set_settings(Settings(budget_size=3, budget_period_s=86400, summons_expiry_s=8))
you.add(Rule(
    id="trains", event_type="train",
    consequence="Silver may knock when a train you booked is about to leave.",
    criteria=(Criterion("booked", "Trains I have a ticket for", {"booked": True}),),
))

agent = Agent(rules, BudgetManager("budget.json"), RecordStore("records.jsonl"),
              summons=..., grant=..., floor=..., speech=...)   # your adapters

result = agent.propose(Candidate(
    event_id="EC 172 2026-11-12",           # identity of the event itself, stable across attempts
    event_type="train",
    occasion="booked train EC 172 leaves in 15 minutes",
    utterance="Your train leaves in fifteen minutes and the walk takes twelve.",
    attributes={"booked": True},
))
# result.status is "summoned", "deferred" or "silent"; result.clause says which requirement decided.

while agent.step().value != "idle":       # call step() every 20 to 50 ms while not idle
    ...
```

`propose` never tells you whether the person granted, refused or ignored the
summons. That is deliberate. See "What flows back" below.

## Adapters

Full reference: `docs/API.md`. Four small interfaces in `unasked/adapters.py`. Simulated versions for tests
are in `unasked/sim.py`; `DeviceLink` (experimental) implements them over a signed link to a device.

| Adapter | What it must guarantee |
| --- | --- |
| `SummonsEmitter.emit(category, intervention_id, expires_in)` | One fixed signal, no substance, no escalation (5.1, 5.8). The SDK calls it exactly once. |
| `GrantRecognizer.poll()` | `GRANT` only for an affirmative act by the user (5.2 to 5.4). Anything else, including an error, is treated as no grant, and an error is logged as a technical failure, not as the person's silence. |
| `FloorRecognizer.poll()` | `STOP`, `CLAIM`, `BACKCHANNEL`, `UNCERTAIN` or `NONE`. Everything except `NONE` and `BACKCHANNEL` makes the agent yield (6.2 to 6.5). |
| `SpeechOutput.start / is_speaking / stop` | `stop()` must stop. |

Rule 7 has no adapter interface of its own. Whatever observes the conversation
feeds a `MatterTracker`: `observe(matter_id, turn)`, `mark_resolved`,
`mark_unknown`. In a Wizard of Oz study that is a person, see
`examples/wizard_of_oz.py`.

## Three conventions the specification leaves open

These are this SDK's choices, not requirements, and are marked as such in code.

1. **When an initiation is charged.** At the attempt to emit the summons,
   atomically with the check. A failed emission is not refunded and not retried.
2. **How long records are kept.** 30 days by default (`Settings.record_retention_s`),
   deletable by the user at any time. No response outcome is ever stored.
3. **When an exchange ends.** When the user ends it, or after
   `Settings.exchange_idle_s` (default 30 s) without a user turn.

Two further behaviours you should know about: if a grant and the expiry
deadline arrive together, expiry wins. And the agent handles one intervention
at a time; a candidate proposed while another is in flight is silenced with
clause `busy`, not queued, because a queue is a deferral that ends in speech.

## What flows back, and what must not

0.4, 2.4, 2.6 and 6.9 forbid the system from learning from what a person
ignored, refused or interrupted. So:

- `propose()` returns only whether a summons went out.
- Records have no outcome field.
- There is no API that reports grants or refusals to the caller.

A study still needs to count outcomes. For that, `Agent(research_log=...)`
receives each lifecycle event. It is write-only from the SDK's side. Keeping
what it receives out of your candidate generator and out of any model's context
is your responsibility, and it is the one place this SDK cannot protect you
from yourself.

## Hardware

No hardware is part of this release. The SDK does not depend on any: you supply
the four adapters. The author's worn one-button device has been built and is being
tested. It is not part of this open release, and the SDK's device link has been
tested only against a simulated device.

## Conformance

`docs/CONFORMANCE.md` maps all 73 requirements to where this SDK meets them,
and prints the conformance claim under Profile P1. This SDK does not claim
full conformance. In short: 10 requirements
are met structurally (there is no code path that could violate them), 34 are
checked at run time, 13 depend on the adapter you plug in, 15 need your
application to do its part, and one (3.6, other people's attention) is not
addressed at all.

```python
from unasked import P1
P1.check_adapters(my_floor_recogniser)   # C.5: raises if the profile is narrower than the hardware
print(P1.claim())                        # C.1 to C.4
```

## What this SDK cannot do

- It cannot tell whether an utterance justifies itself. Rule 1 is about content.
- It cannot tell who pressed the button. 5.4 needs more than a button.
- It cannot see other people in the room. 3.6 is untouched.
- It cannot stop a second agent with its own budget from doubling the load.
- It cannot detect manipulation. A system can pass every test here and still
  steer someone with three well-chosen sentences a day.

## Licence

Code: MIT (see `LICENSE`). The Silver Specification and Rationale: CC BY 4.0.
