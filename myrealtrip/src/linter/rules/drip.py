"""Drip-pricing family (공정위 순차공개 가격책정, 전자상거래법 제21조의2 ①1).

Clean signal in the SAME view scope = either a total is shown, OR MyRealTrip's
KCA-accepted remediation disclosure ('성인 기준 최소 가격' + '별도 수수료') is present.

Precision: a STRONG lure (a price written as "...원~") fires on its own; QUALIFIER
lures (부터/from/1인/최소/성인 기준) only fire when a price is also in the same view,
so benign copy like "내일부터", "1인분 9000원", "from the team" does not trip.
"""
import re

from linter.model import make_finding
from linter.rulepack import meta
from linter.scope import view_of

_STRONG = re.compile(r"\d[\d,]*\s*원\s*~")
_QUAL = re.compile(r"최소\s*(?:인원|가격)|성인\s*기준|1인(?!분|실)|부터|from", re.IGNORECASE)
_FEE = re.compile(r"수수료|유류할증료|유류할증|세금|봉사료|별도\s*부과")
_TOTAL = re.compile(r"총\s*금액|총액|총\s*결제|결제\s*예정\s*금액|\btotal\b", re.IGNORECASE)
_PRICE = re.compile(r"\d[\d,]*\s*원")
# child price adjacency (either order, within a short window) — heuristic/advisory
_CHILD_PRICE = re.compile(r"(?:어린이|소아|아동)[^\n]{0,12}?\d[\d,]*\s*원|\d[\d,]*\s*원[^\n]{0,12}?(?:어린이|소아|아동)")
_ADULT = re.compile(r"성인")


def _remediated(view):
    return bool(re.search(r"성인\s*기준", view) and re.search(r"최소", view)
                and re.search(r"별도", view) and re.search(r"수수료", view))


def _compliant(view):
    return bool(_TOTAL.search(view)) or _remediated(view)


def _emit(m, rule_id):
    md = meta(rule_id)
    return make_finding(m.group(0), rule_id, md["severity"], md["clause"],
                        md["category"], md["source"], m.span(), rewrite=md["rewrite"])


def scan(text):
    out = []
    for m in _STRONG.finditer(text):
        if not _compliant(view_of(text, m.start())):
            out.append(_emit(m, "DRIP-FROMPRICE"))
    for m in _QUAL.finditer(text):
        view = view_of(text, m.start())
        if _PRICE.search(view) and not _compliant(view):
            out.append(_emit(m, "DRIP-FROMPRICE"))
    for m in _FEE.finditer(text):
        view = view_of(text, m.start())
        if (_PRICE.search(view) or _STRONG.search(view)) and not _compliant(view):
            out.append(_emit(m, "DRIP-NOTOTAL"))
    for m in _CHILD_PRICE.finditer(text):
        if not _ADULT.search(view_of(text, m.start())):
            out.append(_emit(m, "BASELINE-CHILD"))
    return out
