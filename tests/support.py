"""Shared test helpers. Importing this puts tools/ on sys.path."""

import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent
TOOLS = PLUGIN / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import contextlib
import io
import os
import subprocess
import tempfile

# Never read the real Claude Code installs on the computer running the tests (release.installed).
_CLAUDE_HOME = tempfile.TemporaryDirectory(prefix="imagineering-test-claude-")
os.environ["CLAUDE_CONFIG_DIR"] = _CLAUDE_HOME.name
# Nor the real Codex plugin cache: tests that need an install make one in their own temporary home.
_CODEX_HOME = tempfile.TemporaryDirectory(prefix="imagineering-test-codex-")
os.environ["CODEX_HOME"] = _CODEX_HOME.name


def cli(root, *args, who="victor"):
    """Run holon.py's main in-process. Returns (exit code, stdout, stderr)."""
    import holon

    out, err = io.StringIO(), io.StringIO()
    argv = list(args) + ["--root", str(root)]
    if who:
        argv += ["--who", who]
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = holon.main(argv)
        except SystemExit as stop:
            code = stop.code if isinstance(stop.code, int) else 2
    return code, out.getvalue(), err.getvalue()


class ProjectCase:
    """Mixin: a temp folder with a fresh project 'demo' and people victor, ana, ben."""

    people = (("Victor", "Vorski Imagineering"), ("Ana", "Acme"), ("Ben", "Bolt"))

    def make_project(self, git=False):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = __import__("pathlib").Path(self._tmp.name)
        if git:
            subprocess.run(["git", "init", "-q", "-b", "main", str(self.root)], check=True)
        code, out, err = cli(self.root, "init", "--name", "Demo", "--short", "demo", "--kind", "project",
                             "--why", "testing")
        assert code == 0, err
        for name, org in self.people:
            code, out, err = cli(self.root, "add", "person", "--name", name, "--organisation", org,
                                 "--role", "test person", "--why", "testing")
            assert code == 0, err
        return self.root

    def drop_project(self):
        self._tmp.cleanup()
