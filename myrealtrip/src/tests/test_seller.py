import unittest
from linter.rules.seller import _brn_valid, scan


class TestSeller(unittest.TestCase):
    def test_brn_checksum_valid(self):
        self.assertTrue(_brn_valid("1234567891"))   # 123-45-67891

    def test_brn_checksum_invalid(self):
        self.assertFalse(_brn_valid("1234567890"))   # 123-45-67890

    def test_invalid_brn_flagged(self):
        ids = [f["rule_id"] for f in scan("사업자등록번호 123-45-67890")]
        self.assertIn("SELLER-INFO-MISSING", ids)

    def test_full_seller_info_clean(self):
        text = "상호: 마이리얼트립 대표자: 홍길동 주소: 서울 전화: 02-1 사업자등록번호 123-45-67891 통신판매업"
        self.assertEqual(scan(text), [])


if __name__ == "__main__":
    unittest.main()
