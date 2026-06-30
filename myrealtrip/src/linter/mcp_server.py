"""Minimal stdlib JSON-RPC (MCP) server for the honest-ux dark-pattern linter.
Tools: lint_listing(path), score_claim(text), compliance_checklist(path),
diff_compliance(before_path, after_path), list_rules(). No third-party deps."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # add src/ for `import linter`

from linter.engine import scan, diff, checklist  # noqa: E402
from linter.rulepack import load as load_rules  # noqa: E402

TOOLS = [
    {"name": "lint_listing", "description": "Scan a checkout/product copy file for dark patterns.",
     "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "score_claim", "description": "Scan a raw checkout/copy string for dark patterns.",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    {"name": "compliance_checklist", "description": "Per-finding remediation for a copy file.",
     "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "diff_compliance", "description": "Compare two versions; returns fixed/remaining/regressed rule ids (PR gate).",
     "inputSchema": {"type": "object", "properties": {"before_path": {"type": "string"}, "after_path": {"type": "string"}},
                     "required": ["before_path", "after_path"]}},
    {"name": "list_rules", "description": "Return the frozen rule pack.", "inputSchema": {"type": "object", "properties": {}}},
]


def _text(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def _call(name, args):
    if name == "score_claim":
        return scan(args.get("text", ""))
    if name == "lint_listing":
        return scan(_text(args["path"]))
    if name == "compliance_checklist":
        return checklist(scan(_text(args["path"])))
    if name == "diff_compliance":
        return diff(_text(args["before_path"]), _text(args["after_path"]))
    if name == "list_rules":
        return load_rules()
    raise ValueError("unknown tool: %s" % name)


def _handle(msg):
    mid = msg.get("id")
    method = msg.get("method")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": "2024-11-05",
            "serverInfo": {"name": "honest-ux", "version": "0.1.0"},
            "capabilities": {"tools": {}}}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = msg.get("params", {})
        try:
            result = _call(params.get("name"), params.get("arguments", {}))
            return {"jsonrpc": "2.0", "id": mid,
                    "result": {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}]}}
        except Exception as exc:  # noqa: BLE001
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32000, "message": str(exc)}}
    if mid is None:
        return None
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "method not found"}}


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        reply = _handle(msg)
        if reply is not None:
            sys.stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
