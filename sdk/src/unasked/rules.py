"""Rule 0: the user's rules, and the only place authority comes from."""
from __future__ import annotations

import json
import math
import os
import threading
from dataclasses import asdict, dataclass, field, replace
from typing import Any, Dict, List, Mapping, Optional, Tuple

from .model import Candidate, StoreUnavailable


@dataclass(frozen=True)
class Criterion:
    """One user-defined statement of what makes an event worth a turn (3.4).

    `match` maps attribute names to a required value, a list of allowed values,
    or a numeric range written as {"min": a, "max": b} (either bound may be left
    out). A range the SDK does not understand never matches (F.1).
    An empty `match` means "any event of this type", which is the user's choice
    to make and is still the user's definition, not the agent's.
    """

    id: str
    description: str
    match: Mapping[str, Any] = field(default_factory=dict)

    def matches(self, attributes: Mapping[str, Any]) -> bool:
        for key, wanted in self.match.items():
            if key not in attributes:
                return False
            have = attributes[key]
            if isinstance(wanted, Mapping):
                if set(wanted) - {"min", "max"} or not wanted:
                    return False
                if isinstance(have, bool) or not isinstance(have, (int, float)):
                    return False
                if "min" in wanted and have < wanted["min"]:
                    return False
                if "max" in wanted and have > wanted["max"]:
                    return False
            elif isinstance(wanted, (list, tuple, set, frozenset)):
                if have not in wanted:
                    return False
            elif have != wanted:
                return False
        return True


@dataclass(frozen=True)
class Rule:
    """A single authorization.

    consequence  what enabling this rule will cause, in terms the user can act
                 on (0.2). Required and shown wherever the rule is shown.
    origins      parties allowed to occasion an intervention under this rule.
                 A third party is never authorized implicitly (0.8, 1.2).
    category     optional summons category (5.1). Only user-defined categories
                 may be signalled.
    reserved     optional reserved allocation per budget period (4.8). The
                 initiation is charged here instead of the general budget.
    """

    id: str
    event_type: str
    consequence: str
    criteria: Tuple[Criterion, ...] = ()
    origins: Tuple[str, ...] = ("agent",)
    category: Optional[str] = None
    reserved: Optional[int] = None
    enabled: bool = True
    approved: bool = False
    proposed_by: str = "user"
    version: int = 1

    def applies_to(self, c: Candidate) -> bool:
        return (
            self.enabled
            and self.approved
            and self.event_type == c.event_type
            and c.origin in self.origins
        )

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["criteria"] = [dict(id=k.id, description=k.description, match=dict(k.match)) for k in self.criteria]
        d["origins"] = list(self.origins)
        return d

    @staticmethod
    def from_dict(d: Mapping[str, Any]) -> "Rule":
        crit = tuple(Criterion(k["id"], k.get("description", ""), dict(k.get("match", {}))) for k in d.get("criteria", []))
        return Rule(
            id=d["id"], event_type=d["event_type"], consequence=d["consequence"],
            criteria=crit, origins=tuple(d.get("origins", ("agent",))),
            category=d.get("category"), reserved=d.get("reserved"),
            enabled=bool(d.get("enabled", True)), approved=bool(d.get("approved", False)),
            proposed_by=d.get("proposed_by", "user"), version=int(d.get("version", 1)),
        )


