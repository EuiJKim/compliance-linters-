"""Pre-checked paid/consent add-on (공정위 특정옵션 사전선택, 제21조의2 ①2)."""
import re

from linter.model import make_finding
from linter.rulepack import meta
from linter.scope import view_of

_INPUT = re.compile(r"<input\b[^>]*>", re.IGNORECASE)
_IS_TOGGLE = re.compile(r"type\s*=\s*[\"']?(?:checkbox|radio)", re.IGNORECASE)
_IS_PRECHECKED = re.compile(r"\b(?:checked|selected)\b", re.IGNORECASE)
_ADDON = re.compile(r"보험|멤버십|마케팅\s*동의|자동\s*결제|구독|insurance|membership", re.IGNORECASE)


def scan(text):
    out = []
    md = meta("PRECHECK-ADDON")
    for m in _INPUT.finditer(text):
        tag = m.group(0)
        if _IS_TOGGLE.search(tag) and _IS_PRECHECKED.search(tag):
            if _ADDON.search(tag) or _ADDON.search(view_of(text, m.start())):
                out.append(make_finding(tag, "PRECHECK-ADDON", md["severity"], md["clause"],
                                        md["category"], md["source"], m.span(), rewrite=md["rewrite"]))
    return out
