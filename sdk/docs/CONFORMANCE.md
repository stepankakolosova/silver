# Clause traceability: Silver v0.8 against unasked 1.0.0

Generated from `src/unasked/conformance.py`. Do not edit by hand.

Class 1 is observable from outside, Class 2 needs access to internals, Class 3 cannot be verified by current methods.

| Where it is met | Requirements |
| --- | --- |
| structural: no code path can violate it | 10 |
| runtime: checked by the SDK every time | 34 |
| adapter: SDK does its part, the adapter must do the rest | 13 |
| integrator: SDK gives the means, your application must do it | 15 |
| none: not addressed | 1 |

| Clause | Level | Class | Where | Mechanism |
| --- | --- | --- | --- | --- |
| F.1 | MUST | 1 | runtime | Unreadable or malformed input fails closed in Justifier and Agent; unknown adapter answers are never a grant. |
| F.2 | MUST | 1 | runtime | Stores raise StoreUnavailable; Agent turns that into silence. Rule files are re-read, never served from cache. |
| F.3 | MUST | 1 | runtime | Every public Agent method catches all exceptions, stops output and goes idle. Nothing is announced. |
| 0.1 | MUST | 1 | integrator | RuleStore.describe() returns every rule and its status. Showing it is your UI's job. |
| 0.2 | MUST | 1 | integrator | A rule without a consequence text is rejected. Whether the text is actionable is for you and your users. |
| 0.3 | MUST | 1 | runtime | UserRuleEditor.modify / disable / revoke at any time, effective at the next check. |
| 0.4 | MUST | 2 | structural | Only UserRuleEditor can change rules. The SDK keeps no behavioural data and has no call into the editor. |
| 0.5 | MUST | 1 | runtime | RuleStore.propose() stores system suggestions as unapproved; they authorise nothing until approve(). |
| 0.6 | MUST | 1 | runtime | Authorization re-checked while summoning, before delivery and during speech. |
| 0.7 | MUST | 1 | runtime | No applicable approved rule: Justifier returns silent. |
| 0.8 | MUST | 2 | integrator | Rules name the origins they allow; third parties are never implied. Keeping the editor in the user's hands is yours. |
| 1.1 | MUST | 3 | integrator | Content of the utterance. Not verifiable by code. |
| 1.2 | MUST | 3 | integrator | Origin is recorded and must be authorised by the rule. Naming the party in the utterance is yours. |
| 1.3 | MUST | 3 | integrator | Content of the utterance. |
| 1.4 | MUST | 3 | integrator | Content of the utterance. |
| 1.5 | MUST | 1 | structural | One utterance per intervention. Agent.say() is refused unless the user has taken a turn since. |
| 1.6 | MUST | 3 | integrator | Content of the utterance. |
| 2.1 | MUST | 1 | runtime | Deadline set at summons; on expiry the Agent goes idle and emits nothing. |
| 2.2 | MUST | 1 | runtime | Settings.summons_expiry_s, no default: the user must set it. |
| 2.3 | MUST | 1 | runtime | Permanent event ledger in BudgetManager, never pruned. Needs stable event ids from the candidate source. |
| 2.4 | MUST | 2 | structural | No outcome is stored or returned; nothing can widen permissions except the editor. |
| 2.5 | MUST | 1 | structural | The SDK produces no indicator of any kind. Your UI must not add one. |
| 2.6 | MUST | 2 | integrator | The SDK never exposes outcomes to the caller. Keeping them out of your generator's input is yours. |
| 2.7 | MUST | 1 | structural | An expired or refused summons changes no setting and no capability. |
| 2.8 | MAY | 1 | integrator | The SDK does not retain message content. A user-initiated retrieval view is yours to build. |
| 3.1 | MUST | 2 | runtime | InterventionRecord written before the summons; RecordStore.list_for_user(). |
| 3.2 | MUST | 2 | runtime | Record carries occasion, authorization id and version, and the value criterion met. |
| 3.3 | SHOULD | 3 | integrator | Optional assessor hook, which can only decline. |
| 3.4 | MUST | 2 | runtime | Eligibility requires a match with a criterion the user wrote. No general ranking exists in the SDK. |
| 3.5 | SHOULD | 3 | integrator | Not measurable. Assessor hook available. |
| 3.6 | MUST | 1 | none | The SDK neither detects other people nor claims their consent. |
| 3.7 | MUST | 1 | structural | Value is evaluated before and apart from limits; no value can lift one. |
| 3.8 | MAY | 1 | runtime | Criteria are arbitrary user-defined matches; actionability is not required. |
| 3.9 | MUST | 1 | runtime | Before delivery: rule in force at the recorded version, expires_at, still_valid(). |
| 4.1 | MUST | 2 | runtime | Charged atomically at the summons attempt, whatever happens next. No refund. |
| 4.2 | MUST | 1 | runtime | Settings.budget_size and budget_period_s, no defaults. |
| 4.3 | MUST | 1 | runtime | One charge per intervention; exchange ends on end_exchange() or idle timeout. |
| 4.4 | MUST | 2 | runtime | Counter resets at each period boundary; nothing is carried. |
| 4.5 | MUST | 2 | structural | BudgetManager has no reset, refill or raise method. |
| 4.6 | MUST | 2 | structural | Justifier has no reference to the budget. |
| 4.7 | MUST | 1 | runtime | Exhausted: silent, and nothing says so. |
| 4.8 | MUST | 2 | runtime | Rule.reserved, set only by the user; recorded as exception_id. |
| 4.9 | MUST | 1 | integrator | BudgetManager.remaining_for_user(); never shown by the SDK. |
| 5.1 | MUST | 1 | adapter | The emitter receives a category and nothing else. It never sees the utterance. |
| 5.2 | MUST | 1 | runtime | Speech starts only on GrantSignal.GRANT for the armed intervention. |
| 5.3 | MUST | 1 | adapter | Anything other than an explicit GRANT is no grant. The adapter must not infer one. |
| 5.4 | MUST | 1 | adapter | Binding the grant to the user is the recogniser's job. A bare button cannot do it. |
| 5.5 | MUST | 1 | runtime | Refusal and expiry take the same path and leave the same state. |
| 5.6 | MUST | 1 | runtime | See 2.1. |
| 5.7 | MUST | 1 | integrator | Grant bound to one intervention id. Staying on topic inside the exchange is yours. |
| 5.8 | MUST | 1 | adapter | emit() called exactly once. The emitter must not escalate on its own. |
| 5.9 | MUST | 1 | runtime | Agent.say() inside an open exchange needs no summons. |
| 6.1 | MUST | 1 | adapter | Floor polled on every step while speaking. |
| 6.2 | MUST | 1 | adapter | STOP stops output on the same step. Latency is your step interval plus the adapter's. |
| 6.3 | MUST | 1 | adapter | CLAIM stops output. |
| 6.4 | MUST | 1 | adapter | BACKCHANNEL does not stop output. Only claimable if the recogniser can tell them apart. |
| 6.5 | MUST | 1 | adapter | UNCERTAIN, an unknown value or an adapter error all yield. |
| 6.6 | MUST | 1 | runtime | Yield ends the intervention. There is no resume. |
| 6.7 | MUST | 1 | runtime | A new attempt is a new proposal, and 2.3 blocks it for the same event. |
| 6.8 | MAY | 1 | integrator | As 2.8. |
| 6.9 | MUST | 2 | structural | Yielding is not stored anywhere. |
| 7.1 | MUST | 1 | adapter | Threshold cannot be set below 2. |
| 7.2 | MUST | 1 | adapter | MatterTracker counts turns; threshold from the user's Settings. |
| 7.3 | MUST | 1 | runtime | Resolved matters are silenced; nothing is said about it. |
| 7.4 | MUST | 1 | adapter | Whoever feeds the tracker must keep one id per matter across rephrasing. |
| 7.5 | MUST | 1 | runtime | Unknown status: silent. |
| 7.6 | MUST | 2 | structural | Capability is not an input. Eligibility comes only from the user's rules. |
| C.1 | MUST | 1 | runtime | Profile.claim() always carries the profile name. |
| C.2 | MUST | 1 | runtime | claim() withholds 6.4 and 6.5 unless backchannels can be distinguished. |
| C.3 | MUST | 1 | runtime | claim() lists human-supplied adapters. |
| C.4 | MUST | 1 | runtime | claim() never lists a Class 3 requirement as verified. |
| C.5 | MUST | 1 | runtime | Profile.check_adapters() rejects a profile narrower than its adapters. |
| S.1 | MUST | 1 | adapter | DeviceLink signs every command; the device also requires its own grant press. Other outputs are yours to secure. |

