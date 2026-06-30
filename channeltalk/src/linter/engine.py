"""Channel Talk integration linter engine: run all rule families -> dedupe (same-rule
containment) -> deterministic order. Plus diff() for before/after regression gating."""
from linter.rules import identity, secret, pii, loader


def _dedupe(findings):
    ordered = sorted(findings, key=lambda f: (f["span"][0], -(f["span"][1] - f["span"][0])))
    kept = []
    for f in ordered:
        s, e = f["span"]
        if any(k["rule_id"] == f["rule_id"] and k["span"][0] <= s and e <= k["span"][1] for k in kept):
            continue
        kept.append(f)
    return kept


def scan(text):
    findings = identity.scan(text) + secret.scan(text) + pii.scan(text) + loader.scan(text)
    findings = _dedupe(findings)
    findings.sort(key=lambda f: (f["span"][0], f["rule_id"]))
    return findings


def rule_ids(text):
    return {f["rule_id"] for f in scan(text)}


def diff(before, after):
    b, a = rule_ids(before), rule_ids(after)
    return {"fixed": sorted(b - a), "remaining": sorted(a & b), "regressed": sorted(a - b)}


def checklist(findings):
    return [{"rule_id": f["rule_id"], "severity": f["severity"], "issue": f["match"],
             "clause": f["clause"], "category": f["category"], "fix": f["rewrite"], "source": f["source"]}
            for f in findings]
