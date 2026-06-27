import unittest
from linter.rules.rewrite_table import REWRITES, rewrite_for


class TestRewrite(unittest.TestCase):
    def test_known_rewrites_are_fixed_strings(self):
        self.assertEqual(rewrite_for("DRUG-REGEN"), "피부 컨디션 케어/보습")
        self.assertEqual(rewrite_for("SUB-ABSOLUTE"), "[실증자료 첨부 또는 삭제]")

    def test_every_rule_id_has_rewrite(self):
        for rid in ["DRUG-REGEN", "DRUG-ANTI", "DRUG-WOUND", "PROC-NEEDLE",
                    "PROC-DERMIS", "PROC-BOTOX", "CHANNEL-EXCLUSIVE",
                    "CTX-EXOSOME", "CTX-TREAT", "CTX-SKINAGE",
                    "SUB-ABSOLUTE", "SUB-FUNCTIONAL"]:
            self.assertIn(rid, REWRITES)

    def test_unknown_returns_none(self):
        self.assertIsNone(rewrite_for("NOPE"))


if __name__ == "__main__":
    unittest.main()
