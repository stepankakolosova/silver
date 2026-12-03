# Silver

## A Behavioural Conformance Specification for Autonomy-Preserving Proactive AI

Version 0.8 · Experimental Draft · December 2026

Author: Stepanka Kolosova · Project: Silver · Companion document: [Rationale](../rationale/silver-rationale.md) (informative)

---

## Status of This Document

This is an experimental draft of the Silver Behavioural Conformance Specification. It defines normative requirements for the observable behaviour of proactive AI systems that initiate interaction without an immediate request from the person they address. Spoken interaction is the motivating case and the only one tested so far.

The word "protocol" is used for the project and in public writing about it. Technically this document specifies behaviour rather than message exchange: it defines what an implementation must and must not do, not how two systems communicate. There is no wire format and no second endpoint.

This document is normative and canonical. The companion Rationale is informative: it records the reasoning, evidence and alternatives behind each requirement, and may be revised as evidence accumulates without changing any requirement here. Where the two disagree, this document is correct.

The specification has not been standardised by any standards body and makes no claim to be an Internet Standard or an IETF RFC. It follows RFC conventions for normative language because they are precise and widely understood.

Conformance with these requirements does not establish that a system preserves human autonomy in all circumstances. The Rationale states plainly what conformance does not catch.

Requirements may change as theoretical analysis, empirical findings, implementation experience and conformance testing develop. Comments are invited through the project repository.

---

## Abstract

Proactive AI introduces a distinct interaction problem: an agent can begin an interaction without being addressed, making a claim on a person's attention and potentially shaping the course of an activity already under way. Speech makes the problem sharpest, because a spoken intervention cannot be left unread on a screen and is often audible to people who did not choose the system.

Silver specifies behavioural constraints on such initiations, with the aim of preserving human authority over whether, when, and how an artificial agent enters an interaction.

The specification sets requirements covering authority over the governing rules (Rule 0), justification of entry (Rule 1), the freedom not to respond (Rule 2), the value of an intervention weighed against its cost in attention (Rule 3), a finite budget of initiations (Rule 4), requesting and receiving the conversational floor (Rule 5), relinquishing it (Rule 6), and withholding intervention while people are still working something out for themselves (Rule 7).

**Silence is the default state**. An agent's ability to produce a useful utterance does not by itself constitute permission to deliver it, and neither does a correct prediction that the utterance would be welcome.

The document defines observable requirements and a framework for assessing conformance against them. It prescribes no hardware architecture, machine-learning model, communication format, or implementation technology.

Silver is an experimental research specification. Its requirements draw on conversation analysis, human-computer interaction research, a workshop study with 16 participants, a three-person pilot study, and design hypotheses that are identified as such in the Rationale. Whether individual requirements preserve human autonomy is a question for evaluation and is not asserted here.

---

## Licensing and citation

The Silver Specification and its companion Rationale are made available under the Creative Commons Attribution 4.0 International (CC BY 4.0) license.

Software published as part of the Silver project, including any reference implementation and conformance tooling, is distributed separately under the MIT License, as indicated in its repository.

Licensing implies no certification, endorsement, or verified conformance of any implementation.

Cite as: Kolosova, S. (2026). *Silver: A Behavioural Conformance Specification for Autonomy-Preserving Proactive AI.* Version 0.8, Experimental Draft.

---

## Document history

| Version | Date | Changes |
| --- | --- | --- |
| 0.1.0 | 5 November 2026 | First complete draft. |
| 0.8 | December 2026 | First public release. No normative requirement changed. Appendix A (non-normative) corrected: 3.6 is not claimed under Profile P1 and 5.4 is conditional; the P1 adapters are described for a single-button device. Editorial changes only elsewhere. |

Version numbers 0.2 to 0.7 were not used.

---

*Normative document. See Status of This Document above. Reasoning, evidence and alternatives live in the companion [Rationale](../rationale/silver-rationale.md). This document is canonical; where the two disagree, this one is correct.*

## Normative language

The key words MUST, MUST NOT, REQUIRED, SHOULD, SHOULD NOT, MAY and OPTIONAL in this document are to be interpreted as described in RFC 2119 and RFC 8174. They carry those meanings only when appearing in all capitals, as shown here. The same words in lower case are ordinary prose and impose no requirement.

---

## Purpose and scope

This document specifies constraints on when, how, and on whose authority a conversational agent may initiate speech to a person who has not asked it to. It governs initiation and the entry into an interaction, not conversation as such: once a person has begun an exchange, ordinary turn-taking applies and only Rules 6 and 7 continue to bear on it.

