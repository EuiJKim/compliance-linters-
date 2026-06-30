import unittest
from linter.scope import boot_objects
from linter.engine import rule_ids


class TestScope(unittest.TestCase):
    def test_extracts_single_object(self):
        objs = boot_objects("ChannelIO('boot', {pluginKey:'x', memberId: a})")
        self.assertEqual(len(objs), 1)
        self.assertIn("memberId", objs[0]["obj"])

    def test_nested_braces_balanced(self):
        objs = boot_objects("ChannelIO('boot', {profile:{a:{b:1}}, k:2})")
        self.assertEqual(objs[0]["obj"], "{profile:{a:{b:1}}, k:2}")

    def test_distant_hash_does_not_mask(self):
        # a memberHash in a SEPARATE boot call must not clear the first call's CHT001
        t = "ChannelIO('boot', {memberId: a})\n\nChannelIO('boot', {memberId: b, memberHash: hb})"
        self.assertIn("CHT001", rule_ids(t))

    def test_dotboot_form(self):
        self.assertEqual(len(boot_objects("ChannelService.boot({memberId: a})")), 1)

    def test_non_channel_boot_ignored(self):
        self.assertEqual(boot_objects("server.boot({memberId: a})"), [])


if __name__ == "__main__":
    unittest.main()
