import unittest
from linter.engine import scan, diff, _dedupe, rule_ids


class TestEngine(unittest.TestCase):
    def test_deterministic(self):
        t = "199,550원~ 최소 인원 1명 유류할증료 별도"
        self.assertEqual(scan(t), scan(t))

    def test_diff_fixed(self):
        before = "199,550원~ 최소 인원 1명 유류할증료 별도"
        after = "성인 기준 최소 가격 199,550원 총금액 215,000원"
        d = diff(before, after)
        self.assertIn("DRIP-FROMPRICE", d["fixed"])
        self.assertEqual(d["remaining"], [])
        self.assertEqual(d["regressed"], [])

    def test_diff_regressed(self):
        before = "성인 기준 최소 가격 199,550원 총금액 215,000원"
        after = "199,550원~ 유류할증료 별도"
        d = diff(before, after)
        self.assertTrue(d["regressed"])  # a backslide introduces new violations

    def test_dedupe_same_rule_only(self):
        a = {"rule_id": "X", "span": [0, 6]}
        b = {"rule_id": "X", "span": [2, 4]}
        c = {"rule_id": "Y", "span": [0, 6]}
        kept = _dedupe([a, b, c])
        self.assertEqual({f["rule_id"] for f in kept}, {"X", "Y"})
        self.assertEqual(len([f for f in kept if f["rule_id"] == "X"]), 1)

    def test_preselect_clean_when_unchecked(self):
        self.assertNotIn("PRECHECK-ADDON", rule_ids('<input type="checkbox" name="insurance">'))


if __name__ == "__main__":
    unittest.main()