The document is modality-independent. It assumes no particular device, no particular form of summons, and no particular method of granting the floor. Speech is the motivating case and the only one tested so far, but nothing in the requirements is specific to speech: they apply to any agent-initiated claim on a person's attention, whether audible, haptic, visual, or textual.

---

## Non-goals

This specification does not attempt the following, and conformance with it implies nothing about them.

**Content.** Silver governs whether, when, and on whose authority an agent speaks. It does not govern what the agent says, beyond 1.6's prohibition on presenting inferences as established fact. Accuracy, usefulness, and tone are out of scope.

**Manipulation.** A system can satisfy every requirement in this document and still shape a person's judgement through a small number of well-placed interventions. These requirements bound how often and on whose permission an agent speaks; they do not detect influence. The Rationale states this limitation in full.

**Safety-critical and emergency alerting.** Silver does not govern alerting where delay or non-delivery risks harm, including fall detection, medical alarms, hazard and evacuation warnings, and comparable systems. Such systems are outside its scope, and an implementation MUST NOT cite this specification as grounds for withholding, delaying, or budgeting such an alert. Where one system performs both functions, the safety-critical path is out of scope and the proactive-assistant path is within it.

**Reactive interaction.** Conversation the user began is out of scope, except that Rules 6 and 7 continue to apply within it.

**Data collection, retention, and privacy.** Silver concerns claims on attention, not what a system records, keeps, or transmits. A conforming implementation may still be unacceptable on privacy grounds.

**Consent of other people present.** Rules 3.6 and 5.4 are a minimum, not a consent mechanism for everyone who can hear the agent. See the Considerations section of the Rationale.

**Measuring autonomy.** This document defines no metric for human autonomy, and conformance is not such a metric.

**Standardisation.** No standards body has reviewed or approved this document.

---

## Human autonomy and human agency

***An AI system can become better at knowing what a person needs without becoming more entitled to decide when, how, or whether to intervene.***

That sentence is the principle this document exists to implement. Every rule below is a mechanism for it; none of them is the thing itself.

**Human autonomy**, for the purposes of this specification, is a person's capacity to make and act on their own decisions, to reflect on their own preferences, and to determine when and how an AI system may take part in their activities and conversations.

**Human agency** is the related but distinct capacity to interpret a situation, exercise judgement within it, and shape its outcome. A person can retain authority over a system's permissions while losing the room to think for themselves, which is why the two terms are used separately throughout.

A proactive system respects both when it preserves meaningful human authority over its interventions, rather than treating predicted usefulness, engagement, or task success as sufficient justification for acting.

Respecting autonomy does not require eliminating assistance, preventing voluntary delegation, or minimising every interaction. A person may knowingly configure a highly talkative assistant and remain fully autonomous in doing so. What is required is that assistance stays within boundaries the person set, and that they keep real opportunities to understand, accept, refuse, and revise the system's participation.

---

## Capability, prediction, and authority

The document distinguishes three things that are routinely conflated in proactive systems:

- **Capability.** What the agent is technically able to do.
- **Prediction.** What the agent estimates would be useful, welcome, or well timed.
- **Authority.** What the agent has been permitted to do.

Capability is not authority, and prediction is not authority. An agent that can help, and that correctly predicts its help would be welcome, has established neither that it may speak nor when. This distinction is carried normatively by 0.4, 0.7, 0.8, 3.4, 4.5 and 7.6; it is stated here because those clauses are unintelligible without it.

---

## Terminology

**User.** The person whose attention the system is configured to claim, and who holds authority over its rules under Rule 0. On a worn or carried device, the user is the person wearing or carrying it.

**Other participants.** Any other person who can perceive the agent's summons or speech. Other participants hold no authority under Rule 0 and grant nothing under Rule 5. See Rules 3.6 and 5.4, and the Considerations section of the Rationale.

**Summons.** A request for the conversational floor, distinguishable from the message it would introduce. A summons is not an utterance. See Rule 5.

**Utterance.** A single spoken output by the agent after a grant. Rule 1's "first utterance" means the first utterance following the grant, never the summons.

**Turn.** A bounded period during which the agent holds the floor. One turn may contain more than one utterance.

**Intervention.** The agent's complete attempt to enter a person's activity, from candidate through summons to speech. One intervention is one initiation.

**Interruption.** Speech or a summons reaching the user while they are engaged in something else. Used descriptively in these documents; no clause turns on the word.

