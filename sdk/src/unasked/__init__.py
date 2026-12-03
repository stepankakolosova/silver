"""unasked: a reference implementation of the Silver Specification v0.8.

A behavioural gate for proactive AI. It decides whether an agent may ask for a
person's attention, and it holds the agent to what happens next.
"""
from .adapters import FloorSignal, GrantSignal, SummonsNotDelivered
from .agent import Agent, State
from .budget import BudgetManager
from .conformance import P1, REGISTRY, Profile
from .deferral import MatterStatus, MatterTracker
from .justify import Justifier
from .link import DeviceLink, LoopbackTransport, TcpTransport, load_wav_pcm
from .model import Candidate, Decision, InterventionRecord, ProposalResult, StoreUnavailable, Verdict
from .records import RecordStore
from .rules import Criterion, Rule, RuleStore, Settings, UserRuleEditor

__version__ = "1.0.0"
SPEC_VERSION = "0.8"

# The stable public API (docs/API.md). Names outside this list may change in any release.
__all__ = [
    # the gate
    "Agent", "State", "Candidate", "ProposalResult", "InterventionRecord", "StoreUnavailable",
    # the user's rules and limits
    "Rule", "Criterion", "Settings", "RuleStore", "UserRuleEditor",
    # state the SDK keeps
    "BudgetManager", "RecordStore", "MatterTracker", "MatterStatus",
    # what adapters return or raise
    "GrantSignal", "FloorSignal", "SummonsNotDelivered",
    # conformance claims
    "Profile", "P1", "REGISTRY",
]

# Importable, but EXPERIMENTAL and outside the stability promise: the signed link to
# a worn output device (DeviceLink, LoopbackTransport, TcpTransport, load_wav_pcm) and the
# justifier's internals (Justifier, Decision, Verdict).
EXPERIMENTAL = ["DeviceLink", "LoopbackTransport", "TcpTransport", "load_wav_pcm",
                "Justifier", "Decision", "Verdict"]
