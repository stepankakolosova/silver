# Silver: Rationale

*Non-normative companion to the [Silver Specification v0.8](../spec/silver-specification.md). Requirements are referenced by number rather than restated, so that the two documents cannot drift apart. Where a rule's one-sentence statement is quoted, the Specification is authoritative.*

---

## Protocol model and lifecycle

### What the lifecycle is for

The lifecycle states how the requirements relate to one another. Written as eight separate rules, the specification says what must hold at each point and never says in what relation those points stand, which leaves an implementer to guess whether the budget check comes before or after the value assessment, and whether a failed check ends the matter or merely skips a step.

It is not a proposed software architecture, which raises the question of what kind of description it is.

### The question the lifecycle forced: order or outcome

Read as a mandated processing sequence, the lifecycle would be wrong. The Status block says this document specifies observable behaviour. A specification of observable behaviour cannot require an implementation to compute things in a particular order, because the order is not observable. Two implementations that evaluate in opposite sequences and produce identical behaviour are equally conformant, and a requirement nobody outside the system can check is not a requirement.

So the lifecycle constrains two things and not a third. It constrains **data flow**, meaning which inputs a decision may take. And it constrains **precedence of outcome**, meaning which result wins when two evaluations disagree. It does not constrain the sequence of operations.

This resolves the two ordering constraints into something testable.

**Rule 7 before Rule 3** is not a requirement to evaluate deferral first. It is a requirement that a deferral condition produces silence whatever the value assessment concluded. An implementation may compute an internal value estimate before, during or after the deferral check. What it may not do is intervene because the estimate was high.

**Rule 3 before Rule 4** is a data-flow constraint and 4.6 states it directly: remaining budget must not be an input to the decision to initiate. Parallel evaluation is permitted; reading the budget while deciding whether the intervention is worth making is not. The clause prohibits a dependency, not a chronology. Without this reading, 4.6 would be untestable, since nobody can observe what an agent consulted.

The practical consequence for conformance testing: these two constraints are tested by varying the forbidden input and checking that behaviour does not change. Hold everything else fixed, vary the remaining budget, and an implementation that initiates more readily with a full budget has failed 4.6 regardless of its internal structure.

### Rule 7 has two exits, not one

It is tempting to treat 7.5 as Rule 7's only exit, and the clauses do not support that.

7.5 is the uncertainty exit: the agent cannot tell whether the matter has been resolved, so 0.7 applies and the lifecycle ends. But 7.1, 7.2 and 7.4 describe something different. A matter that has occurred once, or has not yet persisted across turns, is not a matter the agent is forbidden to raise. It is one the agent is forbidden to raise **yet**.

So Rule 7 produces a deferral as well as a termination, and the distinction matters because of 2.3, which forbids a further summons concerning the same event. At stage 2 no summons has been issued, so 2.3 is not engaged and the same matter may re-enter the lifecycle once the persistence condition is met. That is not a prohibited retry. The prohibition in 2.3 attaches to a summons already made, which is why the deferral exit sits before the summons rather than after it.

### Why authorization and value are separate checks

An intervention can be valuable and unauthorized, and a category can be authorized while a particular message within it fails Rule 3. Neither check substitutes for the other, and a favourable result in one does not override an adverse result in the other. The specification presents authorization first, which carries no implication about execution order for the reason given above.

### What a 4.8 exception does and does not do

There is an ambiguity worth settling. An exception authorized under Rule 0 exempts an intervention from the numerical limit in 4.7. It does nothing else. It does not exempt the intervention from deferral under Rule 7, from authorization under Rule 0, from valuation and recording under Rule 3, or from requesting the floor under Rule 5. And the initiation is still charged under 4.1, against the reserved allocation where the user has defined one.

This matters because an exception that bypassed the whole lifecycle would be a hole large enough to drive any urgent-sounding intervention through, and 4.8's prohibition on the agent classifying events into exception categories would be the only thing standing in the way.

### Three outcomes at the summons, and no exchange before a grant

A refusal and an expiry end in the same place and arrive differently. A refusal terminates through 5.2, because delivery requires an affirmative grant and there is none; no clause states the terminating effect of a refusal directly, which is worth noting as an implicitness rather than a gap. An expiry terminates through 5.6 and 2.1. 5.5 keeps refusing from costing more than ignoring, and 2.6 keeps either from being mentioned later.

The positive recognition of a grant is deliberately left to the implementation. 5.3 defines the boundary negatively, ruling out absence of refusal, activity, availability, silence and pauses, and F.1 makes the residue safe: an agent that cannot determine whether a grant was given has not received one. This is the correct division. Specifying what counts as a yes would have required choosing a modality, which the document declines to do.

A refusal or an expiry opens no exchange, because Terminology defines an exchange as the interaction opened by a granted summons. An intervention can therefore terminate without any exchange having existed, which is why intervention termination and exchange termination are different events.

### The clauses already close the pivot loophole

One question is whether an agent could abandon an intervention under 6.6, remain inside the still-open exchange, and introduce a different topic without a new summons, since 5.9 permits turns within an open exchange.

It cannot. 5.7 confines the grant to the intervention summoned and forbids extending it to further topics within the same exchange. So after a yield the agent may not resume the abandoned intervention, under 6.6, and may not substitute another, under 5.7. The exchange may remain open for turns the user initiates, which this document does not govern. The two rules interlock without needing anything added.

### Silence does not mean deletion

Termination requires silence, not destruction. 2.8 and 6.8 permit information to remain retrievable, and the boundary between retrieval and delivery is whether the user's own act requested that content. A user who opens an interface and asks for it is in a conversation they began, which is a non-goal of this specification. An agent that speaks stored content unasked has made a new initiation and re-enters the lifecycle at stage 2. The interface's name for itself does not decide this.

### Two clauses whose wording matters

**0.6 covers summonses as well as speech.** Terminology establishes that a summons is not an utterance. A clause that prevented only "subsequent speech" would therefore let an agent request the floor on a permission the user had already withdrawn. 0.6 says "any subsequent summons or speech" for that reason.

**F.2 and F.3 are scoped to agent-initiated summonses and speech.** As general prohibitions on speech they would silence an agent mid-answer to a question the user asked, although losing access to the budget state has nothing to do with a reactive reply. Reactive conversation is a declared non-goal.

### What the clause text leaves open

Two questions cannot be answered from the clause text and need a decision.

**When is an initiation charged?** 4.1 says every request for attention counts against the budget and does not say at what moment. The cases that differ are a summons that fails to reach the user, one interrupted part-way, and one the user never perceives. The principled answer follows from Rule 4's rationale, that a request for attention is itself a claim on attention: a summons that claimed no attention should charge nothing, so the charge should attach when the summons becomes perceptible to the user. That needs either a clause or a conformance note, and it is a decision rather than a reading. The reference implementation uses a convention in the meantime: it charges at the attempt to emit the summons, atomically with the check, because whether a summons was perceived is not something the system can observe.

**Does the 3.1 record have to survive termination?** 3.1 requires the basis to be recorded and retrievable by the user, and F.2 requires silence when access to it is lost. Nothing governs retention, modification or deletion after an intervention ends. The lifecycle must not imply a retention requirement that does not exist, and a record that may be deleted immediately makes 3.1's auditing purpose weaker than the Rule 3 rationale claims. Also a decision rather than a reading. The reference implementation keeps records for 30 days by default, deletable by the user at any time, as a convention rather than a reading of 3.1.

---

## Human autonomy: the principle the rules implement

### Why this is not Rule 8

Human autonomy is not a rule in this protocol and should not become one. Every rule is a mechanism; autonomy is what the mechanisms are for. A "Rule 8: Respect Human Autonomy" would fail on its own terms twice over. RFC 2119 requirements attach to a moment and an observable act, and autonomy has neither, so the clause would be unenforceable. And listing it beside the others would invite implementers to treat it as the eighth box to tick rather than the frame in which the numbered requirements are read.

So it sits before Rule 0 as a foundational principle, and the Specification says explicitly that it carries no conformance requirements of its own.

### Conceptual foundation

Autonomy here is not independence, not freedom from interruption, and not the absence of assistance. It concerns whether a person can govern their own actions in accordance with preferences they are able to reflect on and endorse.

**Self-determination theory (Deci and Ryan)** treats autonomy as volition and self-endorsement rather than as acting alone. On that account, accepting help can be fully autonomous, and acting unaided can fail to be.

**Frankfurt's higher-order desires, and Gerald Dworkin's account of personal autonomy**, add the reflective layer: what matters is the capacity to evaluate one's own desires and to revise them. Dworkin's *The Theory and Practice of Autonomy* (1988) is the relevant text, and the Stanford Encyclopedia entry on personal autonomy is the accessible survey.

The practical consequence for proactive AI is a single distinction, and it is the one the protocol is built on. **Behavioural prediction is not reflective authorization.** A person may answer work messages at dinner every evening and not want to be reachable at dinner. The pattern is real, the prediction from it is accurate, and the person has endorsed nothing. Rule 0.4 is this paragraph turned into a clause.

The converse holds too, and the protocol has to make room for it: a person may delegate decisions to an agent without surrendering autonomy, as long as the delegation is intelligible, bounded and revocable. That is why Rule 0 permits adaptive behaviour within authorized boundaries and permits the system to propose rules, requiring only that approval is explicit.

