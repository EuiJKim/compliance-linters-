"""CHT005 — over-shared sensitive PII in the Channel Talk boot profile.
Sending 주민번호/카드/계좌 etc. to a third-party widget violates 개인정보보호법
제23조(민감정보)·제24조(고유식별정보)·제3조(최소수집). Checks keys inside each boot
option object."""
import re

from linter.model import make_finding
from linter.rulepack import meta
from linter.scope import boot_objects

_PII_KEY = re.compile(
    r"['\"]?(rrn|ssn|주민등록번호|주민번호|cardNumber|card_number|카드번호|"
    r"accountNumber|account_number|계좌번호|password|passwd|birth|생년월일|여권)['\"]?\s*:",
    re.IGNORECASE,
)


def scan(text):
    md = meta("CHT005")
    out = []
    for b in boot_objects(text):
        seen = set()
        for m in _PII_KEY.finditer(b["obj"]):
            key = m.group(1).lower()
            if key in seen:
                continue
            seen.add(key)
            out.append(make_finding("profile." + m.group(1), "CHT005", md["severity"],
                                    md["clause"], md["category"], md["source"],
                                    (b["start"], b["start"] + 4), rewrite=md["rewrite"]))
    return out
