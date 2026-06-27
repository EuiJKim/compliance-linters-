"""CLI:  python -m linter scan <path>   |   python -m linter selftest"""
import json
import os
import sys

from linter.engine import scan, build_checklist

_FIXTURES = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "fixtures", "precheck.fixtures.json"))


def _norm(findings):
    return sorted(
        [{"rule_id": f["rule_id"], "severity": f["severity"], "clause": f["clause"], "rewrite": f["rewrite"]}
         for f in findings],
        key=lambda x: x["rule_id"])


def selftest():
    with open(_FIXTURES, encoding="utf-8") as fh:
        cases = json.load(fh)
    passed = failed = 0
    for c in cases:
        got = _norm(scan(c["input"]))
        exp = sorted(c["expected"], key=lambda x: x["rule_id"])
        if got == exp:
            passed += 1
            print("PASS  %r" % c["input"])
        else:
            failed += 1
            print("FAIL  %r\n  expected=%s\n  got     =%s" % (c["input"], exp, got))
    print("\n%d passed, %d failed" % (passed, failed))
    return 1 if failed else 0


def scan_path(path):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    findings = scan(text)
    out = {"findings": findings, "substantiation_checklist": build_checklist(findings)}
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def main(argv=None):
    try:  # ensure Korean output renders on Windows (cp949) consoles
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print("usage: python -m linter (scan <path> | selftest)")
        return 2
    if argv[0] == "selftest":
        return selftest()
    if argv[0] == "scan" and len(argv) >= 2:
        return scan_path(argv[1])
    print("usage: python -m linter (scan <path> | selftest)")
    return 2


if __name__ == "__main__":
    sys.exit(main())
