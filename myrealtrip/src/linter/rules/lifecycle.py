"""Subscription-lifecycle dark patterns: 숨은갱신(auto-renew w/o notice) and
반복간섭(nagging re-prompt without opt-out)."""
import re

from linter.model import make_finding
from linter.rulepack import meta
from linter.scope import view_of

_AUTORENEW = re.compile(r"자동\s*갱신|자동\s*연장|auto-?renew", re.IGNORECASE)
_RENEW_OK = re.compile(r"갱신.{0,8}\d+\s*일\s*전|사전\s*고지|사전\s*동의|별도\s*동의")

_REPROMPT = re.compile(r"data-reprompt\s*=\s*[\"']?true|한\s*번\s*더|정말.{0,8}(?:나가|떠나|취소)")
_REPROMPT_OK = re.compile(r"다시\s*묻지|don'?t\s*ask|그만\s*보기", re.IGNORECASE)


def _emit(m, rule_id):
    md = meta(rule_id)
    return make_finding(m.group(0), rule_id, md["severity"], md["clause"],
                        md["category"], md["source"], m.span(), rewrite=md["rewrite"])


def scan(text):
    out = []
    for m in _AUTORENEW.finditer(text):
        if not _RENEW_OK.search(view_of(text, m.start())):
            out.append(_emit(m, "AUTORENEW-NONOTICE"))
    for m in _REPROMPT.finditer(text):
        if not _REPROMPT_OK.search(view_of(text, m.start())):
            out.append(_emit(m, "REPROMPT-NOOPTOUT"))
    return out
