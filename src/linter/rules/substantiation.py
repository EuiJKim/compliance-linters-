"""Layer 3 — evidence-gating. Catches claims with NO banned token that still
require 실증(substantiation): absolute/superlative/rank claims and functional
claims lacking a 기능성화장품 registration flag. Attaches the required evidence type.
"""
import functools
import json
import os
import re

from linter.model import make_finding

_RULEPACK = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "data", "rulepack.json"))
_EVIDENCE = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "data", "evidence_map.json"))


@functools.lru_cache(maxsize=None)
def _load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _line_of(text, pos):
    """Return the line containing position `pos` (for line-scoped skip rules)."""
    start = text.rfind("\n", 0, pos) + 1
    end = text.find("\n", pos)
    return text[start:(end if end != -1 else len(text))]


def scan(text):
    rules = _load(_RULEPACK)["substantiation"]
    evidence = _load(_EVIDENCE)
    findings = []
    for rule_id, rule in rules.items():
        skip = rule.get("skip_if")
        ev = evidence.get(rule_id, {})
        for pat in rule["patterns"]:
            for m in re.finditer(pat, text):
                if skip and skip in _line_of(text, m.start()):
                    continue  # registration flag present on the SAME line -> allowed
                findings.append(make_finding(
                    m.group(0), rule_id, rule["severity"], rule["clause"],
                    rule["category"], rule["source"], m.span(),
                    substantiation={
                        "evidence_type": ev.get("evidence_type", ""),
                        "evidence_clause": ev.get("clause", ""),
                        "evidence_source": ev.get("source", ""),
                        "evidence_on_hand": False,   # user-supplied; deterministic default
                        "risk_if_missing": rule["severity"],
                    }))
    return findings
