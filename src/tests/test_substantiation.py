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

    def test_functional_not_skipped_when_flag_on_other_line(self):
        # registration flag on a DIFFERENT line must not suppress an unrelated line's claim
        self.assertEqual(self.ids("주름개선 세럼\n기능성화장품 라인 별도"), ["SUB-FUNCTIONAL"])

    def test_rank_currency_not_flagged(self):
        # "5위안" (currency 위안) and "10위권" are different words, not rank claims
        self.assertEqual(substantiation.scan("5위안 할인, 10위권 진입"), [])

    def test_rank_claim_flagged(self):
        self.assertEqual(self.ids("판매 1위"), ["SUB-ABSOLUTE"])


if __name__ == "__main__":
    unittest.main()