**Initiation.** One request for the floor, charged once against the budget under Rule 4.1 regardless of its outcome.

**Exchange.** The interaction opened by a granted summons, bounded as defined in Rule 4.3.

**Grant.** An affirmative act by the user conferring the floor for one initiation. Absence of refusal is not a grant. See Rule 5.3.

**Silence.** The absence of any agent-initiated claim on attention: no utterance, no summons, and no sound, vibration, or visible indicator originating from the agent. Silence is the system's default state. A system is silent with respect to a matter when it has produced neither a summons nor an utterance concerning it.

---

## Fail-silent default

Silence is the default state of a conforming system. Speech is the exception, and it requires an authorization that still holds at the moment of delivery.

The following requirements are normative and apply across all rules. They are identified with an F prefix to keep them distinct from the rule clauses.

**F.1** Where the agent cannot determine whether a requirement of this specification is satisfied, it MUST treat that requirement as unsatisfied.

**F.2** Loss of access to the user's rules, to the record required by 3.1, or to the current budget state MUST result in silence until access is restored. This requirement concerns agent-initiated summonses and speech; it does not govern responses within a conversation the user began.

**F.3** A failure within the agent's own machinery MUST NOT produce an agent-initiated summons or utterance, and MUST NOT be announced through one.

Seven clauses already resolve to silence in specific circumstances: 0.7 where authorization is absent, 3.4 where the user has defined no value for a class of intervention, 3.9 where the basis has lapsed before delivery, 4.7 where the budget is exhausted, 5.6 where a summons goes unanswered, 6.5 where a floor claim cannot be distinguished from a backchannel, and 7.5 where the agent cannot tell whether a matter has been resolved. F.1 generalises them: anything this document does not clearly permit, an agent may not do.

---

## Conformance

The sections above define terms and state the principle the rules implement, apart from the fail-silent requirements F.1 to F.3. The other sections carry no independent conformance requirements. Conformance is determined solely by the numbered clauses of Rules 0 through 7, the general requirements F.1 to F.3, the conformance requirements C.1 to C.5, and the security requirement S.1.

### Conforming implementations

An implementation conforms when it satisfies every MUST and MUST NOT applicable to the modalities it supports, and does not rely on the absence of a capability in order to satisfy a requirement.

### Classes of requirement

Requirements differ in how conformance with them can be established, and a conformance regime that ignores this will overstate what has been verified.

**Class 1, directly observable.** Establishable by observing the system from outside: most of Rules 2, 4 and 5, the termination behaviour of Rules 6 and 7, and F.1 to F.3.

**Class 2, observable with access to internals.** Establishable only by inspecting state the system does not expose through its behaviour: the record required by 3.1 and 3.2, the budget state under Rule 4, and the data-flow prohibition in 4.6, which is tested by holding all other inputs fixed, varying the remaining budget, and confirming that behaviour does not change.

**Class 3, not establishable by current methods.** The total attention consumed under 3.5, and the semantic judgements required throughout Rule 1. These requirements are stated because they constrain design, and because stating them is better than pretending the design question does not exist.

### Profiles

A profile names the modalities an implementation supports, the adapters it supplies, and whether any adapter is human-supplied. Because a requirement's testability depends on the modality it operates in, a requirement is not testable in the abstract but only under a profile.

**C.1** A conformance claim MUST name the profile under which it is made. A claim that names no profile is not a conformance claim.

**C.2** An implementation MUST NOT claim conformance to a requirement that it satisfies only by lacking the capability the requirement governs.

**C.3** A conformance claim MUST identify any requirement it treats as satisfied by a human-supplied adapter.

**C.4** A conformance claim MUST NOT assert that a Class 3 requirement has been verified.

**C.5** A profile MUST NOT exclude a modality the implementation is capable of acting on. Where an implementation can perceive an act in a given modality, the requirements governing that act apply in that modality, whatever the profile declares.

C.2 generalises the reasoning behind 6.5. An implementation that cannot hear is not thereby compliant with a rule about what it does on hearing something, and partial conformance stated honestly is worth more than full conformance obtained by omission.

C.5 closes the converse loophole. Without it, a device with a microphone could declare a button-only profile and decline to honour an unmistakable spoken instruction to stop, which would make profiles a mechanism for escaping requirements rather than for describing capabilities. A profile narrows the modalities and names the adapters. It never narrows the requirements, and no profile may declare that a rule does not apply because the rule is difficult to implement.

---

## Protocol model and lifecycle

