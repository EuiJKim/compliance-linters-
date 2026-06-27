import unittest
from linter.rules import context


class TestContext(unittest.TestCase):
    def ids(self, text):
        return sorted(f["rule_id"] for f in context.scan(text))

    def test_bare_exosome_is_high(self):
        fs = context.scan("엑소좀 세럼")
        self.assertEqual([f["rule_id"] for f in fs], ["CTX-EXOSOME"])
        self.assertEqual(fs[0]["severity"], "high")

    def test_plant_exosome_passes(self):
        self.assertEqual(context.scan("식물 엑소좀 세럼"), [])

    def test_plant_exosome_no_space_passes(self):
        self.assertEqual(context.scan("식물엑소좀 앰플"), [])

    def test_milk_exosome_passes(self):
        self.assertEqual(context.scan("우유 엑소좀"), [])

    def test_treat_is_high_relief_passes(self):
        self.assertEqual(self.ids("여드름 치료"), ["CTX-TREAT"])
        self.assertEqual(self.ids("여드름  치료"), ["CTX-TREAT"])  # double space
        self.assertEqual(context.scan("여드름 완화"), [])

    def test_skinage_needs_number(self):
        self.assertEqual(context.scan("피부나이 관리"), [])
        self.assertEqual(self.ids("피부나이 -10살"), ["CTX-SKINAGE"])


if __name__ == "__main__":
    unittest.main()
