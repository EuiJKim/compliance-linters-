"""CLI:  python -m linter scan <path> | diff <before> <after> | selftest

diff is a CI gate: it exits non-zero only when a BLOCKING (error/warn) rule remains or
is newly introduced. INFO/advisory findings never affect the exit code."""
import json
import os
import sys

from linter.engine import scan, diff, checklist
from linter.rulepack import meta

_FIXTURES = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "fixtures", "channel-boot.fixtures.json"))
_BLOCKING = ("error", "warn")


def _norm(findings):
    seen, out = set(), []
    for f in sorted(findings, key=lambda x: x["rule_id"]):
        key = (f["rule_id"], f["severity"], f["clause"], f["rewrite"])
        if key in seen:
            continue
        seen.add(key)
        out.append({"rule_id": f["rule_id"], "severity": f["severity"], "clause": f["clause"], "rewrite": f["rewrite"]})
    return out


def selftest():
    with open(_FIXTURES, encoding="utf-8") as fh:
        cases = json.load(fh)
    passed = failed = 0
    for c in cases:
        got = _norm(scan(c["input"]))
        exp = sorted(c["expected"], key=lambda x: x["rule_id"])
        if got == exp:
            passed += 1
            print("PASS  %s" % c.get("name", c["input"][:40]))
        else:
            failed += 1
            print("FAIL  %s\n  expected=%s\n  got     =%s" % (c.get("name", c["input"][:40]), exp, got))
    print("\n%d passed, %d failed" % (passed, failed))
    return 1 if failed else 0


def _read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def scan_path(path):
    findings = scan(_read(path))
    print(json.dumps({"findings": findings, "checklist": checklist(findings)}, ensure_ascii=False, indent=2))
    return 0


def _blocking(ids):
    return [r for r in ids if meta(r)["severity"] in _BLOCKING]


def diff_paths(before, after):
    result = diff(_read(before), _read(after))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    gate = _blocking(result["remaining"]) + _blocking(result["regressed"])
    return 1 if gate else 0


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "selftest":
        return selftest()
    if len(argv) >= 2 and argv[0] == "scan":
        return scan_path(argv[1])
    if len(argv) >= 3 and argv[0] == "diff":
        return diff_paths(argv[1], argv[2])
    print("usage: python -m linter (scan <path> | diff <before> <after> | selftest)")
    return 2


if __name__ == "__main__":
    sys.exit(main())
