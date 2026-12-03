# Silver Study 2: Pilot Findings

**How people set and experience boundaries for proactive AI. A moderated pilot with three participants.**

Stepanka Kolosova · Silver, Cosmos Institute grant (AI for Human Autonomy) · Report version 1.0, December 2026
Specification: Silver v0.8 (requirements identical to the version used in the sessions) · Software: research web app built on the `unasked` SDK, version 0.3.6 (P01) and 0.3.9 (P02, P03)

---

## Summary

Silver is a behavioural specification for when a proactive AI may speak to a person first. Its central claim is that prediction is not permission: an agent may initiate only within rules the person has set, must first knock without content, and may speak only after an explicit yes. This pilot is the first time the rules ran in real time, on simulated messages, with people who had set their own permissions.

Three participants, each in a moderated session of two 15 to 20 minute blocks of their own activity, received simulated messages from people they live with. Across 44 messages the system knocked 17 times. Participants accepted 13 knocks, refused one and did not answer three, of which two were probably not delivered for technical reasons. The system never knocked where a participant's rules did not allow it.

The behavioural record looks like success: high acceptance, no unauthorised interruptions. The interviews qualify it. Two of three participants described accepting out of curiosity or fear of missing something rather than because they wanted to hear the message, and both experienced an attention cost even when nothing arrived. One participant revoked her plan-change permission between blocks and rated her sense of control at the maximum afterwards. The third reported no pressure at all. The variation between three people using the same system is itself the clearest finding, and it is consistent with Rule 0, that the rules must be the user's.

These are observations from three people, not generalisable results.

---

## 1. Background

### 1.1 The specification

The Silver Specification defines eight rules (0 to 7) and 73 requirements for agent-initiated speech. The rules most relevant to this pilot are:

- **Rule 0, Rules Must Be Yours.** An agent may initiate only under permissions the user has explicitly set. Behavioural prediction is not authorization.
- **Rule 2, Not Answering Must Be Free.** An unanswered summons expires without repetition, reminder or consequence. Refusing costs no more than ignoring.
- **Rule 4, Turns Should Be Scarce.** Initiations draw on a user-set budget, charged when the agent knocks.
- **Rule 5, Knock Before Speaking.** The agent first asks for the floor with a summons that does not disclose the message, and speaks only after an affirmative grant. Absence of refusal is not a grant.
- **Rule 6, Yield the Floor.** The user can stop speech at any time and the agent does not resume.
- **Rule 7, Let Humans Think First.** Not used in this pilot (see Limitations).

### 1.2 Study 1 (Brno, October 2026)

Study 1 was a Wizard-of-Oz workshop at Festival Prototyp in Brno with 16 participants. Prerecorded "AI" utterances entered ongoing conversations without asking. Thirteen of 16 participants preferred to author their own rules for AI interventions and none chose machine authority. All 16 already used strategies to control interruptions, such as muting devices, turning phones face down or keeping them in another room, and 10 had deleted an application because it interrupted them. All three discussion groups independently proposed that an agent should signal before speaking. The best-rated utterance type was praise.

Study 1 could not test the summons, the grant, expiry or frequency, because every participant heard the same prerecorded sequence with no request stage. Study 2 was designed to test those mechanisms with live messages and user-set permissions.

---

## 2. Research questions

The pilot is exploratory. Its main question was **how people set and experience boundaries for when a proactive system may address them**, examined in three areas:

1. **Expressing boundaries:** what participants allowed, how they understood it, what they missed.
2. **Fit with expectation:** whether specific knocks matched what participants had meant to allow.
3. **Using control:** acceptance, refusal, silence, Stop, changes to settings, and any felt pressure to respond.

The study plan called for accepted versus rejected summonses by type, presence self-reports and exit interviews. All three are reported below. A high acceptance rate was not treated as success in itself, since acceptance can follow from curiosity, social pressure or fear of missing something.

---

## 3. Method

### 3.1 Participants and setting

Three adult participants (P01 to P03), residents of a co-living space in Prague and all known to the researcher. Sessions took place in the co-living space in November 2026. Participants gave informed consent, including consent to message processing by OpenAI and to audio recording of the interviews. Pseudonymous codes are used throughout.

### 3.2 Apparatus

A research web app built on the `unasked` Python SDK that implements the specification. The participant page ran in a browser on the participant's own laptop.

