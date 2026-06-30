"""Layer 1 — unconditional prohibited tokens, data-driven from rulepack.json."""
import functools
import json
import os
import re

from linter.model import make_finding

_RULEPACK = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "data", "rulepack.json"))


@functools.lru_cache(maxsize=1)
def _pack():
    with open(_RULEPACK, encoding="utf-8") as fh:
        return json.load(fh)


def _rules():
    return _pack()["prohibit"]


def scan(text):
    findings = []
    for rule in _rules():
        for pat in rule["patterns"]:
            for m in re.finditer(pat, text):
                findings.append(make_finding(
                    m.group(0), rule["id"], rule["severity"], rule["clause"],
                    rule["category"], rule["source"], m.span()))
    return findings
