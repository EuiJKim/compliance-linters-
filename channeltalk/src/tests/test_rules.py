import unittest
from linter.engine import rule_ids


class TestRules(unittest.TestCase):
    def ids(self, t):
        return rule_ids(t)

    def test_cht001(self):
        self.assertEqual(self.ids("ChannelIO('boot', {memberId: a})"), {"CHT001"})

    def test_cht002(self):
        self.assertEqual(self.ids("ChannelIO('boot', {memberHash: h})"), {"CHT002"})

    def test_cht003(self):
        self.assertEqual(self.ids("ChannelIO('boot', {memberId: a, memberHash: 'abc123'})"), {"CHT003"})

    def test_cht004(self):
        self.assertEqual(self.ids("crypto.createHmac('sha256', SECRET)"), {"CHT004"})

    def test_cht005_sensitive_pii(self):
        self.assertIn("CHT005", self.ids("if (consent) { ChannelIO('boot', {profile:{rrn:'900101-1234567'}}) }"))

    def test_cht005_minimal_profile_clean(self):
        self.assertNotIn("CHT005", self.ids("if (consent) { ChannelIO('boot', {profile:{name:n, email:e}}) }"))

    def test_cht006_sync_script(self):
        self.assertEqual(self.ids('<script src="https://cdn.channel.io/plugin/ch-plugin-web.js"></script>'), {"CHT006"})

    def test_cht006_async_clean(self):
        self.assertEqual(self.ids('<script async src="https://cdn.channel.io/plugin/ch-plugin-web.js"></script>'), set())

    def test_cht008_pii_before_consent(self):
        self.assertEqual(self.ids("ChannelIO('boot', {profile:{email: e}})"), {"CHT008"})

    def test_cht008_consent_gated_clean(self):
        self.assertNotIn("CHT008", self.ids("if (consent.marketing) { ChannelIO('boot', {profile:{email: e}}) }"))

    def test_anonymous_boot_clean(self):
        self.assertEqual(self.ids("ChannelIO('boot', {pluginKey:'x'})"), set())


if __name__ == "__main__":
    unittest.main()
