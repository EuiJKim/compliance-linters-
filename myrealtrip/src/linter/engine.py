"""Dark-pattern engine: run all rule families -> dedupe (same-rule containment) ->
deterministic order. Plus diff() for before/after compliance regression gating."""
from linter.rules import drip, preselect, lifecycle, seller


def _dedupe(findings):
    """Drop a finding contained in another of the SAME rule (keep the longer)."""
    ordered = sorted(findings, key=lambda f: (f["span"][0], -(f["span"][1] - f["span"][0])))
    kept = []
    for f in ordered:
        s, e = f["span"]
        if any(k["rule_id"] == f["rule_id"] and k["span"][0] <= s and e <= k["span"][1] for k in kept):
            continue
        kept.append(f)
    return kept


def scan(text):
    findings = drip.scan(text) + preselect.scan(text) + lifecycle.scan(text) + seller.scan(text)
    findings = _dedupe(findings)
    findings.sort(key=lambda f: (f["span"][0], f["rule_id"]))
    return findings


def rule_ids(text):
    """Unique set of rule_ids fired (for diff/regression gating)."""
    return {f["rule_id"] for f in scan(text)}


def diff(before, after):
    """Compliance regression gate between two versions of the same view."""
    b, a = rule_ids(before), rule_ids(after)
    return {"fixed": sorted(b - a), "remaining": sorted(a & b), "regressed": sorted(a - b)}


def checklist(findings):
    """Per-finding remediation rows."""
    return [{"rule_id": f["rule_id"], "violation": f["match"], "clause": f["clause"],
             "category": f["category"], "fix": f["rewrite"], "source": f["source"]}
            for f in findings]
