"""User-verification rules (Channel Talk memberHash / HMAC-SHA256), per-boot-call.
CHT001 impersonation, CHT002 orphan hash, CHT003 static (hardcoded) hash."""
import re

from linter.model import make_finding
from linter.rulepack import meta
from linter.scope import boot_objects

_MEMBERID = re.compile(r"\bmemberId\s*:")
_MEMBERHASH = re.compile(r"\bmemberHash\s*:")
_HASH_LITERAL = re.compile(r"\bmemberHash\s*:\s*['\"]")


def _emit(rule_id, label, pos):
    md = meta(rule_id)
    return make_finding(label, rule_id, md["severity"], md["clause"],
                        md["category"], md["source"], (pos, pos + 4), rewrite=md["rewrite"])


def scan(text):
    out = []
    for b in boot_objects(text):
        obj, pos = b["obj"], b["start"]
        has_id = bool(_MEMBERID.search(obj))
        has_hash = bool(_MEMBERHASH.search(obj))
        if has_id and not has_hash:
            out.append(_emit("CHT001", "boot(memberId without memberHash)", pos))
        if has_hash and not has_id:
            out.append(_emit("CHT002", "boot(memberHash without memberId)", pos))
        if _HASH_LITERAL.search(obj):
            out.append(_emit("CHT003", "memberHash: <string literal>", pos))
    return out
