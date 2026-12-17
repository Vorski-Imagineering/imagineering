"""Rules from issue 83: partner emails, recording-service summaries, drafts."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read(rel):
    return (ROOT / rel).read_text()


class Issue83Rules(unittest.TestCase):
    def test_team_emails_has_partner_mode(self):
        text = read("prompts/team-emails.md")
        self.assertIn("## Partner and proposal emails", text)
        self.assertIn("Promise nothing the sender didn't state", text)
        self.assertIn("Show the whole draft after every revision", text)

    def test_write_up_never_relays_a_recording_summary(self):
        text = read("processes/workshop/skills/write-up-workshop/SKILL.md")
        self.assertIn("Never relay a recording service's summary", text)

    def test_invite_member_keeps_only_the_final_email(self):
        text = read("skills/invite-member/SKILL.md")
        self.assertIn("keep only the final email", text)


if __name__ == "__main__":
    unittest.main()
