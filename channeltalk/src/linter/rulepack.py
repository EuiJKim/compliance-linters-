"""Cached loader for the frozen Channel Talk rule pack (metadata + doc/statute mapping)."""
import functools
import json
import os

_PATH = os.path.normpath(os.path.join(os.path.dirname(__file__), "data", "rulepack.json"))


@functools.lru_cache(maxsize=1)
def load():
    with open(_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def meta(rule_id):
    return load()["rules"][rule_id]
