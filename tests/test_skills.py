"""Static checks on every skill: they are prose, so these catch drift between skills and tools."""

import re
import unittest
import json

from tests.support import PLUGIN
from holonlib import catalogue
import holon

CORE = {"start-project", "start-run", "my-part", "run-status", "next-step", "remind", "check-in", "wrap-up", "find",
        "draw-page", "settings", "create-theme", "new-repo", "transcribe", "show-dashboard", "invite-member", "join-project",
        "sub-projects", "publish-dashboard", "create-voice", "handover", "review-sales-material", "estimate-outreach", "customer-persona", "work-with-personas", "overview"}
PROCESS_SKILLS = {"questionnaire": {"draft-questionnaire", "answer-questionnaire", "summarise-responses"},
                  "meeting": {"plan-agenda", "log-meeting", "summarise-meeting"},
                  "plan-a-chapter": {"plan-chapter", "look-back"},
                  "workshop": {"plan-workshop", "run-workshop", "write-up-workshop", "review-workshop"},
                  "research": {"plan-research", "do-research"},
                  "state-of-the-nation": {"state-of-the-nation"},
                  "seed": {"capture-seed", "develop-seed", "grow-seed"}}
DATA_FILES = re.compile(r"\b(runs\.js|people\.js|actions\.js|records\.js|holon\.js)\b")


def skill_files():
    return sorted(PLUGIN.glob("skills/*/SKILL.md")) + sorted(PLUGIN.glob("processes/*/skills/*/SKILL.md"))


def _inside(path, folder):
    try:
        path.relative_to(folder)
        return True
    except ValueError:
        return False


def commands():
    parser = holon.build_parser()
    sub = next(a for a in parser._actions if a.__class__.__name__ == "_SubParsersAction")
    return set(sub.choices)


