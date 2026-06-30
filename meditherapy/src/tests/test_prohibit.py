import unittest
from linter.rules import prohibit


class TestProhibit(unittest.TestCase):
    def ids(self, text):
        return sorted(f["rule_id"] for f in prohibit.scan(text))

    def test_skin_regen_is_high(self):
        fs = prohibit.scan("피부 재생 크림")
        self.assertEqual(len(fs), 1)
        self.assertEqual(fs[0]["rule_id"], "DRUG-REGEN")
        self.assertEqual(fs[0]["severity"], "high")
        self.assertEqual(fs[0]["clause"], "화장품법 제13조 제1호")

    def test_portmanteau_botox_caught(self):
        self.assertIn("PROC-BOTOX", self.ids("메디테라피인모톡스텐션업마스크"))

    def test_channel_exclusive_is_medium(self):
        fs = prohibit.scan("병원전용 앰플")
        self.assertEqual(fs[0]["rule_id"], "CHANNEL-EXCLUSIVE")
        self.assertEqual(fs[0]["severity"], "medium")

    def test_clean_copy_no_findings(self):
        self.assertEqual(prohibit.scan("수분 가득 보습 크림"), [])

    def test_needle_pronoun_not_flagged(self):
        # "니들" = colloquial "you guys"; must NOT be a high-severity needle finding
        self.assertNotIn("PROC-NEEDLE", self.ids("니들이 필요해"))

    def test_needle_context_is_flagged(self):
        self.assertIn("PROC-NEEDLE", self.ids("니들 패치"))

    def test_micro_needle_still_flagged(self):
        self.assertIn("PROC-NEEDLE", self.ids("마이크로 니들"))


if __name__ == "__main__":
    unittest.main()
