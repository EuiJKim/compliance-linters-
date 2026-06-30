"""3-layer orchestration: PROHIBIT + CONTEXT + SUBSTANTIATION -> deduped,
rewrite-annotated, deterministically ordered findings."""
from linter.rules import prohibit, context, substantiation
from linter.rules.rewrite_table import rewrite_for


def _dedupe(findings):
    """Drop a finding whose span is fully contained in another's of the SAME rule.
    Cross-rule overlaps and equal-span distinct rules are both kept (no silent loss)."""
    ordered = sorted(findings, key=lambda f: (f["span"][0], -(f["span"][1] - f["span"][0])))
    kept = []
    for f in ordered:
        s, e = f["span"]
        if any(k["rule_id"] == f["rule_id"] and k["span"][0] <= s and e <= k["span"][1] for k in kept):
            continue
        kept.append(f)
    return kept


def scan(text):
    findings = prohibit.scan(text) + context.scan(text) + substantiation.scan(text)
    findings = _dedupe(findings)
    for f in findings:
        if f.get("rewrite") is None:
            f["rewrite"] = rewrite_for(f["rule_id"])
    findings.sort(key=lambda f: (f["span"][0], f["rule_id"]))
    return findings


def build_checklist(findings):
    """제14조 substantiation packet rows from Layer-3 findings."""
    rows = []
    for f in findings:
        sub = f.get("substantiation")
        if not sub:
            continue
        rows.append({
            "claim": f["match"],
            "clause": sub.get("evidence_clause", f["clause"]),
            "evidence_type": sub.get("evidence_type", ""),
            "evidence_on_hand": sub.get("evidence_on_hand", False),
            "risk_if_missing": sub.get("risk_if_missing", f["severity"]),
            "source": sub.get("evidence_source", f["source"]),
        })
    return rows