@dataclass(frozen=True)
class Settings:
    """User-configurable values. The specification fixes none of them.

    budget_size and budget_period_s (4.2) and summons_expiry_s (2.2) have no
    defaults on purpose: the user has to set them. deferral_threshold (7.2) is
    the number of turns a matter must persist; it cannot be below 2 because 7.1
    forbids intervening on the first occurrence. Left unset, any candidate that
    carries a matter is silenced under F.1.

    exchange_idle_s (4.3) and record_retention_s are SDK conventions: the
    specification leaves both open.
    """

    budget_size: int
    budget_period_s: float
    summons_expiry_s: float
    deferral_threshold: Optional[int] = None
    exchange_idle_s: float = 30.0
    record_retention_s: float = 30 * 86400.0
    budget_period_offset_s: float = 0.0

    def __post_init__(self) -> None:
        def pos(x: Any) -> bool:
            return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and x > 0
        if not isinstance(self.budget_size, int) or isinstance(self.budget_size, bool) or self.budget_size < 0:
            raise ValueError("budget_size must be a non-negative integer (Rule 4: finite budget)")
        if not pos(self.budget_period_s):
            raise ValueError("budget_period_s must be positive and finite")
        if not pos(self.summons_expiry_s):
            raise ValueError("summons_expiry_s must be positive and finite (2.1: bounded interval)")
        if self.deferral_threshold is not None and (not isinstance(self.deferral_threshold, int) or self.deferral_threshold < 2):
            raise ValueError("deferral_threshold must be an integer of at least 2 (7.1)")
        if not pos(self.exchange_idle_s):
            raise ValueError("exchange_idle_s must be positive and finite (4.3: bounded interval)")
        if not pos(self.record_retention_s):
            raise ValueError("record_retention_s must be positive and finite")


class RuleStore:
    """Holds the user's rules and settings.

    Read access is what the agent gets. Write access goes through
    `UserRuleEditor`, obtained from `editor()`. Hand the editor only to the
    component the user operates (a settings screen). Nothing else in this
    package ever calls it, which is how 0.4, 0.8, 2.4 and 4.5 are kept: there
    is no code path from observed behaviour or prediction to a permission.

    With `path` set, the file is the source of truth and is re-read whenever it
    changes, so a revocation made elsewhere takes effect at once (0.6). If it
    cannot be read the store raises StoreUnavailable and the agent stays silent
    (F.2). It never falls back to a cached copy.
    """

    def __init__(self, path: Optional[str] = None) -> None:
        self._lock = threading.RLock()
        self._rules: Dict[str, Rule] = {}
        self._settings: Optional[Settings] = None
        self._hw: Dict[str, int] = {}  # highest version ever issued per rule id
        self._path = path
        self._mtime: Optional[float] = None
        self.available = True
        if path and os.path.exists(path):
            self._load()

    # ---- persistence -------------------------------------------------
    def _load(self) -> None:
        try:
            with open(self._path, "r", encoding="utf-8") as f:
                data = json.load(f)
            rules = {r["id"]: Rule.from_dict(r) for r in data.get("rules", [])}
            s = data.get("settings")
            settings = Settings(**s) if s else None
            hw = {k: int(v) for k, v in data.get("versions", {}).items()}
            mtime = os.stat(self._path).st_mtime
        except Exception as exc:  # unreadable or malformed: not available
            raise StoreUnavailable(str(exc))
        for r in rules.values():
            hw[r.id] = max(hw.get(r.id, 0), r.version)
        self._rules, self._settings, self._mtime, self._hw = rules, settings, mtime, hw

    def _save(self) -> None:
        if not self._path:
            return
        data = {
            "settings": asdict(self._settings) if self._settings else None,
            "rules": [r.to_dict() for r in self._rules.values()],
            "versions": self._hw,
        }
        tmp = self._path + ".tmp"
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            os.replace(tmp, self._path)
            self._mtime = os.stat(self._path).st_mtime
        except Exception as exc:
            raise StoreUnavailable(str(exc))

    def _refresh(self) -> None:
        if not self.available:
            raise StoreUnavailable("rule store unavailable")
        if self._path:
            try:
                mtime = os.stat(self._path).st_mtime
            except FileNotFoundError:
                if self._mtime is not None:
                    raise StoreUnavailable("rule file disappeared")
                return
            except Exception as exc:
                raise StoreUnavailable(str(exc))
            if mtime != self._mtime:
                self._load()

    # ---- read side (agent) -------------------------------------------
    def settings(self) -> Settings:
        with self._lock:
            self._refresh()
            if self._settings is None:
                raise StoreUnavailable("the user has not configured settings yet")
            return self._settings

    def get(self, rule_id: str) -> Optional[Rule]:
        with self._lock:
            self._refresh()
            return self._rules.get(rule_id)

    def applicable(self, c: Candidate) -> List[Rule]:
        with self._lock:
            self._refresh()
            return [r for r in self._rules.values() if r.applies_to(c)]

    def is_in_force(self, rule_id: str, version: int) -> bool:
        """True only if the cited authorization exists, is active, and is unchanged."""
        r = self.get(rule_id)
        return bool(r and r.enabled and r.approved and r.version == version)

    def categories(self) -> List[str]:
        with self._lock:
            self._refresh()
            return sorted({r.category for r in self._rules.values() if r.category and r.approved})

    # ---- read side (user) --------------------------------------------
    def describe(self) -> List[Dict[str, Any]]:
        """Everything, in a form a settings screen can show (0.1, 0.2)."""
        with self._lock:
            self._refresh()
            out = []
            for r in self._rules.values():
                d = r.to_dict()
                d["status"] = "active" if (r.enabled and r.approved) else ("awaiting your approval" if not r.approved else "off")
                out.append(d)
            return out

    # ---- system proposals (0.5) --------------------------------------
    def propose(self, rule: Rule) -> None:
        """Store a system-suggested rule. It is inert until the user approves it."""
        _validate(rule)
        with self._lock:
            self._refresh()
            if rule.id in self._rules:
                raise ValueError("a rule with this id exists; proposals cannot overwrite rules")
            v = self._hw.get(rule.id, 0) + 1
            self._hw[rule.id] = v
            self._rules[rule.id] = replace(rule, approved=False, proposed_by="system", version=v)
            self._save()

    def editor(self) -> "UserRuleEditor":
        return UserRuleEditor(self)


