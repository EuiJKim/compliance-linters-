"""Stable finding shape shared by all layers. Plain dict so it JSON-serializes."""


def make_finding(match, rule_id, severity, clause, category, source, span,
                 rewrite=None, substantiation=None):
    return {
        "match": match,
        "rule_id": rule_id,
        "severity": severity,        # "high" | "medium" | "low"
        "clause": clause,            # e.g. "화장품법 제13조 제1호"
        "category": category,        # e.g. "의약품 오인"
        "source": source,            # public URL
        "span": [span[0], span[1]],
        "rewrite": rewrite,          # filled by engine from rewrite_table
        "substantiation": substantiation,  # dict for Layer 3, else None
    }
