"""The shared prompts are read from the plugin; a project overrides one only with a file of its own."""

import shutil
import tempfile
import unittest
from pathlib import Path

from tests.support import PLUGIN, ProjectCase, cli
from holonlib import prompts, sync


class PromptsTest(ProjectCase, unittest.TestCase):
    def setUp(self):
        self.make_project(git=True)
        self._plugin = tempfile.TemporaryDirectory()
        self.plugin = Path(self._plugin.name)
        shutil.copytree(PLUGIN / "prompts", self.plugin / "prompts")
        self.copy = prompts.project_folder(self.root) / "team-emails.md"

    def tearDown(self):
        self._plugin.cleanup()
        self.drop_project()

    def change_plugin(self):
        source = self.plugin / "prompts" / "team-emails.md"
        source.write_text(source.read_text() + "\nA new rule.\n")

    def stamped_copy(self, name="team-emails", extra=""):
        """A copy as sync used to make it (before 17 December 2026)."""
        text = (self.plugin / "prompts" / f"{name}.md").read_text(encoding="utf-8")
        path = prompts.project_folder(self.root) / f"{name}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(prompts.stamped(text) + extra, encoding="utf-8")
        return path

    def test_sync_copies_nothing_and_the_plugins_text_is_used(self):
        changed = sync.sync(self.root, PLUGIN)
        self.assertEqual([c for c in changed if "/prompts/" in c], [])
        self.assertEqual(list(prompts.project_folder(self.root).glob("*.md")), [])
        self.assertEqual(prompts.state(self.root, self.plugin, "team-emails"), "plugin")
        code, out, _ = cli(self.root, "prompt", "team-emails")
        self.assertIn("A short email", out) if "A short email" in out else self.assertEqual(code, 0)
        self.assertNotIn("from plugin:", out)

    def test_an_untouched_old_copy_is_removed_by_sync_even_when_the_plugin_moved_on(self):
        self.stamped_copy()
        self.change_plugin()
        self.assertEqual(prompts.state(self.root, self.plugin, "team-emails"), "newer")
        removed = prompts.migrate(self.root, self.plugin)
        self.assertEqual([p.name for p in removed], ["team-emails.md"])
        self.assertFalse(self.copy.exists())

    def test_an_edited_old_copy_and_a_hand_made_one_stay_as_overrides(self):
        self.stamped_copy(extra="\nOur addition.\n")
        own = prompts.project_folder(self.root) / "start.md"
        own.write_text("Our own way.\n")
        self.assertEqual(prompts.migrate(self.root, self.plugin), [])
        self.assertTrue(self.copy.is_file())
        self.assertEqual(prompts.state(self.root, self.plugin, "team-emails"), "edited")
        self.assertEqual(prompts.state(self.root, self.plugin, "start"), "own")
        self.assertEqual(prompts.problems(self.root, self.plugin), [])
        self.change_plugin()
        self.assertEqual(prompts.state(self.root, self.plugin, "team-emails"), "both")
        self.assertIn("changed since this project's edited copy", prompts.problems(self.root, self.plugin)[0])

    def test_an_override_wins_and_update_drops_it(self):
        self.copy.parent.mkdir(parents=True, exist_ok=True)
        self.copy.write_text("Our own way.\n")
        self.assertIn("Our own way.", cli(self.root, "prompt", "team-emails")[1])
        self.assertNotIn("Our own way.", cli(self.root, "prompt", "team-emails", "--plugin")[1])
        code, _, err = cli(self.root, "prompt", "team-emails", "--update")
        self.assertEqual(code, 1)
        self.assertIn("--force", err)
        with self.assertRaises(ValueError):
            prompts.update(self.root, self.plugin, "team-emails")
        prompts.update(self.root, self.plugin, "team-emails", force=True)
        self.assertFalse(self.copy.exists())
        self.assertIn("(plugin)", cli(self.root, "prompt")[1])

    def test_no_prompt_still_says_each_project_has_its_own_copy(self):
        for path in sorted((PLUGIN / "prompts").glob("*.md")):
            self.assertNotIn("its own copy", path.read_text(encoding="utf-8"), path.name)
        agents = (PLUGIN / "project" / "AGENTS.md").read_text(encoding="utf-8")
        self.assertNotIn("copied from the plugin", agents)

    def test_agents_says_check_the_release_before_copying_from_another_project(self):
        agents = (PLUGIN / "project" / "AGENTS.md").read_text(encoding="utf-8")
        paragraph = next(p for p in agents.split("\n\n") if p.startswith("**Shared prompts:**"))
        self.assertIn("Before copying prompts, skills or templates in from another project", paragraph)
        self.assertIn("holon version", paragraph)
        self.assertNotIn("copied from the plugin", paragraph)

    def test_transcript_summaries_are_our_own_by_kind_and_name_their_prompt(self):
        prompt = (PLUGIN / "prompts" / "transcript-summary.md").read_text(encoding="utf-8")
        for needed in ("**Exploration summary:**", "**Planning summary:**", "**Updates summary:**",
                       "**Interview notes:**", "**Sectioned summary**", "**Written following:**",
                       "never used", "**Idea**", "**View**", "**open again**"):
            self.assertIn(needed, prompt)
        skills = PLUGIN / "processes" / "meeting" / "skills"
        summarise = (skills / "summarise-meeting" / "SKILL.md").read_text(encoding="utf-8")
        for needed in ("Pick the kind of meeting", "**Written following:**", "A service's summary is not read",
                       "This line is never left out"):
            self.assertIn(needed, summarise)
        self.assertNotIn("Against Fathom's summary", summarise)
        self.assertIn("Sounds like a decision, isn't one", (skills / "summarise-meeting" / "decisions-pass.md").read_text(encoding="utf-8"))
        log = (skills / "log-meeting" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("never used, not even as a list of candidates", log)
        self.assertNotIn("the account from its summary", log)


if __name__ == "__main__":
    unittest.main()


class VoiceTest(ProjectCase, unittest.TestCase):
    """The project's voice: a template until create-voice fills it, then the project's own, which no plugin
    update touches. Every writing prompt loads it first."""

    WRITERS = ("writing", "writing-article", "writing-report-section", "writing-one-pager", "writing-social-post",
               "build-in-public", "linkedin-article", "team-update", "team-emails")

    def setUp(self):
        self.make_project(git=True)

    def tearDown(self):
        self.drop_project()

    def test_the_template_is_marked_and_has_the_sections_prompts_look_for(self):
        text = (PLUGIN / "prompts" / "voice.md").read_text(encoding="utf-8")
        self.assertIn("\nstatus: template\n", text.split("\n---\n", 1)[0] + "\n")
        for heading in ("## Who we are", "## Who we serve", "## Our story in time", "## How we sound",
                        "## Sentences and paragraphs", "## Our authors", "## Words we use", "## Words we avoid",
                        "## Checklist before you share a draft"):
            self.assertIn(heading, text)

    def test_the_writing_prompt_says_what_goes_in_and_what_is_checked_and_has_no_rules_of_style(self):
        # 29 December 2026: blind readers preferred drafts written without the page of rules that stood here.
        text = (PLUGIN / "prompts" / "writing.md").read_text(encoding="utf-8")
        for needed in ("## Before: is enough there?", "## Write it as well as you can", "## Before you hand it over",
                       "Never a summary of them", "[FACT NEEDED", "Is this yours? Yes or no", "limits a claim stays"):
            self.assertIn(needed, text)
        self.assertNotIn("EMET", text.split("\n---\n", 1)[1])  # the plugin's default names no project
        old = ("cause-to-effect chain", "ends on a point", "End each paragraph on a point", "No vague quantifiers",
               "sentence and paragraph rules", "No rhetorical parallelism")
        for path in [*(PLUGIN / "prompts").glob("*.md"), PLUGIN / "skills" / "create-voice" / "SKILL.md",
                     PLUGIN / "processes" / "state-of-the-nation" / "templates" / "prompts.md"]:
            for phrase in old:
                self.assertNotIn(phrase, path.read_text(encoding="utf-8"), path.name)

    def test_no_plugin_prompt_names_another_project(self):
        # every project gets a copy, some of them public: a prompt never names where it came from
        for path in sorted((PLUGIN / "prompts").glob("*.md")):
            self.assertNotIn("EMET", path.read_text(encoding="utf-8"), path.name)

    def test_every_writing_prompt_loads_the_voice_first(self):
        for name in self.WRITERS:
            text = (PLUGIN / "prompts" / f"{name}.md").read_text(encoding="utf-8")
            self.assertIn("holon prompt voice", text, name)
            if name != "writing":
                self.assertIn("`writing` prompt" if name.startswith("writing-") else "holon prompt writing", text, name)
            self.assertLess(text.index("holon prompt voice"), len(text) // 2, f"{name}: the voice comes first")

    def test_a_filled_voice_is_the_projects_own_and_never_flagged(self):
        sync.sync(self.root, PLUGIN)
        voice = prompts.project_folder(self.root) / "voice.md"
        self.assertFalse(voice.exists())
        self.assertIn("status: template", cli(self.root, "prompt", "voice")[1])
        voice.parent.mkdir(parents=True, exist_ok=True)
        voice.write_text("---\nname: Our voice\nstatus: draft, 16 Dec 2026\n---\n\n# Our voice\n\n## Who we serve\n")
        self.assertEqual(prompts.state(self.root, PLUGIN, "voice"), "own")
        self.assertEqual([p for p in prompts.problems(self.root, PLUGIN) if "voice" in p], [])
        with self.assertRaises(ValueError):
            prompts.update(self.root, PLUGIN, "voice")
        sync.sync(self.root, PLUGIN)
        self.assertIn("status: draft", voice.read_text())
        self.assertIn("status: draft", cli(self.root, "prompt", "voice")[1])