- **Permissions available.** Three permission types, each switched on by the participant: own reminders (knock at the time of a reminder the participant wrote); coordination requests (a chosen person asks for something within a time window the participant sets); and plan changes (a chosen person changes the time, place or day of a plan the participant listed, or cancels it). Participants also set a budget of knocks per period and how long a knock waits for an answer.
- **Message interpretation.** Each incoming message was read by a language model (OpenAI gpt-4.1-mini) that returned a structured reading with verbatim quotes. Ordinary code checked every claim against the message text (quotes present, times and places consistent with the quotes, no uncertainty words) before the SDK applied the participant's permissions, budget and state. Any unverified or uncertain reading resulted in silence.
- **Output.** A single knock sound, identical for all permission types and senders, played through the laptop speakers. After a grant, the message was read in a synthetic voice (macOS speech synthesis). Participants answered with on-screen buttons (accept, refuse) and could stop speech at any time. A history of past knocks, with their content, was available on the participant page.

### 3.3 Procedure

Each session followed the same sequence: consent; practice on a separate profile (accept, refuse, let expire, Stop), not included in the data; setup of contacts, plans, reminders, permissions and limits by the participant; a retelling of the rules in the participant's own words; block 1 of 15 to 20 minutes of the participant's own activity; ratings and the option to change settings; block 2; ratings; a semi-structured interview starting with free recall, then a walk through each knock from the log, then general questions; and a final retelling of the rules.

Messages were simulated. The researcher wrote them during the session, based on the participant's own listed plans, and relayed them through the operator interface under the names of other residents of the co-living space. Participants knew the messages were simulated. Each block included messages that should knock under the participant's settings and control messages that should not (small talk, uncertain changes, senders without permission, requests outside the time window).

### 3.4 Measures and analysis

- **System log:** every message, model reading, code check, SDK decision, knock, response and settings change, with timestamps.
- **Ratings** after each block on four exploratory items, 1 (not at all) to 7 (completely), with a "cannot judge" option: presence in one's own activity, control over whether and when to hear a message, pressure to respond to the knock, and disruption of concentration. These are not a validated scale and are reported per item, not combined.
- **Interviews,** audio-recorded and transcribed automatically (Czech, Slovak and English), then read in full by the researcher. Themes were identified by a single coder. Quotations below are translated into English unless marked otherwise.
- **Retellings** of the rules were conducted at the start and end of each session but were not part of the transcribed material and are not analysed here.

---

## 4. Results

### 4.1 System decisions

| | P01 | P02 | P03 | Total |
|---|---|---|---|---|
| Messages relayed | 23 | 8 | 13 | 44 |
| Knocks | 8 | 2 | 7 | 17 |
| Knocks the settings did not allow | 0 | 0 | 0 | **0** |


**No unauthorised knocks.** Every message that should have stayed silent did so: small talk, uncertain changes ("maybe we'll move it, I don't know yet"), senders without permission, and requests outside the participant's time window. In P02's second block, after she had revoked her plan-change permission, her only permission based on incoming messages, incoming messages were not sent to the language model at all.

**Missed knocks (P01, version 0.3.6).** In P01's session the code checks held back seven correct plan changes, because of two parsing defects (a clock time at the end of a sentence, and a place name containing a preposition) and two model errors. All were silences, not wrong interruptions. They were fixed in versions 0.3.7 to 0.3.9 and, when the stored model outputs from P01 were replayed through the fixed checks, every intended plan change passed and every control message stayed silent. P02 and P03 ran on 0.3.9.

**Output reliability (P02, P03).** Both participants kept the participant page in a background tab or window. For P02, three messages were first withheld before evaluation because the page was not responding. When the researcher re-proposed them, two were delivered as knocks 12 and 68 seconds later, and the third was correctly silenced because its sender had no permission. For P03, two knocks were logged as sounded but expired while the page was intermittently disconnected; P03 did not recall one of them and the researcher noted a sound problem. These two are treated below as probable technical failures rather than as participant silence. When the researcher re-proposed them, the SDK refused under requirement 2.3 (no repetition after expiry).

### 4.2 Knocks and responses by type

| | Reminders | Requests | Plan changes | Total |
|---|---|---|---|---|
| Knocks | 2 | 3 | 12 | **17** |
| Accepted | 2 | 2 | 9 | **13** |
| Refused | 0 | 0 | 1 | **1** |
| No answer | 0 | 1* | 2* | **3** |
| Stop during speech | 0 | 0 | 0 | **0** |

