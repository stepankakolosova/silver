"""Build docs/TRACEABILITY.md: every requirement of the Silver specification, where the
unasked SDK meets it, and which automated tests exercise it, with their result.

Run from the repository root:  python tools/trace_conformance.py

How tests are linked to requirements:
1. tests/test_conformance.py is split into sections headed "# ---- Txx: 0.7, F.1 ----".
   Every test in a section covers the requirements named in its header.
2. A test whose name contains a requirement number (test_5_5_..., test_3_1_3_2_...,
   test_F2_...) covers that requirement.
3. A short, hand-checked list (EXTRA below) links tests in other files that clearly
   exercise a requirement. Nothing is inferred beyond that.
The script then runs those test files with pytest and records pass or fail.
"""
from __future__ import annotations

import ast
import os
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
from unasked import __version__ as SDK_VERSION  # noqa: E402
from unasked.conformance import P1, REGISTRY  # noqa: E402

SPEC = "Silver v0.8, Experimental Draft"
FILES = ["tests/test_conformance.py", "tests/test_device.py",
         "tests/test_review_concerns.py", "tests/test_tcp.py"]

# Hand-checked links for tests outside test_conformance.py. Keep this list short and literal.
EXTRA = {
    "tests/test_conformance.py": {
        # asserts in its body: say() after a user turn needs no new summons (5.9) and is not charged again (4.3)
        "test_1_5_no_second_utterance_without_a_user_turn": ["5.9", "4.3"],
    },
    "tests/test_device.py": {
        "*": ["S.1"],
        "test_device_expires_silently_and_grant_before_summons_does_not_count": ["2.1", "5.2"],
        "test_device_stop_button_cuts_audio_locally_and_host_abandons": ["6.2", "6.6"],
        "test_revocation_reaches_the_device_mid_speech": ["0.6"],
        "test_device_refuse_button_and_wrong_key": ["5.5"],
        "test_link_lost_goes_quiet": ["F.3"],
    },
    "tests/test_review_concerns.py": {
        "test_ledger_outlives_record_retention": ["2.3"],
        "test_ledger_survives_restart": ["2.3"],
        "test_signed_link_authenticates_but_device_cannot_check_the_rules": ["S.1"],
        "test_host_and_device_expire_independently_and_late_grant_is_dead": ["2.1", "5.2", "S.1"],
    },
    "tests/test_tcp.py": {
        "test_full_intervention_over_tcp_with_streamed_audio": ["S.1", "5.2"],
    },
}

# Tests in test_conformance.py that sit under a section header but check something else.
UNLINKED = {"test_one_intervention_at_a_time", "test_registry_covers_all_73_requirements"}

HEADER = re.compile(r"^# ---- (.*?) -+\s*$")
CLAUSE = re.compile(r"\b([FCS]\.\d|\d\.\d)\b")


def _expand(text):
    """'T14: 7.1 to 7.6' -> 7.1..7.6; 'C.1 to C.5' -> C.1..C.5; otherwise every requirement named."""
    out = []
    for m in re.finditer(r"\b([FCS]|\d)\.(\d)\s+to\s+([FCS]|\d)\.(\d)\b", text):
        if m.group(1) == m.group(3):
            out += ["%s.%d" % (m.group(1), i) for i in range(int(m.group(2)), int(m.group(4)) + 1)]
    out += CLAUSE.findall(text)
    return [c for c in dict.fromkeys(out) if c in REGISTRY]


def _from_name(name):
    """test_5_5_..., test_3_1_3_2_... (3.1 and 3.2), ..._and_4_7_..., test_F2_..., test_C5_..."""
    out = []
    m = re.match(r"test_((?:\d_\d_)+)", name)
    if m:
        digits = m.group(1).strip("_").split("_")
        out += ["%s.%s" % (digits[i], digits[i + 1]) for i in range(0, len(digits) - 1, 2)]
    out += ["%s.%s" % g for g in re.findall(r"_and_(\d)_(\d)_", name)]
    out += ["%s.%s" % g for g in re.findall(r"^test_([FCS])(\d)_", name)]
    return [c for c in out if c in REGISTRY]


def map_tests():
    cover = defaultdict(set)
    for rel in FILES:
        path = os.path.join(ROOT, rel)
        lines = open(path, encoding="utf-8").read().splitlines()
        section = []
        heads = {}
        for i, line in enumerate(lines, 1):
            m = HEADER.match(line)
            if m and rel.endswith("test_conformance.py"):
                section = _expand(m.group(1))
            heads[i] = list(section)
        tree = ast.parse("\n".join(lines))
        extra = EXTRA.get(rel, {})
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test"):
                tid = "%s::%s" % (os.path.basename(rel), node.name)
                cl = set()
                if rel.endswith("test_conformance.py") and node.name not in UNLINKED:
                    # a requirement number in the name is more specific than the section header
                    cl = set(_from_name(node.name)) or set(heads.get(node.lineno, []))
                cl |= set(extra.get(node.name, []))
                cl |= set(extra.get("*", []))
                for c in cl:
                    cover[c].add(tid)
    return cover


