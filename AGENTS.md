# Imagineering (instructions for Codex)

This is the Imagineering plugin's own repository. Run the tests with `python3 -m unittest discover -s tests -t .`. Ask before any change listed under Hard Stops in `CLAUDE.md`: among them, only `tools/holon.py` writes project data, and sensitive information is never committed.

When a larger piece of work is done and its tests pass, commit it and get it onto `main` without asking: push, or open the pull request and squash-merge it. Say in a line what went. If someone else pushed first, pull and merge their changes with care; never force-push or discard someone else's work.
