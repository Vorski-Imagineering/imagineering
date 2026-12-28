import shutil
import tempfile
import unittest
from pathlib import Path

from tests.support import ProjectCase, cli
from holonlib import catalogue, datafile


def make_plugin(root):
    proc = root / "processes" / "questionnaire"
    (proc / "skills" / "answer-questionnaire").mkdir(parents=True)
    (proc / "skills" / "draft-questionnaire").mkdir(parents=True)
    (proc / "PROCESS.md").write_text("---\nname: Questionnaire\nmaturity: tried\n---\n\n# Questionnaire\n",
                                     encoding="utf-8")
    datafile.write(proc / "process.js", "process", [{
        "id": "questionnaire", "name": "Questionnaire", "purpose": "Ask people", "length": "short",
        "steps": [{"id": "answer", "name": "Everyone answers", "who": {"kind": "everyone", "ref": "participants"}}],
        "may_trigger": ["meeting"]}])
    typ = root / "types" / "response"
    typ.mkdir(parents=True)
    (typ / "TYPE.md").write_text("---\nname: Response\npurpose: One person's answers\nmaturity: draft\n"
                                 "made_by: questionnaire\n---\n\n# Response\n", encoding="utf-8")


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        make_plugin(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def test_lists_processes_and_types(self):
        entries = catalogue.build_catalogue(self.root)
        process = next(e for e in entries if e["kind"] == "process")
        self.assertEqual(process["id"], "questionnaire")
        self.assertEqual(process["maturity"], "tried")
        self.assertEqual(process["skills"], ["answer-questionnaire", "draft-questionnaire"])
        kind = next(e for e in entries if e["kind"] == "type")
        self.assertEqual((kind["id"], kind["name"], kind["made_by"]), ("response", "Response", ["questionnaire"]))

    def test_lists_skills_with_what_they_are_for(self):
        core = self.root / "skills" / "find-things"
        core.mkdir(parents=True)
        (core / "SKILL.md").write_text("---\nname: find-things\ndescription: Find things in the project. "
                                       "Use when someone asks where something is.\n---\n\n# Find\n", encoding="utf-8")
        (self.root / "processes" / "questionnaire" / "skills" / "answer-questionnaire" / "SKILL.md").write_text(
            "---\nname: answer-questionnaire\ndescription: Walk one person through answering: one question at a time. "
            "Use for the answering step.\n---\n", encoding="utf-8")
        skills = {e["id"]: e for e in catalogue.build_catalogue(self.root) if e["kind"] == "skill"}
        self.assertEqual(set(skills), {"find-things", "answer-questionnaire"})
        self.assertEqual(skills["find-things"]["purpose"], "Find things in the project.")
        self.assertEqual(skills["answer-questionnaire"]["purpose"],
                         "Walk one person through answering: one question at a time.")
        self.assertEqual(skills["answer-questionnaire"]["process"], "questionnaire")
        self.assertNotIn("process", skills["find-things"])


    def test_plugin_registry_is_deterministic(self):
        for _ in range(2):
            code, _, err = cli(self.root, "registry", "--plugin", str(self.root), who=None)
            self.assertEqual(code, 0, err)
        first = (self.root / "catalogue.js").read_bytes(), (self.root / "REGISTRY.md").read_bytes()
        cli(self.root, "registry", "--plugin", str(self.root), who=None)
        self.assertEqual(first, ((self.root / "catalogue.js").read_bytes(), (self.root / "REGISTRY.md").read_bytes()))
        registry = (self.root / "REGISTRY.md").read_text(encoding="utf-8")
        self.assertIn("GENERATED", registry)
        self.assertIn("Questionnaire", registry)
        self.assertIn("Response", registry)


class ProjectRegistryTest(ProjectCase, unittest.TestCase):
    def setUp(self):
        self.make_project()
        self.plugin = Path(tempfile.mkdtemp())
        make_plugin(self.plugin)
        cli(self.plugin, "registry", "--plugin", str(self.plugin), who=None)
        shutil.copy(self.plugin / "catalogue.js", self.root / ".imagineering" / "plugin-catalogue.js")

    def tearDown(self):
        self.drop_project()
        shutil.rmtree(self.plugin)

    def test_local_wins_and_is_marked(self):
        local = self.root / ".imagineering" / "project" / "processes" / "questionnaire"
        local.mkdir(parents=True)
        datafile.write(local / "process.js", "process", [{
            "id": "questionnaire", "name": "Our questionnaire", "purpose": "Ours", "length": "short",
            "steps": [{"id": "a", "name": "A", "who": {"kind": "any"}}]}])
        code, _, err = cli(self.root, "registry")
        self.assertEqual(code, 0, err)
        _, entries = datafile.read(self.root / ".imagineering" / "catalogue.js")
        process = next(e for e in entries if e["id"] == "questionnaire")
        self.assertEqual(process["name"], "Our questionnaire")
        self.assertTrue(process["local"])
        self.assertTrue(any(e["id"] == "response" for e in entries))


    def test_plugin_skills_reach_the_project_catalogue(self):
        skill = self.plugin / "skills" / "find-things"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("---\nname: find-things\ndescription: Find things. Use when asked.\n---\n",
                                        encoding="utf-8")
        cli(self.plugin, "registry", "--plugin", str(self.plugin), who=None)
        shutil.copy(self.plugin / "catalogue.js", self.root / ".imagineering" / "plugin-catalogue.js")
        code, _, err = cli(self.root, "registry")
        self.assertEqual(code, 0, err)
        _, entries = datafile.read(self.root / ".imagineering" / "catalogue.js")
        self.assertIn(("skill", "find-things"), {(e["kind"], e["id"]) for e in entries})

if __name__ == "__main__":
    unittest.main()


class PluginCatalogueTest(unittest.TestCase):
    """The plugin's own processes and types."""

    def test_plugin_catalogue_is_valid(self):
        from tests.support import PLUGIN
        from holonlib import check

        entries = catalogue.build_catalogue(PLUGIN)
        processes = {e["id"]: e for e in entries if e["kind"] == "process"}
        types = {e["id"] for e in entries if e["kind"] == "type"}
        self.assertEqual(set(processes), {"questionnaire", "meeting", "plan-a-chapter", "workshop", "research",
                                            "state-of-the-nation", "seed", "idea"})
        self.assertEqual(types, {"questionnaire", "response", "summary", "decision", "to-do", "review",
                                 "plan-document", "agenda", "meeting-notes", "person", "workshop", "document",
                                 "question", "border"})
        for process in processes.values():
            self.assertEqual(check.check_process(process, process["id"]), [])
            for step in process["steps"]:
                for made in step.get("makes", []) + step.get("uses", []):
                    self.assertIn(made, types, f"{process['id']}.{step['id']}")
            for trigger in process.get("may_trigger", []):
                self.assertIn(trigger, processes)
        self.assertEqual(processes["plan-a-chapter"]["length"], "long")
        self.assertEqual([o["step"] for o in processes["plan-a-chapter"]["outline"]],
                         [s["id"] for s in processes["plan-a-chapter"]["steps"]][1:])

    def test_plugin_catalogue_lists_every_skill(self):
        from tests.support import PLUGIN

        folders = {p.parent.name for p in PLUGIN.glob("skills/*/SKILL.md")} | \
            {p.parent.name for p in PLUGIN.glob("processes/*/skills/*/SKILL.md")}
        skills = {e["id"]: e for e in catalogue.build_catalogue(PLUGIN) if e["kind"] == "skill"}
        self.assertEqual(set(skills), folders)
        for skill in skills.values():
            self.assertTrue(skill["purpose"] and "Use when" not in skill["purpose"], skill["id"])

    def test_registry_is_fresh(self):
        from tests.support import PLUGIN

        expected = catalogue.build_catalogue(PLUGIN)
        self.assertEqual(datafile.read(PLUGIN / "catalogue.js")[1], expected,
                         "run: python3 tools/holon.py registry --plugin .")
        self.assertEqual((PLUGIN / "REGISTRY.md").read_text(encoding="utf-8"), catalogue.registry_markdown(expected))


class DocumentTypesTest(unittest.TestCase):
    """Types whose TYPE.md says `document: yes` are documents; the rest are records."""

    def setUp(self):
        from tests.support import PLUGIN
        self.entries = catalogue.build_catalogue(PLUGIN)

    def test_document_types_are_flagged(self):
        types = {e["id"]: e for e in self.entries if e["kind"] == "type"}
        self.assertTrue(types["document"]["document"])
        self.assertTrue(types["plan-document"]["document"])
        self.assertNotIn("document", types["to-do"])

    def test_document_types_helper(self):
        self.assertEqual(catalogue.document_types(self.entries), {"document", "plan-document"})


if __name__ == "__main__":
    unittest.main()
