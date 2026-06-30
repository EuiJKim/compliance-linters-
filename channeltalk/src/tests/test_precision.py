"""Regression tests for adversarial-review findings (false negatives / precision)."""
import unittest
from linter.engine import rule_ids
from linter.scope import boot_objects


class TestPrecision(unittest.TestCase):
    def test_quoted_memberId_key_detected(self):
        self.assertIn("CHT001", rule_ids("ChannelIO('boot', {'memberId': user.id})"))
        self.assertIn("CHT001", rule_ids('ChannelIO("boot", {"memberId": user.id})'))

    def test_shorthand_memberId_detected(self):
        self.assertIn("CHT001", rule_ids("ChannelIO('boot', {memberId})"))

    def test_quoted_memberHash_literal_is_static(self):
        self.assertIn("CHT003", rule_ids("ChannelIO('boot', {memberId: a, 'memberHash': 'deadbeef'})"))

    def test_data_async_does_not_clear_sync_tag(self):
        tag = '<script data-async src="https://cdn.channel.io/plugin/ch-plugin-web.js"></script>'
        self.assertIn("CHT006", rule_ids(tag))

    def test_real_async_attribute_is_clean(self):
        tag = '<script async src="https://cdn.channel.io/plugin/ch-plugin-web.js"></script>'
        self.assertNotIn("CHT006", rule_ids(tag))

    def test_template_literal_brace_does_not_desync(self):
        # `${ {a:1} }` inside a template must not break brace balancing
        objs = boot_objects("ChannelIO('boot', {url: `x${ {a:1} }y`, memberId: u})")
        self.assertEqual(len(objs), 1)
        self.assertIn("memberId", objs[0]["obj"])


if __name__ == "__main__":
    unittest.main()