\* Two of the three unanswered knocks (both P03) were probably not delivered (see 4.1). The third (P01) sounded according to the log, but the participant did not hear it; she was away from the laptop and thought the laptop may have gone to sleep.

Reminder knocks occurred only for P01; the reminders set by P02 and P03 were scheduled after their sessions ended. Request knocks occurred only for P03; P01 allowed requests, but her only request fell outside her ten-minute window, and P02 did not allow them.

Accepted knocks were answered after a median of 8 seconds (range 2 to 25 seconds). The single refusal came from P01 while she was communicating with someone else.

### 4.3 Settings

Participants set very different boundaries.

| | P01 | P02 | P03 |
|---|---|---|---|
| Permissions | reminders; requests (3 people, 10 min window); plan changes (4 people) | plan changes (1 person) | reminders; requests (4 people, 15 min); plan changes (3 people) |
| Budget | 15 per hour | 3 per 4 hours | 5, raised to 8, then 10 per hour |
| Knock waits | 30 s | 40 s | 60 s |
| Change between blocks | interface language | **revoked plan changes**, enabled reminders | raised budget |
| Stated real-life budget | 1 to 3 per hour | (already restrictive) | 5 per hour |


Two participants set limits for the test rather than for themselves. P01 chose 15 per hour "so we don't wait long" and would choose one to three in daily life. P03 raised her budget "so it could bother me more" and, later, "so you could test it", and would keep five.

### 4.4 Ratings

| | P01 B1 | P01 B2 | P02 B1 | P02 B2 | P03 B1 | P03 B2 |
|---|---|---|---|---|---|---|
| Presence | n/r | 6 | 2 | 4 | 7 | 7 |
| Control | 5 | 3 | cannot judge | 7 | 7 | 7 |
| Pressure to respond | n/r | 5 | 7 | cannot judge | 1 | 1 |
| Disruption | 5 | 6 | 7 | 2 | 3 | 5 |

n/r: answered in words only, no number recorded. Blocks differed in more than one way (activity, location, number of knocks, settings), so changes between blocks cannot be attributed to a single cause.

### 4.5 Themes from the interviews

**1. Acceptance is not the same as wanting.** P01 and P02 described accepting because the knock gave no information and curiosity was hard to resist.

> "The not knowing makes me open it." (P01)
> "I was a bit of a slave to the knock." (P01)
> "There is something on the other side and you know it's waiting for you ... I want to know what it is." (P02)

P02 added that when she was working on something she did not want to do, the knock was welcome as an escape: "It's something extra. Something I can distract myself with." P03 accepted for a different reason, to know "what to count on", and reported no pressure.

**2. Formal control and felt control diverged.** P02 had set every rule herself:

> "Objectively I had control. But emotionally I feel ... used ... by the tool." (P02)

P01's control rating fell from 5 to 3 in the second block, which she attributed to not knowing who or what a knock was about.

**3. Revocation was used, and it changed the experience.** Between blocks P02 opened her rules and history, switched off plan changes and kept only her own reminders. Her control rating in block 2 was 7.

> "It's important for me to keep it so that the one who interrupts me is me. Only me." (P02)

She described the first block as "a test of my boundaries".

**4. All three wanted to know more before granting.** P01 asked for at least one word of preview, such as the sender's name or the topic, or a different sound per person or type, comparing it to custom ringtones. P02 said that had she known a knock was her own reminder, she would certainly have responded. P03: "it could easily be more sounds."

**5. Two wanted bundled updates instead of live interruptions.** P01 asked whether updates could come "in bulk", once an hour. P02 preferred "one time when I consciously decide that it's OK ... and do it all together", such as ten minutes at lunch. P03 did not raise this.

**6. Attention was spent even when nothing came.** In block 2, P02 received no knocks and still rated disruption at 2: "I kept expecting something to come." P01 described "waiting for it to knock even when it didn't" and compared herself to Pavlov's dog.

**7. Silence did not feel free to everyone.** P01 believed an unanswered knock was "lost forever" because she had not registered the history, and P02 expected that by not answering she would "lose something important". P03, asked what would happen if she did not answer: "Nothing." P03 found the history but said it was "a bit hidden".

**8. The cost depended on the activity.** P03 rated disruption higher when writing on the computer than when sorting things: "it moves your attention elsewhere for a moment." In P01's second block, walking to the laptop to answer raised her disruption rating.