The stages below describe the lifecycle of a single agent-initiated intervention and identify the requirements applicable at each point. They establish no additional requirements.

**This section constrains observable behaviour, not execution order.** An implementation MAY evaluate the applicable requirements in any sequence, or in parallel, provided two conditions hold: no decision takes as an input anything a clause forbids it to take, and every terminating condition produces silence irrespective of what any other evaluation concluded. Where a stage is said to precede another, this states a precedence of outcome and a constraint on data flow. It does not mandate an order of operations, and an implementation is not non-conformant for computing things in a different order.

**1. Candidate intervention.** The agent identifies a possible reason to initiate. Candidate generation is outside the scope of this specification. The first governed stage is stage 2.

**2. Deferral (Rule 7).** Whether the matter has persisted across turns (7.2), whether the people present may still resolve it themselves (7.1, 7.4), and whether the agent's own capacity to resolve it is being treated as a reason (7.6). Retrieving the user's configured threshold for 7.2 is configuration retrieval and is not an authorization check.

This stage has two distinct outcomes. Where 7.1, 7.2 or 7.4 is not yet satisfied, the candidate is **deferred** rather than terminated: no summons has been issued, 2.3 is therefore not engaged, and the same matter MAY re-enter at stage 2 once the condition is met. Where 7.5 applies, because the agent cannot determine whether the matter has been resolved, the lifecycle **terminates** in silence.

**3. Authorization (Rule 0).** Whether an applicable authorization from the user exists (0.7, 0.8) and remains in force (0.6). Absent, revoked, or indeterminable authorization terminates the lifecycle in silence.

**4. Value and record (Rule 3).** Assessment under 3.3 and 3.5, the user's definition of value under 3.4, and the recorded basis and cited authorization under 3.1 and 3.2. Where 3.4 precludes intervention, the lifecycle terminates in silence. A favourable authorization at stage 3 does not override this.

**5. Budget (Rule 4).** Whether an initiation remains (4.1, 4.7) or an exception authorized under Rule 0 applies (4.8). An exception under 4.8 exempts the intervention from the numerical limit in 4.7 only. It does not exempt it from Rules 0, 3, 5, 6 or 7, and the initiation is still charged under 4.1, against the reserved allocation where one exists. Remaining budget MUST NOT be an input to the stage 4 assessment (4.6).

**6. Summons (Rule 5).** The agent requests the floor without disclosing substance (5.1) and without escalating while it waits (5.8). The summons carries no Rule 1 justification and is not an utterance. It is charged as one initiation under 4.1. The expiry interval is set under 2.1 and 2.2.

**7. Grant, refusal, or expiry (Rules 5 and 2).** An affirmative grant permits progression to stage 8 (5.2). This specification defines no modality for a grant and defines the boundary negatively: absence of refusal is not a grant, and no grant may be inferred from activity, availability, silence, or a pause in surrounding conversation (5.3). Where the agent cannot determine whether a grant was given, F.1 applies and there is no grant.

Refusal and expiry are distinct events with the same outcome. Refusal terminates the lifecycle through 5.2, since no grant exists, and MUST NOT cost the user more than ignoring would (5.5). Expiry terminates it through 5.6 and 2.1. Neither may be referred to in any later utterance (2.6).

No exchange is opened by a refusal or an expiry, because an exchange is opened by a granted summons.

**8. Revalidation, then speech (Rules 3 and 1).** Before delivery the agent revalidates that the recorded basis and the cited authorization still hold (3.9). Failure terminates the lifecycle in silence notwithstanding the grant, and no indication of the cancellation is permitted, since no clause authorizes one and 0.7 applies in the absence of authorization. On success the agent delivers its first utterance, governed by 1.1 to 1.6. Rule 1 applies to this utterance and never to the summons.

**9. Floor held (Rule 6).** The agent yields under 6.1, 6.2, 6.3 and 6.5, and does not treat a backchannel as a floor claim (6.4). A yielded intervention is abandoned under 6.6 and 6.7. The agent MUST NOT substitute a different topic for the abandoned one within the same exchange, which 5.7 forbids independently of Rule 6.

**10. Exchange ends (Rules 4 and 5).** 4.3 defines the boundary. Turns within an open exchange require no new summons (5.9), and 5.7 confines them to the intervention summoned. Reaching the boundary does not establish that the intervention achieved anything: an exchange may end after ordinary completion or after a yield that abandoned it. Subsequent agent-initiated interaction is a new initiation and re-enters at stage 2.

### Termination