class SkillsTest(unittest.TestCase):
    def test_core_skills_exist(self):
        names = {p.parent.name for p in skill_files()}
        self.assertLessEqual(CORE, names, sorted(CORE - names))

    def test_process_skills_exist(self):
        for process, skills in PROCESS_SKILLS.items():
            folder = {p.name for p in (PLUGIN / "processes" / process / "skills").glob("*") if p.is_dir()}
            self.assertEqual(folder, skills, process)

    def test_grow_seed_uses_new_repo_without_asking(self):
        grow = (PLUGIN / "processes/seed/skills/grow-seed/SKILL.md").read_text(encoding="utf-8")
        for word in ("new-repo", "grow", "--plan", "--apply"):
            self.assertIn(word, grow)
        new_repo = (PLUGIN / "skills/new-repo/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("When another skill has the answers", new_repo)

    def test_steps_name_real_skills(self):
        names = {p.parent.name for p in skill_files()}
        for path in PLUGIN.glob("processes/*/process.js"):
            from holonlib import datafile
            for step in datafile.read(path)[1][0]["steps"]:
                if step.get("skill"):
                    self.assertIn(step["skill"], names, f"{path.parent.name}.{step['id']}")

    def test_manifest_lists_process_skill_folders(self):
        manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        listed = set(manifest.get("skills", []))
        for process in PROCESS_SKILLS:
            self.assertIn(f"./processes/{process}/skills/", listed)

    def test_codex_manifest_is_valid_and_reaches_every_skill(self):
        manifest = json.loads((PLUGIN / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "imagineering")
        self.assertRegex(manifest["version"], r"^\d+\.\d+\.\d+$")
        for field in ("description", "author", "interface"):
            self.assertIn(field, manifest)
        roots = manifest["skills"] if isinstance(manifest["skills"], list) else [manifest["skills"]]
        self.assertIn("./skills/", roots)
        folders = []
        for relative in roots:
            self.assertTrue(relative.startswith("./"), relative)
            folder = (PLUGIN / relative).resolve()
            self.assertTrue(folder.is_dir(), relative)
            self.assertTrue(_inside(folder, PLUGIN.resolve()), relative)
            folders.append(folder)
        for skill in skill_files():
            self.assertTrue(any(_inside(skill.resolve(), folder) for folder in folders), skill)

    def test_codex_marketplace_points_at_the_repository_root(self):
        market = json.loads((PLUGIN / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(market["name"], "vorski-imagineering")
        plugin = next(entry for entry in market["plugins"] if entry["name"] == "imagineering")
        self.assertEqual(plugin["source"], {
            "source": "url", "url": "https://github.com/Vorski-Imagineering/imagineering.git"})
        self.assertIn(plugin["policy"]["installation"], {"AVAILABLE", "INSTALLED_BY_DEFAULT", "NOT_AVAILABLE"})
        self.assertIn(plugin["policy"]["authentication"], {"ON_INSTALL", "ON_USE"})

    def test_create_theme_covers_the_brief(self):
        text = (PLUGIN / "skills" / "create-theme" / "SKILL.md").read_text(encoding="utf-8")
        for needed in ("CLASSES.md", "theme-preview.html", "theme/SOURCES.md", "4.5:1", "licence"):
            self.assertIn(needed, text)

    def test_create_theme_previews_from_disk(self):
        # #24: the theme is checked in the single-file Dashboard in the app's pane, at three widths, and the
        # preview page opens in the person's own browser from disk, never through a web server.
        text = (PLUGIN / "skills" / "create-theme" / "SKILL.md").read_text(encoding="utf-8")
        step = re.search(r"^## 5\. Show it\n(.*?)(?=^## )", text, re.M | re.S)
        self.assertIsNotNone(step, "create-theme has no step 5, Show it")
        step = step.group(1)
        for needed in ("Dashboard (single file).html", "build-pages", "phone", "pane", "wide", "50 KB"):
            self.assertIn(needed, step)
        for line in text.splitlines():
            if "http.server" in line:
                self.assertIn("never", line.lower(), line)

    def test_create_voice_covers_the_brief(self):
        text = (PLUGIN / "skills" / "create-voice" / "SKILL.md").read_text(encoding="utf-8")
        for needed in ("status: template", "prompt voice --plugin", "Who we serve", "Our story in time",
                       "before and after", "explicit yes", "Create `.imagineering/project/prompts/`", "guard scan-all", "Show drafts"):
            self.assertIn(needed, text)

    def test_overview_skill_saves_only_on_yes_through_holon(self):
        # #75: the overview is a document written on the person's yes and recorded only through holon.py.
        text = (PLUGIN / "skills" / "overview" / "SKILL.md").read_text(encoding="utf-8")
        for needed in ("holon add artifact --type document", "guard scan-all", "explicit yes", "overview.md",
                       "## Vision", "## Values", "## Goals", "## Customers", "## How we communicate"):
            self.assertIn(needed, text)
        self.assertNotRegex(text, DATA_FILES)

    def test_writing_skills_load_the_voice_first(self):
        steer = (PLUGIN / "processes" / "state-of-the-nation" / "skills" / "state-of-the-nation" / "SKILL.md")
        sotn_prompts = PLUGIN / "processes" / "state-of-the-nation" / "templates" / "prompts.md"
        for path in (steer, sotn_prompts):
            text = path.read_text(encoding="utf-8")
            self.assertIn("prompt voice", text, path)
            self.assertIn("writing-report-section", text, path)
        agents = (PLUGIN / "project" / "AGENTS.md").read_text(encoding="utf-8")
        for needed in ("**Writing for the project:**", "holon prompt voice", "holon prompt writing", "create-voice",
                       "status: template"):
            self.assertIn(needed, agents)

    def test_what_people_read_says_process_and_document(self):
        for path in skill_files():
            description = re.search(r"^description: (.*)$", path.read_text(encoding="utf-8"), re.M).group(1)
            purpose = catalogue.skill_purpose(description)
            self.assertNotRegex(purpose, r"(?i)\b(runs?|artifacts?)\b", path.parent.name)

    def test_skills_name_the_pages_people_see(self):
        for path in skill_files():
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("registry.html", text, path.parent.name)
            self.assertNotRegex(text, r"\b(Run|Registry|Activity) pages?\b|\(Home, Run\b", path.parent.name)

    def test_project_instructions_name_the_words(self):
        text = (PLUGIN / "project" / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn('a process definition is a **journey**, each time one is started (a run) is a **flow**', text)

    def test_sync_runs_the_plugins_own_tools(self):
        # The project's copy may be too old to know the new migrations: use the plugin's current tool.
        text = (PLUGIN / "skills" / "start-project" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("python3 <plugin>/tools/holon.py upgrade", text)
        self.assertNotIn("python3 .imagineering/holon.py upgrade", text)

    def test_workshop_page_follows_the_page_format(self):
        page = (PLUGIN / "processes" / "workshop" / "templates" / "workshop.html").read_text(encoding="utf-8")
        for needed in ('<body data-masthead>', 'href="../../.imagineering/viewer/theme.css"',
                       'src="../../.imagineering/viewer/holon-pages.js"'):
            self.assertIn(needed, page)
        shared = set(re.findall(r"`\.([a-z-]+)`", (PLUGIN / "pages" / "CLASSES.md").read_text(encoding="utf-8")))
        own = set(re.findall(r"\.((?:workshop|ws)-[a-z-]+)", (PLUGIN / "pages" / "workshop.css").read_text(encoding="utf-8")))
        used = {c for group in re.findall(r'class="([^"]+)"', page) for c in group.split()}
        self.assertLessEqual(used, shared | own, sorted(used - shared - own))

    def test_chatgpt_export_lets_chrome_save_the_pictures(self):
        text = (PLUGIN / "skills" / "export-chatgpt-as-markdown" / "SKILL.md").read_text(encoding="utf-8")
        for needed in ("Chrome saves the files, not Claude", "a.download", "fetch(p.src",
                       "Never pass picture data", "answers that prompt themselves"):
            self.assertIn(needed, text)
        self.assertNotIn("readAsDataURL", text)

    def test_new_repo_asks_before_github_and_offers_the_plugin(self):
        text = (PLUGIN / "skills" / "new-repo" / "SKILL.md").read_text(encoding="utf-8")
        for needed in ("gh repo create", "wait for a yes", "symbolic-ref HEAD refs/heads/main",
                       "python3 <plugin>/tools/holon.py init", ".claude/settings.json", "Never delete"):
            self.assertIn(needed, text)
        self.assertLess(text.index("wait for a yes"), text.index("gh repo create"))

    def test_new_repo_suggests_a_folder_next_to_the_parent(self):
        # #42: a sub-project cloned inside its parent was hidden by the parent's Git from the app's file pane,
        # and nothing listed it as the parent's sub-project.
        text = (PLUGIN / "skills" / "new-repo" / "SKILL.md").read_text(encoding="utf-8")
        for needed in ("next to the parent", "file pane", "sub-projects add --root", '--path "<path from the parent',
                       ".git/info/exclude", "never `git add -A`"):
            self.assertIn(needed, text)
        record = text.index("## 8. Record it in the parent")
        self.assertLess(text.index("git push -u origin main"), record)
        self.assertLess(record, text.index("## 9. Close"))
        caller = text[text.index("## When another skill has the answers"):text.index("## Rules")]
        for needed in ("skipped", "Record it in the parent"):
            self.assertIn(needed, caller)

    def test_scan_text_is_always_shown_with_its_input(self):
        # #72: `guard scan-text` reads stdin and takes no file names; a bare form led an assistant to pass files.
        files = sorted(PLUGIN.glob("skills/**/*.md")) + sorted(PLUGIN.glob("processes/**/*.md")) \
            + sorted(PLUGIN.glob("prompts/**/*.md")) + [PLUGIN / "project" / "AGENTS.md"]
        bare = []
        for path in files:
            fenced = False
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.lstrip().startswith("```"):
                    fenced = not fenced
                    continue
                for span in [line] if fenced else re.findall(r"`([^`]*)`", line):
                    if "holon guard scan-text" in span and "<" not in span and "|" not in span:
                        bare.append(f"{path.relative_to(PLUGIN)}: {span}")
        self.assertEqual(bare, [])

    def test_do_research_opens_bring_together_before_giving_it(self):
        # #72: give refuses a step not started, and closing research does not open bring-together.
        text = (PLUGIN / "processes" / "research" / "skills" / "do-research" / "SKILL.md").read_text(encoding="utf-8")
        close = text.index("step <run id> research --band finished")
        open_ = text.index("step <run id> bring-together")
        give = text.index("give <run id> bring-together")
        self.assertLess(close, open_)
        self.assertLess(open_, give)

    def _existing_folder_section(self):
        text = (PLUGIN / "skills" / "new-repo" / "SKILL.md").read_text(encoding="utf-8")
        heading = "## An existing folder that holds other repositories"
        self.assertIn(heading, text)
        start = text.index(heading)
        self.assertLess(start, text.index("## When another skill has the answers"))
        return text[start:text.index("## When another skill has the answers")]

    def test_new_repo_starts_a_project_in_a_folder_that_holds_repositories(self):
        # #58: a folder already holding checkouts was refused because it was not empty, so the repository and
        # its ignore list were made by hand.
        section = self._existing_folder_section()
        for needed in ('git -C "<folder>" init -b main', "remote add origin", "/*", "sub-projects add",
                       "-maxdepth 3", "already exist in the folder", "has to move first"):
            self.assertIn(needed, section)
        # The allow-list is written before init, or init's files and the checkouts are seen before it exists.
        self.assertLess(section.index("/*"), section.index("holon.py init"))
        text = (PLUGIN / "skills" / "new-repo" / "SKILL.md").read_text(encoding="utf-8")
        checks = text[text.index("## 2. Check before anything is made"):text.index("## 3. Show the plan")]
        self.assertIn("An existing folder that holds other repositories", checks)
        start = (PLUGIN / "skills" / "start-project" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("An existing folder that holds other repositories", start)

    def test_new_repo_allow_list_lets_back_in_everything_init_makes(self):
        # #58: a file init adds at the top of the folder that the allow-list does not let back in is never committed.
        import subprocess
        import tempfile
        from pathlib import Path
        from tests.support import cli

        section = self._existing_folder_section()
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["git", "init", "-q", "-b", "main", tmp], check=True)
            code, out, err = cli(Path(tmp), "init", "--name", "Demo", "--short", "demo", "--kind", "organisation",
                                 "--plugin", str(PLUGIN), "--why", "test", "--dry-run")
        self.assertEqual(code, 0, err)
        added = out[out.index("It would add"):out.index("It would set")].splitlines()[1:]
        names = set()
        for line in added:
            path = line.strip()
            top, _, rest = path.partition("/")
            names.add(top + "/" if rest else top)
        names.discard("Dashboard (single file).html")
        self.assertIn("Transcripts/", names)
        for name in sorted(names):
            self.assertIn(f"!/{name}", section, name)

    def _allow_list(self):
        section = self._existing_folder_section()
        fence = section[section.index("```gitignore") + len("```gitignore"):]
        return [l.strip() for l in fence[:fence.index("```")].strip().splitlines() if l.strip()]

    @staticmethod
    def _git_repo(tmp, ignore_lines):
        import subprocess
        from pathlib import Path
        subprocess.run(["git", "init", "-q", "-b", "main", tmp], check=True)
        Path(tmp, ".gitignore").write_text("\n".join(ignore_lines) + "\n", encoding="utf-8")

    @staticmethod
    def _ignored(tmp, path):
        import subprocess
        return subprocess.run(["git", "-C", tmp, "check-ignore", "-q", path]).returncode == 0

    def test_new_repo_existing_gitignore_goes_above_the_allow_list(self):
        # #131: a folder's own lines below the allow-list could hide Dashboard.html or let a checkout back in.
        import tempfile
        from pathlib import Path
        section = self._existing_folder_section()
        self.assertNotIn("keep its own lines below them", section)
        self.assertIn("own lines go **above** the allow-list", section)
        with tempfile.TemporaryDirectory() as tmp:
            self._git_repo(tmp, ["*.html", "!/Archive/"] + self._allow_list())
            Path(tmp, "Dashboard.html").write_text("x", encoding="utf-8")
            Path(tmp, "Archive").mkdir()
            Path(tmp, "Archive", "x").write_text("x", encoding="utf-8")
            self.assertFalse(self._ignored(tmp, "Dashboard.html"))
            self.assertTrue(self._ignored(tmp, "Archive/x"))

    def test_new_repo_lists_claude_folder_but_not_gitignore(self):
        # #131: a person's own .claude/commands/ was committed unseen, and an existing .gitignore stopped the run.
        section = self._existing_folder_section()
        step1 = section[section.index("1. **Find the checkouts**"):section.index("2. **The plan**")]
        for needed in ("except `.gitignore`", '`ls -A "<folder>/.claude"`', "`settings.local.json`", "`worktrees/`"):
            self.assertIn(needed, step1)
        self.assertNotIn("A `.claude/` folder the assistant made here is not listed", section)
        self.assertIn("/.claude/<name>", section)

    def test_new_repo_finds_deep_checkouts_and_staged_links(self):
        # #131: a checkout four levels down was not found, and `git add -A` staged it as a link (mode 160000).
        import subprocess
        import tempfile
        from pathlib import Path
        section = self._existing_folder_section()
        deep = [l for l in section.splitlines() if "-name .git" in l and "-maxdepth" not in l]
        self.assertTrue(deep, "a search for .git with no depth limit")
        self.assertIn("git reset -q", section)
        self.assertLess(section.index("Then step 7"), section.index("160000"))
        with tempfile.TemporaryDirectory() as tmp:
            self._git_repo(tmp, self._allow_list())
            inner = Path(tmp, "Research", "old", "site")
            inner.mkdir(parents=True)
            subprocess.run(["git", "init", "-q", str(inner)], check=True)
            subprocess.run(["git", "-C", str(inner), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                            "commit", "-q", "--allow-empty", "-m", "x"], check=True)
            subprocess.run(["git", "-C", tmp, "add", "-A"], check=True, capture_output=True)
            summary = subprocess.run(["git", "-C", tmp, "diff", "--cached", "--summary"], check=True,
                                     capture_output=True, text=True).stdout
        self.assertIn("160000 Research/old/site", summary)

    def test_new_repo_leaves_out_only_checkouts_with_no_origin(self):
        # #131: the plan said "no GitHub address" while step 1 kept any origin, a GitLab one too.
        section = self._existing_folder_section()
        self.assertNotIn("no GitHub address", section)
        self.assertNotIn("GitHub address itself", section)
        step1 = section[section.index("1. **Find the checkouts**"):section.index("2. **The plan**")]
        plan = section[section.index("2. **The plan**"):section.index("3. **On the yes**")]
        for part in (step1, plan):
            self.assertIn("no `origin` (local only)", part)

    def test_publish_dashboard_unignores_functions_before_committing(self):
        # #131: in a project whose .gitignore starts with /*, `git add functions/_middleware.js` failed as ignored.
        import tempfile
        from pathlib import Path
        text = (PLUGIN / "skills" / "publish-dashboard" / "SKILL.md").read_text(encoding="utf-8")
        step = text[text.index("## 3. Commit and push the gate"):text.index("## 4.")]
        push = step.index("Push to `main`")
        self.assertLess(step.index("git check-ignore -q functions/_middleware.js"), push)
        self.assertLess(step.index("!/functions/"), push)
        with tempfile.TemporaryDirectory() as tmp:
            self._git_repo(tmp, self._allow_list())
            Path(tmp, "functions").mkdir()
            Path(tmp, "functions", "_middleware.js").write_text("x", encoding="utf-8")
            self.assertTrue(self._ignored(tmp, "functions/_middleware.js"))
            self._git_repo(tmp, self._allow_list() + ["!/functions/"])
            self.assertFalse(self._ignored(tmp, "functions/_middleware.js"))

    def test_wrap_up_records_only_what_is_confirmed_and_ends_with_check_in(self):
        text = (PLUGIN / "skills" / "wrap-up" / "SKILL.md").read_text(encoding="utf-8")
        for needed in ('"Session started"', "holon changes --since", "git status --porcelain",
                       "holon guard scan-text", "Record nothing they haven't confirmed", "Safe to close",
                       "Not yet, because", "on their yes"):
            self.assertIn(needed, text)
        self.assertLess(text.index("Show one list"), text.index("holon add artifact"))
        self.assertLess(text.index("holon add artifact"), text.index("Run the `check-in` skill"))
        check_in = catalogue.front_matter(PLUGIN / "skills" / "check-in" / "SKILL.md")["description"]
        self.assertIn('("wrap up", "I\'m done for today"), use `wrap-up`', check_in)

    def test_handover_sorts_threads_and_coordinates_safely(self):
        text = (PLUGIN / "skills" / "handover" / "SKILL.md").read_text(encoding="utf-8")
        for needed in ("Documents/handovers/<YYYY-MM-DD>-<slug>.md", "Documents/handovers/index.md",
                       "at least three of these hold", "Look for siblings first", "Merge first",
                       "never from memory", "catalogue.js", "write the note file only", "git status --porcelain",
                       "never `git add -A`", "Archive a session only after its note is pushed",
                       "send_message` wakes a stopped session", "thinner than one the thread writes itself",
                       "hand over the current session only", "holon guard scan-text", "--set files='[\"Documents/handovers/\"]'",
                       "Only `holon` writes project data", "start-run"):
            self.assertIn(needed, text)
        # No fixed list of journeys, and nothing from any one project.
        self.assertNotRegex(text, r"(?i)coherence|metis|christine|victor|/Users/|\bRFP\b|`bid`|`research`")
        self.assertLess(text.index("Triage"), text.index("ask each session that needs a note"))
        self.assertLess(text.index("Check git before"), text.index("Record and commit from this one session"))
        self.assertLess(text.index("Record and commit from this one session"), text.index("Archive a session only after"))

    def test_wrap_up_offers_handover_when_a_thread_continues(self):
        text = (PLUGIN / "skills" / "wrap-up" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("A thread that continues", text)
        self.assertIn("`handover` skill", text)
        self.assertLess(text.index("A thread that continues"), text.index("## 2. Ask what was learned"))
        description = catalogue.front_matter(PLUGIN / "skills" / "handover" / "SKILL.md")["description"]
        self.assertIn("`wrap-up`", description)

    def test_workshop_frames_invites_and_learns(self):
        plan = (PLUGIN / "processes" / "workshop" / "skills" / "plan-workshop" / "SKILL.md").read_text(encoding="utf-8")
        write_up = (PLUGIN / "processes" / "workshop" / "skills" / "write-up-workshop" / "SKILL.md").read_text(encoding="utf-8")
        page = (PLUGIN / "processes" / "workshop" / "templates" / "workshop.html").read_text(encoding="utf-8")
        for needed in ("Frame it", "decide or inform", "If we don't get there", "remind", "What we'd do differently"):
            self.assertIn(needed, plan)
        self.assertIn("What we'd do differently", write_up)
        self.assertIn('id="brief"', page)
        self.assertIn("90n", (PLUGIN / "processes" / "workshop" / "PROCESS.md").read_text(encoding="utf-8"))

    def test_plan_workshop_is_a_gated_path(self):
        root = PLUGIN / "processes" / "workshop"
        plan = (root / "skills" / "plan-workshop" / "SKILL.md").read_text(encoding="utf-8")
        run = (root / "skills" / "run-workshop" / "SKILL.md").read_text(encoding="utf-8")
        page = (root / "templates" / "workshop.html").read_text(encoding="utf-8") + "".join(
            (PLUGIN / "pages" / name).read_text(encoding="utf-8") for name in ("workshop.css", "workshop-live.js"))
        stages = ["## Where are we", "## 0. The kind", "### 1. Frame it", "### 2. Readiness", "### 3. Questions",
                  "### 4. Page", "### 5. Walkthrough", "### 6. Approve"]
        self.assertEqual(sorted(stages, key=plan.index), stages)  # in this order
        for needed in ("workshop-kind.md", "example page", "Say what you'll build, then wait for a yes",
                       "the evening before at the latest", "approved=<lead id>", "holon workshop-ready",
                       "never\nstraight to `run-workshop`", "one question at a time", "What is out of scope today?",
                       "Roles", "word for word", "the lead's yes", "a workshop live in Claude", "Written (date)", "Said today",
                       "presses\nrecord in Claude", "checks\nthe step off", "with no reload", "one heading",
                       "ask one thing", "Nothing on screen is for the facilitator alone", "start with `ws-`",
                       "approves their own gist", "last 10 minutes", "starts **empty**",
                       "ends on celebration, never planning", "Parked points",
                       "Would someone who's never seen this know what to do?", "one yes per item",
                       "at least a day before", "their own gist to check", "agreed the direction",
                       'step <run id> <step> --state "readiness:'):
            self.assertIn(needed, plan)
        # The approval is recorded, and the step given, only after the approval checklist.
        self.assertLess(plan.index("one yes per item"), plan.index("approved=<lead id>"))
        self.assertLess(plan.index("approved=<lead id>"), plan.index("give <run id> prepare"))
        # Nothing big is built before the lead's yes.
        self.assertLess(plan.index("Say what you'll build, then wait for a yes"), plan.index("holon template <journey>/<template>.html"))
        for needed in ("Don't start on a page that isn't approved", "There is no starting without it",
                       "holon workshop-ready", "## How it runs: live in Claude", "presses record in Claude",
                       "holon workshop serve", "workshop propose", "workshop agree", "The host checks the steps off",
                       "Everything the room reads and reacts to is on the screen", "never only in chat",
                       "Whoever hasn't answered in writing speaks first", "workshop close",
                       "never set `is-current`", "Never into the written answer",
                       "Nothing on screen is for the facilitator alone", "Keep the last 10 minutes",
                       "## The celebration", "Ready to publish?", "settled in the feedback round",
                       "agreed the direction", "\"I'm good\" is not one", "as it stands on\nscreen"):
            self.assertIn(needed, run)
        for needed in ("Out of scope today", "Roles", 'class="ws-asked">We answered:', "Written {{D Mon}}",
                       "<details>", 'class="ws-said" data-said="{{person-a}}"', 'class="ws-steps"',
                       "Discuss what you agree, what you differ, what comes to mind.", "Speaking order:",
                       ".ws-said:empty", ".ws-a:empty", 'id="ws-i-discuss"', 'id="ws-i-report"',
                       'id="ws-i-decide"', 'class="ws-check"', "localStorage", "data-workshop-live",
                       "class=\"masthead-logo\"", 'class="ws-head"', 'aria-label="Next slide"', 'class="ws-doc"',
                       "<iframe", "querySelectorAll('.ws-doc iframe')", 'class="ws-parked-list"></ul>',
                       'id="celebrate"', "Ready to publish?", "prefers-reduced-motion", 'id="readback"'):
            self.assertIn(needed, page)
        # Nothing for the facilitator alone on the shared screen, no reload, no colour of one project's own.
        for gone in ("data-round", "workshop-round-line", "Second round", "location.reload(",
                     "text-wrap: balance", "rgba(", "#156d6d", "Coherence", 'class="lede"'):
            self.assertNotIn(gone, page)
        self.assertNotIn("Nothing yet", page)
        self.assertLess(page.index('id="readback"'), page.index('id="open-questions"'))

    def test_state_of_the_nation_journey(self):
        folder = PLUGIN / "processes" / "state-of-the-nation"
        steer = (folder / "skills" / "state-of-the-nation" / "SKILL.md").read_text(encoding="utf-8")
        page = (folder / "templates" / "report.html").read_text(encoding="utf-8")
        for section in ("who-we-are", "our-year", "what-we-learned", "where-were-heading", "join-us"):
            self.assertIn(f'id="{section}"', page)
        self.assertEqual(page.count('<td data-endorse=""></td>'), 5)  # one cell per section in the grid
        # In the workshop the report is shown in a frame the workshop page reloads: no reload line of its own.
        self.assertNotIn("location.reload(", page)
        for needed in ('id="endorsement"', 'data-endorse=""', "workshop-only", ".changed", 'href="report-print.css"'):
            self.assertIn(needed, page)
        for template in ("invitation.md", "questions.md", "baseline.md", "exploration-notes.md", "prompts.md",
                         "report-print.css", "theme-map.md"):
            self.assertTrue((folder / "templates" / template).is_file(), template)
            self.assertIn(template, steer)
        for needed in ("soft seal", "draft in the lead's name", "Never send it", "publish-check", "doc-page --pdf",
                       "explicit yes", "Gap", "only on\n   the lead's yes", "No statements about next year", "--type summary"):
            self.assertIn(needed, steer)
        prompts = (folder / "templates" / "prompts.md").read_text(encoding="utf-8")
        for needed in ("## Researcher", "pass 1: points", "pass 2: the theme map", "pass 3: report v1",
                       "two or more people hold it, and nobody pulls against it", "never as what went wrong"):
            self.assertIn(needed, prompts)
        invitation = (folder / "templates" / "invitation.md").read_text(encoding="utf-8")
        for needed in ("(flow [run id])", "Nothing else for now", "Pull the latest from the repository"):
            self.assertIn(needed, invitation)  # the answer prompt names the flow, so nothing else gets in the way
        self.assertIn("answer prompt", steer)
        questions = (folder / "templates" / "questions.md").read_text(encoding="utf-8")
        self.assertEqual(sum(1 for line in questions.splitlines() if line[:3] in {f"{n}. " for n in range(1, 6)}), 5)

    def test_a_missing_address_is_looked_for_in_the_senders_sent_mail(self):
        # One shared rule (#59): the address list, then the sender's own sent mail on their yes, then the sender.
        settings = (PLUGIN / "skills" / "settings" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("## When an address is missing", settings)
        rule = settings.split("## When an address is missing", 1)[1].split("\n## ", 1)[0]
        for needed in ("sent mail", "settings --file contacts set", "yes"):
            self.assertIn(needed, rule)
        remind = (PLUGIN / "skills" / "remind" / "SKILL.md").read_text(encoding="utf-8")
        steer = (PLUGIN / "processes" / "state-of-the-nation" / "skills" / "state-of-the-nation" / "SKILL.md").read_text(
            encoding="utf-8")
        for text in (remind, (PLUGIN / "skills" / "invite-member" / "SKILL.md").read_text(encoding="utf-8"), steer):
            self.assertIn("When an address is missing", text)
        self.assertNotIn("ask the sender for it once and store it there", remind)
        invitation_step = steer.split("4. **The invitation.**", 1)[1].split("5. **Check**", 1)[0]
        self.assertIn("deadline", invitation_step)

    def test_document_on_screen_and_interviewer_mode(self):
        run = (PLUGIN / "processes" / "workshop" / "skills" / "run-workshop" / "SKILL.md").read_text(encoding="utf-8")
        for needed in ("## Question slides", "## Reviewing a document, in rounds, until we agree", "**a break**, never in their place",
                       "Feedback, round 2", "reloads only the frame",
                       "## The endorsement round", "both versions side by side", "exploration notes",
                       "change log", "give <run id> workshop --person <id> --note", "Endorsing afterwards",
                       "Silence is not agreement"):
            self.assertIn(needed, run)
        answer = (PLUGIN / "processes" / "questionnaire" / "skills" / "answer-questionnaire" / "SKILL.md").read_text(
            encoding="utf-8")
        for needed in ("## Interviewer mode", "at most two per question", "in their own words", "approve",
                       "The soft seal", "ask one follow-up at most"):
            self.assertIn(needed, answer)

    def test_draw_page_starts_from_the_template(self):
        text = (PLUGIN / "skills" / "draw-page" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("holon template page", text)
        self.assertIn("data-masthead", text)

    def test_front_matter(self):
        for path in skill_files():
            meta = catalogue.front_matter(path)
            self.assertEqual(meta.get("name"), path.parent.name, path)
            description = meta.get("description", "")
            self.assertTrue(20 < len(description) < 1024, path)
            self.assertIn("Use", description, f"{path}: say when to use it")

    def test_holon_commands_exist(self):
        known = commands() | {"settings", "guard", "where"}  # the last three: .imagineering/holon's own
        for path in skill_files() + [PLUGIN / "project" / "AGENTS.md"]:
            used = set(re.findall(r"(?:holon\.py|\.imagineering/holon)\s+([a-z][a-z-]+)",
                                  path.read_text(encoding="utf-8")))
            self.assertLessEqual(used, known, f"{path}: {sorted(used - known)}")

    def test_settings_used_are_known(self):
        table = (PLUGIN / "skills" / "settings" / "SKILL.md").read_text(encoding="utf-8")
        for path in skill_files():
            text = path.read_text(encoding="utf-8")
            for name in re.findall(r"(?:settings\.py|holon settings) (?:--file \w+ )?(?:get|set) \"([^\"]+)\"", text):
                if name.startswith("<"):
                    continue
                self.assertIn(f"| {name} |", table, f"{path} uses setting {name!r}")

    def test_data_files_only_through_holon(self):
        for path in skill_files():
            for line in path.read_text(encoding="utf-8").splitlines():
                if DATA_FILES.search(line) and re.search(r"(?i)\b(edit|write|change|update|add|append)", line):
                    self.assertRegex(line, r"holon\.py|\.imagineering/holon|[Nn]ever|Python is missing|pages",
                                     f"{path}: {line}")

    def test_show_dashboard_shows_the_real_pages(self):
        text = (PLUGIN / "skills" / "show-dashboard" / "SKILL.md").read_text(encoding="utf-8")
        head = text.split("---")[1]
        for words in ("show me the dashboard", "show me the project", "show me the HTML", "the dashboard didn't open",
                      "set me up", "session-start offer"):
            self.assertIn(words, head)
        for rule in ("Done means the person can see the dashboard", "Never use artifacts",
                     "Dashboard (single file).html", "preview_start", "Never start a server",
                     "never say it is open unless"):
            self.assertIn(rule, text)


class FiguresAndSourcePagesTest(unittest.TestCase):
    """#65: hand-made diagrams go in figure files, and a saved web page is kept as a text copy."""

    def test_doc_page_points_to_figure_files(self):
        text = (PLUGIN / "skills" / "doc-page" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn(".figures/", text)
        self.assertIn("<!-- figure:", text)
        self.assertNotIn("Diagrams are inline SVG in the page", text)

    def test_do_research_keeps_originals_out_of_git(self):
        text = (PLUGIN / "processes" / "research" / "skills" / "do-research" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("originals/", text)


class HandOverSkillTest(unittest.TestCase):
    def test_plan_research_gives_for_whom_the_step_is_owed(self):
        text = (PLUGIN / "processes/research/skills/plan-research/SKILL.md").read_text()
        self.assertNotIn("--person <starter id>", text)


if __name__ == "__main__":
    unittest.main()
