"""The shared prompts are copied into each project, never overwritten, and doctor says when the plugin's is newer."""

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

    def test_seed_copies_what_is_missing_with_a_fingerprint(self):
        written = prompts.seed(self.root, self.plugin)
        self.assertEqual(sorted(p.name for p in written), ["build-in-public.md", "linkedin-article.md", "start.md", "team-emails.md", "team-update.md", "transcript-summary.md",
                          "voice.md", "writing-article.md", "writing-one-pager.md", "writing-report-section.md",
                          "writing-social-post.md", "writing.md"])
        self.assertRegex(self.copy.read_text(), r"\nfrom plugin: [0-9a-f]{12}\n---\n")
        self.assertEqual(prompts.state(self.root, self.plugin, "team-emails"), "current")
        self.assertEqual(prompts.seed(self.root, self.plugin), [])

    def test_seed_never_overwrites(self):
        self.copy.parent.mkdir(parents=True, exist_ok=True)
        self.copy.write_text("Our own way.\n")
        prompts.seed(self.root, self.plugin)
        self.assertEqual(self.copy.read_text(), "Our own way.\n")
        self.assertEqual(prompts.state(self.root, self.plugin, "team-emails"), "own")
        self.change_plugin()
        self.assertEqual(prompts.problems(self.root, self.plugin), [])

    def test_a_newer_plugin_version_is_reported_and_taken(self):
        prompts.seed(self.root, self.plugin)
        self.change_plugin()
        self.assertEqual(prompts.state(self.root, self.plugin, "team-emails"), "newer")
        self.assertIn("newer version of the team-emails prompt", prompts.problems(self.root, self.plugin)[0])
        prompts.update(self.root, self.plugin, "team-emails")
        self.assertIn("A new rule.", self.copy.read_text())
        self.assertEqual(prompts.problems(self.root, self.plugin), [])

    def test_an_edited_copy_is_not_overwritten_without_force(self):
        prompts.seed(self.root, self.plugin)
        self.copy.write_text(self.copy.read_text() + "\nOur addition.\n")
        self.assertEqual(prompts.state(self.root, self.plugin, "team-emails"), "edited")
        self.assertEqual(prompts.problems(self.root, self.plugin), [])
        self.change_plugin()
        self.assertEqual(prompts.state(self.root, self.plugin, "team-emails"), "both")
        self.assertIn("been edited here", prompts.problems(self.root, self.plugin)[0])
        with self.assertRaises(ValueError):
            prompts.update(self.root, self.plugin, "team-emails")
        prompts.update(self.root, self.plugin, "team-emails", force=True)
        self.assertNotIn("Our addition.", self.copy.read_text())

    def test_sync_seeds_the_prompts(self):
        changed = sync.sync(self.root, PLUGIN)
        self.assertIn(".imagineering/project/prompts/team-emails.md", changed)
        self.assertTrue((prompts.project_folder(self.root) / "start.md").is_file())

    def test_cli_prints_the_plugins_version_and_lists_states(self):
        prompts.seed(self.root, PLUGIN)
        code, out, _ = cli(self.root, "prompt")
        self.assertIn("team-emails  (current)", out)
        self.assertNotIn("from plugin:", cli(self.root, "prompt", "team-emails", "--plugin")[1])
        self.assertIn("from plugin:", cli(self.root, "prompt", "team-emails")[1])
        self.copy.write_text(self.copy.read_text() + "\nOurs.\n")
        code, _, err = cli(self.root, "prompt", "team-emails", "--update")
        self.assertEqual(code, 1)
        self.assertIn("--force", err)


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

    def test_the_writing_prompt_carries_the_shared_rules(self):
        text = (PLUGIN / "prompts" / "writing.md").read_text(encoding="utf-8")
        for rule in ("cause-to-effect chain", "End each paragraph on a point", "No redefinitions",
                     "No pseudo-profound fragments", "No rhetorical parallelism", "No fragment questions",
                     "No signposting", "most X can't Y", "Concrete, not abstract", "noun stacks",
                     "No vague quantifiers", "[FACT NEEDED"):
            self.assertIn(rule, text)
        self.assertNotIn("EMET", text.split("\n---\n", 1)[1])  # the plugin's default names no project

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
        self.assertEqual(prompts.state(self.root, PLUGIN, "voice"), "current")
        voice.write_text("---\nname: Our voice\nstatus: draft, 16 Dec 2026\n---\n\n# Our voice\n\n## Who we serve\n")
        self.assertEqual(prompts.state(self.root, PLUGIN, "voice"), "own")
        self.assertEqual([p for p in prompts.problems(self.root, PLUGIN) if "voice" in p], [])
        with self.assertRaises(ValueError):
            prompts.update(self.root, PLUGIN, "voice")
        sync.sync(self.root, PLUGIN)
        self.assertIn("status: draft", voice.read_text())
