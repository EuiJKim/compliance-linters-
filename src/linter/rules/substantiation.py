"""Layer 3 — evidence-gating. Catches claims with NO banned token that still
require 실증(substantiation): absolute/superlative/rank claims and functional
claims lacking a 기능성화장품 registration flag. Attaches the required evidence type.
"""
import json
import os
import re

from linter.model import make_finding

_RULEPACK = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "data", "rulepack.json"))
_EVIDENCE = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "data", "evidence_map.json"))


def _load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def scan(text):
    rules = _load(_RULEPACK)["substantiation"]
    evidence = _load(_EVIDENCE)
    findings = []
    for rule_id, rule in rules.items():
        if rule.get("skip_if") and rule["skip_if"] in text:
            continue
        ev = evidence.get(rule_id, {})
        for pat in rule["patterns"]:
            for m in re.finditer(pat, text):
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