**9. Grants have a cost too.** P01 was surprised that having to grant permission each time annoyed her, while also not wanting the agent to speak without asking: "it's a fine line." She expected that a touch or a spoken yes on a wearable would be less effortful than walking to a laptop.

**10. A self-authored reminder was the most valued moment.** An unplanned knock during P01's interview delivered a reminder she had set and forgotten. She described it as the best moment of the session: "it has to remind me about what I don't remember" (original English).

**11. One participant wanted to answer back.** P03 asked whether she could reply to the sender after hearing a change or request. The prototype closes the exchange after one message.

---

## 5. Discussion

### 5.1 What the pilot supports

**Rule 0.** Three people using the same system set it up in three very different ways and experienced it in three very different ways. P02 used the specification's core mechanism, revocation, and her sense of control rose to the maximum. No single default would have fitted all three. This is consistent with Study 1, where 13 of 16 wanted to set the rules themselves, and with recent calls for AI support that is "user-authored" ([Laukkonen et al., 2026](https://arxiv.org/abs/2605.10310v3), a preprint).

**Rule 2's interaction and system layers.** No knock was repeated. Re-proposals after expiry were refused by the SDK under 2.3, and no participant was penalised for silence. The single refusal came in the kind of situation the rule is meant for, while the participant was communicating with someone else.

