import json
import os
import subprocess
import sys
import unittest

SERVER = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "linter", "mcp_server.py"))
SRC = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))


def _rpc(*messages):
    env = dict(os.environ, PYTHONPATH=SRC, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    proc = subprocess.run([sys.executable, SERVER], input="\n".join(messages) + "\n",
                          capture_output=True, text=True, encoding="utf-8", env=env, timeout=30)
    return [json.loads(l) for l in proc.stdout.splitlines() if l.strip()]


class TestMcp(unittest.TestCase):
    def test_tools_list(self):
        out = _rpc(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}))
        names = {t["name"] for t in out[-1]["result"]["tools"]}
        self.assertEqual(names, {"lint_listing", "score_claim", "compliance_checklist", "diff_compliance", "list_rules"})

    def test_score_claim_drip(self):
        out = _rpc(json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                               "params": {"name": "score_claim", "arguments": {"text": "199,550원~ 최소 인원 1명"}}}))
        payload = json.loads(out[-1]["result"]["content"][0]["text"])
        self.assertEqual(payload[0]["rule_id"], "DRIP-FROMPRICE")


if __name__ == "__main__":
    unittest.main()