def run_tests():
    xml = os.path.join(tempfile.mkdtemp(), "r.xml")
    subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--junitxml", xml] + FILES,
                   cwd=ROOT, capture_output=True, text=True)
    result = {}
    for tc in ET.parse(xml).getroot().iter("testcase"):
        # parametrised cases (test_x[a], test_x[b]) roll up into one entry for test_x
        name = "%s::%s" % (tc.get("classname").split(".")[-1] + ".py", tc.get("name").split("[")[0])
        failed = any(child.tag in ("failure", "error") for child in tc)
        skipped = any(child.tag == "skipped" for child in tc)
        r = "fail" if failed else ("skip" if skipped else "pass")
        if result.get(name) in ("fail", "skip") and r == "pass":
            continue
        result[name] = r
    return result


def why_untested(level, klass, how):
    if level != "MUST":
        return "%s, not a requirement" % level
    if klass == 3:
        return "Class 3: cannot be verified by code (content of the utterance)"
    if how == "integrator":
        return "left to the integrating application"
    if how == "structural":
        return "structural: no code path exists that could violate it"
    if how == "none":
        return "not addressed by this SDK"
    return "NO TEST YET"


NOT_CLAIMED = P1.claim()["not_claimed"]


def main():
    cover = map_tests()
    status = run_tests()
    rows, gaps = [], []
    counts = defaultdict(int)
    for clause, (level, klass, how, mech) in REGISTRY.items():
        tests = sorted(cover.get(clause, []))
        res = [status.get(t, "not run") for t in tests]
        if tests:
            verdict = "all pass" if all(r == "pass" for r in res) else "FAILING"
            if clause in NOT_CLAIMED:
                verdict += "; not claimed under P1: " + NOT_CLAIMED[clause]
            cell = "<br>".join("`%s` %s" % (t, "✓" if r == "pass" else r) for t, r in zip(tests, res))
            counts["tested"] += 1
        else:
            verdict = why_untested(level, klass, how)
            cell = ""
            counts["untested_" + ("gap" if verdict == "NO TEST YET" else "ok")] += 1
            if verdict == "NO TEST YET":
                gaps.append(clause)
        if level == "MUST":
            counts["must"] += 1
            if tests:
                counts["must_tested"] += 1
        rows.append("| %s | %s | %d | %s | %s | %s |" % (clause, level, klass, how, cell or "none", verdict))
    total = len(REGISTRY)
    passed = sum(1 for v in status.values() if v == "pass")
    out = [
        "# Requirement to test traceability",
        "",
        "Specification: %s · SDK: unasked %s · Generated by `tools/trace_conformance.py`. Do not edit by hand." % (SPEC, SDK_VERSION),
        "",
        "For every requirement: its level, its verification class (1 observable from outside, 2 needs access to internals, "
        "3 cannot be verified by current methods), where the SDK meets it (see CONFORMANCE.md), the automated tests that "
        "exercise it with their result in this run, and, if there is no test, why.",
        "",
        "## Summary",
        "",
        "| | Count |",
        "| --- | --- |",
        "| Requirements in the registry | %d |" % total,
        "| MUST requirements | %d |" % counts["must"],
        "| MUST requirements with at least one test | %d |" % counts["must_tested"],
        "| Requirements with tests (any level) | %d |" % counts["tested"],
        "| Without a test, for a stated reason | %d |" % counts["untested_ok"],
        "| **Without a test and without a reason (gaps)** | **%d** |" % counts["untested_gap"],
        "| Test functions run / passed | %d / %d |" % (len(status), passed),
        "",
    ]
    if gaps:
        out += ["**Gaps:** " + ", ".join(gaps), ""]
    out += [
        "Linking rules: tests in `test_conformance.py` are linked by their section header and by requirement numbers in "
        "their names; a short hand-checked list links tests in `test_device.py`, "
        "`test_review_concerns.py` and `test_tcp.py`. A requirement met structurally can still have a test that tries "
        "to violate it. A passing test is not a claim: a requirement listed as not claimed under Profile P1 is tested "
        "in simulation, but the SDK does not claim it for the reason given (see CONFORMANCE.md).",
        "",
        "## Requirements",
        "",
        "| Requirement | Level | Class | Where met | Tests | Result |",
        "| --- | --- | --- | --- | --- | --- |",
    ] + rows + [""]
    path = os.path.join(ROOT, "docs", "TRACEABILITY.md")
    open(path, "w", encoding="utf-8").write("\n".join(out))
    print("wrote", path, "| tested", counts["tested"], "| gaps", gaps, "| tests", len(status), "passed", passed)


if __name__ == "__main__":
    main()
