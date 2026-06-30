"""Layer 2 — context-sensitive tagger. Resolves exceptions a blocklist cannot:
- 엑소좀 banned, but 식물/우유(비인체유래) 엑소좀 allowed (MFDS-confirmed exception)
- 여드름/아토피/피부염 + 치료/치유 banned, but + 완화 allowed
- 피부나이 only fires with a numeric modifier (피부나이 -10살)
"""
import functools
import json
import os
import re

from linter.model import make_finding

_RULEPACK = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "data", "rulepack.json"))

_EXOSOME_ALLOWED = ("식물", "우유", "식물성")
_TREAT_CONDITIONS = ("여드름", "아토피", "피부염")
_TREAT_VERBS = ("치료", "치유", "완치")


@functools.lru_cache(maxsize=1)
def _pack():
    with open(_RULEPACK, encoding="utf-8") as fh:
        return json.load(fh)


def _ctx(rule_id):
    return _pack()["context"][rule_id]


def _exosome(text):
    out = []
    meta = _ctx("CTX-EXOSOME")
    for m in re.finditer("엑소좀", text):
        prefix = text[max(0, m.start() - 4):m.start()]
        if any(tok in prefix for tok in _EXOSOME_ALLOWED):
            continue  # 식물/우유 엑소좀 -> allowed
        out.append(make_finding(m.group(0), "CTX-EXOSOME", meta["severity"],
                                meta["clause"], meta["category"], meta["source"], m.span()))
    return out


def _treat(text):
    out = []
    meta = _ctx("CTX-TREAT")
    cond = "|".join(_TREAT_CONDITIONS)
    verb = "|".join(_TREAT_VERBS)
    for m in re.finditer(r"(%s)\s*(%s)" % (cond, verb), text):
        out.append(make_finding(m.group(0), "CTX-TREAT", meta["severity"],
                                meta["clause"], meta["category"], meta["source"], m.span()))
    return out


def _skinage(text):
    out = []
    meta = _ctx("CTX-SKINAGE")
    for m in re.finditer(r"피부나이\s*-?\s*\d+\s*(살|세)?", text):
        if not re.search(r"\d", m.group(0)):
            continue
        out.append(make_finding(m.group(0), "CTX-SKINAGE", meta["severity"],
                                meta["clause"], meta["category"], meta["source"], m.span()))
    return out


def scan(text):
    return _exosome(text) + _treat(text) + _skinage(text)
