"""Bringing a member in: a GitHub username on their record, "I'm <name>" on a first run, and the shared prompts."""

import subprocess
import unittest
from pathlib import Path

from tests.support import PLUGIN, ProjectCase, cli


class MembersTest(ProjectCase, unittest.TestCase):
    people = (("Victor Vorski", "Vorski Imagineering"), ("Pavel Luksha", "GEF"), ("Peter Levich", "GEF"))

    def setUp(self):
        self.make_project(git=True)

    def tearDown(self):
        self.drop_project()

    def test_add_person_keeps_a_github_username(self):
        code, out, err = cli(self.root, "add", "person", "--name", "Christine Bauer", "--organisation", "TCC",
                             "--role", "", "--github", "https://github.com/@cbauer/", "--why", "joining")
        self.assertEqual(code, 0, err)
        code, out, _ = cli(self.root, "show", "christine-bauer")
        self.assertIn('"github": "cbauer"', out)
        self.assertEqual(cli(self.root, "check")[0], 0)

    def test_add_person_refuses_a_username_that_isnt_one(self):
        code, _, err = cli(self.root, "add", "person", "--name", "X", "--organisation", "Y", "--role", "",
                           "--github", "not a name", "--why", "joining")
        self.assertEqual(code, 1)
        self.assertIn("GitHub username", err)

    def whoami(self, text):
        return cli(self.root, "whoami", text, who=None)

    def test_whoami_finds_a_person_by_name(self):
        for said, expected in (("Pavel Luksha", "pavel-luksha"), ("pavel", "pavel-luksha"),
                               ("Peter", "peter-levich"), ("peter-levich", "peter-levich")):
            code, out, err = self.whoami(said)
            self.assertEqual((code, out.strip()), (0, expected), (said, err))

    def test_whoami_finds_a_person_by_github_username(self):
        cli(self.root, "set", "pavel-luksha", "github=pluksha", "--why", "username")
        self.assertEqual(self.whoami("@pluksha")[1].strip(), "pavel-luksha")

    def test_whoami_asks_when_more_than_one_fits(self):
        cli(self.root, "add", "person", "--name", "Pavel Novak", "--organisation", "X", "--role", "", "--why", "t")
        code, _, err = self.whoami("Pavel")
        self.assertEqual(code, 1)
        self.assertIn("More than one", err)
        self.assertEqual(self.whoami("Pavel Novak")[1].strip(), "pavel-novak")

    def test_whoami_refuses_a_name_nobody_has(self):
        code, _, err = self.whoami("Nobody Here")
        self.assertEqual(code, 1)
        self.assertIn("Pavel Luksha (pavel-luksha)", err)

    def test_whoami_still_takes_an_id_not_added_yet(self):
        code, out, err = self.whoami("newcomer")
        self.assertEqual((code, out.strip()), (0, "newcomer"))
        self.assertIn("not among", err)

    def test_prompts_are_listed(self):
        code, out, _ = cli(self.root, "prompt")
        self.assertEqual(code, 0)
        self.assertIn("team-emails", out.split())
        self.assertIn("start", out.split())

    def test_start_prompt_is_filled_in(self):
        subprocess.run(["git", "-C", str(self.root), "remote", "add", "origin",
                        "git@github.com:Example-Org/demo-project.git"], check=True)
        code, out, err = cli(self.root, "prompt", "start", "--person", "Pavel Luksha")
        self.assertEqual(code, 0, err)
        self.assertIn("https://github.com/Example-Org/demo-project into the folder", out)
        self.assertIn("I'm Pavel Luksha. Set me up in this project, show the dashboard", out)
        self.assertIn("my work in Demo,", out)
        self.assertIn("Check in.", out)

    def test_holon_github_field_wins_over_the_remote(self):
        holon = self.root / ".imagineering" / "data" / "holon.js"
        holon.write_text(holon.read_text().replace('"github": null', '"github": "Org/real"'))
        out = cli(self.root, "prompt", "start")[1]
        self.assertIn("https://github.com/Org/real ", out)
        self.assertIn("{name}", out)  # left for the skill to fill when no --person is given

    def test_a_projects_own_prompt_wins(self):
        own = self.root / ".imagineering" / "project" / "prompts" / "team-emails.md"
        own.parent.mkdir(parents=True, exist_ok=True)
        own.write_text("Our own way.\n")
        self.assertEqual(cli(self.root, "prompt", "team-emails")[1], "Our own way.\n")
        self.assertEqual(Path(cli(self.root, "prompt", "team-emails", "--where")[1].strip()).resolve(), own.resolve())
        own.unlink()
        self.assertEqual(cli(self.root, "prompt", "team-emails", "--where")[1].strip(),
                         str(PLUGIN / "prompts" / "team-emails.md"))

    def test_unknown_prompt_is_refused(self):
        code, _, err = cli(self.root, "prompt", "nope")
        self.assertEqual(code, 1)
        self.assertIn("team-emails", err)


class StartBlockTest(unittest.TestCase):
    def test_start_block_works_in_both_assistants(self):
        text = (PLUGIN / "prompts" / "start.md").read_text(encoding="utf-8")
        for needed in ("Claude Code or Codex", "Join the project: clone the GitHub repository {repository}",
                       "help me sign in", "new **local** session", "Claude GitHub App", "Imagineering plugin",
                       "I'm {name}. Set me up in this project, show the dashboard, and tell me what's waiting on me.",
                       "Pull the latest", "What's my work?", "Follow our team-update and team-emails prompts", "Check in."):
            self.assertIn(needed, text)
        self.assertLess(text.index("Follow our team-update and team-emails prompts"), text.index("Check in."))

    def test_start_prompt_does_not_say_private(self):
        # A public repository (a website project) is joined the same way: the prompt never calls it private (#43).
        text = (PLUGIN / "prompts" / "start.md").read_text(encoding="utf-8")
        self.assertNotRegex(text, r"(?i)private GitHub repository")

    def test_join_project_does_not_call_the_repository_private(self):
        # The skill serves public repositories too; its description keeps the old trigger phrase (#43).
        text = (PLUGIN / "skills" / "join-project" / "SKILL.md").read_text(encoding="utf-8")
        body = text.split("\n---\n", 1)[1]
        self.assertNotRegex(body, r"(?i)invited to a private")

    def test_start_steps_survive_email(self):
        # Numbered list items split by code blocks restart at 1 in email, so the steps are labelled paragraphs.
        start = (PLUGIN / "prompts" / "start.md").read_text(encoding="utf-8").split("## Every time")[0]
        for n in range(1, 8):
            self.assertIn(f"**Step {n}.", start)
        self.assertNotRegex(start, r"(?m)^\d+\. ")
        self.assertIn("go back to Step 5", start)
        self.assertNotIn("private", start)
        self.assertNotIn("accept my invitation", start)

    def test_first_run_is_the_same_in_codex(self):
        # Codex has no session-start hook: the project's AGENTS.md carries the first run.
        text = (PLUGIN / "project" / "AGENTS.md").read_text(encoding="utf-8")
        for needed in ("I'm Pavel Luksha. Set me up", 'whoami "<their name>"', "show-dashboard", "my-part",
                       "holon prompt team-emails", "invite-member"):
            self.assertIn(needed, text)
        hook = (PLUGIN / "hooks" / "session-start").read_text(encoding="utf-8")
        self.assertIn('whoami \\"<name>\\" (it finds them by name)', hook)


if __name__ == "__main__":
    unittest.main()
