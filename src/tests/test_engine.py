import unittest
from linter.engine import scan, build_checklist, _dedupe


class TestEngine(unittest.TestCase):
    def ids(self, text):
        return sorted(f["rule_id"] for f in scan(text))

    def test_combines_layers(self):
        # one prohibit + one substantiation in the same copy
        self.assertEqual(self.ids("피부 재생, 재구매율 1위"), ["DRUG-REGEN", "SUB-ABSOLUTE"])

    def test_attaches_rewrite(self):
        f = scan("피부 재생")[0]
        self.assertEqual(f["rewrite"], "피부 컨디션 케어/보습")

    def test_dedupes_nested_match(self):
        # "마이크로 니들" must not also yield a nested "니들" finding
        fs = scan("마이크로 니들")
        self.assertEqual(len(fs), 1)
        self.assertEqual(fs[0]["rule_id"], "PROC-NEEDLE")

    def test_deterministic_same_input_same_output(self):
        self.assertEqual(scan("엑소좀 피부 재생"), scan("엑소좀 피부 재생"))

    def test_dedupe_keeps_distinct_rules_same_span(self):
        # two DIFFERENT rules at the same span must both survive (no silent loss)
        a = {"rule_id": "AAA", "span": [0, 4]}
        b = {"rule_id": "BBB", "span": [0, 4]}
        self.assertEqual({f["rule_id"] for f in _dedupe([a, b])}, {"AAA", "BBB"})

    def test_dedupe_drops_same_rule_nested(self):
        outer = {"rule_id": "X", "span": [0, 6]}
        inner = {"rule_id": "X", "span": [2, 4]}
        self.assertEqual(len(_dedupe([outer, inner])), 1)

    def test_checklist_from_substantiation(self):
        rows = build_checklist(scan("재구매율 1위"))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["claim"], "1위")
        self.assertFalse(rows[0]["evidence_on_hand"])


if __name__ == "__main__":
    unittest.main()
