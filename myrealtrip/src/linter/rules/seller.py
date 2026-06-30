"""Seller-information disclosure (전자상거래법 제10조①/제20조②) — the 공정위
Jan-2026 sanction against MyRealTrip. Two deterministic checks:
1) any HYPHENATED 사업자등록번호 (xxx-xx-xxxxx) present with an INVALID checksum, or
2) a seller-info context (통신판매업/사업자정보/사업자등록) missing required identity fields.

Precision: only the hyphenated BRN form is validated, so a bare 10-digit phone/order
number is not flagged. At most one finding per document.
"""
import re

from linter.model import make_finding
from linter.rulepack import meta

_BRN = re.compile(r"\b(\d{3})-(\d{2})-(\d{5})\b")
_CONTEXT = re.compile(r"통신판매업|사업자정보|사업자\s*등록")
_IDENTITY = ("상호", "대표", "주소", "전화")


def _brn_valid(d):
    if len(d) != 10 or not d.isdigit():
        return False
    weights = [1, 3, 7, 1, 3, 7, 1, 3, 5]
    s = sum(int(d[i]) * weights[i] for i in range(9))
    s += (int(d[8]) * 5) // 10
    return (10 - (s % 10)) % 10 == int(d[9])


def _emit(match, span):
    md = meta("SELLER-INFO-MISSING")
    return make_finding(match, "SELLER-INFO-MISSING", md["severity"], md["clause"],
                        md["category"], md["source"], span, rewrite=md["rewrite"])


def scan(text):
    out = []
    for m in _BRN.finditer(text):
        if not _brn_valid(m.group(1) + m.group(2) + m.group(3)):
            out.append(_emit(m.group(0), m.span()))
    ctx = _CONTEXT.search(text)
    if ctx:
        missing = [f for f in _IDENTITY if f not in text]
        if missing or not _BRN.search(text):
            out.append(_emit(ctx.group(0), ctx.span()))
    return out[:1]  # one seller-info finding per document
