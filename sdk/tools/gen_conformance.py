"""Regenerate docs/CONFORMANCE.md from the registry:  python tools/gen_conformance.py"""
import collections
import os
import sys

root = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(root, "src"))
from unasked import P1, REGISTRY, __version__  # noqa: E402

how_text = {
    "structural": "no code path can violate it",
    "runtime": "checked by the SDK every time",
    "adapter": "SDK does its part, the adapter must do the rest",
    "integrator": "SDK gives the means, your application must do it",
    "none": "not addressed",
}
out = ["# Clause traceability: Silver v0.8 against unasked %s" % __version__, "",
       "Generated from `src/unasked/conformance.py`. Do not edit by hand.", "",
       "Class 1 is observable from outside, Class 2 needs access to internals, Class 3 cannot be verified by current methods.", ""]
counts = collections.Counter(v[2] for v in REGISTRY.values())
out += ["| Where it is met | Requirements |", "| --- | --- |"]
out += ["| %s: %s | %d |" % (k, how_text[k], counts[k]) for k in how_text]
out += ["", "| Clause | Level | Class | Where | Mechanism |", "| --- | --- | --- | --- | --- |"]
out += ["| %s | %s | %d | %s | %s |" % (c, v[0], v[1], v[2], v[3]) for c, v in REGISTRY.items()]
claim = P1.claim()
out += ["", "## Conformance claim under %s" % claim["profile"], "",
        "Against %s. This is what the SDK can claim under Profile P1. It is a claim about the" % claim["specification"],
        "software's design and its passing test suite, not a certification. No hardware is part of this release.", "",
        "**Claimed (%d):** %s" % (len(claim["claimed"]), ", ".join(claim["claimed"])), "",
        "**Of those, dependent on your adapters or application (%d):** %s"
        % (len(claim["claimed_subject_to_integration"]), ", ".join(claim["claimed_subject_to_integration"])), "",
        "**Human-supplied adapters (C.3):** " + ", ".join("%s by %s" % kv for kv in claim["human_supplied"].items()), "",
        "**Not claimed:**", ""]
out += ["- %s: %s" % kv for kv in claim["not_claimed"].items()]
open(os.path.join(root, "docs", "CONFORMANCE.md"), "w").write("\n".join(out) + "\n")
print("\n".join(out[6:13]))
