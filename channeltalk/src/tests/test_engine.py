import unittest
from linter.engine import scan, diff, rule_ids


class TestEngine(unittest.TestCase):
    def test_idempotent(self):
        t = "ChannelIO('boot', {memberId: a, profile:{rrn:'900101-1234567'}})"
        self.assertEqual(scan(t), scan(t))

    def test_diff_fixed(self):
        before = "ChannelIO('boot', {memberId: a})"
        after = "if (consent) { ChannelIO('boot', {memberId: a, memberHash: h}) }"
        d = diff(before, after)
        self.assertIn("CHT001", d["fixed"])
        self.assertEqual(d["remaining"], [])

    def test_diff_regressed(self):
        before = "if (consent) { ChannelIO('boot', {memberId: a, memberHash: h}) }"
        after = "ChannelIO('boot', {memberId: a})"
        self.assertIn("CHT001", diff(before, after)["regressed"])

    def test_anonymous_clean(self):
        self.assertEqual(rule_ids("ChannelIO('boot', {pluginKey:'x'})"), set())


if __name__ == "__main__":
    unittest.main()
