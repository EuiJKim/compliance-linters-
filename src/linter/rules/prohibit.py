"""Layer 1 — unconditional prohibited tokens, data-driven from rulepack.json."""
import json
import os
import re

from linter.model import make_finding

_RULEPACK = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "data", "rulepack.json"))


def _rules():
    with open(_RULEPACK, encoding="utf-8") as fh:
        return json.load(fh)["prohibit"]


def scan(text):
    findings = []
    for rule in _rules():
        for pat in rule["patterns"]:
            for m in re.finditer(pat, text):
                findings.append(make_finding(
                    m.group(0), rule["id"], rule["severity"], rule["clause"],
                    rule["category"], rule["source"], m.span()))
    return findings