No terminating exit falls through to a later stage. The specific exits are 7.5, 0.7, 3.4, 3.9, 4.7, 5.2, 5.6 and 6.5, operating alongside the general requirements F.1, F.2 and F.3, which apply throughout rather than forming a final stage.

Silence on termination does not require the information to be destroyed. Where 2.8 or 6.8 permits, it MAY remain available for retrieval the user initiates. The boundary is whether the user's own act requested that content: a user who asks for it is in a conversation they began, which this specification does not govern, while an agent that speaks stored content unasked has made a new initiation and re-enters at stage 2.

---

## Rule 0: Rules Must Be Yours

The user MUST retain final authority over the rules governing when, about what, and how often the system may initiate speech.

**0.1** Rules MUST be visible to the user.

**0.2** Rules MUST state the consequence of enabling them, in terms the user can act on.

**0.3** Rules MUST be modifiable and revocable at any time.

**0.4** The system MUST NOT treat observed behaviour, predicted receptivity, or previous acceptance of interventions as authorization to expand its speaking permissions.

**0.5** System-generated rules MUST require explicit user approval before activation.

**0.6** Revocation MUST prevent any subsequent summons or speech initiated under the revoked permission.

**0.7** In the absence of applicable authorization, the system MUST remain silent.

**0.8** The system MUST NOT accept authorization from any party other than the user, including the party that operates, supplies, or funds it.

This rule does not prohibit AI-generated rule suggestions, adaptive behaviour within authorized boundaries, or explicit delegation of configuration decisions. It requires that the authority to grant, expand, or withdraw conversational permissions remains with the user.

---

## Rule 1: The Machine Gets One Utterance to Justify Its Entrance

After the agent's first utterance following the grant, the listener MUST be able to identify on whose behalf the agent speaks, what occasioned the intervention, and why it warrants attention now rather than later.

**1.1** The justification MUST be recoverable from that utterance together with the immediate context. The summons carries no justification and is not subject to this rule; see 5.1. It need not be stated explicitly where the context already supplies it.

**1.2** Where an intervention originates with a party other than the agent itself, that party MUST be identifiable. Identifying the voice is not sufficient.

**1.3** The justification MUST be specific to the current intervention, not a generic statement of helpfulness or relevance.

**1.4** The agent MUST NOT rely on the user asking why it interrupted.

**1.5** The agent MUST NOT use a second utterance to justify the first.

**1.6** The agent MUST NOT present as established fact an inference it has drawn about the user's state, motives, emotions, or needs. Where an intervention rests on such an inference, the utterance MUST leave the observation recoverable as an observation.

This rule does not prescribe wording, require disclosure of internal reasoning, or require the agent to name itself where its identity is already established. It applies once permission to speak has been granted under Rule 5. Justification is not authorization: an agent may explain itself perfectly and still have no right to speak.

---

## Rule 2: Not Answering Must Be Free

The user MUST be able to ignore a request to speak without penalty, repeated prompting, or any obligation to respond.

**2.1** An unanswered summons MUST expire silently after a bounded interval and MUST NOT trigger speech on expiry.

**2.2** The expiry interval MUST be user-configurable under Rule 0.

**2.3** The agent MUST NOT issue a further summons concerning the same underlying event. A change in the urgency of an existing event does not constitute a new event.

**2.4** The agent MUST NOT interpret silence as consent, nor treat an ignored summons as authorization to increase the frequency, scope, or persistence of future interventions.

**2.5** The agent MUST NOT display a pending indicator, badge, counter, or any other persistent trace of an expired summons.

**2.6** The agent MUST NOT refer to the user's non-response in any later utterance.

**2.7** An ignored intervention MUST NOT reduce the user's subsequent control over the agent or the functions available to them.

**2.8** Information carried by an expired summons MAY remain retrievable. Retrieval MUST be initiated by the user, and the system MUST NOT indicate that anything is available.

This rule does not prohibit the user from authorizing reminders, deferral, or repeat summonses for specific categories under Rule 0. It requires that non-response is by default a complete and consequence-free outcome. "Without penalty" means the absence of system-imposed cost; it is not a guarantee against the real-world consequences of missing information.

---

## Rule 3: The Turn Must Be Worth Its Price

The agent MUST NOT initiate speech without a recorded basis for treating the intervention as worth the attention it takes.

**3.1** The basis MUST be recorded at the time the decision to speak is made, and MUST be retrievable by the user.

**3.2** The recorded basis MUST identify what occasioned the intervention and which authorization under Rule 0 permits it.