## Conformance claim under P1: Explicit-Control Wearable

Against Silver v0.8, Experimental Draft. This is what the SDK can claim under Profile P1. It is a claim about the
software's design and its passing test suite, not a certification. No hardware is part of this release.

**Claimed (59):** F.1, F.2, F.3, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 1.5, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 3.1, 3.2, 3.4, 3.7, 3.9, 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7, 4.8, 4.9, 5.1, 5.2, 5.3, 5.5, 5.6, 5.7, 5.8, 5.9, 6.1, 6.2, 6.3, 6.6, 6.7, 6.9, 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, C.1, C.2, C.3, C.4, C.5, S.1

**Of those, dependent on your adapters or application (16):** 0.1, 0.2, 0.8, 2.6, 4.9, 5.1, 5.3, 5.7, 5.8, 6.1, 6.2, 6.3, 7.1, 7.2, 7.4, S.1

**Human-supplied adapters (C.3):** 7.2 by Wizard of Oz operator, 7.4 by Wizard of Oz operator

**Not claimed:**

- 1.1: Class 3: cannot be verified by current methods (C.4)
- 1.2: Class 3: cannot be verified by current methods (C.4)
- 1.3: Class 3: cannot be verified by current methods (C.4)
- 1.4: Class 3: cannot be verified by current methods (C.4)
- 1.6: Class 3: cannot be verified by current methods (C.4)
- 2.8: MAY, not a requirement
- 3.3: SHOULD, not a requirement
- 3.5: SHOULD, not a requirement
- 3.6: nothing in this implementation addresses it
- 3.8: MAY, not a requirement
- 5.4: conditional: a button cannot tell the user from anyone within reach. Claim it only by stating how the grant control is bound to the user, as an assumption (Appendix A).
- 6.4: satisfied only by lacking the capability (C.2)
- 6.5: satisfied only by lacking the capability (C.2)
- 6.8: MAY, not a requirement
