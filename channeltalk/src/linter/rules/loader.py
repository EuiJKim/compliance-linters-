"""Loader / lifecycle rules.
CHT006 sync script loading (WARN), CHT007 server-side execution risk (INFO/advisory),
CHT008 PII-bearing boot before consent (WARN)."""
import re

from linter.model import make_finding
from linter.rulepack import meta
from linter.scope import boot_objects, view_of

_SCRIPT_TAG = re.compile(r"<script\b[^>]*ch-plugin-web\.js[^>]*>", re.IGNORECASE)
_HAS_ASYNC = re.compile(r"(?<![\w-])async(?![\w-])", re.IGNORECASE)  # the async attribute, not data-async
_ASYNC_FALSE = re.compile(r"\.async\s*=\s*false")
_USE_CLIENT = re.compile(r"['\"]use client['\"]")
_REACT = re.compile(r"from\s+['\"]react['\"]|useEffect|useState|export\s+default\s+function")
_PROFILE = re.compile(r"\bprofile\s*:")
_CONSENT = re.compile(r"consent|agree|동의|허용|opt-?in", re.IGNORECASE)


def _emit(rule_id, label, span):
    md = meta(rule_id)
    return make_finding(label, rule_id, md["severity"], md["clause"],
                        md["category"], md["source"], span, rewrite=md["rewrite"])


def scan(text):
    out = []
    # CHT006 — synchronous SDK script loading
    for m in _SCRIPT_TAG.finditer(text):
        if not _HAS_ASYNC.search(m.group(0)):
            out.append(_emit("CHT006", m.group(0)[:60], m.span()))
    for m in _ASYNC_FALSE.finditer(text):
        out.append(_emit("CHT006", m.group(0), m.span()))

    boots = boot_objects(text)
    # CHT007 — boot in a React module with no 'use client' (advisory text proxy)
    if boots and _REACT.search(text) and not _USE_CLIENT.search(text):
        out.append(_emit("CHT007", "boot() in module without 'use client'", (boots[0]["start"], boots[0]["start"] + 4)))

    # CHT008 — PII-bearing boot (has profile) not consent-gated in its enclosing block
    for b in boots:
        if _PROFILE.search(b["obj"]) and not _CONSENT.search(view_of(text, b["start"])):
            out.append(_emit("CHT008", "boot(profile) before consent", (b["start"], b["start"] + 4)))
    return out