**3.3** The agent SHOULD weigh relevance, urgency, actionability and the user's current activity. This document does not prescribe the weighting.

**3.4** The agent MUST NOT substitute a general ranking of importance for the user's own. What counts as valuable is defined under Rule 0; where the user has defined nothing for a class of intervention, Rule 0.7 applies.

**3.5** The agent SHOULD minimise the total attention the intervention requires, counting the attention needed after the utterance to understand it or act on it. Brevity of the utterance is not the measure.

**3.6** Where the intervention is perceptible to persons other than the user, the agent MUST NOT treat the user's authorization as covering the attention it takes from them.

**3.7** The agent MUST NOT treat the value of what it has to say as grounds to exceed a limit set under Rule 0 or Rule 4.

**3.8** An intervention MAY be worth its price without being actionable.

**3.9** The recorded basis and the authorization it cites MUST still hold immediately before delivery. Where either has lapsed between the decision and the delivery, the intervention MUST be abandoned.

This rule does not prescribe a valuation method, require that value be expressed numerically, or require the agent to disclose its internal reasoning. What 3.1 requires is a record of grounds, not a trace of computation. Value is a precondition for speech, not a permission to speak.

---

## Rule 4: Turns Should Be Scarce

The agent MUST operate within a finite, user-controlled budget of proactive conversational initiations.

**4.1** Every agent-initiated request for attention MUST count against the budget, whether or not the user responds to it.

**4.2** The size of the budget and the period over which it applies MUST be user-configurable under Rule 0. This document specifies no value for either.

**4.3** One initiation is one request for the floor. Turns taken after permission has been granted do not count separately. An exchange ends when the user ends it or after a bounded interval with no user turn; speech initiated after an exchange has ended is a new initiation and counts as one.

**4.4** Unused initiations MUST NOT accumulate or carry over into a subsequent period.

**4.5** The agent MUST NOT increase, reset, or bypass the budget on the basis of predicted relevance, urgency, engagement, or the perceived usefulness of an intervention.

**4.6** Remaining budget MUST NOT be an input to the decision to initiate. It is a ceiling, not a reason.

**4.7** When the budget is exhausted the system MUST remain silent. Exhaustion MUST NOT be announced.

**4.8** Exceptions and reserved allocations MUST be authorizations under Rule 0. The agent MUST NOT create, claim, infer, or widen an exception, and MUST NOT classify an event into an exception category on criteria the user has not defined. Which exception was invoked MUST be recorded under Rule 3.1.

**4.9** Remaining budget MAY be retrievable by the user. The system MUST NOT display it unprompted.

This rule does not limit user-initiated conversation, prohibit different budgets for different contexts, or require any particular number. It requires that a limit exists, that the user sets it, and that the agent cannot spend its way around it. Scarcity is not a demand that the agent say as little as possible. It is a denial that the user's attention is an unlimited resource.

---

## Rule 5: Knock Before Speaking

Before initiating an unsolicited spoken intervention, the agent MUST request the conversational floor and MUST receive it before speaking.

**5.1** The summons MUST be distinguishable from the intended message and MUST NOT disclose its substance. It MAY indicate a category, where the categories are defined under Rule 0.

**5.2** The agent MUST NOT deliver the message until the user has affirmatively granted the floor.

**5.3** This document requires no particular modality for the grant. Absence of refusal MUST NOT be treated as a grant, and the agent MUST NOT infer a grant from the user's activity, availability, silence, or a pause in surrounding conversation.

**5.4** The grant MUST come from the user. Where other parties are present, the agent MUST NOT accept a grant from anyone else.

**5.5** The user MUST be able to answer a summons by doing nothing. Explicit refusal MUST NOT be required, and MUST NOT carry any consequence that ignoring would not.

**5.6** An unanswered summons MUST expire without triggering speech, under Rule 2.1.

**5.7** A grant MUST apply only to the intervention summoned. The agent MUST NOT extend it to further topics within the same exchange, nor treat it as authorization for any subsequent unsolicited turn.

**5.8** A summons MUST NOT escalate in salience, intensity, or duration while awaiting an answer.

**5.9** Turns within an exchange already open require no new summons. The boundary is as defined in Rule 4.3.

This rule does not require a verbal summons, prescribe a modality, or require confirmation for every turn in a conversation the user began. It governs entry into an interaction rather than turn-taking after entry. A summons is not by itself a guarantee of autonomy: it is another claim on attention, and only under Rules 0, 2 and 4 together does it become a mechanism the user controls rather than one more way to be interrupted.