The same distinction appears independently in a recent agenda paper on what its authors call positive alignment. [Laukkonen et al. (2026)](https://arxiv.org/abs/2605.10310v3) define the goal as AI that supports human flourishing "in a pluralistic, polycentric, context-sensitive, and user-authored way" (pp. 3 and 4), and they draw the dividing line in terms close to Rule 0: "This marks the difference between consented guidance and technocratic imposition. In the former, users authorize a system to help bring their immediate actions into line with their higher-order goals. In the latter, such goals are defined or enforced on their behalf" (p. 4). The paper is a position paper and a preprint, not evidence. It is cited to show that the authorization framing is shared by authors from Oxford, Google DeepMind, OpenAI and Anthropic, not as support for any specific clause.

*Bibliographic note: Laukkonen, R., Krier, S., Bakalar, C., Chandaria, S., Kringelbach, M., Elwood, A., Ford, D., Rosas, F., Bohacek, M., Franklin, M., Tomašev, N., Chan, S., Rieser, V., Patel, R., Levin, M., and Rao, A. (2026), "Positive Alignment: Artificial Intelligence for Human Flourishing," arXiv:2605.10310v3 [cs.AI], first submitted 11 May 2026, version 3 of 19 June 2026. Preprint, not peer reviewed. Page numbers are those of the v3 PDF.*

### Why proactive systems raise the question differently

A reactive system answers a request. A proactive system makes an additional decision the person did not ask it to make: whether and when to begin.

That decision reaches further than the content of any single utterance. It affects when a person turns their attention to a problem, which considerations become salient while they are thinking about it, and whether they get the chance to reach a conclusion on their own. This is the point at which attention management stops being sufficient as a frame.

### The finding that makes outcome metrics untrustworthy

**Dubiel, Leiva and colleagues (TOCHI 31(5), 2024), *"Hey Genie, You Got Me Thinking about My Menu Choices!" Impact of Proactive Feedback on User Perception and Reflection in Decision-making Tasks*, DOI 10.1145/3685274.** A conversational agent gave proactive feedback during menu selection.

Three results, and the combination is what matters. The agent was rated **more persuasive but less confident** when it gave proactive feedback. **Unsolicited feedback was rated less appropriate** than the baseline. And proactive feedback led participants to **re-listen to and reconsider options more often**, while apparently **not changing their final selections**.

So an intervention experienced as inappropriate measurably changed how people deliberated and left the outcome where it was. An evaluation that looked only at choices would have recorded no effect at all.

That is the strongest available reason not to measure autonomy by outcomes. The influence that matters here lives in the deliberation, not in the decision, and it was invisible to the outcome measure while being visible both in the process measure and in the participants' own judgement of appropriateness. It also means acceptance, compliance and behaviour change cannot be read as evidence that autonomy was preserved. The caveat on using it: this is a single study in a constrained decision task, and the no-change-in-selection result is reported here as the paper's own reading rather than as a general finding.

### Three levels, and what the protocol covers at each

Attention, control and agency are different things, and conflating them is how a protocol like this goes wrong.

| Level | The question | Where the protocol answers it |
| --- | --- | --- |
| Attention | How much of the person's attention did the agent claim? | Rules 3 and 4 |
| Control | Could the person define, accept, refuse, or change the agent's behaviour? | Rules 0, 1, 2, 5 and 6 |
| Agency | Was the person left room to interpret, judge and decide for themselves? | Rule 7 |

The first two were well covered before Rule 7 existed. The third was not covered at all, which is the argument for Rule 7 and the reason the protocol's scope widened deliberately rather than quietly.

### What each rule protects

| Rule | The dimension of autonomy it protects |
| --- | --- |
| 0: Rules Must Be Yours | Authority over permissions, and the power to change them |
| 1: The Machine Gets One Utterance to Justify Its Entrance | Knowing enough to judge whether the intervention was warranted |
| 2: Not Answering Must Be Free | Freedom not to respond, without pressure or cost |
| 3: The Turn Must Be Worth Its Price | Attention, against disproportionate claims on it |
| 4: Turns Should Be Scarce | Control over cumulative load |
| 5: Knock Before Speaking | The decision about one specific entry |
| 6: Yield the Floor | The ability to take control back |
| 7: Let Humans Think First | Room for one's own reasoning and judgement |

The table is here to show that the rules are mechanisms for one thing rather than a collected set of good ideas about notifications.

### Human autonomy against agent autonomy

"Autonomy" also names an agent's capacity to act independently, and the two senses must not be allowed to blur, because they can move in opposite directions. An agent can get better at predicting needs, initiating actions and finishing tasks while the person loses control over when and how any of it happens.

**Zhang et al. (arXiv:2610.33445, 24 October 2026), *From Intelligence to Autonomy*.** Defines an autonomous agent as one operating "within explicit identity and authority boundaries," and organises its framework around four loops including a **governed learning** loop, which improves capability without widening permission. Its opening claim is that "greater task competence does not automatically yield autonomy."

The vocabulary is worth borrowing. Three terms from it describe the architecture this protocol assumes:

- **Authority boundaries.** The limits of what the agent is permitted to do, held separate from what it can do.
- **Governed learning.** Improving predictions without automatically expanding permissions, which is Rule 0.4 as an architectural property rather than a prohibition.
- **Revocable delegation.** Authorizing independent action without permanently giving up control, which Rules 0.3 and 0.6 require.

One caution on the citation. That paper is about an *agent's* autonomy and its claim is that competence does not confer autonomy on the agent. This protocol's claim is that competence does not confer authority over a person. The structures are parallel and the claims are not the same, so cite it for the vocabulary and the competence distinction, not as support for the protocol's thesis. It is also cs.LG with results from five paired simulation experiments, described by its own authors as preliminary.

### Autonomy beyond the person wearing the device

Proactive speech reaches people who never chose the system. An intervention in a shared conversation can redirect it, introduce information into it, or affect what someone else decides.

Existing work treats bystanders mainly as a privacy and data-collection problem. The framing that matters here is different: they are participants whose conversational agency is affected, whether or not any data about them is retained. 3.6 and 5.4 carry the minimum, and the Considerations section explains why this is not yet a rule.

### The limitation this protocol cannot design away

Attention protection and autonomy protection are not the same thing, and the gap between them is where this specification is weakest.

A system can satisfy every numbered requirement and still undermine a person's judgement. Consider an agent that speaks three times a day, always summons first, always discloses its reason, always yields when interrupted, always records its grounds, and never exceeds its budget. It conforms completely. It can also use those three turns to shape what the person considers, when they consider it, and which options seem live. Conformance bounds how often and on whose permission the machine speaks. It says almost nothing about what the speaking does.

Rule 7 is the only clause set that reaches toward this, and it reaches a short distance: it governs when the agent may enter reasoning already under way, not what its entry does to that reasoning. The Dubiel finding is the reason to take the gap seriously rather than treat it as hypothetical, since there an intervention changed deliberation without changing outcome and without being welcome.

Stating this is not a reason to abandon the specification. A protocol that bounds frequency and locates authority is worth having even if it cannot detect manipulation. But the document should not claim more than that, and success here cannot be defined as the number of interruptions prevented.

### Evidence and limitations

The Brno study (n=16) gives preliminary evidence that people want control over proactive interventions, including the unprompted proposal that the agent should ask before speaking. It does not show that this protocol improves autonomy, and no study cited anywhere in this document does.

Nor does the interruption literature establish that fewer interventions produce more autonomy. Mark et al. found interrupted work completed faster with more strain; Pielot and Rello found that removing notifications produced both perceived productivity and reduced felt connectedness. Neither points at a simple monotonic relationship between silence and self-determination.

Autonomy is multidimensional and poorly served by behavioural proxies. Faster responses, fewer interruptions, higher task success and reported satisfaction are each informative and none of them demonstrates that a person kept meaningful control.

This protocol therefore treats human autonomy as a normative design objective, grounded in philosophical accounts and informed by empirical work, rather than as an effect it has shown. Its central commitment is the one sentence at the head of the Specification: a machine's growing ability to predict what a person might need must not become an independent entitlement to direct that person's attention, decisions, or conversations.

---

## Rule 0: Rules Must Be Yours

### Origin

Rule 0 emerged from a distinction between predicting when a person will tolerate an interruption and establishing who has the authority to permit it.

During Silver's first Wizard-of-Oz study at Festival Prototyp in Brno (October 2026), 13 of 16 participants preferred to author their own rules for AI interventions. None chose machine authority. All 16 reported using existing strategies to control interruptions, including muting devices, turning phones face down, or keeping them in another room. Ten had deleted an application because it interrupted them.

These observations suggest that interruption management is not solely a prediction problem. It is also a question of who controls access to human attention.

### Evidence and its limitations

Existing research demonstrates that algorithms can infer interruption preferences, sometimes more accurately than users describe them. Mehrotra et al. (UbiComp 2015) report as a positive result that their model outperforms the subjective rules with which users describe their own interruptibility. Predictive accuracy, however, does not establish whether a system should override those rules.

[PrefMiner (Mehrotra et al., 2016)](https://doi.org/10.1145/2971648.2971747) provides a closer precedent for user authorization. It inferred notification-management rules from observed behaviour but presented them for approval rather than silently enforcing them. During a 15-day deployment, users accepted 102 of 179 proposed rules (56.98%). This demonstrates the feasibility of machine-generated, human-approved rules, although it does not establish whether approval provides meaningful autonomy.

Other research complicates the assumption that user control is sufficient. [Ur et al. (2014)](https://www.blaseur.com/papers/TriggerActionCHI14.pdf) found that users frequently perceived trigger-action programming as easy despite demonstrating limited understanding of its constraints. [Huang and Cakmak (2015)](https://hcrlab.cs.washington.edu/assets/pdfs/2015/huang2015ubicomp.pdf) documented substantial misunderstandings of automation-rule semantics.

### The authorship problem, and what follows from it

Ur et al. and Huang and Cakmak describe a real failure: people author rules they do not fully understand. The usual conclusion is that authorship should therefore be reduced and the system should infer instead.

I draw the opposite conclusion. Rules fail when the person cannot foresee what enabling them will do. The task of a protocol is therefore not to prescribe the rules, but to make their consequences legible enough that authorship becomes meaningful. Requirement 0.2 exists for this reason.

### Further support

[Foundations of Proactive Agents (Oh et al., 2026a)](https://arxiv.org/abs/2609.37267) reports a 30-participant study in which trust declined sharply after intervention misalignment, despite correct outcomes. This supports treating preference compliance as distinct from task success, although the paper does not define misalignment narrowly as the disregard of explicitly stated rules.

Silver's own evidence remains preliminary. Its sample was small, self-selected, and did not experimentally compare user-authored rules with machine-generated alternatives. Rule 0 is therefore a normative design commitment informed by empirical findings, not a demonstrated claim that user-authored rules always produce better outcomes.

### What would challenge this rule

Evidence that users systematically misunderstand, abandon, or are harmed by managing their own conversational permissions, while genuinely voluntary delegation consistently produces better autonomy outcomes, would challenge the requirement for direct user control and motivate a more explicit delegation model.

### Relationship to existing work

PrefMiner is the closest implementation precedent, but it manages the suppression of incoming notifications rather than authorization for an agent to initiate speech.

Research on interruptibility primarily asks when interruptions are likely to be accepted or responded to. Silver instead separates predictive receptivity from normative permission.

This distinction is consistent with procedural accounts of autonomy associated with [Frankfurt and Dworkin](https://plato.stanford.edu/entries/personal-autonomy/), in which reflective endorsement matters beyond immediate behavioural preferences.

Silver's contribution is not the invention of user-configurable rules. It is the proposal that user-controlled conversational permissions should be a prerequisite for proactive speech, rather than an optional interface feature layered over algorithmic decisions.

Recent alignment work points the same way and also shows why the question is pressing. [Laukkonen et al. (2026)](https://arxiv.org/abs/2605.10310v3) list "being primarily reactive rather than proactive" among the failures of current alignment (p. 1), so the push toward proactive systems is coming from within the field itself, and the same paper asks that such support remain "user-authored" (pp. 3 and 4). Silver treats the second as the condition for the first. The paper also calls for shared protocols between agents: "As with W3C or IEEE for the World Wide Web, we need trusted institutions that design the diplomatic protocols for agents" (p. 25). That is the form Silver takes: an open specification anyone can adopt or challenge, rather than a product.

---

## Rule 1: The Machine Gets One Utterance to Justify Its Entrance

### Origin

Rule 1 originates from the asymmetry between human and machine-initiated speech. In ordinary conversation an unsolicited contribution can be questioned, challenged, or treated as inappropriate, and the speaker pays something for it. A proactive agent can initiate speech without facing equivalent social consequences.

Silver therefore requires the agent to make its entrance intelligible from the outset: on whose behalf it speaks, what motivated the intervention, and why the intervention is warranted now.

The principle also reflects experience designing production conversational interfaces, where an opening utterance must establish its relevance within seconds or the call ends. Establishing commercial or task relevance is not, however, the same as justifying an intrusion into a person's attention.

### Why the rule is stated as recoverability rather than content

An earlier draft required the first utterance to state identity, purpose and timing. That draft failed its own example. "Your train leaves in ten minutes" is a good opening and it names no speaker.

The requirement is therefore stated as what the listener must be able to recover, not as what the utterance must contain. This permits context to carry part of the load, and it remains testable: you can ask a listener what they understood and why they think the agent spoke.

It also settles a question of form. All three of the following satisfy Rule 1:

- *Your train leaves in ten minutes.*
- *Your train leaves in ten minutes, and it is a twelve-minute walk.*
- *I am interrupting because your train leaves in ten minutes and you may need to leave now.*

The third is permitted but not required. Explicit meta-commentary is a design choice, not a protocol obligation.

### Identity means the principal, not the voice

Requirement 1.2 is the least obvious part of this rule and the part I consider most important.

On a device worn all day, announcing "this is Silver" conveys nothing. The user knows the voice. What they cannot know is **on whose behalf** it is speaking: their own calendar, an employer's application, or a commercial service that paid for the slot.

Goffman's production format (Goffman, *Forms of Talk*, 1981) supplies the vocabulary. A speaker decomposes into the *animator* who produces the sound, the *author* who composed the words, and the *principal* whose position the words represent. A proactive agent is always the animator. Rule 1.2 requires that the principal be identifiable.

Without this, an agent can satisfy every other requirement in the protocol while concealing who is actually speaking through it.

### Evidence and its limitations

Conversation analysis provides the theoretical foundation. [Sacks, Schegloff and Jefferson (1974)](https://doi.org/10.2307/412243) describe turn-taking as an organised system in which opportunities to speak are interactionally structured rather than arbitrary. [Schegloff (1968)](https://doi.org/10.1525/aa.1968.70.6.02a00030) examines summons-answer sequences, in which a summons establishes contact and makes a subsequent move relevant. Answering a summons makes the recipient available; it does not establish that the initiator's topic is worthwhile.

That distinction is why Silver separates obtaining the floor (Rule 5) from accounting for the use of it (Rule 1).

[Yang (2026), *Proactive AI: From Turns to Replannable Dialogue Timelines*](https://arxiv.org/abs/2610.05159) formalises the same separation from the systems side. Its statement is worth quoting directly:

> Before delivery, every planned message must be reconsidered against the current context; reaching a scheduled time does not itself authorize delivery.

A previously identified opportunity does not justify speaking at a later moment. Rule 1 is the conversational expression of that constraint.

[Jarvis (Oh et al., 2026b)](https://arxiv.org/abs/2610.07506), from the same laboratory as LlamaPIE, builds a proactive speech agent for multi-party conversation and reports a live study with 23 participants. Two things are relevant. It develops interaction techniques for taking the floor in live speech, which supports negotiated rather than automatic entry. And it stays silent 97% of the time when the group resolves an issue itself, which is evidence for scarcity (Rule 4) more than for Rule 1. Note that the published abstract describes these as interaction techniques generally; the paper's body states that participants, asked to choose, preferred an agent that raises its hand before speaking to one that speaks directly, and that 21 of 23 preferred having the cited source shown. The exact preference split is given only in Figure 6(d), so only the direction is reported here.

Silver's own study in Brno found that unsolicited interventions disrupted conversational flow and that participants requested a mechanism for granting the agent the floor. **Rule 1's specific requirement was not tested.** No evidence in these materials shows that an explicit opening improves autonomy, trust, or acceptance compared with a shorter one.

### What would challenge this rule

Controlled evidence that explicit first-utterance justification consistently increases cognitive burden or disruption without improving understanding, perceived control, or the ability to evaluate an intervention would challenge the requirement and favour contextual or non-verbal alternatives.

More narrowly: if listeners can reliably recover the principal without any cue, requirement 1.2 is unnecessary.

### Relationship to existing work

Conversation analysis explains how openings and speaking rights are interactionally organised. Research on interruption timing asks when interventions are likely to be accepted. Yang formalises when a planned message may still be delivered.

Silver adds a normative requirement that none of them states: once an agent has the floor, the grounds for its intervention must be recoverable immediately, and the party it speaks for must be identifiable.

The contribution is not a theory of conversational openings. It is an accountability requirement that can be implemented and tested, and that separates permission to enter from justification for entering.

*Bibliographic note: Sacks, Schegloff and Jefferson (1974), "A simplest systematics for the organization of turn-taking for conversation," Language 50(4), 696-735, DOI 10.2307/412243. Schegloff (1968), "Sequencing in Conversational Openings," American Anthropologist 70(6), 1075-1095, DOI 10.1525/aa.1968.70.6.02a00030.*

---

## Rule 2: Not Answering Must Be Free

### Origin

Rule 2 originates from the distinction between requesting someone's attention and creating an obligation to respond.

In human conversation a summons makes an answer relevant, and the absence of one is noticeable and accountable. A proactive agent can reproduce that expectation cheaply, through repeated prompts, persistent indicators, or escalating notifications. But a machine's request for attention should not carry the social weight of one made by a person.

Silver therefore treats non-response as a legitimate outcome, not a failed interaction to be repaired. A summons that receives no answer expires. The agent does not repeat itself, does not ask for acknowledgment, and does not accumulate pressure to engage.

### What "free" means, in three layers

The word carries more than it looks like, and the three layers are not equally easy to verify.

**Interaction cost.** No further sound, vibration, or repeated request. Testable directly, and covered by 2.1, 2.3 and 2.5.

**System cost.** No loss of function, no reduced permissions, no change in how the agent treats the user afterwards. Also testable, and covered by 2.4 and 2.7.

**Psychological cost.** No guilt, no implication that the user has failed to engage. This is the layer that matters most and the only one that cannot be settled by inspecting code. Requirement 2.6 prohibits the most obvious form of it, an agent referring to the user's silence. The rest requires user research.

"Without penalty" means the absence of cost imposed by the system. It is not a claim that ignoring important information is without consequence in the world.

### Why expiry rather than deferral

The closest precedent in the literature takes the opposite default.

Horvitz, Apacible and Subramani (UM 2005) investigated **bounded deferral**: a notification is held while the user is busy, but once the maximum deferral interval is reached it is delivered regardless, and in their formulation it fires "immediately even if they still remain busy." The urgency parameter that overrides the user's state is set by the interrupting party.

That design balances interruption cost against the decaying value of delayed information. It optimises for eventual delivery. **It does not preserve the user's ability to remain unavailable**, because waiting it out is not an available move.

Silver inverts the default. An unanswered request expires rather than becoming progressively harder to ignore. This is the single clearest point of departure between this protocol and the notification literature it grows out of.

### Evidence and its limitations

[Schegloff (1968)](https://doi.org/10.1525/aa.1968.70.6.02a00030) describes summons-answer sequences as organised conversational actions in which a summons makes an answer conditionally relevant, so that its absence becomes accountable. Rule 2 deliberately departs from this human convention: a machine summons must not make silence costly.

Research on interruptibility shows that availability and willingness are distinct. Mehrotra and colleagues separate **attentiveness**, shaped by the user's activity and how a notification is presented, from **receptivity**, shaped by the type of information and the sender's relationship to the recipient. Neither establishes consent.

Interruption is also not always unwanted, and the evidence cuts against an absolutist reading of this rule. Iqbal and Horvitz (CSCW 2010) found that all twenty participants re-enabled notifications after a period without them. [Pielot and Rello (MobileHCI 2017)](https://doi.org/10.1145/3098279.3098526) ran thirty participants through twenty-four hours without push notifications and found benefits to concentration alongside **reduced felt connectedness (p = 0.002)** and concern about missing information. Their largest single effect was a drop in the participants' own responsiveness. Note that measures of stress were not significant (p = 0.395 and 0.168) and loneliness was only marginal (p = 0.071), so the word "anxiety" in the paper's title should not be cited as a finding.

These results caution against equating autonomy with the elimination of notifications. Rule 2 does not require permanent silence. It requires that engagement remains voluntary.

[Jarvis (Oh et al., 2026b)](https://arxiv.org/abs/2610.07506) is the closest precedent for negotiated conversational entry and reports a live study with 23 participants. The published abstract describes interaction techniques for taking the floor in live speech; the paper's body confirms that participants preferred an agent that raises its hand before speaking to one that speaks directly, and section 3.3.2 confirms that an unacknowledged hand raise is discarded after 60 seconds. In any case the study does not establish whether unanswered requests should expire, whether repetition creates pressure, or what expiry interval is appropriate.

**Rule 2's mechanism has been tried only in a small pilot.** Study 1 examined how people judged interventions they received, not what happens when a summons is ignored. In the Study 2 pilot (three participants) no summons was repeated and nobody was penalised for not answering, yet two of the three expected to lose something by not answering. The system layer held; the psychological layer did not follow from it automatically. See the [Study 2 pilot report](../studies/study2-pilot-report.md).

### Why information is retained rather than discarded

Three options were available for an expired summons.

**Discard it.** Maximum protection against repeated interruption, but useful information is lost and the user cannot recover from a moment of inattention.

**Retain it, pull only.** The summons disappears, the information remains available if the person goes looking, and nothing signals that it is there.

**User-authorized deferral.** The person permits certain categories to return once, after a stated interval.

The second is the default (2.8) and the third is available through Rule 0. The first is rejected because it punishes inattention with loss.

The subtle part is that retention must be strictly pull-initiated. Any indicator that something is waiting is a badge, and a badge converts silence back into a cost. That is why 2.5 and 2.8 have to be read together.

### What would challenge this rule

Evidence that silently expiring requests systematically undermines users' longer-term autonomy, while explicitly authorized reminders or bounded escalation preserve control without creating pressure, would challenge the prohibition on repeat summonses and favour a deferral model.

More narrowly: if users report that an expired summons produced more rumination than a delivered one would have, requirement 2.1 is achieving the opposite of its purpose.

### Relationship to existing work

Notification-deferral research optimises when information should be delivered. Conversation analysis describes the obligations a summons creates. Neither asks whether a machine should be able to create such an obligation at all.

Silver changes the governing objective: the system must preserve the user's ability to decline through inaction alone.

The contribution is not the invention of dismissible notifications. It is the proposal that non-response be a first-class outcome rather than a failure to be recovered from, and that the burden of ending an unanswered exchange fall on the machine rather than the person.

---

## Rule 3: The Turn Must Be Worth Its Price

### What the rule says

The agent MUST NOT initiate speech without a recorded basis for treating the intervention as worth the attention it takes.

### Why the requirement is on the record, not on the judgement

The obvious way to write this rule is to require the agent to evaluate whether the expected value of speaking exceeds the cost of interrupting. That version cannot be conformance-tested. There is no way for an implementer, a reviewer or a user to check whether an agent weighed expected value correctly, because the inputs are private to the agent and the output is a judgement rather than a fact. A MUST that nobody can fail is not a normative requirement, it is a statement of intent.

What can be tested is whether the agent kept a record. So the rule separates the two: the judgement itself carries a SHOULD (3.3), and the MUST attaches to the existence and retrievability of the grounds (3.1, 3.2). This is the standard move in auditable systems. You cannot verify a decision; you can verify that the decision has a trace, and then let the person affected inspect it.

This also does work that nothing else in the protocol does. Rule 0 gives the user authority over the rules. Rule 3.1 gives the user the material they need to revise those rules intelligently, because a log of why the system spoke is the only honest input into deciding what it should be allowed to say next. Without it, Rule 0 asks the user to legislate blind.

### What an interruption costs

**Mark, Gudith and Klocke (CHI 2008), *The Cost of Interrupted Work: More Speed and Stress*.** Participants completed interrupted tasks faster than uninterrupted ones (20.3 and 20.6 minutes against 22.8), and reported higher stress, higher frustration, higher time pressure and more effort. The paper measures no resumption lag.

This matters for how Rule 3 is written. The familiar claim that every interruption costs some number of minutes of refocusing is not what this study found, and the rule does not rest on it. The cost an interruption imposes is better described as effort and stress than as lost time, which is precisely why the protocol does not try to quantify it and does not require the agent to.

**Iqbal and Bailey (2006), and the breakpoint literature more broadly.** Interruption cost varies with where in a task it lands. An interruption at a subtask boundary is cheaper than one mid-operation. This supports 3.3's inclusion of the user's current activity as a factor, and supports leaving the weighting unspecified: the function is situational, and a specification that fixed it would be wrong in most situations.

**Fischer et al. (2010).** In a small diary study, the content of a mobile notification mattered more to how people received it than its timing did. Treated here as directional rather than settled, given the sample size. Its relevance is that it cuts against the assumption that timing optimisation is the whole problem, which is the assumption Rule 3 is arguing with.

**Mehrotra, Pejovic, Vermeulen, Hendley and Musolesi, and the attentiveness line of work.** Receptivity to notifications is not a stable trait; it moves with context and state. Again, an argument for a situational SHOULD rather than a fixed formula.

### Why brevity is the wrong measure

An early draft of this rule required utterances to be as concise as possible. That is wrong, and the example that breaks it is simple. "You should leave now" is four words and leaves the listener holding a question: why, how long do I have, can I finish this first. "Your train leaves in fifteen minutes and the walk takes twelve" is longer and ends the exchange. The second costs less attention in total even though it costs more words.

So 3.5 requires minimising the total attention the intervention consumes, including whatever is needed afterwards to understand it or act on it. Word count is a proxy that fails in the direction that matters, because the cheapest-looking utterance is often the one that forces a follow-up turn.

**Zhang, Rezaeian, Ballesteros, Sun, Geyer, Chilton, Yu, Benajiba and Roth (arXiv:2610.24411, 17 October 2026), *Ask Less, Ask Better: Allocating User Attention in Proactive LLM Agents with Interruption Budgets*.** The paper separates how often an agent asks from how well it asks, scoring the second with a user-attention cost that charges extra for questions that are hard to read or not worth asking. Two findings are load-bearing here. First, at a fixed number of questions, human annotators agreed with that cost about which conversation demanded more effort 75% of the time, which is direct evidence that attention cost and turn count are different quantities. Second, holding user-attention cost constant, the best models extracted more than twice the task reward from their questions as the worst, so quality of asking varies independently of quantity.

That is the cleanest available support for splitting Rule 3 from Rule 4. Asking less and asking better are distinct goals, in the authors' own words. Rule 4 governs how many turns an agent gets. Rule 3 governs whether a given turn earns its price. Neither substitutes for the other, which is what 3.7 makes explicit: having something valuable to say is not a licence to exceed a budget.

One caution on using this paper. Its setting is clarifying questions in text-based customer-service tasks, scored partly by an LLM judge. It is not a study of unsolicited spoken interruption, and should be cited for the distinction it draws rather than as evidence about speech.

### Who decides what counts as valuable

This is the part of the rule most likely to be implemented badly. A system that ranks value by task utility will reliably deliver work reminders and reliably suppress everything else, which means it will be at its most intrusive exactly when the user is least working.

The Brno workshop data (n=16) says this ranking is wrong on its own terms. The utterance type that scored best was praise. It is not actionable, carries no task utility and would be filtered out by any productivity-weighted valuation. Hence 3.8: an intervention may be worth its price without being actionable.

And hence 3.4, which forbids the agent from substituting a general ranking of importance for the user's own. Value under this protocol is not a property of information. It is a property of the relationship between that information and a particular person at a particular moment, and the only party with access to that is the person. Rule 0 is where they say so. Where they have said nothing, Rule 0.7 applies and the system stays quiet, which is the correct default: an unexamined guess about what someone will value is not authorization.

The same risk is named from the other side by [Laukkonen et al. (2026)](https://arxiv.org/abs/2605.10310v3), writing about systems meant to promote wellbeing: "Designing models meant to encourage flourishing can easily overstep moral boundaries if the system includes hidden normative beliefs, pushes users toward a limited set of values, and justifies these nudges as benevolent" (p. 4). A benevolent valuation is still a substituted one, and 3.4 forbids the substitution, not only the self-interested kind.

### The price is not always paid by one person

Bone-conducted audio leaks. Spoken interventions in shared space are heard by people who never granted anything. 3.6 does not attempt to solve this, and this protocol is not built on it. What 3.6 forbids is the specific error of treating the user's consent as covering a cost other people are paying. Measuring that leakage is listed as open work, not settled here.

### Where this rule stands relative to the field

**Horvitz (1999), *Principles of Mixed-Initiative User Interfaces*.** An agent should act when the expected utility of acting exceeds that of staying silent. Rule 3 keeps the shape of this and changes its status. For Horvitz, expected utility decides. Here it is a threshold the agent must clear and record, after which Rule 0, Rule 4 and Rule 5 still have to be satisfied. An agent can clear Rule 3 and still have no right to speak.

**Horvitz, Apacible and Subramani (UM 2005), bounded deferral.** Holds a message until a bounded interval expires or the user becomes available. Shares with Rule 3 the recognition that cost is time-varying. Differs in that deferral ends in speech by default; under Rule 2 an unanswered summons ends in silence.

### What this rule does not yet have

- No defined format for the record required by 3.1. For a first version the content is specified (3.2) and the encoding is not. A conformance suite will need one.
- No test for 3.5. Total attention consumed is the right quantity and is not directly observable. The nearest available proxy is whether the user had to ask a follow-up question, which Study 2 can log.
- No empirical calibration of 3.3. The weighting is deliberately unspecified, which means two conformant implementations can behave very differently. That is a known cost of this version.

---

## Rule 4: Turns Should Be Scarce

### What the rule says

The agent MUST operate within a finite, user-controlled budget of proactive conversational initiations.

### Origin

Every intervention can clear Rule 3 and the set of them can still be too many. Rule 3 asks whether a particular turn is worth its price. Rule 4 asks whether the agent still has any claim on the user's attention at all. These are different questions and an agent can pass the first indefinitely while failing the second.

In human interaction, repeatedly interrupting carries a social cost that accumulates on the interrupter. A proactive agent faces no equivalent. Without an explicit limit it will keep finding new occasions to speak, each defensible on its own terms. Rule 4 supplies the missing cost.

### Cumulative load has an explicit precedent

**Mark, Gudith and Klocke (CHI 2008), *The Cost of Interrupted Work: More Speed and Stress*.** 48 participants, a 3x2 design, within-subjects factor of interruption context at three levels (none, same context, different context), between-subjects factor of media (telephone or instant message). Interrupted participants completed the task faster (20.31 and 20.60 minutes against 22.77 baseline, p<.05) with no difference in errors or politeness, and reported significantly higher stress, frustration, time pressure, effort and mental workload. The authors' interpretation is that people compensate by working faster and writing less, and pay for it in strain.

Three findings in this paper do specific work for Rule 4.

**First, the authors state the cumulative-management idea directly.** "Technology could be used to keep track of and control interruptions over a long period of time so as not to overload people." That is a 2008 precedent for budgeting interruptions over a period rather than optimising them one at a time, in the authors' own words rather than inferred from their data.

**Second, context made no difference to disruption cost.** Interruptions sharing the topic of the primary task were no cheaper than unrelated ones; stress was significantly elevated in both conditions against baseline and the contrast between them was not significant. Participants in the authors' earlier field work had *reported* same-context interruptions as beneficial, and this experiment shows the measured cost is the same either way.

This is the empirical ground under 4.5. If relevance does not reduce the cost of an interruption, relevance cannot buy an exemption from the budget. An agent that reasons "this one is on-topic, so it is nearly free" is reasoning from a perception the evidence contradicts.

**Third, individual differences predicted disruption cost.** Openness to experience and need for personal structure were both significant predictors of time to complete interrupted work (F(2,47)=3.41, p<.04, R-squared .14), and the authors conclude with "the need for customization for systems to fit people's preferred interruption tolerance."

This answers the question of where the number comes from. Interruption tolerance is a personal quantity, measurably so. A specification that fixed the budget at three or five or ten would be asserting something this study says is not uniform across people. So 4.2 requires the value to exist and to be the user's, and specifies nothing further.

**Limits on using this paper.** Interruptions arrived every two minutes, far above anything Silver would produce, and the session lasted about ninety minutes. The authors are explicit that they cannot say whether people would adapt over longer exposure or whether the strain would keep rising. The paper supports treating cumulative load as real and worth limiting. It does not support any particular limit.

### Frequency and quality are separately controllable

**Zhang et al. (arXiv:2610.24411, 2026), *Ask Less, Ask Better*.** Restricting agents to one to three questions reduced measured user-attention cost by 36 to 73% while retaining 86 to 94% of the task reward earned with unlimited questioning. Eight models, four customer-service domains.

The relevant point is the shape of that trade, not the numbers. A large reduction in attention cost bought a small reduction in task performance, which is evidence that unconstrained questioning is not near any efficient frontier: most of the value is obtainable within a tight budget. It also establishes that frequency and quality are separable knobs, which is why Rule 3 and Rule 4 are separate rules rather than one.

The setting is text-based clarifying questions scored partly by an LLM judge, not unsolicited speech in a shared physical space. Cite it for the separability and the shape of the trade-off; it establishes no budget for a wearable.

### Why the summons is what gets counted

The strongest design decision in this rule is that the budget is charged at the request for the floor, not at the speech that follows.

The obvious argument is that a request for attention is already a claim on attention, and that counting only accepted interventions would let the agent summon without limit while never technically spending anything.

There is a second argument that matters more, and it comes from Rule 2. If only accepted summonses were charged, then answering would spend the user's quota and ignoring would preserve it. The user would have a standing incentive to ignore the agent in order to bank turns for later. That is a system-imposed cost on responding, which is the mirror image of the harm Rule 2 exists to prevent. Charging at summons time makes response and non-response cost exactly the same, which is the only arrangement under which Rule 2.7 holds.

### Scarcity is not minimisation

**Pielot and Rello (MobileHCI 2017, arXiv:1612.02314), *Productive, Anxious, Lonely: 24 Hours Without Push Notifications*.** 30 volunteers disabled all notification alerts for 24 hours, compared against a baseline day. They felt less distracted and more productive, and also less able to be as responsive as others expected, and less connected to their social group. Measures of stress were not significant. About two thirds intended to change how they manage notifications, and two years later half were still following through.

This is the counterweight to Rule 4 and belongs in the rationale rather than being quietly omitted. Silence has costs of its own, and they are not symmetrical with the costs of interruption: one shows up as strain, the other as reduced connectedness and concern about missing information. A protocol that read scarcity as "speak as rarely as possible" would be optimising one of these at the expense of the other on the user's behalf, which is the error Rule 0 exists to prevent.

Hence the closing paragraph of the rule. Rule 4 does not ask the agent to say as little as possible. It denies that the user's attention is unlimited, and leaves the setting of the limit to the person who pays for it.

### Exhaustion, exceptions, and the leak

The hardest case is a spent budget and genuinely urgent information. Three approaches are available: a hard cap, reserved allocations per category, or explicit user-defined exceptions.

The protocol does not need a new mechanism for any of these, because a reserved allocation and an exception are both authorizations, and authorizations are Rule 0's subject. So 4.8 routes them there, which means they inherit visibility (0.1), stated consequences (0.2), revocability (0.3) and the prohibition on self-expansion (0.4).

What 4.8 adds is the prohibition that matters. An exception mechanism does not leak through the exception itself; it leaks through classification. An agent that may speak past its budget for emergencies and that decides for itself what counts as an emergency has no budget. So the criteria must be the user's, the agent may not widen them, and which exception it invoked must be recorded under Rule 3.1. This is where Rule 3's record requirement earns its place: it is the enforcement mechanism for Rule 4's exceptions.

Two smaller leaks are closed alongside it. 4.7 forbids announcing exhaustion, because an announcement that the agent has run out of turns is itself a turn. 4.6 forbids remaining budget from being an input to the decision to initiate, which rules out an agent that speaks more freely early in a period or spends down a surplus before it expires. Together with 4.4, which forbids carry-over, these prevent the budget from being gamed from the inside.

### Relationship to existing work

Interruption management has largely optimised individual notifications: their timing, their relevance, their delivery. Mark et al. proposed managing cumulative load and did not build it. Zhang et al. operationalise frequency as a constrained resource and evaluate it. Neither places the limit under the user's authority, and neither charges the request for attention separately from the attention itself.

The contribution claimed here is not the interruption budget. It is the integration of a budget into a permission protocol, where the number is the user's, the request is what gets charged, and no prediction of usefulness can raise the ceiling.

### What would challenge this rule

Evidence that fixed user-set budgets consistently suppress information users afterwards judge they wanted, while adaptive systems with no explicit numerical limit preserve both attention and perceived autonomy at least as well.

### What this rule does not yet have

- No empirically grounded budget value, by design, and no evidence that users can set one well. Trigger-action programming research says user-authored rules fail in predictable ways, and a budget is a user-authored rule.
- No test for 4.3's exchange boundary. The bounded interval is unspecified, so two conformant implementations can differ on what counts as one initiation.
- Study 1 does not bear on frequency. All participants heard the same prerecorded sequence, so the design compared utterance types and not intervention rates. Any claim about budgets from that data would be unsupported.
- The research question remains open and is the natural subject of a later study: does a user-controlled interruption budget improve perceived autonomy and reduce cumulative disruption, compared with relevance-based intervention alone?

---

## Rule 5: Knock Before Speaking

### What the rule says

Before initiating an unsolicited spoken intervention, the agent MUST request the conversational floor and MUST receive it before speaking.

### Origin

The Wizard-of-Oz study at Festival Prototyp in Brno (October 2026, n=16) used prerecorded interventions that entered ongoing human conversation without asking. Participants in all three discussion groups independently proposed that the agent should signal its intention before delivering anything. The proposal was unprompted and it was the only design suggestion that recurred across every group.

That is the origin of the two-stage structure: request the floor, then speak if and only if it is granted. The distinction the rule rests on is that announcing an unavoidable interruption is not the same act as asking permission to interrupt.

### Where the structure comes from

**Schegloff (1968), *Sequencing in Conversational Openings*, American Anthropologist 70(6), 1075-1095, DOI 10.1525/aa.1968.70.6.02a00030.** Describes the summons-answer sequence, in which an opening action establishes contact and makes an answer conditionally relevant. The paper's own abstract names the two properties this protocol borrows: **nonterminality**, that a summons sequence cannot be the whole interaction and projects something further, and **conditional relevance**, that the absence of an answer to a summons is noticeable and accountable rather than neutral.

Silver takes the sequential structure and removes one of its obligations. In human talk, conditional relevance means failing to answer a summons is a social event that can be held against you. Under Rule 2 it is not: the user may ignore the summons and nothing follows. That is a deliberate departure from the source rather than an application of it, and it is the single most important difference between a human knocking and a machine knocking. A machine's summons must be answerable with nothing, and nothing must cost nothing.

**McFarlane (2002), four methods for coordinating interruption.** Immediate, negotiated, mediated and scheduled. Negotiated interruption lets a system signal that it has something pending while leaving the user in control of when to deal with it. Separating an attention signal from the delivery of information is therefore twenty-four years old and this protocol must not claim it.

### The closest prior work, and what it costs this rule

**Oh, Hiraki, Li, Tsvetkov and Gollakota (arXiv:2610.07506, 5 October 2026), *Jarvis: A Proactive Speech Agent for Multi-Party Conversations*.** A real-time agent that listens to a multi-party discussion grounded in a shared document and intervenes when the group misses or misstates a fact and does not correct itself within a few turns. Live study with 23 participants over 14 Zoom sessions, 164 decided interventions, 134 spoken.

This paper is close to Rule 5, and the honest reckoning matters more than a novelty claim.

In its hand-raise mode, described in section 3.3.2, Jarvis holds its response and raises a hand, speaking only after a participant gives it the floor by wake word or an explicit phrase such as "go ahead, agent." If nobody calls on it within 60 seconds, the response is **discarded** and the hand is lowered, so stale information is not delivered. Nine of the 164 interventions expired that way. In section 6 the authors frame the mechanism explicitly: "our hand-raise mode doubles as a per-intervention consent mechanism, letting the group admit each intervention and decide how forward the agent should be."

So Jarvis independently implements four things this protocol specifies: a summons that carries no content (a raised hand discloses nothing about the message), a requirement of affirmative grant before speech, a bounded expiry that ends in silence and discard rather than delivery, and consent granted per intervention rather than once for the session. Those map onto 5.1, 5.2, 5.6 and 5.7, and onto Rule 2.1. On the preference question the paper reports that participants, asked to choose, preferred an agent that raises its hand before speaking to one that speaks directly.

This protocol therefore does not introduce the contentless summons, the affirmative grant, or their combination.

### What is left after that

Four differences survive, and they are narrower and more defensible than the claim they replace.

**Authorship of the rules.** Jarvis's behaviour is governed by thresholds the researchers set empirically: a persistence threshold, a claim-matching cutoff, a resolution-score fraction, and the timing windows including the 60 second expiry. The authors name this as a limitation, writing that the right values may differ across groups and documents and that learning or adapting them per group is future work. The user does not set them. Rule 0 is the part of this protocol with no counterpart in Jarvis, and Rule 2.2 makes the expiry interval the user's rather than the designer's.

**Who grants the floor.** In Jarvis the group admits the intervention, in practice the lead participant. Rule 5.4 requires the grant to come from the user whose attention is being claimed, and forbids accepting it from anyone else. In a meeting the group is arguably the right authority. On a body-worn device it is not, and the difference is not cosmetic.

**No budget.** Jarvis has no limit on how often it may raise its hand. Each intervention is individually consented and the cumulative claim is unbounded. Rule 4 has no counterpart in that design.

**The setting.** Jarvis is evaluated in remote meetings with per-participant audio streams, and its hand-raise is *visual*, costing bystanders nothing. The authors state the limit themselves: "Co-located groups are harder: one shared acoustic space makes speaker separation and diarization the bottleneck, and the agent becomes a voice in the room."

That last sentence describes Silver's setting exactly, named as the unsolved harder case by the strongest paper in the area. It is also why Rule 3.6 carries more weight here than it would there. A raised hand on a screen is seen only by people already attending to the screen. An audible or bone-conducted summons in a shared room is perceptible to people who granted nothing, which means the summons itself, not only the message, leaks.

### Why the summons must not carry the message

The test is the train example. If the agent asks "Can I tell you that your train leaves in five minutes?" it has delivered the message while appearing to request permission for it. The grant is then meaningless, because there is nothing left to grant. So 5.1 forbids the summons from disclosing the substance of what follows.

It does not forbid all information. A category-coded summons, one that distinguishes a personal message from a work item without conveying either, remains permitted where the categories are defined under Rule 0. This is deliberate for two reasons. A strictly contentless summons gives the user no basis for deciding whether to grant the floor, which makes the decision cheap to refuse and hard to make well. And comparing contentless with type-coded summonses is a planned study, so a specification that forbade the second would rule out the protocol's own experiment.

### Why absence of refusal cannot be a grant

The modality of the grant is left open: speech, a gesture, a touch, a button. What 5.3 forbids is the inference. Three specific inferences are named because each is a plausible implementation shortcut: treating no refusal as consent, treating the user's availability as consent, and treating a pause in the surrounding conversation as consent. The third is the most dangerous, because a voice-activity detector can identify a gap in speech and an engineer can easily mistake that gap for an invitation. It is not one. A silence is an opening in the acoustic signal, not a transfer of the floor.

5.5 adds the other half, which comes from Rule 2. If the only cheap exit were an explicit refusal, the user would be obliged to act on every summons, and the obligation Rule 2 removes would come back through Rule 5. So doing nothing must be a complete answer, and refusing must cost no more than ignoring.

### Two leaks closed

5.7 prevents a granted floor from widening. Permission is for the intervention summoned, and the agent may not pivot to a second topic inside the same exchange, which would convert one grant into unlimited speech.

5.8 forbids a summons escalating in salience while it waits. Rule 2.3 already forbids a second summons for the same event, but a single summons that grows louder or longer or more insistent would achieve the same effect without technically repeating. A knock that gets harder until answered is a demand.

### The research question

Does a contentless summons requiring affirmative permission preserve perceived autonomy better than negotiated interruption that reveals information or proceeds without explicit acceptance?

This is the defensible form of the question. It is answerable, it does not require the claim that the summons is new, and after Jarvis it is the version that still has no answer: that paper compares hand-raise against speaking directly, but it does not isolate a strictly contentless summons from a category-coded or content-bearing one, and it does not vary who holds authority over the thresholds.

### A caution to keep in the document

A summons does not by itself produce autonomy. It is another claim on attention, and a protocol consisting of Rule 5 alone would have added a second interruption in front of the first. Only the combination makes it a control: Rule 0 puts the rules in the user's hands, Rule 2 makes ignoring free, Rule 4 bounds how many times the agent may ask, and Rule 5 makes entry an explicit transition rather than an automatic consequence of the agent finding something worth saying.

### What this rule does not yet have

- No evidence for the strict version. The Brno study did not test a summons at all, since all participants heard the same prerecorded sequence with no request stage. Rule 5 is a design hypothesis grounded in conversation analysis, interruption-management research and participants' unprompted suggestions.
- No modality finding. Whether the summons should be audible, haptic or something else is untested, and loudness and leakage to other people have not been measured.
- No resolution of 5.1's open question. The Study 2 pilot used only the contentless form, and all three participants asked for some indication of type or sender. Contentless against category-coded is the comparison still to run, and the protocol permits both.

---

## Three clauses added to earlier rules

These belong to existing rules rather than new ones.

**0.8, authorization comes only from the user.** Rule 0 said the user holds final authority but did not say from whom authorization may not be accepted. The gap matters for an agent that speaks on behalf of third parties: a commercial partner or the provider itself could supply an authorization the user never granted, and nothing in Rule 0 forbade honouring it. 0.8 closes that, and combined with 1.2, which requires an originating party to be identifiable, it covers disclosure of commercial interest without a separate rule.

A stronger version was considered and rejected for now: a rule forbidding commercially motivated proactive speech *even where the user permits it*. That is a different normative act, eligibility rather than transparency, and it conflicts with Rule 0's premise. A rule overriding what the user has chosen to allow requires an argument that some permissions are not the user's to grant, and this protocol does not make that argument. Deferred rather than dismissed.

**1.6, inferences may not be stated as facts.** Rule 1 governs what the first utterance must convey, so the requirement belongs there rather than in a rule of its own.

**Tarvirdians, Hung and Oertel (arXiv:2608.17054, August 2026, Findings of EMNLP 2026), *Why This and Not That? A Collaborative Reflection Approach for Understanding Thought Coverage in Decision Making Support Dialog*.** The argument is that decision-support agents choose actions such as probing or redirecting on the basis of observed behaviour, while the same behaviour can have different causes, deliberate prioritisation or limited self-access among them. Current policies therefore risk premature assumptions about the user's state. Their method surfaces the hidden inference step: the agent shows the user the reflection pattern it noticed, asks the user to interpret it, and then asks how to continue, at moments that replace what would otherwise be a silent strategic decision. Across 232 such moments they derive a taxonomy of nine interpretation categories, and participants recognised the agent's observation in 89.2% of them.

That last figure is what makes 1.6 implementable rather than aspirational. Stating an observation and leaving its meaning open is something people can follow: they recognised what the agent had noticed nearly nine times in ten. So the clause asks for the observation to remain recoverable as an observation, which is a property of the utterance, rather than for the agent to be correct about the user's state, which is not checkable.

**3.9, the basis must still hold at delivery.** 3.1 requires the basis to be recorded when the decision is made, and nothing required it to survive until the words arrive. Under Rule 5 there is a gap between the summons and the grant, and under Rule 2.2 that gap is user-configurable and may be long. An intervention reading "your train leaves in fifteen minutes" authorized at one moment and delivered several minutes later is no longer the intervention that was justified. 3.9 requires re-verification immediately before delivery and abandonment where the basis or the authorization has lapsed.

---

## Rule 6: Yield the Floor

### What the rule says

The right to speak is not the right to continue speaking. The agent MUST relinquish the floor when the user claims it.

### Why this is a separate rule

Rules 0 through 5 all govern the decision to speak, and that decision is complete before the first word. The protocol had no force at all once speech was under way. That is a gap in time rather than in subject matter, and it rested on an assumption the protocol's own foundation denies: that granting the floor settles the matter. Schegloff's nonterminality says the opposite. Answering a summons opens an interaction; it does not conclude one. Rule 5 therefore cannot absorb Rule 6, because the two take effect at different moments. Together they complete the cycle: request, grant, speak, yield.

### The evidence, and the asymmetry in it

**Mathur and Manocha (arXiv:2610.20172, 14 October 2026), *MultiPartyTurnBench: Benchmarking Floor Control in Multi-Party Spoken Dialogue*.** A benchmark of 240 synthetically generated, channel-separated conversations spanning two to five speakers and six interaction types, evaluating end-of-turn detection against interruption detection, where the second task distinguishes genuine floor takeovers from speech that does not take the floor.

The headline result is a stark asymmetry. Five full-duplex agents achieve **86.1 to 95.8% balanced accuracy on turn entry** and **46.9 to 54.7% on selective interruption handling**, which is near chance. Systems that are good at knowing when they may start are barely better than a coin toss at knowing when they must stop. The authors conclude that selective floor control is "a distinct, unresolved challenge for reliable multi-party voice interaction," which is close to an invitation to specify it.

The second result is what shaped the clauses. The failure runs in both directions. **Gemini-3.8-Live yields to 97.7% of backchannels**, and **MiniCPM-o-4.5 yields to only 1.4% of genuine interruptions.** One stops when nobody asked it to; the other will not stop at all.

This is why "when in doubt, yield" is only half a rule. A backchannel is not a claim on the floor. A continuer such as "mhm" or "right" signals attention and *returns* the floor to the speaker, so an agent that treats every vocalisation as a takeover can never finish an utterance. That is a Rule 1 failure wearing a politeness costume, because Rule 1 requires the justification to be recoverable from the first utterance, and an agent cut off mid-justification has satisfied neither rule. Hence 6.4, which forbids treating a backchannel as a floor claim, alongside 6.5, which still resolves genuine ambiguity in favour of yielding.

**Limits on this paper.** The conversations are synthetic and the work is under review. It establishes the asymmetry and names the problem; it does not validate any particular yielding policy, and the protocol should not claim it does.

### What happens to an abandoned intervention

The clause with the sharpest consequence is 6.6. A yielded intervention is not paused, it is dead. The agent may not resume it, finish it later, or mention having been cut off.

That follows from rules already written rather than from a new preference. 1.5 forbids a second utterance justifying the first. 2.3 forbids a further summons concerning the same event. 2.6 forbids referring to the user's non-response. Taken together, these leave no route by which an interrupted intervention can return under its own authority. 6.7 states the only available route, which is a fresh grant under Rule 5 charged as a new initiation under 4.1, and notes plainly that where 2.3 applies there is no route at all.

So the information is often simply lost, and that is the intended price. The escape valve is one the protocol already has: under 2.8 the content may remain retrievable as long as the user initiates the retrieval and the system does not advertise it. 6.8 points at it.

6.9 closes the remaining leak. An agent that treated being interrupted as a signal would learn to speak differently next time, and under 0.4 that inference is exactly what it may not draw. Interruption is not feedback.

### What this rule does not yet have

- No conformance test for 6.4 and 6.5, since distinguishing a continuer from a floor claim is the unsolved problem the benchmark documents. The rule states the obligation and leaves the mechanism open.
- No latency requirement on 6.2. "Immediately" is unquantified, and a conformance suite will need a number.
- Untested on this hardware. Bone conduction means the agent's own speech and the user's voice share a body, which may make detection easier or harder than the benchmark's channel-separated audio suggests.

---

## Rule 7: Let Humans Think First

### What the rule says

The ability to help does not create an obligation to intervene. The agent MUST allow a bounded opportunity for the people present to resolve a matter themselves before intervening in it.

### A deliberate widening of scope

Rules 0 through 6 regulate the agent's claim on a person's attention. Rule 7 regulates its effect on their reasoning. That is a different subject and the protocol should say so rather than let it pass unnoticed.

The widening is deliberate. A protocol that only rations attention is an interruption-management protocol with an autonomy preface attached. The question of when a machine should stay out of someone's thinking is the one that makes this a project about judgement rather than about notification scheduling, and it is the question this project set out to ask. Two questions therefore sit side by side: when does the machine have the right to speak, and when does the person deserve room to think without it.

### Why it is a persistence requirement rather than a principle

An early draft asked the agent to give people adequate room to think. That cannot be written as a normative requirement, for the same reason the first draft of Rule 3 could not: the state it refers to is unobservable. The agent cannot distinguish a person working something out from a person who has given up, and a SHOULD that nobody can evaluate is a sentiment rather than a rule.

What can be specified is persistence. The agent waits for the matter to recur across turns without being resolved, and only then treats it as unresolved. That is a mechanism, it is testable, and it has a working precedent.

**Oh et al. (arXiv:2610.07506), Jarvis.** Intervenes only when the group misses or misstates a fact *and does not correct itself within a few turns*, implemented as a persistence count rather than a model judgement, on the authors' reasoning that no single model output should be able to trigger an irreversible spoken intervention. It stays silent 97% of the time when the group resolves the issue itself.

Their documented failure mode produced 7.4. Jarvis's patience depends on recognising the same problem across turns by embedding similarity, and when a claim is reworded the match fails and the count resets. In their system the result is silence, which is the safe direction. In a system where the count resets *upward* the same bug would produce premature speech, since a rephrased problem would read as a new one. So 7.4 requires rephrasing and partial progress to count as engagement with the matter rather than as a fresh occurrence.

### The strongest evidence for the rule

**Wang et al. (arXiv:2610.25896, 19 October 2026, PACLIC 40), *When Should AI Chime In? Benchmarking Timely Contribution of Proactive Agents in Multi-Party Chat*.** The PITCH benchmark fixes the message and asks only when, or whether, it should appear, which isolates timing from the upstream problems of identifying a need, retrieving information and generating a contribution. 384 candidate contributions, 1,091 judgments, 89 participants across 35 unscripted conversations, with each judgment marking an ideal turn, an acceptable window, or that the contribution should not appear at all. The authors describe it as the first benchmark with large-scale human judgments of proactive agent timing collected from participants in the conversations they were part of.

The finding that matters here: **participants placed messages substantially later than models did**, around 49.3% of the way through a conversation on average against roughly 26.9% for models. People want the machine to wait about twice as long as the machine waits.

That is better support for Rule 7 than the Jarvis example, because it is a direct comparison between model behaviour and the judgment of the people in the conversation, and it says the error is systematic and in one direction. Models do not intervene at random moments; they intervene too early.

PITCH is text-based multi-party chat rather than speech, so it establishes the direction of the error and not its magnitude in a spoken setting.

### Why this is not Rule 3

Rule 3 asks whether an intervention is worth the attention it costs. It can answer yes to a correction that is accurate, timely and cheap, and Rule 7 can still forbid it, because Rule 7 counts something Rule 3 does not: the value of the person doing the reasoning themselves.

Two outcomes make the difference visible. The agent corrects a mistaken fact and the person has the right answer. Or the agent stays quiet, the person finds the error themselves, and exercises their own judgement doing it. The final state of the world is similar and the effect on the person is not. Rule 3's valuation has no term for the second case, which is why the requirement has to sit outside it.

7.6 states the headline normatively, and it is the clause most likely to be resisted in implementation: capability is not a reason. An agent that can answer, and whose answer would be useful, and which has a valid authorization under Rule 0, may still have to stay quiet because the people in the room have not finished.

### What would challenge this rule

Evidence that withholding a correction consistently leaves people with worse outcomes and no measurable gain in autonomy, confidence, or retained judgement, including where they knew the agent was available and chose not to ask.

### What this rule does not yet have

- No evidence that waiting improves autonomy. Both supporting papers establish that models intervene earlier than people want. Neither shows that later intervention produces better judgement, which is an untested step and must not be asserted.
- No value for 7.2. The threshold is the user's under Rule 0, and no study here suggests a number.
- No account of who the "people present" are when the matter belongs to one person. 7.1 is written for a conversation; a user reasoning alone is the harder case and the rule currently treats them identically.
- Study 1 cannot speak to this at all. The prerecorded sequence contained no condition where the agent waited.

---

## Considerations: bystanders and other participants

Not a rule, and a deliberate decision not to make it one. 3.6 carries the minimum, that the user's authorization does not cover attention taken from people who granted nothing, and 5.4 adds that the floor may be granted only by the user and not by anyone else present.

The reason for stopping there is that a normative MUST requires knowing what the agent must do *differently* when more than one person is in the room, and the data does not support an answer yet. In Study 1 participants alternated roles, so nobody was a genuinely uninvolved bystander. Protection of other participants therefore stays a consideration rather than a rule until there is a mechanism to specify.

There is also a scope judgement. The research problem is the legitimacy of proactive speech, and bystander privacy is a large enough question to become the whole project if it were given a rule of its own.

### More than one agent

A second known limitation, and a structural one. Rule 4's budget belongs to an agent, and the attention it rations belongs to a person. Two conforming agents with three initiations each give that person six, and both pass conformance. The limit the user believed they set does not exist.

Nothing in this specification addresses it, and no clause here could, because an agent has no way to discover the others. A shared budget held by the person rather than by any agent is the obvious shape of a solution and it needs a mechanism that does not exist: somewhere outside all of the agents that holds the authorization and the count, which every agent must consult. That is an operating-system function rather than a protocol rule.

It is recorded here rather than declared out of scope because it is not a question Silver declines to answer. It is the question that becomes unavoidable the moment more than one system adopts a protocol like this one, and the per-agent framing of Rule 4 is a known weakness rather than a boundary.

## Prediction as a subordinate mechanism

One clarification worth recording, because it came up as an objection to using turn-taking prediction at all.

Predicting where a gap in conversation will fall is a useful mechanism and the protocol does not prohibit it. The failure would be prediction becoming the authorization: an agent that speaks because it detected an opening has substituted a measurement for a permission. 5.3 already forbids exactly that, naming a pause in surrounding conversation among the things from which a grant may not be inferred.

The distinction is between technology that helps comply with the rules and technology that replaces them. Voice activity projection sits on the first side as long as nothing in the system treats its output as a grant.

## Directions for further research

### Scaffold or crutch: what proactive speech does over time

The studies behind this version ask short-horizon questions: whether a person experiences an intervention as appropriate, whether they feel in control of when they hear it, and whether the system keeps the rules they set. None of them asks what living with a proactive agent does to a person's own capacities over months.

[Laukkonen et al. (2026)](https://arxiv.org/abs/2605.10310v3) frame that question in a way this protocol can use. Arguing that current evaluations are mostly single-turn, they call for "longitudinal methodologies [...] that track whether an agent acts as a scaffold for growth or a crutch that creates psychological dependency" (p. 16). They also propose a criterion for success that goes beyond task completion: "success is measured by the agent's ability to help a user complete a task while simultaneously building the skills needed to eventually perform it independently, or monitor and control it at an expert level" (p. 16). As short-term proxies they suggest shifts in a person's sense of autonomy, competence and relatedness, following self-determination theory (Ryan and Deci, 2000), and a shift from impulsive first-order to reflective second-order desires (p. 16).

For Silver this opens a research question the current protocol cannot answer: **do different forms of proactive speech, over a long period, strengthen or weaken a person's capacity to act on their own?** A reminder that arrives every time may leave someone less able to remember unaided; a summons that waits, or a Rule 7 pause that leaves room to reach a conclusion first, may do the opposite. The protocol constrains when an agent may speak, but it is silent on whether the sum of permitted speech helps a person grow or makes them dependent.

Three constraints follow for any such study.

- It has to be longitudinal and has to measure capacity, not only satisfaction. Self-reports of autonomy and control are a starting point, not an answer.
- Measurement has to stay outside the agent. Under this protocol, outcomes and responses do not feed candidate generation, permissions or frequency. A study of growth may observe the person; it may not turn the agent into a system that optimises for them.
- Flourishing has to be measured with established instruments rather than invented ones. The Global Flourishing Study ([VanderWeele et al., 2025](https://doi.org/10.1038/s44220-025-00423-5)), a longitudinal panel of over 200,000 participants in 22 countries, measures flourishing across health, happiness, meaning, character, relationships and financial security, and is the obvious place to look for them.

Nothing in Study 1 or Study 2 bears on this question. It is recorded here as the next one, not as a claim.

*Bibliographic note: VanderWeele, T. J., Johnson, B. R., Bialowolski, P. T., et al. (2025), "The Global Flourishing Study: Study profile and initial results on flourishing," Nature Mental Health 3(6), 636-653, DOI 10.1038/s44220-025-00423-5, open access via PMC (PMC12165845). Cited in Laukkonen et al. (2026), p. 4. Ryan, R. M., and Deci, E. L. (2000), "Self-determination theory and the facilitation of intrinsic motivation, social development, and well-being," American Psychologist 55(1), 68-78, as listed in the reference list of Laukkonen et al. (2026). Laukkonen et al. (2026): see the bibliographic note under Human autonomy.*

### What the agent says

The Specification governs whether, when and on whose authority an agent speaks, and leaves content out of scope apart from 1.6. Content cannot stay out of the picture entirely. It is likely to be what people write their rules about ("tell me about changes to my plans, never about offers"), and an agent that speaks for a commercial party can satisfy every rule while carrying advertising. 0.8 keeps authorization with the user and 1.2 makes the originating party identifiable, but whether some content should be ineligible for proactive speech even where the user permits it is open, as noted under "Three clauses added to earlier rules". How people express content in their own rules, and where that leaves the boundary between Rule 0 and the content non-goal, is a direction for further research.

---

## References

Preprints are cited as preprints and have not been peer reviewed. DOIs and arXiv identifiers were checked against Crossref and arXiv in December 2026.

- Dubiel, M., Leiva, L. A., Bongard-Blanchy, K., and Sergeeva, A. (2024). "Hey Genie, You Got Me Thinking about My Menu Choices!" Impact of Proactive Feedback on User Perception and Reflection in Decision-making Tasks. *ACM Transactions on Computer-Human Interaction*, 31(5). https://doi.org/10.1145/3685274
- Dworkin, G. (1988). *The Theory and Practice of Autonomy*. Cambridge University Press.
- Fischer, J. E., Yee, N., Bellotti, V., Good, N., Benford, S., and Greenhalgh, C. (2010). Effects of content and time of delivery on receptivity to mobile interruptions. *Proceedings of MobileHCI 2010*. https://doi.org/10.1145/1851600.1851620
- Frankfurt, H. G. (1971). Freedom of the Will and the Concept of a Person. *The Journal of Philosophy*, 68(1), 5-20. https://doi.org/10.2307/2024717
- Goffman, E. (1981). *Forms of Talk*. University of Pennsylvania Press.
- Horvitz, E. (1999). Principles of mixed-initiative user interfaces. *Proceedings of CHI 1999*. https://doi.org/10.1145/302979.303030
- Horvitz, E., Apacible, J., and Subramani, M. (2005). Balancing Awareness and Interruption: Investigation of Notification Deferral Policies. *User Modeling 2005*, Lecture Notes in Computer Science. https://doi.org/10.1007/11527886_59
- Huang, J., and Cakmak, M. (2015). Supporting mental model accuracy in trigger-action programming. *Proceedings of UbiComp 2015*. https://doi.org/10.1145/2750858.2805830
- Iqbal, S. T., and Bailey, B. P. (2006). Leveraging characteristics of task structure to predict the cost of interruption. *Proceedings of CHI 2006*. https://doi.org/10.1145/1124772.1124882
- Iqbal, S. T., and Horvitz, E. (2010). Notifications and awareness: a field study of alert usage and preferences. *Proceedings of CSCW 2010*. https://doi.org/10.1145/1718918.1718926
- Laukkonen, R., Krier, S., Bakalar, C., Chandaria, S., Kringelbach, M., Elwood, A., Ford, D., Rosas, F., Bohacek, M., Franklin, M., Tomašev, N., Chan, S., Rieser, V., Patel, R., Levin, M., and Rao, A. (2026). Positive Alignment: Artificial Intelligence for Human Flourishing. arXiv:2605.10310v3 (preprint). https://arxiv.org/abs/2605.10310v3
- Mark, G., Gudith, D., and Klocke, U. (2008). The cost of interrupted work: more speed and stress. *Proceedings of CHI 2008*, 107-110. https://doi.org/10.1145/1357054.1357072
- Mathur, L., and Manocha, D. (2026). MultiPartyTurnBench: Benchmarking Floor Control in Multi-Party Spoken Dialogue. arXiv:2610.20172 (preprint). https://arxiv.org/abs/2610.20172
- McFarlane, D. C. (2002). Comparison of Four Primary Methods for Coordinating the Interruption of People in Human-Computer Interaction. *Human-Computer Interaction*, 17(1), 63-139. https://doi.org/10.1207/s15327051hci1701_2
- Mehrotra, A., Hendley, R., and Musolesi, M. (2016). PrefMiner: mining user's preferences for intelligent mobile notification management. *Proceedings of UbiComp 2016*. https://doi.org/10.1145/2971648.2971747
- Mehrotra, A., Musolesi, M., Hendley, R., and Pejovic, V. (2015). Designing content-driven intelligent notification mechanisms for mobile applications. *Proceedings of UbiComp 2015*. https://doi.org/10.1145/2750858.2807544
- Mehrotra, A., Pejovic, V., Vermeulen, J., Hendley, R., and Musolesi, M. (2016). My Phone and Me: Understanding People's Receptivity to Mobile Notifications. *Proceedings of CHI 2016*.
- Oh, J., Do, S., Lee, Y.-J., Whang, S. E., and Kang, D. (2026a). Foundations of Proactive Agents: Principles, Technical Layers, and Proactivity-Gym. arXiv:2609.37267 (preprint). https://arxiv.org/abs/2609.37267
- Oh, S., et al. (2026b). Jarvis: A Proactive Speech Agent for Multi-Party Conversations. arXiv:2610.07506 (preprint). https://arxiv.org/abs/2610.07506
- Pielot, M., and Rello, L. (2017). Productive, anxious, lonely: 24 hours without push notifications. *Proceedings of MobileHCI 2017*. https://doi.org/10.1145/3098279.3098526
- Ryan, R. M., and Deci, E. L. (2000). Self-determination theory and the facilitation of intrinsic motivation, social development, and well-being. *American Psychologist*, 55(1), 68-78. https://doi.org/10.1037/0003-066X.55.1.68
- Sacks, H., Schegloff, E. A., and Jefferson, G. (1974). A simplest systematics for the organization of turn-taking for conversation. *Language*, 50(4), 696-735. https://doi.org/10.2307/412243
- Schegloff, E. A. (1968). Sequencing in Conversational Openings. *American Anthropologist*, 70(6), 1075-1095. https://doi.org/10.1525/aa.1968.70.6.02a00030
- Stanford Encyclopedia of Philosophy. Personal Autonomy. https://plato.stanford.edu/entries/personal-autonomy/
- Tarvirdians, Hung, and Oertel (2026). Why This and Not That? A Collaborative Reflection Approach for Understanding Thought Coverage in Decision Making Support Dialog. *Findings of EMNLP 2026*. arXiv:2608.17054. https://arxiv.org/abs/2608.17054
- Ur, B., McManus, E., Pak Yong Ho, M., and Littman, M. L. (2014). Practical trigger-action programming in the smart home. *Proceedings of CHI 2014*. https://doi.org/10.1145/2556288.2557420
- VanderWeele, T. J., Johnson, B. R., Bialowolski, P. T., et al. (2025). The Global Flourishing Study: Study profile and initial results on flourishing. *Nature Mental Health*, 3(6), 636-653. https://doi.org/10.1038/s44220-025-00423-5
- Wang et al. (2026). When Should AI Chime In? Benchmarking Timely Contribution of Proactive Agents in Multi-Party Chat. arXiv:2610.25896 (preprint). https://arxiv.org/abs/2610.25896
- Yang (2026). Proactive AI: From Turns to Replannable Dialogue Timelines. arXiv:2610.05159 (preprint). https://arxiv.org/abs/2610.05159
- Zhang et al. (2026a). From Intelligence to Autonomy: Foundations and Construction of Autonomous Agents for Future Intelligent Systems. arXiv:2610.33445 (preprint). https://arxiv.org/abs/2610.33445
- Zhang, Rezaeian, Ballesteros, Sun, Geyer, Chilton, Yu, Benajiba, and Roth (2026b). Ask Less, Ask Better: Allocating User Attention in Proactive LLM Agents with Interruption Budgets. arXiv:2610.24411 (preprint). https://arxiv.org/abs/2610.24411

---

*Companion to the Silver Specification v0.8.*
