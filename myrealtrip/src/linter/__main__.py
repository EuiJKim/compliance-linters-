"""CLI:  python -m linter scan <path> | diff <before> <after> | selftest"""
import json
import os
import sys

from linter.engine import scan, diff, checklist

_FIXTURES = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "fixtures", "honest-ux.fixtures.json"))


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


def scan_path(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    findings = scan(text)
    print(json.dumps({"findings": findings, "remediation": checklist(findings)}, ensure_ascii=False, indent=2))
    return 0


def diff_paths(before, after):
    with open(before, encoding="utf-8", errors="replace") as fh:
        b = fh.read()
    with open(after, encoding="utf-8", errors="replace") as fh:
        a = fh.read()
    result = diff(b, a)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    # CI gate: non-zero if violations remain or a regression was introduced
    return 1 if (result["remaining"] or result["regressed"]) else 0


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