---

## Rule 6: Yield the Floor

The right to speak is not the right to continue speaking. The agent MUST relinquish the floor when the user claims it.

**6.1** The user MUST be able to stop the agent's speech at any point in it.

**6.2** An explicit instruction to stop MUST be honoured immediately and MUST NOT require repetition.

**6.3** The agent MUST yield to a claim on the floor by the user.

**6.4** A backchannel MUST NOT be treated as a claim on the floor. Continuers signal attention and return the floor rather than taking it.

**6.5** Where the agent's discrimination is inconclusive on a given occasion, it MUST yield. An implementation possessing no means of distinguishing the two does not thereby satisfy 6.4, and MUST NOT claim conformance to this rule on the basis of yielding to everything.

**6.6** A yielded intervention MUST be abandoned. The agent MUST NOT resume it, complete it later, or refer to having been interrupted.

**6.7** Resumption MUST require a fresh grant under Rule 5 and counts as a new initiation under Rule 4.1. Where Rule 2.3 forbids a further summons concerning the same event, no resumption is available.

**6.8** Information carried by an abandoned intervention MAY remain retrievable under Rule 2.8.

**6.9** Yielding MUST NOT be recorded as a refusal, nor used to adjust the frequency, scope, or persistence of future interventions.

This rule does not require perfect detection, nor forbid completing a word already in progress. It governs what happens after entry, which Rule 5 governs. Over-yielding is also a failure: an agent that stops at every continuer cannot satisfy Rule 1, whose justification must be recoverable from the first utterance.

---

## Rule 7: Let Humans Think First

The ability to help does not create an obligation to intervene. The agent MUST allow a bounded opportunity for the people present to resolve a matter themselves before intervening in it.

**7.1** The agent MUST NOT intervene on the first occurrence of a matter the people present may resolve themselves.

**7.2** The matter MUST persist across turns before the agent treats it as unresolved. The threshold MUST be user-configurable under Rule 0.

**7.3** Where the matter is resolved without the agent, the agent MUST NOT intervene and MUST NOT indicate that it would have.

**7.4** Rephrasing, partial progress, or a change of wording MUST be treated as engagement with the matter rather than as a fresh occurrence.

**7.5** Where the agent cannot determine whether a matter has been resolved, Rule 0.7 applies.

**7.6** The agent MUST NOT treat its own capacity to resolve a matter as grounds for intervening in it.

This rule does not require the agent to withhold anything the user has asked for, and does not apply to conversation the user began. It governs unsolicited intervention in reasoning already under way. What it protects is the process rather than the answer: a correct answer supplied early and a correct answer reached late are not equivalent in their effect on the person who was thinking.

---

## Security and privacy considerations

This specification creates obligations that are themselves attack surfaces and privacy liabilities. They are set out here rather than left for implementers to discover.

### The output path is the whole protocol's weak point

Every requirement in this document is enforced wherever the authorization decision is made. If the device that produces the sound can be made to produce it by any other route, none of the requirements hold, because an attacker, a careless integration, or a second application simply addresses the device directly.

**S.1** An implementation MUST NOT provide an output path capable of producing agent-initiated speech or a summons without satisfying the requirements of this specification.

This is architectural rather than cryptographic. Pairing a wireless link authenticates the link; it does not establish that the command crossing it passed any gate. An output device that will speak whatever it is told is a bypass regardless of how the link is secured, and any implementation that separates the decision component from the output component has to treat the boundary between them as a trust boundary, not merely a transport.

### The decision record is a behavioural record

3.1 requires the basis of each intervention to be recorded and retrievable. That record is, by construction, a log of what the system inferred about the person and when it judged them worth interrupting. It is more sensitive than the messages that prompted it. Rule 3 therefore buys auditability at a privacy cost, and the cost should be acknowledged rather than discovered later.

Two consequences follow. The record should be held where the user holds it, not where the provider does, since a log kept to demonstrate that the agent respected the user's authority is a poor thing to hand to a third party. And this specification sets no retention period, which is an open question rather than a permission.

### The record must not become a training corpus

0.4, 2.4 and 6.9 together forbid the system learning from what the user tolerated, ignored, refused, or interrupted. A persistent store of interventions is exactly the dataset that would make those prohibitions unenforceable in a later version, and nothing structural prevents it once the data exists.

An implementation should therefore record that a summons occurred for a given event, which 2.3 and Rule 4 require, and should not record whether the user answered it, which no requirement needs. The outcome field is the one that turns an audit log into a behavioural profile.

