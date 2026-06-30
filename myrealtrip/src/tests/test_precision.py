"""Regression tests for adversarial-review false positives (precision)."""
import unittest
from linter.engine import rule_ids


class TestPrecision(unittest.TestCase):
    def assertClean(self, text, rule):
        self.assertNotIn(rule, rule_ids(text), "%r should not fire %s" % (text, rule))

    def test_drip_not_on_serving_size(self):
        self.assertClean("돼지국밥 1인분 9000원", "DRIP-FROMPRICE")
        self.assertClean("1인실 추가요금 50000원", "DRIP-FROMPRICE")

    def test_drip_not_on_common_words(self):
        self.assertClean("내일부터 휴무입니다", "DRIP-FROMPRICE")
        self.assertClean("A note from the team about your trip", "DRIP-FROMPRICE")

    def test_nototal_not_on_benign_tax(self):
        self.assertClean("세금 계산서를 발행해 드립니다", "DRIP-NOTOTAL")

    def test_reprompt_not_on_once_more(self):
        self.assertClean("비밀번호를 한 번 더 입력해 주세요", "REPROMPT-NOOPTOUT")

    def test_seller_not_on_phone_number(self):
        self.assertClean("대표번호 0212345678 입니다", "SELLER-INFO-MISSING")

    def test_autorenew_not_on_deadline_extension(self):
        self.assertClean("마감이 자동 연장되었습니다", "AUTORENEW-NONOTICE")

    def test_baseline_not_on_distant_price(self):
        self.assertClean("어린이 보호구역 입니다. 주차 요금 10000원", "BASELINE-CHILD")


if __name__ == "__main__":
    unittest.main()
