"""Minimal stdlib JSON-RPC (MCP) server. No third-party deps.
Tools: lint_listing(path), score_claim(text), substantiation_checklist(path), list_rules()."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # add src/ for `import linter`

from linter.engine import scan, build_checklist  # noqa: E402

_RULEPACK = os.path.normpath(os.path.join(os.path.dirname(__file__), "data", "rulepack.json"))

TOOLS = [
    {"name": "lint_listing", "description": "Scan a copy file for 화장품법 violations.",
     "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "score_claim", "description": "Score a single ad-copy string.",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    {"name": "substantiation_checklist", "description": "Build the 제14조 substantiation checklist for a copy file.",
     "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "list_rules", "description": "Return the frozen rulepack.", "inputSchema": {"type": "object", "properties": {}}},
]


def _text_of(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def _call(name, args):
    if name == "score_claim":
        return scan(args.get("text", ""))
    if name == "lint_listing":
        return scan(_text_of(args["path"]))
    if name == "substantiation_checklist":
        return build_checklist(scan(_text_of(args["path"])))
    if name == "list_rules":
        with open(_RULEPACK, encoding="utf-8") as fh:
            return json.load(fh)
    raise ValueError("unknown tool: %s" % name)


def _handle(msg):
    mid = msg.get("id")
    method = msg.get("method")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": "2024-11-05",
            "serverInfo": {"name": "cosmetic-ad", "version": "0.1.0"},
            "capabilities": {"tools": {}}}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = msg.get("params", {})
        try:
            result = _call(params.get("name"), params.get("arguments", {}))
            text = json.dumps(result, ensure_ascii=False)
            return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": text}]}}
        except Exception as exc:  # noqa: BLE001
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32000, "message": str(exc)}}
    if mid is None:
        return None  # notification, no reply
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "method not found"}}


def main():
    try:  # ensure UTF-8 JSON on Windows (cp949) consoles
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
