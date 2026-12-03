"""Clause registry, profiles and conformance claims (C.1 to C.5).

`how` says where a requirement is met in this SDK:
  structural  no code path exists that could violate it
  runtime     checked by the SDK every time
  adapter     the SDK does its part; the rest depends on the adapter you plug in
  integrator  the SDK gives you the means; your application has to do it
  none        this SDK does nothing about it either way
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, FrozenSet, List, Tuple

# clause: (level, class, how, mechanism)
REGISTRY: Dict[str, Tuple[str, int, str, str]] = {
    "F.1": ("MUST", 1, "runtime", "Unreadable or malformed input fails closed in Justifier and Agent; unknown adapter answers are never a grant."),
    "F.2": ("MUST", 1, "runtime", "Stores raise StoreUnavailable; Agent turns that into silence. Rule files are re-read, never served from cache."),
    "F.3": ("MUST", 1, "runtime", "Every public Agent method catches all exceptions, stops output and goes idle. Nothing is announced."),
    "0.1": ("MUST", 1, "integrator", "RuleStore.describe() returns every rule and its status. Showing it is your UI's job."),
    "0.2": ("MUST", 1, "integrator", "A rule without a consequence text is rejected. Whether the text is actionable is for you and your users."),
    "0.3": ("MUST", 1, "runtime", "UserRuleEditor.modify / disable / revoke at any time, effective at the next check."),
    "0.4": ("MUST", 2, "structural", "Only UserRuleEditor can change rules. The SDK keeps no behavioural data and has no call into the editor."),
    "0.5": ("MUST", 1, "runtime", "RuleStore.propose() stores system suggestions as unapproved; they authorise nothing until approve()."),
    "0.6": ("MUST", 1, "runtime", "Authorization re-checked while summoning, before delivery and during speech."),
    "0.7": ("MUST", 1, "runtime", "No applicable approved rule: Justifier returns silent."),
    "0.8": ("MUST", 2, "integrator", "Rules name the origins they allow; third parties are never implied. Keeping the editor in the user's hands is yours."),
    "1.1": ("MUST", 3, "integrator", "Content of the utterance. Not verifiable by code."),
    "1.2": ("MUST", 3, "integrator", "Origin is recorded and must be authorised by the rule. Naming the party in the utterance is yours."),
    "1.3": ("MUST", 3, "integrator", "Content of the utterance."),
    "1.4": ("MUST", 3, "integrator", "Content of the utterance."),
    "1.5": ("MUST", 1, "structural", "One utterance per intervention. Agent.say() is refused unless the user has taken a turn since."),
    "1.6": ("MUST", 3, "integrator", "Content of the utterance."),
    "2.1": ("MUST", 1, "runtime", "Deadline set at summons; on expiry the Agent goes idle and emits nothing."),
    "2.2": ("MUST", 1, "runtime", "Settings.summons_expiry_s, no default: the user must set it."),
    "2.3": ("MUST", 1, "runtime", "Permanent event ledger in BudgetManager, never pruned. Needs stable event ids from the candidate source."),
    "2.4": ("MUST", 2, "structural", "No outcome is stored or returned; nothing can widen permissions except the editor."),
    "2.5": ("MUST", 1, "structural", "The SDK produces no indicator of any kind. Your UI must not add one."),
    "2.6": ("MUST", 2, "integrator", "The SDK never exposes outcomes to the caller. Keeping them out of your generator's input is yours."),
    "2.7": ("MUST", 1, "structural", "An expired or refused summons changes no setting and no capability."),
    "2.8": ("MAY", 1, "integrator", "The SDK does not retain message content. A user-initiated retrieval view is yours to build."),
    "3.1": ("MUST", 2, "runtime", "InterventionRecord written before the summons; RecordStore.list_for_user()."),
    "3.2": ("MUST", 2, "runtime", "Record carries occasion, authorization id and version, and the value criterion met."),
    "3.3": ("SHOULD", 3, "integrator", "Optional assessor hook, which can only decline."),
    "3.4": ("MUST", 2, "runtime", "Eligibility requires a match with a criterion the user wrote. No general ranking exists in the SDK."),
    "3.5": ("SHOULD", 3, "integrator", "Not measurable. Assessor hook available."),
    "3.6": ("MUST", 1, "none", "The SDK neither detects other people nor claims their consent."),
    "3.7": ("MUST", 1, "structural", "Value is evaluated before and apart from limits; no value can lift one."),
    "3.8": ("MAY", 1, "runtime", "Criteria are arbitrary user-defined matches; actionability is not required."),
    "3.9": ("MUST", 1, "runtime", "Before delivery: rule in force at the recorded version, expires_at, still_valid()."),
    "4.1": ("MUST", 2, "runtime", "Charged atomically at the summons attempt, whatever happens next. No refund."),
    "4.2": ("MUST", 1, "runtime", "Settings.budget_size and budget_period_s, no defaults."),
    "4.3": ("MUST", 1, "runtime", "One charge per intervention; exchange ends on end_exchange() or idle timeout."),
    "4.4": ("MUST", 2, "runtime", "Counter resets at each period boundary; nothing is carried."),
    "4.5": ("MUST", 2, "structural", "BudgetManager has no reset, refill or raise method."),
    "4.6": ("MUST", 2, "structural", "Justifier has no reference to the budget."),
    "4.7": ("MUST", 1, "runtime", "Exhausted: silent, and nothing says so."),
    "4.8": ("MUST", 2, "runtime", "Rule.reserved, set only by the user; recorded as exception_id."),
    "4.9": ("MUST", 1, "integrator", "BudgetManager.remaining_for_user(); never shown by the SDK."),
    "5.1": ("MUST", 1, "adapter", "The emitter receives a category and nothing else. It never sees the utterance."),
    "5.2": ("MUST", 1, "runtime", "Speech starts only on GrantSignal.GRANT for the armed intervention."),
    "5.3": ("MUST", 1, "adapter", "Anything other than an explicit GRANT is no grant. The adapter must not infer one."),
    "5.4": ("MUST", 1, "adapter", "Binding the grant to the user is the recogniser's job. A bare button cannot do it."),
    "5.5": ("MUST", 1, "runtime", "Refusal and expiry take the same path and leave the same state."),
    "5.6": ("MUST", 1, "runtime", "See 2.1."),
    "5.7": ("MUST", 1, "integrator", "Grant bound to one intervention id. Staying on topic inside the exchange is yours."),
    "5.8": ("MUST", 1, "adapter", "emit() called exactly once. The emitter must not escalate on its own."),
    "5.9": ("MUST", 1, "runtime", "Agent.say() inside an open exchange needs no summons."),
    "6.1": ("MUST", 1, "adapter", "Floor polled on every step while speaking."),
    "6.2": ("MUST", 1, "adapter", "STOP stops output on the same step. Latency is your step interval plus the adapter's."),
    "6.3": ("MUST", 1, "adapter", "CLAIM stops output."),
    "6.4": ("MUST", 1, "adapter", "BACKCHANNEL does not stop output. Only claimable if the recogniser can tell them apart."),
    "6.5": ("MUST", 1, "adapter", "UNCERTAIN, an unknown value or an adapter error all yield."),
    "6.6": ("MUST", 1, "runtime", "Yield ends the intervention. There is no resume."),
    "6.7": ("MUST", 1, "runtime", "A new attempt is a new proposal, and 2.3 blocks it for the same event."),
    "6.8": ("MAY", 1, "integrator", "As 2.8."),
    "6.9": ("MUST", 2, "structural", "Yielding is not stored anywhere."),
    "7.1": ("MUST", 1, "adapter", "Threshold cannot be set below 2."),
    "7.2": ("MUST", 1, "adapter", "MatterTracker counts turns; threshold from the user's Settings."),
    "7.3": ("MUST", 1, "runtime", "Resolved matters are silenced; nothing is said about it."),
    "7.4": ("MUST", 1, "adapter", "Whoever feeds the tracker must keep one id per matter across rephrasing."),
    "7.5": ("MUST", 1, "runtime", "Unknown status: silent."),
    "7.6": ("MUST", 2, "structural", "Capability is not an input. Eligibility comes only from the user's rules."),
    "C.1": ("MUST", 1, "runtime", "Profile.claim() always carries the profile name."),
    "C.2": ("MUST", 1, "runtime", "claim() withholds 6.4 and 6.5 unless backchannels can be distinguished."),
    "C.3": ("MUST", 1, "runtime", "claim() lists human-supplied adapters."),
    "C.4": ("MUST", 1, "runtime", "claim() never lists a Class 3 requirement as verified."),
    "C.5": ("MUST", 1, "runtime", "Profile.check_adapters() rejects a profile narrower than its adapters."),
    "S.1": ("MUST", 1, "adapter", "DeviceLink signs every command; the device also requires its own grant press. Other outputs are yours to secure."),
}


@dataclass(frozen=True)
class Profile:
    name: str
    modalities: FrozenSet[str]
    adapters: Dict[str, str]
    human_supplied: Dict[str, str] = field(default_factory=dict)   # clause -> who supplies it
    distinguishes_backchannels: bool = False
    out_of_profile: Dict[str, str] = field(default_factory=dict)   # clause -> reason not claimed

    def check_adapters(self, floor: Any) -> None:
        """C.5: a profile may not exclude a modality the implementation can act on."""
        extra = set(getattr(floor, "modalities", ())) - set(self.modalities)
        if extra:
            raise ValueError("profile %s excludes modalities the adapter supports: %s (C.5)"
                             % (self.name, ", ".join(sorted(extra))))

    def claim(self) -> Dict[str, Any]:
        claimed: List[str] = []
        not_claimed: Dict[str, str] = {}
        for clause, (level, cls, how, _) in REGISTRY.items():
            if clause in self.out_of_profile:
                not_claimed[clause] = self.out_of_profile[clause]
            elif level != "MUST":
                not_claimed[clause] = "%s, not a requirement" % level
            elif cls == 3:
                not_claimed[clause] = "Class 3: cannot be verified by current methods (C.4)"
            elif clause in ("6.4", "6.5") and not self.distinguishes_backchannels:
                not_claimed[clause] = "satisfied only by lacking the capability (C.2)"
            elif how == "none":
                not_claimed[clause] = "nothing in this implementation addresses it"
            else:
                claimed.append(clause)
        return {
            "profile": self.name,                                   # C.1
            "specification": "Silver v0.8, Experimental Draft",
            "claimed": claimed,
            "claimed_subject_to_integration": [c for c in claimed if REGISTRY[c][2] in ("integrator", "adapter")],
            "human_supplied": dict(self.human_supplied),            # C.3
            "not_claimed": not_claimed,
        }


P1 = Profile(
    name="P1: Explicit-Control Wearable",
    modalities=frozenset({"button"}),
    adapters={
        "summons": "audio signal played by the device",
        "grant": "a press of the device's button",
        "floor": "a press of the device's button while the agent speaks",
        "event identity": "supplied by the originating system",
        "authorization boundary": "the unasked SDK",
        "output": "a worn audio device accepting only signed commands, which speaks only after its own grant press",
    },
    human_supplied={"7.2": "Wizard of Oz operator", "7.4": "Wizard of Oz operator"},
    distinguishes_backchannels=False,
    out_of_profile={
        "5.4": "conditional: a button cannot tell the user from anyone within reach. Claim it only by "
               "stating how the grant control is bound to the user, as an assumption (Appendix A).",
    },
)
