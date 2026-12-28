"""The ChatGPT export skill: what a run on the live page showed it must do."""

import unittest
from pathlib import Path

SKILL = (Path(__file__).resolve().parents[1] / "skills" / "export-chatgpt-as-markdown" / "SKILL.md")


class ExportChatgptSkill(unittest.TestCase):
    def setUp(self):
        self.text = SKILL.read_text(encoding="utf-8")

    def test_old_selectors_are_gone(self):
        # ChatGPT dropped both, and the script captured nothing
        self.assertNotIn("data-message-author-role", self.text)
        self.assertNotIn("querySelector('.markdown')", self.text)

    def test_the_count_is_checked_against_the_page(self):
        for phrase in ("turnList()", "fetchMissing(turns)", "MISMATCH", "NOT CHECKED"):
            self.assertIn(phrase, self.text)


if __name__ == "__main__":
    unittest.main()