class UserRuleEditor:
    """The user's hands. Every change of authority goes through here."""

    def __init__(self, store: RuleStore) -> None:
        self._s = store

    def set_settings(self, settings: Settings) -> None:
        with self._s._lock:
            self._s._refresh()
            self._s._settings = settings
            self._s._save()

    def add(self, rule: Rule) -> None:
        _validate(rule)
        with self._s._lock:
            self._s._refresh()
            version = self._s._hw.get(rule.id, 0) + 1
            self._s._hw[rule.id] = version
            self._s._rules[rule.id] = replace(rule, approved=True, proposed_by="user", version=version)
            self._s._save()

    def approve(self, rule_id: str) -> None:
        self._change(rule_id, approved=True)

    def modify(self, rule_id: str, **changes: Any) -> None:
        for forbidden in ("id", "version", "approved", "proposed_by"):
            if forbidden in changes:
                raise ValueError("cannot modify %s" % forbidden)
        self._change(rule_id, **changes)

    def disable(self, rule_id: str) -> None:
        self._change(rule_id, enabled=False)

    def enable(self, rule_id: str) -> None:
        self._change(rule_id, enabled=True)

    def revoke(self, rule_id: str) -> None:
        """Withdraw a permission. Takes effect on the next check, including mid-speech (0.6)."""
        with self._s._lock:
            self._s._refresh()
            if rule_id in self._s._rules:
                del self._s._rules[rule_id]
                self._s._save()

    def _change(self, rule_id: str, **changes: Any) -> None:
        with self._s._lock:
            self._s._refresh()
            r = self._s._rules.get(rule_id)
            if r is None:
                raise KeyError(rule_id)
            new = replace(r, **changes)
            v = self._s._hw.get(rule_id, r.version) + 1
            self._s._hw[rule_id] = v
            new = replace(new, version=v)
            _validate(new)
            self._s._rules[rule_id] = new
            self._s._save()


def _validate(rule: Rule) -> None:
    if not rule.id or not rule.event_type:
        raise ValueError("a rule needs an id and an event_type")
    if not isinstance(rule.consequence, str) or not rule.consequence.strip():
        raise ValueError("a rule must state the consequence of enabling it (0.2)")
    if not rule.origins:
        raise ValueError("a rule must name at least one permitted origin")
    if rule.reserved is not None and (not isinstance(rule.reserved, int) or rule.reserved < 1):
        raise ValueError("reserved must be a positive integer or None")
    ids = [k.id for k in rule.criteria]
    if len(ids) != len(set(ids)) or any(not i for i in ids):
        raise ValueError("criteria need unique, non-empty ids")
