import unittest
from linter.scope import view_of
from linter.engine import rule_ids


class TestScope(unittest.TestCase):
    def test_view_is_block_bounded(self):
        text = "first block lure\n\nfar away total block"
        v = view_of(text, 0)
        self.assertIn("first block", v)
        self.assertNotIn("far away total", v)

    def test_footer_total_does_not_suppress_first_screen_drip(self):
        # the precision-defining case: a total in a separate block must NOT clear a drip flag
        text = "쿠폰할인가 199,550원~ 최소 인원 1명\n\n총금액은 다음 페이지"
        self.assertIn("DRIP-FROMPRICE", rule_ids(text))

    def test_same_block_total_clears_drip(self):
        text = "성인 기준 최소 가격 199,550원 총금액 215,000원"
        self.assertNotIn("DRIP-FROMPRICE", rule_ids(text))


if __name__ == "__main__":
    unittest.main()
