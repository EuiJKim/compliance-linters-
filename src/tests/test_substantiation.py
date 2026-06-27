import unittest
from linter.rules import substantiation


class TestSubstantiation(unittest.TestCase):
    def ids(self, text):
        return sorted(f["rule_id"] for f in substantiation.scan(text))

    def test_absolute_rank_claim_low(self):
        fs = substantiation.scan("재구매율 1위")
        self.assertEqual([f["rule_id"] for f in fs], ["SUB-ABSOLUTE"])
        self.assertEqual(fs[0]["severity"], "low")
        self.assertIsNotNone(fs[0]["substantiation"])
        self.assertIn("실증", fs[0]["substantiation"]["evidence_type"])

    def test_functional_claim_medium(self):
        self.assertEqual(self.ids("미백 효과"), ["SUB-FUNCTIONAL"])

    def test_functional_skipped_when_registered(self):
        self.assertEqual(substantiation.scan("주름개선 기능성화장품"), [])

    def test_clean_copy_no_findings(self):
        self.assertEqual(substantiation.scan("향이 좋은 보습 로션"), [])


if __name__ == "__main__":
    unittest.main()