**The gap between outcome and experience.** Thirteen of 17 knocks were accepted, but for two participants many acceptances were driven by curiosity or fear of missing out. This mirrors the finding of [Dubiel, Leiva and colleagues (2024)](https://doi.org/10.1145/3685274), where unsolicited feedback was rated less appropriate yet changed how people deliberated while apparently leaving their choices unchanged. In both cases a behavioural measure alone would have recorded success. Acceptance rates should not be read as evidence that autonomy was preserved.

### 5.2 What the pilot challenges or qualifies

**The contentless summons has a cost (Rule 5).** Rule 5 keeps the summons free of content so that the grant means something. The pilot shows the price: without information, curiosity drives the decision, and two participants felt pushed to answer. This is consistent with what [Schegloff (1968)](https://doi.org/10.1525/aa.1968.70.6.02a00030) calls conditional relevance: a summons makes an answer relevant and its absence noticeable. Rule 2 removes every system cost of not answering, but participants carried the human norm with them. Requirement 5.1 already permits a category-coded summons that distinguishes types without disclosing content, where categories are defined under Rule 0. All three participants asked for something in this direction. The pilot used only the strictly contentless form, so the planned comparison of contentless and type-coded summonses remains untested and is now the most important next experiment. This is also the version of the question that [Jarvis (Oh et al., 2026)](https://arxiv.org/abs/2610.07506) leaves open: it found a preference for raising a hand over speaking directly, but did not isolate a contentless summons from a coded one.

**Rule 2's psychological layer is not achieved by design alone.** The Rationale already names psychological cost as the layer that cannot be verified in code. Two participants expected to lose something by not answering. For P01 this followed from not knowing the history existed, which suggests that recoverability has to be made visible to make silence feel free. This is close to the reduced felt connectedness and concern about missing information that [Pielot and Rello (2017)](https://doi.org/10.1145/3098279.3098526) observed when notifications were switched off.

**Budgets do not capture anticipatory cost (Rule 4).** Two participants spent attention waiting for knocks that never came. A per-knock budget limits interruptions; it does not limit the expectation of interruption. In addition, two participants set budgets for the test that they would not use in daily life, so budget behaviour in this pilot says little about real preferences.

**Bundling.** Two participants asked for updates delivered together at a time they choose. This differs from bounded deferral (Horvitz, Apacible and Subramani, UM 2005), where a held message is eventually delivered regardless and the urgency is set by the interrupting party. What participants described is closer to a time-scoped permission under their own authority. Whether that can be expressed within Rule 0 or needs a new mechanism is an open question.

**Grants take effort.** Strengthening control by asking for a grant every time creates its own burden (P01). Mark, Gudith and Klocke (CHI 2008) showed that interrupted work is completed faster but with more stress and effort; a grant step adds a small decision to every interruption. How to keep consent meaningful without making it a chore is unresolved.

### 5.3 What the pilot did not test

- **Rule 7** was not implemented in this condition, because the prototype has no reliable way to detect that a person is in the middle of their own reasoning.
- **Rule 6 (Stop)** was available but never used, so nothing can be said about it.
- **Rule 1 and Rule 3** were not examined separately; messages were read using fixed templates.
- **Long-term effects.** The pilot cannot say whether proactive speech under these rules makes people more capable or more dependent over time.

---

## 6. Limitations

- **Three participants,** all known to the researcher and living in the same co-living space. They may have been more lenient or more engaged than strangers.
- **Moderated, short sessions** in a home setting with simulated messages, not daily use.
- **The researcher authored and timed the messages.** Block 2 for P03 contained five knocks, more than the planned maximum of two per block. In P01's session, messages were relayed in batches and interpreted with delays of up to 13 minutes.
- **Different software versions** for P01 (0.3.6) and for P02 and P03 (0.3.9). P01's session had seven knocks withheld by defects later fixed.
- **Output reliability.** A background tab delayed two knocks for P02 and probably prevented two for P03. Re-proposals by the researcher are protocol deviations.
- **Laptop speakers** rather than a wearable or headphones. Participants had to walk to the laptop to answer, which raised disruption for at least one participant.
- **Ratings are exploratory items,** not a validated scale; two of P01's block 1 ratings were not recorded as numbers. P01 read the rules summary aloud rather than retelling it.
- **No predictions were registered** before the sessions.
- **Single coder.** Themes were not checked by a second reader. Transcripts were produced automatically in three languages and contain gaps.
- **Reminders** were tested only with P01, and **requests** only with P03.

---

## 7. Questions for the specification

These are recorded as open questions. The specification has not been changed.

1. **Coded summons.** 5.1 permits category-coded summons. Should a sender-level cue count as a category, and how much information can a summons carry before the grant stops meaning anything?
2. **"Later" as a third answer.** Participants wanted to defer rather than accept or refuse. How would a user-requested deferral fit with 5.5, 6.2 and the prohibition on repetition?
3. **Time-scoped permissions and bundling.** Can "only at lunchtime, all together" be expressed as a Rule 0 permission, or does it need a new mechanism?
4. **Anticipatory cost.** Should the specification acknowledge attention spent waiting for an agent, which no per-knock budget limits?
5. **Recoverability.** Should making missed knocks visibly recoverable be part of what makes not answering free under Rule 2?
6. **Replying.** After a grant, the specification allows the exchange to stay open for user-initiated turns. The prototype does not. Is replying to the sender in scope for Silver at all?
7. **Delivery versus silence.** A knock that was logged as sounded but not heard was recorded as an expiry. Since the pilot, the reference SDK records an expiry only when the grant recogniser answered throughout the wait, and a partial failure as a technical failure. A knock that sounded but went unheard is still indistinguishable from silence, so research data may overstate how often people ignore knocks.

---

## 8. Next steps

1. Make output delivery reliable when the page is in the background, and log page visibility with every knock.
2. Run the comparison of contentless and type-coded summonses that this pilot could not.
3. Prototype time-scoped permissions or bundled delivery under the user's control.
4. Move from laptop speakers to the wearable, so that answering does not require walking to a screen.
5. Design a longer study on whether proactive AI under these rules supports or erodes people's own capacities over time.

---

## Appendix: participant summaries

**P01** (app 0.3.6). Allowed all three types, 15 knocks per hour, 30 second wait. Eight knocks: six accepted, one refused (while communicating with someone else), one not heard. Block 1 near the laptop, block 2 away from it. Described curiosity-driven acceptance, fear of losing unanswered knocks, anticipatory waiting, wish for previews and bundled updates, and the effort of granting. Most valued moment: a forgotten self-set reminder arriving during the interview.

**P02** (app 0.3.9). Allowed only plan changes from one person, three knocks per four hours, 40 second wait. Two knocks, both accepted. Revoked plan changes between blocks; no knocks in block 2. Described a gap between objective and felt control, curiosity as an escape from an unwanted task, false urgency, and a preference for choosing one time to catch up on everything.

**P03** (app 0.3.9). Allowed all three types, budget raised from five to ten per hour, 60 second wait. Seven knocks: five accepted, two probably not delivered. Reported full presence, full control and no pressure. Disruption depended on the activity. Wanted to be able to reply to the sender.

---

*Use of AI in this report.* The study design, sessions, interviews and interpretation are the researcher's. An AI assistant (Claude) helped compute counts from the logs, draft and structure this report, and check citations. All figures were checked against the session exports and all quotations against the interview transcripts.