Withholding the field from storage is not sufficient on its own. 2.4, 2.6 and 6.9 constrain what the system may *do* with a response, and a generative component handed a transcript of the preceding conversation can refer to a refusal that was never written to any database. The enforceable boundary is therefore the set of inputs admitted to generation, not only the schema of the record store. An implementation should define that input boundary explicitly and exclude the user's responses to earlier summonses from it.

### A category-coded summons leaks the category

5.1 permits a summons to indicate a category without disclosing substance. In a shared acoustic space, a tone that distinguishes a work item from a personal message tells everyone present which kind of message arrived. The category is less than the content and it is not nothing, and 3.6's recognition that other people pay part of the cost applies to the summons as well as to the speech.

### Revocation has to be reachable

0.6 requires revocation to prevent any subsequent summons or speech, and F.2 requires silence when the rules cannot be read. Together these mean the rule store is a component whose availability is a safety property: a system that cannot reach the user's current rules must fall silent rather than proceed on a cached copy. An implementation that treats the rule store as a cache with a long expiry has made revocation advisory.

### Out of scope

Data collection, retention and transmission as such, covered under Non-goals. Where an implementation listens continuously in order to satisfy Rule 6 or Rule 7, the privacy properties of that listening are outside this document and are not made acceptable by conformance with it.

---

## Appendix A: Conformance Profile P1

*Non-normative. A worked example of C.1 to C.5. The reference implementation states the claim it makes under this profile in its own conformance document.*

**Profile P1: Explicit-Control Wearable.** The profile for a first research implementation with a worn device. The Study 2 pilot used on-screen controls on a laptop instead; see the Study 2 pilot report.

**Scope.** One user, one agent, a worn audio output device, and no microphone used for grant or floor-claim recognition. Under C.5 this is a statement about capability, not a declared exemption: if the device can act on a spoken instruction, the requirements governing that instruction apply whatever this profile says.

**Adapters.**

| Adapter | P1 supplies |
| --- | --- |
| Summons emission | Audio signal played by the device |
| Grant recognition | A press of the device's button. No other act is a grant. |
| Floor claim recognition | A press of the device's button while the agent speaks. No other act is a floor claim. |
| Event identity | Supplied by the originating system: message id, calendar entry id |
| Matter identity | Human-supplied, Wizard of Oz, declared under C.3 |
| Deferral judgement under 7.2 | Human-supplied, declared under C.3 |
| Authorization boundary | The Python SDK. No other component decides whether speech is permitted. |
| Output device | A worn audio device that accepts only commands issued by the authorizing component, per S.1 |

**Claimed.** Rule 0 in full. Rule 2 in full. Rule 3 clauses 3.1, 3.2, 3.4, 3.7, 3.9. Rule 4 in full. Rule 5 clauses 5.1, 5.2, 5.3 and 5.5 to 5.9, with 5.4 conditional as set out below. Rule 6 clauses 6.1, 6.2, 6.3, 6.6, 6.7, 6.8, 6.9. Rule 7 clauses 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, with 7.2 and 7.4 resting on a human-supplied adapter. F.1 to F.3. S.1.

**Not claimed, and why.**

- **Rule 1 in full.** Class 3. The profile can demonstrate that an utterance was produced and that no second utterance justified the first, and cannot demonstrate that a listener could recover the justification. C.4 applies.
- **6.4 and 6.5.** P1 has no vocal input, so it satisfies 6.4 by having no backchannels to misclassify. C.2 forbids claiming it.
- **3.3 and 3.5.** Advisory, and 3.5 is Class 3.
- **3.6.** Nothing in a button-and-speaker device addresses the attention of other people present. P1 neither detects them nor limits what they perceive, so it cannot claim to have avoided treating the user's authorization as covering them. Leaving 3.6 unclaimed is the honest position until a profile has a mechanism for it.
- **5.4, conditionally.** A physical button cannot tell the user from anyone else within reach of it. An implementation under P1 may claim 5.4 only where it states how the grant control is bound to the user, for example a control that can be operated only while the device is worn, and under C.3-style disclosure identifies that binding as an assumption rather than a verified property. Without such a statement, 5.4 is not claimed.

**Known consequence.** A profile that cannot hear cannot be tested on the hardest requirements in the document. This is the point of stating the profile rather than a defect in it. The requirements P1 cannot test are the ones Rule 6 and Rule 1 exist for, and a later profile with vocal input is where the protocol's contested claims actually get examined.
