"""Stable finding shape shared by all layers. Plain dict so it JSON-serializes."""


def make_finding(match, rule_id, severity, clause, category, source, span,
                 rewrite=None, substantiation=None):
    return {
        "match": match,
        "rule_id": rule_id,
        "severity": severity,        # "error" | "warn" | "info"
        "clause": clause,            # Channel Talk doc or statute (e.g. "개인정보보호법 제23조")
        "category": category,        # short rule category label
        "source": source,            # public URL
        "span": [span[0], span[1]],
        "rewrite": rewrite,          # remediation suggestion
        "substantiation": substantiation,  # unused here; kept for shape compatibility
    }
