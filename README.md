# Silver

**When may a proactive AI speak first?**

Silver is a behavioural specification for AI systems that start a conversation with a person
who has not asked them to. Its central claim: a machine's growing ability to predict what a
person needs must not become an entitlement to claim their attention. An agent may initiate
only within rules the person has set, must first knock without saying what it wants to say,
and may speak only after an explicit yes.

| | |
| --- | --- |
| [`spec/`](spec/silver-specification.md) | The Silver Specification v0.8: eight rules, 73 requirements. Normative. |
| [`rationale/`](rationale/silver-rationale.md) | The reasoning, evidence and open questions behind each rule. Informative. |
| [`sdk/`](sdk/README.md) | `unasked` 1.0.0, a Python reference implementation of the specification, with its conformance tests. |
| [`studies/`](studies/) | [Study 1](studies/study1-workshop-report.md): an exploratory workshop with 16 participants. [Study 2](studies/study2-pilot-report.md): a moderated in-depth pilot with three participants. |

The worn one-button prototype (bone conduction, a single button) has been built and is being tested. It is the author's own design and is not part of this open release.

## Status

Experimental. The specification has not been reviewed by any standards body, and conformance
with it does not show that a system preserves anyone's autonomy. That is a research question,
and the [Rationale](rationale/silver-rationale.md) says what conformance does not catch.

Comments and challenges are welcome as issues in this repository.

## Licence

Specification, Rationale and study report: CC BY 4.0 (see `LICENSE-docs.md`).
Software: MIT (see `LICENSE`).

Silver was developed by Stepanka Kolosova with a grant from the Cosmos Institute.
