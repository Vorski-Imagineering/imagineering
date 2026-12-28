#!/usr/bin/env python3
"""Read, change and check an Imagineering project's data.

This is the only thing that writes the data files. Every change is logged in .imagineering/data/actions.js
with who made it, when and why (--why). Python standard library only. In a project it is run through the
project's .imagineering/holon, which finds the installed plugin:

    python3 .imagineering/holon add person --name "Ana" --organisation Acme --role "..." --why "..."
    python3 .imagineering/holon set demo:decision/go state=agreed band=finished --why "..."
    python3 .imagineering/holon waiting --person ana
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from holonlib import artifacts, borders, bundle, catalogue, check, decisions, docpage, grow, layout, log, merge, migrations, model, packs, queries, questions, release, runs, site, standing, subprojects, sync, timelog, tree  # noqa: E402
from holonlib.datafile import DataFileError  # noqa: E402
from holonlib.project import NotAProject, Project, Refused, find_root, init  # noqa: E402

FIXED_FIELDS = ("id", "created", "type")
SINCE_HELP = "YYYY-MM-DD, or a time with its offset (2026-12-08T21:00:00+00:00)"


class Usage(Exception):
    pass


def parse_value(text):
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def parse_pairs(pairs):
    """field=value pairs; a value of - is read from standard input (for long text or JSON with quotes)."""
    fields = {}
    used_stdin = False
    for pair in pairs or []:
        if "=" not in pair:
            raise Usage(f"{pair!r} should look like field=value")
        key, value = pair.split("=", 1)
        if value == "-":
            if used_stdin:
                raise Usage("only one field can be read from standard input")
            used_stdin = True
            value = sys.stdin.read().strip()
        fields[key.strip()] = parse_value(value)
    return fields


def need_why(args):
    if not (args.why or "").strip():
        raise Usage("say why with --why; every change is logged with its reason")
    return args.why


# ---- commands -------------------------------------------------------------------------------


def _init(root, args, who, why):
    """What init does, in root; returns the lines it says."""
    notes = []
    made = init(root, args.name, args.short, args.kind, who, why, description=args.description, parent=args.parent,
                notes=notes)
    lines = notes + ["Started the project." if made else "The project is already set up; nothing changed."]
    if args.plugin:
        changed = sync.sync(root, args.plugin)
        migrations.upgrade(root, args.plugin, who, why)
        _, fixed = sync.doctor(root, fix=True)
        lines.append(f"Set the project up to run from the plugin ({len(changed)} files).")
        lines += fixed
    if made:
        import guard

        try:
            flagged = guard.scan_all(root)
        except (OSError, subprocess.CalledProcessError):  # not a Git repository yet: doctor says so
            flagged = []
        if flagged:
            lines.append(f"The guard flags {len(flagged)} thing{'s' if len(flagged) != 1 else ''} already in the repository (python3 .imagineering/holon "
                         f"guard scan-all says where). What isn't sensitive can be allowed, one pattern a line, in "
                         f"{guard.ALLOW_FILE}.")
    return lines


def _tree(root):
    found = {}
    for path in Path(root).rglob("*"):
        rel = path.relative_to(root)
        if rel.parts[0] == ".git" or path.is_dir() and not path.is_symlink():
            continue
        found[rel.as_posix()] = os.readlink(path) if path.is_symlink() else path.read_bytes()
    return found


def _git_config(root):
    result = subprocess.run(["git", "-C", str(root), "config", "--local", "--list"], capture_output=True, text=True)
    return set(result.stdout.splitlines()) if result.returncode == 0 else set()


def init_dry_run(args, who, why):
    """Run init on a copy of the repository and say what it would add, change and remove, and the Git
    settings it would make. Nothing in the repository is touched."""
    root = Path(args.root).resolve()
    if (root / ".git").exists() and not (root / ".git").is_dir():
        # a worktree or submodule: its Git settings live elsewhere, and a copy would still change them
        raise Refused("A dry run needs the repository's main clone, not a worktree or submodule.")
    with tempfile.TemporaryDirectory() as scratch:
        copy = Path(scratch) / root.name
        shutil.copytree(root, copy, symlinks=True, ignore_dangling_symlinks=True)
        before, config = _tree(copy), _git_config(copy)
        said = _init(copy, args, who, why)
        after, config_after = _tree(copy), _git_config(copy)
    lines = ["A dry run: nothing in this repository was changed. Init would say:"] + ["  " + l for l in said]
    for label, names in (("add", sorted(set(after) - set(before))),
                         ("change", sorted(n for n in set(after) & set(before) if after[n] != before[n])),
                         ("remove", sorted(set(before) - set(after)))):
        if names:
            lines.append(f"It would {label} {len(names)} files:")
            lines += ["  " + n for n in names]
    settings = sorted(config_after - config)
    if settings:
        lines.append("It would set, in this clone's Git settings:")
        lines += ["  " + s for s in settings]
    return lines


def cmd_init(args):
    who = log.who_am_i(args.root, args.who)
    why = need_why(args)
    if args.dry_run:
        print("\n".join(init_dry_run(args, who, why)))
        return
    print("\n".join(_init(Path(args.root), args, who, why)))


def cmd_add(args):
    project = Project.find(args.root)
    who = log.who_am_i(project.root, args.who)
    why = need_why(args)
    if args.what == "person":
        if not (args.name and args.organisation and args.role is not None):
            raise Usage("a person needs --name, --organisation and --role")
        person = {"id": project.new_id("person", args.name, args.slug), "name": args.name,
                  "organisation": args.organisation, "role": args.role, "bio": None}
        if args.github:
            person["github"] = github_login(args.github)
        project.people.append(person)
        project.save()
        project.log(who, "added person", [person["id"]], why)
        print(person["id"])
        return
    if not (args.type and args.title):
        raise Usage("an artifact needs --type and --title")
    if args.run and not args.step:
        raise Usage("--run needs --step too")
    record, superseded = artifacts.create(project, args.type, args.title, slug=args.slug, state=args.state,
                                          band=args.band, extra=parse_pairs(args.set), run_id=args.run,
                                          step=args.step, run_role=args.run_role)
    run = project.get(args.run) if args.run else None
    project.save()
    project.log(who, "added " + args.type, [record["id"]] + ([run["id"]] if run else []), why)
    log_superseded(project, who, record, superseded)
    print(record["id"])


def log_superseded(project, who, record, superseded):
    for old_id, change in superseded.items():
        project.log(who, "changed " + ", ".join(change), [old_id, record["id"]], f"replaced by {record['id']}",
                    change=change)
        print(f"Marked {old_id} superseded (replaced by {record['id']}).")


def cmd_set(args):
    project = Project.find(args.root)
    who = log.who_am_i(project.root, args.who)
    why = need_why(args)
    record = project.require(args.id)
    fields = parse_pairs(args.pairs)
    for key in fields:
        if key in FIXED_FIELDS:
            raise Refused(f"{key} can't be changed")
    if "band" in fields and fields["band"] not in model.BANDS:
        raise Refused(f"band must be one of: {', '.join(model.BANDS)}")
    if "evidence" in fields and fields["evidence"] not in model.EVIDENCE + (None,):
        raise Refused(f"evidence must be one of: {', '.join(model.EVIDENCE)}")
    if ":run/" in args.id and any(k in fields for k in ("parent", "children", "links", "in_step")):
        raise Refused("where a flow sits and what it is connected to change with holon.py move and holon.py connect, "
                      "so both ends stay right")
    if "state" in fields and "band" not in fields:
        if record.get("type") == decisions.TYPE and fields["state"] in model.DECISION_STATES:
            fields["band"] = model.DECISION_STATES[fields["state"]]
    change = {k: [record.get(k), v] for k, v in fields.items() if record.get(k) != v}
    if not change:
        print("Nothing to change.")
        return
    wanted = dict(record, **fields)
    before = set(decisions.problems(project, record))
    refused = [p for p in decisions.problems(project, wanted) if p not in before]  # older data stays editable
    if refused:
        raise Refused("; ".join(refused))
    handing_over = ":run/" in record.get("id", "") and "responsible" in change and fields["responsible"] is not None
    if handing_over:
        project.require(fields["responsible"], "person")
    record.update(fields)
    if "updated" in record:
        record["updated"] = model.today()
    moved, still_owed = [], []
    if handing_over:  # in the same save and log entry as the new lead, so no reader sees one without the other
        old_lead, new_lead = change["responsible"]
        moved, still_owed = runs.hand_over(project, record, old_lead, new_lead)
    superseded = decisions.supersede(project, record)
    project.save()
    project.log(who, "changed " + ", ".join(change), [args.id], why, change=change)
    log_superseded(project, who, record, superseded)
    print(f"Changed {args.id}: " + ", ".join(change))

    def name(person_id):
        return (project.get(person_id) or {}).get("name", person_id)
    if moved:
        print(f"Moved to {name(new_lead)}: {', '.join(moved)}.")
    if still_owed:
        print(f"Still owed by {name(old_lead)}: {', '.join(still_owed)}. "
              f'To move one: holon.py step {args.id} <step> --ask {new_lead} --why "..." '
              f"(if {name(new_lead)} already gave their part, this asks for it again)")


def _mentions(value, record_id):
    if isinstance(value, str):
        return value == record_id
    if isinstance(value, dict):
        return any(_mentions(v, record_id) for v in value.values())
    if isinstance(value, list):
        return any(_mentions(v, record_id) for v in value)
    return False


def cmd_remove(args):
    """Take a record out of the project: one recorded by mistake, or a decision that turned out to be a detail.
    Refused while anything else refers to it. The log keeps the whole record, so it can be put back."""
    project = Project.find(args.root)
    who = log.who_am_i(project.root, args.who)
    why = need_why(args)
    record = project.require(args.id)
    kind = project.kind_of(args.id)
    if kind == "run":
        raise Refused("A flow isn't removed: finish it or stop it instead (holon.py set <run id> band=finished).")
    users = [r["id"] for _, r in project.records() if r is not record and _mentions(r, args.id)]
    if _mentions(project.holon, args.id):
        users.append(project.holon.get("id") or "the project record")
    if users:
        raise Refused(f"{args.id} is referred to by {', '.join(users)}. Change those first, or keep it "
                      "(a decision that no longer holds is superseded, not removed).")
    if kind == "person":
        project.people.remove(record)
    else:
        project.artifacts[record["type"]].remove(record)
    project.save()
    project.log(who, "removed " + (record.get("type") or kind), [args.id], why, change={"record": [record, None]})
    files = [f for f in record.get("files") or [] if "://" not in str(f)]
    print(f"Removed {args.id}." + (" Its files are still there: " + ", ".join(files) if files else ""))


def cmd_link(args):
    project = Project.find(args.root)
    who = log.who_am_i(project.root, args.who)
    why = need_why(args)
    record = project.require(args.id)
    if project.kind_of(args.id) in ("run", "person"):
        raise Refused(f"{args.id} is a {project.kind_of(args.id)}; only documents and other records are linked")
    run = project.require(args.run, "run")
    steps = [s.get("id") for s in run.get("steps") or []]
    if args.step not in steps:
        raise Refused(f"{run['id']} has no step {args.step!r}; its steps are: {', '.join(steps)}")
    links = record.setdefault("runs", [])
    if any(l.get("run") == run["id"] and l.get("role") == args.role for l in links):
        raise Refused(f"{args.id} is already linked to {run['id']} as {args.role}")
    links.append({"run": run["id"], "step": args.step, "role": args.role})
    if args.id not in run.setdefault("artifacts", []):
        run["artifacts"].append(args.id)
    if "updated" in record:
        record["updated"] = model.today()
    project.save()
    project.log(who, "linked", [args.id, run["id"]], why)
    print(f"Linked {args.id} to {run['id']} ({args.role}).")


GITHUB_LOGIN = model.re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")


def github_login(text):
    """A GitHub username as given (a leading @ or a profile link is taken off), or Refused."""
    login = str(text).strip().rstrip("/").rsplit("/", 1)[-1].lstrip("@")
    if not GITHUB_LOGIN.match(login):
        raise Refused(f"{text!r} is not a GitHub username (letters, digits and hyphens, up to 39)")
    return login


def match_person(people, text):
    """The people that "I'm <text>" fits: by id, then full name, then GitHub username, then first name."""
    wanted = " ".join(str(text).split()).lower()
    if not wanted:
        return []
    try:
        slug = model.slugify(wanted)
    except ValueError:
        slug = None

    def name(p):
        return " ".join(str(p.get("name") or "").split()).lower()

    tests = (lambda p: p.get("id") in (wanted, slug),
             lambda p: name(p) == wanted,
             lambda p: str(p.get("github") or "").lower() == wanted.lstrip("@"),
             lambda p: name(p).split()[:1] == wanted.split())
    for test in tests:
        found = [p for p in people if test(p)]
        if found:
            return found
    return []


def cmd_whoami(args):
    import settings

    root = find_root(args.root)
    if args.person:
        try:
            people = Project(root).people
        except (NotAProject, DataFileError):
            people = []
        found = match_person(people, args.person)
        if len(found) > 1:
            raise Refused(f"More than one person fits {args.person!r}: "
                          + ", ".join(f"{p['name']} ({p['id']})" for p in found) + ". Give the id.")
        if found:
            me = found[0]["id"]
        else:
            me = args.person
            if not model.re.match(rf"^{model.PART}$", me):
                listed = ", ".join(f"{p['name']} ({p['id']})" for p in people) or "nobody yet"
                raise Refused(f"No one called {args.person!r} in this project. People in it: {listed}. "
                              "Add them first (holon add person), or give an id.")
            if people:
                print(f"Note: {me} is not among this project's people yet; add them (holon add person).",
                      file=sys.stderr)
        settings.set_value("Me", me, root)
        print(me)
        return
    print(log.who_am_i(root))


PLUGIN_ROOT = Path(__file__).resolve().parent.parent


def repository_url(root):
    """The project's GitHub address: holon.js's github field, else the origin remote, as https; or None."""
    try:
        github = Project(root).holon.get("github")
    except (NotAProject, DataFileError):
        github = None
    if not github:
        try:
            github = subprocess.run(["git", "-C", str(root), "remote", "get-url", "origin"], capture_output=True,
                                    text=True, check=True).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            return None
    match = model.re.search(r"github\.com[:/]([^/\s]+/[^/\s]+?)(?:\.git)?/?$", github)
    if match:
        return "https://github.com/" + match.group(1)
    if model.re.match(r"^[^/\s:]+/[^/\s]+$", github):
        return "https://github.com/" + github
    return github if github.startswith("http") else None


def cmd_prompt(args):
    """Print one of the shared prompts: the plugin's, unless the project overrides it with its own file
    (.imagineering/project/prompts/<name>.md). {repository}, {project} and {name} are filled in where known.
    --update drops the project's override, so the plugin's text is used."""
    from holonlib import prompts

    try:
        root = find_root(args.root)
    except (FileNotFoundError, NotAProject):
        root = None
    names = set(prompts.names(PLUGIN_ROOT))
    if root is not None:
        names |= {p.stem for p in prompts.project_folder(root).glob("*.md")}
    names = sorted(names)
    if not args.name:
        for name in names:
            print(name + (f"  ({prompts.state(root, PLUGIN_ROOT, name)})" if root is not None else ""))
        return
    if args.update:
        if root is None:
            raise Refused("--update needs a project")
        try:
            path = prompts.update(root, PLUGIN_ROOT, args.name, force=args.force)
        except ValueError as problem:
            raise Refused(str(problem))
        print(f"Dropped the project's own {args.name} prompt ({path.relative_to(root)}): the plugin's text is used. Commit it.")
        return
    own = prompts.project_folder(root) / f"{args.name}.md" if root is not None else None
    path = own if own is not None and own.is_file() and not args.plugin else prompts.plugin_folder(PLUGIN_ROOT) / f"{args.name}.md"
    if not path.is_file():
        raise Refused(f"No prompt called {args.name!r}. Prompts: {', '.join(names)}")
    if args.where:
        print(path)
        return
    text = path.read_text(encoding="utf-8")
    fill = {}
    if root is not None:
        fill["repository"] = repository_url(root)
        try:
            fill["project"] = Project(root).holon.get("name")
        except (NotAProject, DataFileError):
            pass
    fill["name"] = args.person
    for key, value in fill.items():
        if value:
            text = text.replace("{" + key + "}", value)
    print(text, end="" if text.endswith("\n") else "\n")


def cmd_checkin(args):
    project = Project.find(args.root)
    who = log.who_am_i(project.root, args.who)
    answers = {"did": args.did, "next": args.next, "need": args.need}
    path = project.root / layout.checkins(project.root) / f"{model.today()}-{who}.md"
    text = (f"# Check-in: {who}, {model.today()}\n\n## What I did\n\n{args.did}\n\n"
            f"## What's next\n\n{args.next}\n\n## What I need\n\n{args.need}\n")
    if path.exists():
        text = path.read_text(encoding="utf-8").rstrip("\n") + "\n\n---\n\n" + text
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    project.log(who, "checked in", [], args.why or "check-in", checkin=answers)
    print(f"Checked in: {path.relative_to(project.root)}")


def split_ids(text):
    return [part.strip() for part in (text or "").split(",") if part.strip()]


def cmd_start_run(args):
    project = Project.find(args.root)
    who = log.who_am_i(project.root, args.who)
    outline = parse_value(args.outline) if args.outline else None
    run = runs.start_run(project, args.process, args.title, split_ids(args.participants), who, need_why(args),
                         slug=args.slug, deadline=args.deadline, parent=args.parent, outline=outline,
                         responsible=args.lead, in_step=args.in_step)
    print(run["id"])


def cmd_move(args):
    project = Project.find(args.root)
    who = log.who_am_i(project.root, args.who)
    why = need_why(args)
    if bool(args.into) == args.top:
        raise Usage("say where: --into <flow>, or --top")
    run = project.require(args.run, "run")
    before = [run.get("parent"), run.get("in_step")]
    tree.move(project, run, args.into, step=args.step)
    project.save()
    project.log(who, "moved", [i for i in (args.run, args.into, before[0]) if i], why,
                change={"parent": [before[0], run.get("parent")], "in_step": [before[1], run.get("in_step")]})
    print(f"{args.run} is now " + (f"inside {args.into}" + (f", step {args.step}" if args.step else "")
                                   if args.into else "at the top") + ".")


def cmd_connect(args):
    project = Project.find(args.root)
    who = log.who_am_i(project.root, args.who)
    why = need_why(args)
    run = project.require(args.run, "run")
    before = list(run.get("links") or [])
    if args.remove:
        tree.disconnect(run, args.kind, args.to)
    else:
        tree.connect(project, run, args.kind, args.to, what=args.what, step=args.step)
    project.save()
    project.log(who, ("disconnected" if args.remove else "connected"), [args.run, args.to], why,
                change={"links": [before, run.get("links") or []]})
    print(f"{args.run} {'no longer ' if args.remove else ''}{args.kind} {args.to}")


def cmd_tree(args):
    project = Project.find(args.root)
    print("\n".join(tree.lines(project, args.run)) or "No flows yet.")


def cmd_stand(args):
    project = Project.find(args.root)
    if not args.run:
        late = standing.changed_since(project)
        print("\n".join(f"{page} has changed since the board was told: holon.py stand {run['id']} ..." for run, page in late)
              or "Every page is as the board knows it.")
        return
    who = log.who_am_i(project.root, args.who)
    why = need_why(args)
    run = project.require(args.run, "run")
    said = {k: getattr(args, k) for k in ("talked", "written", "reviewed", "hours", "week", "more", "taken", "replaced_by")
            + standing.SENTENCES if getattr(args, k) is not None}
    change = standing.say(project, run, said)
    if not change:
        print("Nothing to change.")
        return
    project.save()
    project.log(who, "said where it stands", [args.run], why, change=change)
    print(f"{args.run}: " + ", ".join(k for k in change if k != "seen") if set(change) != {"seen"} else
          f"{args.run}: its page is as the board knows it now")


def cmd_border(args):
    project = Project.find(args.root)
    who = log.who_am_i(project.root, args.who)
    why = need_why(args)
    record, change = borders.say(project, args.what, args.run, args.other, args.state, note=args.note, slug=args.slug)
    if change == {}:
        print("Nothing to change.")
        return
    project.save()
    project.log(who, "found a border" if change is None else "changed a border", [record["id"]] + record["between"], why,
                **({"change": change} if change else {}))
    print(f"{record['id']}: {record['state']}")


def cmd_ask(args):
    project = Project.find(args.root)
    who = log.who_am_i(project.root, args.who)
    why = need_why(args)
    record = questions.ask(project, args.run, args.question, of=args.of or who, step=args.step, body=args.body,
                           options=args.option, holds=args.holds, slug=args.slug)
    project.save()
    project.log(who, "asked", [record["id"], args.run], why)
    print(record["id"])


def cmd_answer(args):
    project = Project.find(args.root)
    who = log.who_am_i(project.root, args.who)
    why = need_why(args)
    text = sys.stdin.read().strip() if args.answer == "-" else args.answer
    record, change = questions.answer(project, args.question, text, by=args.by, drop=args.drop)
    project.save()
    project.log(who, record["state"], [record["id"]] + [l["run"] for l in record["runs"]], why, change=change)
    print(f"{record['id']}: {record['state']}")


def cmd_add_journeys(args):
    root = find_root(args.root or ".")
    who = log.who_am_i(root, args.who)
    why = need_why(args)
    name, added = packs.add(root, args.folder)
    copy = (root / ".imagineering" / "plugin-catalogue.js").is_file()
    catalogue.write_project_catalogue(root, None if copy else sync.running_plugin())
    project = Project(root)
    project.log(who, "added journeys from " + name, [project.holon.get("id") or project.short], why)
    print(f"From {name}: " + ", ".join(added))


def cmd_step(args):
    project = Project.find(args.root)
    who = log.who_am_i(project.root, args.who)
    if args.again:
        if args.band or args.state or args.ask:
            raise Usage("--again goes back to the step; give it alone")
        run = runs.go_back(project, args.run, args.step, who, need_why(args))
        print(f"{args.run}: back at {tree.step_name(run)!r}; this step and the later ones are to be done again")
        return
    run = runs.open_step(project, args.run, args.step, who, need_why(args), state=args.state, band=args.band,
                         ask=split_ids(args.ask), asked=args.asked, due=args.due)
    print(f"{args.run}: {run['state']}")


def cmd_give(args):
    project = Project.find(args.root)
    who = log.who_am_i(project.root, args.who)
    before = project.require(args.run, "run")
    was = next((s["band"] for s in before["steps"] if s["id"] == args.step), None)
    run = runs.give(project, args.run, args.step, args.person or who, who, need_why(args),
                    artifact=args.artifact, note=args.note)
    step = next(s for s in run["steps"] if s["id"] == args.step)
    if was == "finished" or step["band"] != "finished":
        print(f"{args.run}: {run['state']}")
        return
    # The run's state is now the next step's, so name both steps: a give that finishes one is never silent.
    finished = f'{args.run}: step "{step["name"]}" finished; '
    current = next((s for s in run["steps"] if s["id"] == run.get("step")), None)
    if run.get("band") == "finished":
        print(finished + f"the flow stays finished ({run['state']})")
    elif current is not None and current["band"] != "finished":
        print(finished + f'the flow moved to "{current["name"]}" ({current["state"]})')
    else:
        print(finished + f"no step is left ({run['state']})")


def show(args, data, lines):
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print("\n".join(lines) if lines else "Nothing.")


def cmd_show(args):
    record = Project.find(args.root).require(args.id)
    print(json.dumps(record, ensure_ascii=False, indent=2))


def cmd_waiting(args):
    project = Project.find(args.root)
    items = [dict(i, kind="step") for i in queries.waiting(project, person=args.person)]
    lines = [f"- {i['run_title']}: {i['step_name']} ({i['person']} owes {i['asked']}"
             + (f", due {i['due']}" if i["due"] else "") + (", OVERDUE" if i["overdue"] else "") + f")  [{i['run']}]"
             for i in items]
    todos = queries.todos(project, person=args.person)
    lines += [f"- To-do: {t['title']} ({t['person'] or 'no owner'}"
              + (f", due {t['due']}" if t["due"] else "") + (", OVERDUE" if t["overdue"] else "") + f")  [{t['id']}]"
              for t in todos]
    asked = questions.open_ones(project, person=args.person)
    lines += [f"- Question{' (holds ' + q['run_title'] + ' back)' if q['holds'] and q['run_title'] else ''}: "
              f"{q['title']} ({q['person'] or 'no one asked'})  [{q['id']}]" for q in asked]
    todos += asked
    if not getattr(args, "sub_projects", False):
        show(args, items + todos, lines)
        return
    me = project.get(args.person) if args.person else None
    if args.person and not me:
        raise Refused(f"{args.person!r} isn't one of this project's people; holon.py find --type person lists them")
    subs = []
    for sub in subprojects.projects_here(project.root):
        try:
            child = Project(sub["folder"])
        except Exception as error:  # noqa: BLE001 - one unreadable sub-project mustn't hide the others
            subs.append({"name": sub["name"], "path": sub["path"], "problem": str(error)})
            lines.append(f"\nIn {sub['name']} ({sub['path']}): can't be read ({error})")
            continue
        them = subprojects.same_person(child.people, me) if me else None
        entry = {"name": sub["name"], "path": sub["path"], "person": them["id"] if them else None}
        lines.append(f"\nIn {sub['name']} (--root \"{sub['path']}\"):")
        if me and not them:
            entry["member"] = False
            lines.append(f"  {me['name']} isn't among its people.")
            subs.append(entry)
            continue
        person = them["id"] if them else None
        owed = [dict(i, kind="step") for i in queries.waiting(child, person=person)]
        open_todos = queries.todos(child, person=person)
        entry["items"] = owed + open_todos
        lines += [f"  - {i['run_title']}: {i['step_name']} ({i['person']} owes {i['asked']}"
                  + (f", due {i['due']}" if i["due"] else "") + (", OVERDUE" if i["overdue"] else "") + f")  [{i['run']}]"
                  for i in owed]
        lines += [f"  - To-do: {t['title']} ({t['person'] or 'no owner'}"
                  + (f", due {t['due']}" if t["due"] else "") + (", OVERDUE" if t["overdue"] else "") + f")  [{t['id']}]"
                  for t in open_todos]
        if not owed and not open_todos:
            lines.append("  Nothing.")
        subs.append(entry)
    if not items and not todos:
        lines.insert(0, "Nothing in this project itself.")
    show(args, {"project": items + todos, "sub_projects": subs}, lines)


def cmd_status(args):
    project = Project.find(args.root)
    data = queries.status(project, args.run)
    run = data["run"]
    lines = [f"{run['title']} [{run['id']}]: {run['state']} ({run['band']})"]
    for step in data["steps"]:
        mark = ">" if step["current"] else " "
        line = f"{mark} {step['name']}: {step['state']} ({step['band']})"
        if step["given_by"]:
            line += "; given by " + ", ".join(step["given_by"])
        if step["owed_by"]:
            line += "; owed by " + ", ".join(step["owed_by"])
        lines.append(line)
    lines += [f"  artifact: {a['title']} ({a['type']}, {a['state']}) [{a['id']}]" for a in data["artifacts"]]
    lines += [f"  child run: {c['title']} ({c['state']}) [{c['id']}]" for c in data["children"]]
    show(args, data, lines)


def cmd_find(args):
    project = Project.find(args.root)
    items = queries.find(project, type=args.type, state=args.state, band=args.band, person=args.person,
                         since=args.since, text=args.text)
    show(args, items, [f"- {i['title']} ({i['kind']}, {i['state']}) [{i['id']}]" for i in items])


def cmd_changes(args):
    project = Project.find(args.root)
    items = queries.changes(project, args.since)
    show(args, items, [f"- {a['when'][:16]} {a['who']}: {a['did']} {', '.join(a['on'])} ({a['why']})" for a in items])


def cmd_suggest(args):
    project = Project.find(args.root)
    items = queries.suggest(project)
    show(args, items, [f"- {i['text']}" for i in items])


def cmd_check(args):
    root = find_root(args.root)
    if args.fix:
        changed = check.fix_layout(root)
        if changed:
            who = log.who_am_i(root, args.who)
            log.append_action(root, who, "tidied the layout of " + ", ".join(changed), [], args.why or "check --fix")
            print("Tidied: " + ", ".join(changed))
    problems = check.check(root)
    for problem in problems:
        where = problem.file + (f":{problem.line}" if problem.line else "")
        print(f"{where}: " + (f"{problem.id}: " if problem.id else "") + problem.message)
    if problems:
        raise SystemExit(1)
    print("All good.")


def cmd_registry(args):
    if args.plugin:
        entries = catalogue.write_plugin_registry(args.plugin)
        where = "the plugin"
    else:
        root = find_root(args.root)
        copy = (root / ".imagineering" / "plugin-catalogue.js").is_file()  # an older project's own copy
        entries = catalogue.write_project_catalogue(root, None if copy else sync.running_plugin())
        where = "this project"
    counts = {k: sum(1 for e in entries if e["kind"] == k) for k in ("process", "type")}
    print(f"Registry for {where}: {counts['process']} processes, {counts['type']} types.")


def cmd_merge_driver(args):
    code, message = merge.run_driver(args.base, args.ours, args.theirs, args.path)
    if message:
        print(message, file=sys.stderr)
    if code:
        raise SystemExit(code)


def plugin_path(args, root):
    import settings

    path = args.plugin or settings.get("Plugin path", root) or release.installed(root)
    if not path:
        raise Usage("say where the plugin is with --plugin PATH (it is then remembered as your Plugin path)")
    if not (Path(path) / "tools" / "holon.py").exists():
        raise Refused(f"{path} doesn't look like the Imagineering plugin (no tools/holon.py there)")
    if args.plugin:
        settings.set_value("Plugin path", str(Path(path).resolve()), root)
    return path


def cmd_sync(args):
    root = find_root(args.root)
    if sync.has_copy(root):
        raise Refused("This project still carries a copy of the plugin's tools. Run upgrade instead (with the "
                      "person's say-so): it removes the copy and sets the project up to run from the plugin.")
    try:
        changed = sync.sync(root, plugin_path(args, root), force=args.force)
    except release.Backwards as error:
        raise Refused(str(error)) from error
    print("Up to date; nothing changed." if not changed else "Updated from the plugin:\n" +
          "\n".join("  " + c for c in changed))


def cmd_version(args):
    root = find_root(args.root)
    plugin = Path(args.plugin) if args.plugin else release.installed(root)
    copied = root / ".imagineering" / migrations.MANIFEST
    source = plugin if plugin and (plugin / migrations.MANIFEST).exists() else copied.parent if copied.exists() else None
    current = migrations.status(root, migrations.manifest(source) if source else None)
    tools = release.project_release(root)
    print(f"This project: Imagineering {release.label(tools)}, data schema {current['schema_version']}")
    print("Applied migrations: " + (", ".join(current["migrations"]) or "none"))
    if not plugin:
        print("Installed plugin: not found (say where with --plugin PATH)")
        return
    theirs = release.identify(plugin)
    print(f"Installed plugin: Imagineering {release.label(theirs)} at {plugin}")
    print({"same": "Up to date.", "newer": "An update is available: run upgrade to apply it.",
           "older": "The installed plugin is older than this project: update the plugin first. "
                    + release.update_steps(root),
           "diverged": "The project and the plugin are on different lines of history.",
           "unknown": "Can't tell which is newer."}[release.relation(release.filled(tools, theirs), theirs)])
    for line in release.stale_installs(root, plugin):
        print(line)


def cmd_upgrade(args):
    root = find_root(args.root)
    who = log.who_am_i(root, args.who)
    why = need_why(args)
    plugin = plugin_path(args, root)
    try:
        result = migrations.upgrade(root, plugin, who, why, force=args.force)
    except migrations.MigrationError as error:
        raise Refused(str(error)) from error
    changed = sync.sync(root, plugin, force=args.force)
    _, fixed = sync.doctor(root, fix=True, tidy=True)  # an upgrade is committed anyway: tidy the shared files too
    if result["ran"]:
        print("Applied migrations: " + ", ".join(result["ran"]))
    removed = [path for path, what in result["moved"] if what == "removed"]
    if removed:
        print(f"Removed {len(removed)} copied plugin files; the project now runs from the installed plugin.")
    print(f"Imagineering {release.label(release.project_release(root))}, schema {result['after']['schema_version']}.")
    if changed:
        print(f"Set up {len(changed)} files.")
    for line in fixed:
        print("Fixed: " + line)


def cmd_migrate_layout(args):
    root = find_root(args.root)
    who = log.who_am_i(root, args.who)
    why = need_why(args)
    try:
        moved = layout.migrate(root)
    except (FileExistsError, FileNotFoundError) as error:
        raise Refused(str(error)) from error
    if not moved:
        print("Already using the compact layout; nothing changed.")
        return
    log.append_action(root, who, "migrated the project to the compact layout", [], why)
    print("Moved into the compact layout:\n" + "\n".join(f"  {old} -> {new}" for old, new in moved))


def cmd_build_pages(args):
    root = find_root(args.root)
    plugin = sync.running_plugin()
    if not plugin:
        raise Refused("run this from the installed plugin (python3 .imagineering/holon build-pages)")
    built = sync.build_pages(root, plugin)
    if sync.pages_committed(root):
        print("The standard pages are committed with the project (an upgrade rewrites them); refreshed the "
              "documents' text and the dashboard in one file.")
    else:
        print(f"Built {len(built)} standard pages from Imagineering {release.label(release.identify(plugin))}.")
    line = bundle.size_line(bundle.last_left_out)
    if line:
        print(line)


def _template(root, name):
    """A template's file: the project's own (under .imagineering/project/processes) first, then the plugin's."""
    plugin = sync.running_plugin()
    if name in ("page", "page-template.html"):
        return plugin / "project" / "page-template.html" if plugin else None
    process, _, rest = name.partition("/")
    if not process or not rest or ".." in Path(name).parts:
        raise Usage("name a template as <process>/<file>, for example workshop/workshop.html, or page")
    places = [root / layout.project_definitions(root) / "processes" / process / "templates" / rest]
    if plugin:
        places.append(plugin / "processes" / process / "templates" / rest)
    return next((p for p in places if p.is_file()), None)


def cmd_template(args):
    root = find_root(args.root)
    source = _template(root, args.name)
    if not source:
        raise Refused(f"there is no template {args.name!r}")
    if not args.to:
        sys.stdout.write(source.read_text(encoding="utf-8"))
        return
    target = Path(args.to) if Path(args.to).is_absolute() else Path.cwd() / args.to
    if target.is_dir():
        target = target / source.name
    if target.exists():
        raise Refused(f"{args.to} already exists; nothing was copied")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(source.read_bytes())
    if layout.exists(root):
        from holonlib import docfolder

        docfolder.relink_file(root, target)  # the page's links to the viewer, for where it landed
    print(f"Copied the {args.name} template to {target}")


def cmd_pre_commit(args):
    """(called by the project's Git hook) the sensitive-information check, then the project's own check."""
    import guard

    code = guard.main(["scan-staged"])
    if code:
        raise SystemExit(code)
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
    local = Path(top or ".") / sync.LOCAL_HOOK
    if local.exists():
        if not os.access(local, os.X_OK):
            print(f"Commit refused: {sync.LOCAL_HOOK} is not executable (chmod +x it).", file=sys.stderr)
            raise SystemExit(1)
        raise SystemExit(subprocess.call([str(local), *args.rest]))


def cmd_doctor(args):
    root = find_root(args.root)
    problems, fixed = sync.doctor(root, fix=args.fix or args.tidy, tidy=args.tidy)
    for line in fixed:
        print("Fixed: " + line)
    for line in problems:
        print(line)
    if not problems and not fixed and not args.quiet:
        print("All set.")


def cmd_doc_page(args):
    if args.example_settings:
        print(json.dumps(docpage.example_settings(), ensure_ascii=False, indent=2))
        return
    if not args.files:
        raise Usage("doc-page: name the Markdown document(s) to make pages from, or with --pdf the page(s) to print")
    if args.pdf:
        from holonlib import pdf

        for name in args.files:
            if Path(name).suffix.lower() not in (".html", ".htm"):
                raise Usage(f"doc-page --pdf: {name} isn't an HTML page")
            try:
                out, pages, browser = pdf.print_pdf(name)
            except (FileNotFoundError, pdf.NoBrowser, RuntimeError, subprocess.TimeoutExpired) as problem:
                raise Refused(str(problem))
            wanted = f" (it should be {args.pages})" if args.pages and pages != args.pages else ""
            print(f"Printed {out}: {pages} page{'s' if pages != 1 else ''}{wanted}, with {Path(browser).name}.")
        return
    for name in args.files:
        source = Path(name)
        if not source.is_file() or source.suffix.lower() != ".md":
            raise Usage(f"doc-page: {name} isn't a Markdown (.md) file")
        try:
            print(docpage.build(source, fetch=args.fetch, force=args.force))
        except (FileNotFoundError, docpage.PageEdited) as problem:
            raise Refused(str(problem))


# ---- activities and time reports (timelog.py) ---------------------------------------------------


def _written(args):
    """The written block from --by, --via, --by-what, --asked-by and --writer-version: all required here."""
    return timelog.written(args.by, args.via, args.by_what, args.asked_by, args.writer_version)


def _people_ids(project):
    return {p.get("id") for p in project.people}


def _range(first, last):
    start = first or model.today()
    end = last or start
    timelog.days(start, end)  # says so when the range is wrong
    return start, end


def _json_arg(text, what):
    if text is None:
        return None
    value = sys.stdin.read().strip() if text == "-" else text
    try:
        return json.loads(value)
    except json.JSONDecodeError as error:
        raise Usage(f"{what} should be JSON ({error.msg})")


def _activity_line(a):
    start, end = str(a.get("start") or ""), a.get("end")
    when = start[11:16] + ("–" + str(end)[11:16] if end else "") if "T" in start else "(no time)"
    w = a.get("written") or {}
    attendees = a.get("attendees") if isinstance(a.get("attendees"), list) else []
    answers = "; answers: " + ", ".join(f"{x.get('id')} {x.get('response')}" for x in attendees
                                        if isinstance(x, dict)) if attendees else ""
    line = (f"- {timelog.activity_day(a)} {when} {a.get('kind')}: {a.get('what')} ({', '.join(a.get('who') or [])}"
            f"{answers}; {a.get('evidence')}, written by {w.get('by')} with {w.get('by_what')})  [{a.get('id')}]")
    return line + (f"  RETRACTED: {a['retracted'].get('reason')}" if a.get("retracted") else "")


def cmd_activity(args):
    project = Project.find(args.root)
    people = _people_ids(project)
    if args.action == "list":
        start, end = _range(args.day_from, args.day_to)
        items = timelog.list_activities(project.root, person=args.person, start=start, end=end,
                                        retracted=args.retracted)
        show(args, items, [_activity_line(a) for a in items])
        return
    block = _written(args)
    if args.action == "retract":
        if not args.id:
            raise Usage("say which activity: --id")
        record = timelog.retract_activity(project.root, people, args.id, args.reason, block)
        print(f"Retracted {record['id']}.")
        return
    attendees = None
    if args.attendee:
        attendees = []
        for value in args.attendee:
            person, sep, response = value.partition("=")
            if not sep:
                raise Usage(f"--attendee {value!r} should be <person>=accepted|tentative|declined|unanswered")
            attendees.append({"id": person.strip(), "response": response.strip()})
    record = {"id": args.id, "who": split_ids(args.person), "attendees": attendees, "start": args.start, "end": args.end, "kind": args.kind,
              "what": args.what, "source": args.source, "ref": args.ref, "evidence": args.evidence, "written": block}
    record = {k: v for k, v in record.items() if v is not None or k in ("id", "start", "kind", "what", "source")}
    outcome, record = timelog.add_activity(project.root, people, record)
    print({"added": "Added", "updated": "Updated", "unchanged": "Already recorded, unchanged:"}[outcome]
          + f" {record['id']}")


def _report_line(r):
    c = r.get("confirmed") or {}
    w = r.get("written") or {}
    figure = timelog.describe(r) + (f" (withdrawn: {r['withdrawn'].get('reason')})" if r.get("withdrawn") else "")
    late = f", {r['reported_late']} days late" if r.get("reported_late") else ""
    replaces = f", replaces {', '.join(timelog.replaced_ids(r))}" if r.get("replaces") else ""
    return (f"- {r.get('day')} {r.get('who')}: {figure}; confirmed {c.get('how')} at {c.get('at')}{late}; written by "
            f"{w.get('by')} with {w.get('by_what')}{replaces}  [{r.get('id')}]")


def _state_line(s):
    if s["status"] == "reported":
        late = f", {s['report']['reported_late']} days late" if s["report"].get("reported_late") else ""
        text = f"{s['hours']:g} h{late}  [{s['report']['id']}]"
    elif s["status"] == "disputed":
        text = "disputed, counts nothing until chosen: " + " or ".join(
            f"{timelog.describe(r)} [{r['id']}]" for r in s["current"])
    else:
        text = "gap" + (" (withdrawn)" if s["report"] else "")
    return f"- {s['day']} {s['person']}: {text}" + "".join(f"\n    note: {f}" for f in s["flags"])


def cmd_time(args):
    project = Project.find(args.root)
    people = _people_ids(project)
    if args.action == "record":
        if not args.person or not args.day:
            raise Usage("a time report needs --person and --day")
        if args.withdraw is None and args.hours is None:
            raise Usage("give --hours (0 for a real 'nothing today'), or --withdraw REASON to take the day back")
        if args.withdraw is not None and args.hours is not None:
            raise Usage("a withdrawal has no --hours")
        hours = None
        if args.hours is not None:
            try:
                hours = float(args.hours)
            except ValueError:
                raise Usage(f"--hours {args.hours!r} should be a number")
            hours = int(hours) if hours == int(hours) else hours
        block = _written(args)
        lines = _json_arg(args.lines, "--lines")
        record = timelog.build_report(
            args.person, args.day, args.tz, hours, lines, split_ids(args.replaces),
            _json_arg(args.suggested, "--suggested"), args.confirmed_how, args.confirmed_at, args.confirmed_by,
            block, withdraw_reason=args.withdraw, report_id=args.id)
        outcome, record, replaced = timelog.record_report(project.root, people, record)
        if outcome == "unchanged":
            print(f"Already recorded, unchanged: {record['id']}")
            return
        what = "Withdrew" if record.get("withdrawn") else f"Recorded {timelog.describe(record)} for"
        said = f"{what} {record['who']} on {record['day']}"
        if replaced:
            said += ", replacing " + ", ".join(f"{timelog.describe(r)} [{r['id']}]" for r in replaced)
        print(f"{said}: {record['id']}")
        return
    reports = timelog.read_reports(project.root)
    start, end = _range(args.start, args.end)
    who = [args.person] if args.person else sorted(people)
    if args.person and args.person not in people:
        raise Refused(f"No one with the id {args.person} in this project.")
    if args.action == "list":
        items = sorted((r for r in reports if r.get("who") in who and start <= str(r.get("day")) <= end),
                       key=lambda r: (r.get("day"), r.get("who"), r.get("confirmed", {}).get("at") or ""))
        show(args, items, [_report_line(r) for r in items])
    elif args.action == "current":
        states = timelog.current(reports, who, start, end)
        data = [dict(s, report=s["report"] and s["report"]["id"], current=[r["id"] for r in s["current"]])
                for s in states]
        show(args, data, [_state_line(s) for s in states])
    elif args.action == "totals":
        items = timelog.totals(reports, who, start, end)
        lines = []
        for t in items:
            line = f"- {t['person']}: {t['hours']:g} h over {t['days_reported']} reported days"
            if t["late_hours"]:
                line += f" ({t['late_hours']:g} h of it reported late)"
            line += f"; {t['gaps']} gaps"
            if t["days_disputed"]:
                line += "; disputed, in neither figure: " + ", ".join(
                    f"{d['day']} ({' or '.join(d['figures'])})" for d in t["days_disputed"])
            lines.append(line)
        show(args, items, [f"{start} to {end}:"] + lines)
    elif args.action == "export":
        text = timelog.to_csv(timelog.csv_rows(reports, who, start, end))
        if args.out:
            Path(args.out).write_text(text, encoding="utf-8")
            print(f"Wrote {args.out}: one row per person and day, {start} to {end}, from holon time current.")
        else:
            sys.stdout.write(text)


def register_timelog(sub, common):
    writer = argparse.ArgumentParser(add_help=False)
    writer.add_argument("--by", help="who wrote the record: emet, victor-vorski/claude-code, or victor-vorski by hand")
    writer.add_argument("--by-what", dest="by_what",
                        help="the exact thing that wrote it: job:calendar-capture, skill:imagineering/check-in, holon time record")
    writer.add_argument("--asked-by", dest="asked_by", help=f"the person who asked for it, or {timelog.NONE} for a scheduled job")
    writer.add_argument("--writer-version", dest="writer_version",
                        help=f"the version of what wrote it (EMET v0.24.1, plugin 1.0.17), or {timelog.NONE}")

    p = sub.add_parser("activity", parents=[common, writer],
                       help="add, list or retract activities: dated evidence of what people did (never hours)")
    p.add_argument("action", choices=("add", "list", "retract"))
    p.add_argument("--id", help="from the source, so capturing it twice gives the same record: cal:<event>:<start>")
    p.add_argument("--person", help="add: the people it is about, comma separated; list: one person")
    p.add_argument("--attendee", action="append",
                   help="add: how one of the people answered the invitation, "
                        "<person>=accepted|tentative|declined|unanswered (repeat for each)")
    p.add_argument("--start", help="add: when it began (2026-12-08T17:30:00+02:00, or a day)")
    p.add_argument("--end", help="add: when it ended, if the source knows")
    p.add_argument("--from", dest="day_from", help="list: first day (default: today)")
    p.add_argument("--to", dest="day_to", help="list: last day (default: --from)")
    p.add_argument("--kind", choices=timelog.ACTIVITY_KINDS)
    p.add_argument("--what", help="one plain sentence; never a quote from a private message")
    p.add_argument("--source", help="calendar, git, chat, check-in, ...")
    p.add_argument("--ref", help="a pointer back to the source")
    p.add_argument("--evidence", choices=timelog.ACTIVITY_EVIDENCE)
    p.add_argument("--reason", help="retract: why the activity is wrong")
    p.add_argument("--retracted", action="store_true", help="list: show retracted activities too")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_activity)

    p = sub.add_parser("time", parents=[common, writer],
                       help="record a person's confirmed time report; list, count (current, totals) or export them")
    p.add_argument("action", choices=("record", "list", "current", "totals", "export"))
    p.add_argument("--person", help="whose time")
    p.add_argument("--day", help="record: the person's own day, 2026-12-08")
    p.add_argument("--tz", help="record: the timezone the day was counted in (Asia/Jerusalem, UTC)")
    p.add_argument("--hours", help="record: the whole day's hours, a multiple of 0.25; 0 is a real 'nothing today'")
    p.add_argument("--lines", help="record: JSON list of {hours, what, activities, goal} (- reads standard input)")
    p.add_argument("--replaces", help="record: the report(s) that count for the day now, comma separated")
    p.add_argument("--withdraw", metavar="REASON", help="record: take the day back to a gap (with --replaces)")
    p.add_argument("--suggested", help="record: JSON copy of the suggestion the person was shown {id, hours, lines}")
    p.add_argument("--confirmed-how", dest="confirmed_how", choices=timelog.CONFIRMED_HOW)
    p.add_argument("--confirmed-at", dest="confirmed_at", help="record: when the person said yes, with its offset")
    p.add_argument("--confirmed-by", dest="confirmed_by", help="record: who said yes; must be --person")
    p.add_argument("--id", help="record: a fixed id (time:<person>:<day>:<key>), so writing it again adds nothing")
    p.add_argument("--from", dest="start", help="first day (default: today)")
    p.add_argument("--to", dest="end", help="last day (default: --from)")
    p.add_argument("--out", help="export: the CSV file to write (default: print it)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_time)


# ---- parser ---------------------------------------------------------------------------------


COMMON_OPTIONS = (
    ("root", {"help": "the project folder (default: here or above)"}),
    ("who", {"help": "person id making the change (default: your Me setting)"}),
    ("why", {"help": "why this change is made; required for every change"}),
    ("via", {"choices": model.VIA, "help": "how the change is made (default: guessed)"}),
)
COMMON_DEFAULTS = {"root": "."}


def merge_common(args):
    """Put each common option given before the command together with the same option given after it."""
    for name, _ in COMMON_OPTIONS:
        before = getattr(args, "top_" + name, None)
        after = getattr(args, name, None)
        if before is not None and after is not None and before != after:
            raise Usage(f"--{name} was given twice with different values ({before!r} before the command, "
                        f"{after!r} after it); give it once")
        value = after if after is not None else before
        setattr(args, name, value if value is not None else COMMON_DEFAULTS.get(name))
        if hasattr(args, "top_" + name):
            delattr(args, "top_" + name)


def build_parser():
    # The common options are taken before the command as well as after it (holon.py --root X waiting).
    # After the command they set nothing unless given (SUPPRESS), so argparse cannot overwrite a value
    # given before it with a default; merge_common puts the two together after parsing.
    common = argparse.ArgumentParser(add_help=False)
    parser = argparse.ArgumentParser(prog="holon.py", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    for name, extra in COMMON_OPTIONS:
        common.add_argument(f"--{name}", default=argparse.SUPPRESS, **extra)
        parser.add_argument(f"--{name}", dest=f"top_{name}", default=None, **extra)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", parents=[common], help="start a project in this folder")
    p.add_argument("--name", required=True)
    p.add_argument("--short", required=True, help="short name used in every id, e.g. riverside")
    p.add_argument("--kind", required=True, choices=model.KINDS_OF_REPO)
    p.add_argument("--description")
    p.add_argument("--parent", help="short name of the parent repo, if any")
    p.add_argument("--plugin", help="the plugin folder: bring in its tools, pages and skills, then set up Git")
    p.add_argument("--dry-run", action="store_true",
                   help="say every file init would add or change, and the Git settings, without writing anything")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("add", parents=[common], help="add a person or an artifact")
    p.add_argument("what", choices=("person", "artifact"))
    p.add_argument("--name")
    p.add_argument("--organisation")
    p.add_argument("--role")
    p.add_argument("--github", help="a person's GitHub username")
    p.add_argument("--type")
    p.add_argument("--title")
    p.add_argument("--slug")
    p.add_argument("--state")
    p.add_argument("--band")
    p.add_argument("--set", action="append", metavar="FIELD=VALUE")
    p.add_argument("--run")
    p.add_argument("--step")
    p.add_argument("--role-in-run", dest="run_role", default="made", choices=model.LINK_ROLES)
    p.set_defaults(func=cmd_add)

    p = sub.add_parser("set", parents=[common], help="change fields of a record")
    p.add_argument("id")
    p.add_argument("pairs", nargs="+", metavar="FIELD=VALUE")
    p.set_defaults(func=cmd_set)

    p = sub.add_parser("remove", parents=[common],
                       help="take a record out (refused while anything refers to it); the log keeps it")
    p.add_argument("id")
    p.set_defaults(func=cmd_remove)

    p = sub.add_parser("link", parents=[common], help="say how a process worked on a record")
    p.add_argument("id")
    p.add_argument("--run", required=True)
    p.add_argument("--step", required=True)
    p.add_argument("--role", required=True, choices=model.LINK_ROLES)
    p.set_defaults(func=cmd_link)

    p = sub.add_parser("whoami", parents=[common], help="show or set who you are (an id, or a name: \"Pavel\")")
    p.add_argument("person", nargs="?")
    p.set_defaults(func=cmd_whoami)

    p = sub.add_parser("prompt", parents=[common],
                       help="print a shared prompt (the plugin's, or the project's own override); no name lists them")
    p.add_argument("name", nargs="?")
    p.add_argument("--person", help="the name to fill in for {name}")
    p.add_argument("--where", action="store_true", help="print which file is used, not the prompt")
    p.add_argument("--plugin", action="store_true", help="the plugin's version, not the project's override")
    p.add_argument("--update", action="store_true", help="drop the project's override, so the plugin's version is used")
    p.add_argument("--force", action="store_true", help="with --update: even over changes made in the project")
    p.set_defaults(func=cmd_prompt)

    p = sub.add_parser("checkin", parents=[common], help="record what you did, what's next, what you need")
    p.add_argument("--did", required=True)
    p.add_argument("--next", required=True)
    p.add_argument("--need", required=True)
    p.set_defaults(func=cmd_checkin)

    p = sub.add_parser("start-run", parents=[common], help="start a run of a process (on a person's say-so)")
    p.add_argument("process")
    p.add_argument("--title", required=True)
    p.add_argument("--participants", required=True, help="person ids, comma separated (the flow's members)")
    p.add_argument("--lead", help="the person who leads the flow (METIS's responsible); defaults to whoever starts it")
    p.add_argument("--slug")
    p.add_argument("--deadline", help="YYYY-MM-DD")
    p.add_argument("--parent", help="the flow this one is inside")
    p.add_argument("--in-step", help="the step of the parent it is part of")
    p.add_argument("--outline", help="JSON list of {id, heading, points, step}")
    p.set_defaults(func=cmd_start_run)

    p = sub.add_parser("step", parents=[common], help="open or update a step of a run")
    p.add_argument("run")
    p.add_argument("step")
    p.add_argument("--state")
    p.add_argument("--band", choices=model.BANDS)
    p.add_argument("--ask", help="person ids to ask, comma separated; someone who already gave is asked again")
    p.add_argument("--asked", help="what they are asked for")
    p.add_argument("--due", help="YYYY-MM-DD")
    p.add_argument("--again", action="store_true",
                   help="go back to this step: it and every later one is done again (a new round)")
    p.set_defaults(func=cmd_step)

    p = sub.add_parser("move", parents=[common], help="put a flow inside another one, or at the top")
    p.add_argument("run")
    p.add_argument("--into", help="the flow it goes inside")
    p.add_argument("--step", help="the step of that flow it is part of")
    p.add_argument("--top", action="store_true", help="inside no other flow")
    p.set_defaults(func=cmd_move)

    p = sub.add_parser("connect", parents=[common], help="draw a line between two flows (waits-for holds work back)")
    p.add_argument("run")
    p.add_argument("kind", choices=tree.KINDS)
    p.add_argument("to")
    p.add_argument("--what", help="what passes between them, in a few words")
    p.add_argument("--step", help="with waits-for: only until the other flow has finished this step")
    p.add_argument("--remove", action="store_true")
    p.set_defaults(func=cmd_connect)

    p = sub.add_parser("tree", parents=[common], help="the flows inside each other")
    p.add_argument("run", nargs="?")
    p.set_defaults(func=cmd_tree)

    p = sub.add_parser("stand", parents=[common],
                       help="say where a flow stands (talked, page, review, what blocks it, hours); alone: which pages changed since")
    p.add_argument("run", nargs="?", help="the flow; with none, list the pages that changed since the board was told")
    p.add_argument("--talked", choices=standing.TALKED, help="the talk with the person it is for")
    p.add_argument("--written", metavar="FILE", help="its page")
    p.add_argument("--reviewed", metavar="FILE", help="the review of its page")
    p.add_argument("--blocked", help='what holds it up, in one sentence ("" when nothing does)')
    p.add_argument("--running", help="what already runs, in one sentence")
    p.add_argument("--can-start", help="what can start now, in one sentence")
    p.add_argument("--hours", help="the person's hours a week it asks for, or unknown")
    p.add_argument("--hours-note", help="where that figure comes from")
    p.add_argument("--more", action="append", metavar='"8:when"', help="a kind of week that asks for more hours; repeat for more")
    p.add_argument("--session", help="the id of the session where it is worked on")
    p.add_argument("--replaced", help="what took its place, in words; the flow stays, marked so")
    p.add_argument("--replaced-by", action="append", metavar="FLOW", help="the flow that took its place; repeat for more")
    p.add_argument("--week", help="on the flow above them all: the hours there are in a week")
    p.add_argument("--taken", action="append", metavar='"8:what"', help="... and hours already spoken for; repeat for more")
    p.set_defaults(func=cmd_stand)

    p = sub.add_parser("border", parents=[common], help="say who has one thing between two flows: both agree, one side, twice, nobody")
    p.add_argument("what", help="the thing that passes between them, in a few words")
    p.add_argument("run")
    p.add_argument("other")
    p.add_argument("--state", choices=borders.STATES, required=True)
    p.add_argument("--note", help="what each side says, or what would settle it")
    p.add_argument("--slug")
    p.set_defaults(func=cmd_border)

    p = sub.add_parser("ask", parents=[common], help="write down a question a flow needs answered")
    p.add_argument("run")
    p.add_argument("question")
    p.add_argument("--of", help="the person asked (default: you)")
    p.add_argument("--step", help="the step it belongs to (default: where the flow is)")
    p.add_argument("--body", help="why it matters, and what you propose")
    p.add_argument("--option", action="append", help="one possible answer; repeat for more")
    p.add_argument("--holds", action="store_true", help="the flow can't go on without the answer")
    p.add_argument("--slug")
    p.set_defaults(func=cmd_ask)

    p = sub.add_parser("answer", parents=[common], help="write down a question's answer, in the person's own words")
    p.add_argument("question")
    p.add_argument("answer", nargs="?", help="their words; - reads them from standard input")
    p.add_argument("--by", help="who answered (default: the person asked)")
    p.add_argument("--drop", action="store_true", help="no longer needed")
    p.set_defaults(func=cmd_answer)

    p = sub.add_parser("add-journeys", parents=[common],
                       help="add (or refresh) the journeys and kinds of record another plugin brings")
    p.add_argument("folder", help="its folder, holding pack.json, processes/ and types/")
    p.set_defaults(func=cmd_add_journeys)

    p = sub.add_parser("give", parents=[common], help="record a person's part in a step")
    p.add_argument("run")
    p.add_argument("step")
    p.add_argument("--person", help="whose part (default: you)")
    p.add_argument("--artifact", help="the artifact they gave, if any")
    p.add_argument("--note")
    p.set_defaults(func=cmd_give)

    p = sub.add_parser("show", parents=[common], help="print one record in full")
    p.add_argument("id")
    p.add_argument("--json", action="store_true", help="(the record is always printed as JSON)")
    p.set_defaults(func=cmd_show)

    p = sub.add_parser("waiting", parents=[common], help="what is waiting on whom: parts in flows, open to-dos")
    p.add_argument("--person")
    p.add_argument("--sub-projects", action="store_true",
                   help="also what waits in each sub-project on this computer (the same person, matched there)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_waiting)

    p = sub.add_parser("status", parents=[common], help="where a run stands")
    p.add_argument("run")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("find", parents=[common], help="find runs, artifacts and people")
    for option in ("--type", "--state", "--band", "--person", "--text"):
        p.add_argument(option)
    p.add_argument("--since", help=SINCE_HELP)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_find)

    p = sub.add_parser("changes", parents=[common], help="logged changes since a date")
    p.add_argument("--since", required=True, help=SINCE_HELP)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_changes)

    p = sub.add_parser("suggest", parents=[common], help="plain suggestions for what to do next")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_suggest)

    p = sub.add_parser("check", parents=[common], help="check the data's format, ids and references")
    p.add_argument("--fix", action="store_true", help="rewrite files in holon.py's layout (no content change)")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("registry", parents=[common], help="regenerate the catalogue of processes and types")
    p.add_argument("--plugin", help="build the plugin's own registry from this plugin folder")
    p.set_defaults(func=cmd_registry)

    p = sub.add_parser("merge-driver", help="(called by git) merge a data file record by record")
    p.add_argument("base")
    p.add_argument("ours")
    p.add_argument("theirs")
    p.add_argument("path", nargs="?", default="")
    p.set_defaults(func=cmd_merge_driver)

    p = sub.add_parser("sync", parents=[common], help="bring in the plugin's tools, pages and skills")
    p.add_argument("--plugin", help="the plugin folder (default: your Plugin path setting, else Claude Code's install)")
    p.add_argument("--force", action="store_true", help="copy from a plugin older than the project, on purpose")
    p.set_defaults(func=cmd_sync)

    p = sub.add_parser("version", parents=[common], help="show this project's release and the installed plugin's")
    p.add_argument("--plugin", help="the plugin folder (default: your Plugin path setting, else Claude Code's install)")
    p.set_defaults(func=cmd_version)

    p = sub.add_parser("upgrade", parents=[common], help="apply missing migrations and sync the plugin")
    p.add_argument("--plugin", help="the plugin folder (default: your Plugin path setting, else Claude Code's install)")
    p.add_argument("--force", action="store_true", help="copy from a plugin older than the project, on purpose")
    p.set_defaults(func=cmd_upgrade)

    p = sub.add_parser("migrate-layout", parents=[common], help="move a legacy project into the compact layout")
    p.set_defaults(func=cmd_migrate_layout)

    p = sub.add_parser("build-pages", parents=[common], help="build the standard pages from the installed plugin")
    p.set_defaults(func=cmd_build_pages)

    p = sub.add_parser("template", parents=[common], help="print a template, or copy it to a new file")
    p.add_argument("name", help="<process>/<file> (for example workshop/workshop.html), or page")
    p.add_argument("to", nargs="?", help="where to copy it (a new file, or a folder)")
    p.set_defaults(func=cmd_template)

    p = sub.add_parser("doc-page", parents=[common], help="make a styled web page from a Markdown document",
                       description="Make a styled web page from a Markdown document. A line <!-- figure: name --> is "
                                   "filled from <document>.figures/name.html or .svg beside it, and 'place' in "
                                   "<document>.page.json may be a list of place blocks, one per section.")
    p.add_argument("files", nargs="*", help="the Markdown document(s); each page is written beside its document")
    p.add_argument("--fetch", action="store_true", help="download the photos and map tiles its .page.json names")
    p.add_argument("--example-settings", action="store_true", help="print an example <document>.page.json")
    p.add_argument("--force", action="store_true", help="replace a page that was edited after doc-page made it")
    p.add_argument("--pdf", action="store_true",
                   help="print the named HTML page(s) to PDF beside them, with the page's print stylesheet")
    p.add_argument("--pages", type=int, help="with --pdf: how many pages it should have; says so if it differs")
    p.set_defaults(func=cmd_doc_page)

    p = sub.add_parser("pre-commit", help="(called by the Git hook) refuse commits with sensitive information")
    p.add_argument("rest", nargs=argparse.REMAINDER)
    p.set_defaults(func=cmd_pre_commit)

    p = sub.add_parser("doctor", parents=[common], help="check this clone is set up safely")
    p.add_argument("--fix", action="store_true", help="fix this clone's own setup (changes nothing committed)")
    p.add_argument("--tidy", action="store_true",
                   help="also rewrite the shared files made from the records (the document index, placeholders)")
    p.add_argument("--quiet", action="store_true")
    p.set_defaults(func=cmd_doctor)

    for register in EXTRA_COMMANDS:
        register(sub, common)
    return parser


def cmd_sub_projects(args):
    """List a project's sub-projects and which are on this computer, or add or remove one (in the record)."""
    if args.action == "list":
        root = find_root(args.root)
        seen = subprojects.write(root) or subprojects.look(root)
        print(json.dumps(seen, ensure_ascii=False, indent=2) if args.json else subprojects.text(seen))
        return
    project = Project.find(args.root)
    who = log.who_am_i(project.root, args.who)
    why = need_why(args)
    if subprojects.portfolio(project.root) is not None:
        raise Refused(f"This project keeps its sub-projects in {subprojects.PORTFOLIO} (holon-control's list), so "
                      "they aren't added or removed here: record a repository there instead (the clone-repo skill "
                      "does it when it checks one out).")
    children = project.holon.get("children")
    children = children if isinstance(children, list) else []
    path = args.path
    if path and Path(path).is_absolute():  # a folder named in full: from this project's folder, up first if need be
        path = os.path.relpath(Path(path).resolve(), project.root.resolve())
    path = subprojects.clean_path(path)
    if args.action == "remove":
        if not path:
            raise Usage("say which sub-project to remove by its path: holon.py sub-projects remove <path> --why ...")
        match = [c for c in children if isinstance(c, dict) and subprojects.clean_path(c.get("path")) == path]
        if not match:
            raise Refused(f"No sub-project is listed at {path!r}; holon.py sub-projects lists them.")
        project.holon["children"] = [c for c in children if c not in match]
        project.save()
        project.log(who, "removed sub-project", [], why, change={"children": [match[0], None]})
        print(f"Removed the sub-project {match[0].get('name')} ({path}). Its folder, if it is here, is untouched.")
        return
    if not path:
        raise Usage("a sub-project needs --path: where it is checked out, from this project's folder")
    if subprojects.outside(path) and not subprojects.problems({"name": "x", "path": path}) \
            and not (project.root / path).is_dir() and not args.github:
        raise Refused(f"Nothing is checked out at {path!r}. A shared sub-project kept elsewhere is added from "
                      "its checkout, or with --github owner/name so it can be found again.")
    folder = project.root / path
    gitdir = subprojects.git_dir(folder)[0] if folder.is_dir() else None
    github = args.github or (subprojects.remote(folder) if gitdir is not None else None)
    entry = {"name": args.name or Path(path).name, "path": path,
             "github": subprojects.github_url(github) if github else None, "description": args.description}
    if args.github and not entry["github"]:
        raise Refused(f"{args.github!r} isn't a GitHub address (owner/name or https://github.com/owner/name)")
    entry = subprojects.add_child(project, entry, who, why)
    here = "checked out here" if folder.is_dir() else "not on this computer"
    print(f"Added the sub-project {entry['name']} at {path} ({here}).")


def cmd_grow(args):
    """What a seed would grow into (--plan, read-only), or carry it into its new project (--apply)."""
    if not (args.plan or args.apply):
        raise Usage("say what to do: holon.py grow <run> --plan, or --apply --into <folder> --why \"...\"")
    project = Project.find(args.root)
    if project.get(args.run) is None:
        raise Refused(f"No run {args.run!r}; holon.py runs lists them.")
    if args.apply:
        if not args.into:
            raise Usage("--apply needs --into <folder>: the new project's folder")
        who = log.who_am_i(project.root, args.who)
        why = need_why(args)
        for line in grow.apply(project, args.run, args.into, who, why):
            print(line)
        return
    print(json.dumps(grow.plan(project, args.run), ensure_ascii=False, indent=2))


def register_grow(sub, common):
    p = sub.add_parser("grow", parents=[common], help="what a seed would grow into, from its brief and its parent")
    p.add_argument("run", help="the seed's run id, like demo:run/riverside-commons")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--plan", action="store_true", help="print the plan as JSON (writes nothing)")
    mode.add_argument("--apply", action="store_true", help="carry the plan out into the new project, safe to run again")
    p.add_argument("--into", help="--apply: the new project's folder, from this project's folder")
    p.set_defaults(func=cmd_grow)


def register_subprojects(sub, common):
    p = sub.add_parser("sub-projects", parents=[common],
                       help="the repositories this project is made of, and which are on this computer")
    p.add_argument("action", nargs="?", default="list", choices=("list", "add", "remove"))
    p.add_argument("path", nargs="?", help="remove: the sub-project's path")
    p.add_argument("--path", dest="path_option", help="add: where it is checked out, from this project's folder "
                   "(../… for one shared with another project)")
    p.add_argument("--name", help="add: its name (default: the folder's)")
    p.add_argument("--github", help="add: where it lives, owner/name (default: the checkout's origin)")
    p.add_argument("--description", help="add: one line on what it is")
    p.add_argument("--json", action="store_true", help="list: everything seen, as JSON")
    p.set_defaults(func=_sub_projects_args)


def _sub_projects_args(args):
    args.path = args.path_option or args.path
    cmd_sub_projects(args)


def cmd_site(args):
    """Build the dashboard as a website (site build) or write its password gate (site gate)."""
    root = find_root(args.root)
    try:
        if args.action == "gate":
            done = site.write_gate(root, force=args.force)
            if done == "same":
                print(f"{site.GATE.as_posix()} is already the plugin's gate; nothing changed.")
            else:
                print(f"Wrote the password gate to {site.GATE.as_posix()}. It reads the SITE_PASSWORD secret in "
                      "Cloudflare; until that is set the site answers \"Site locked\".")
            return
        made = site.build(root, out=args.out, gate=not args.no_gate)
    except site.SiteError as problem:
        raise Refused(f"site: {problem}")
    for note in made["notes"]:
        print(f"Note: {note}")
    print(f"Built the site in {made['out'].relative_to(root).as_posix()}/: {made['copied']} files copied, "
          f"{made['markdown']} Markdown documents as pages, {made['listings']} folder listings, "
          f"{made['total']} files in all.")


def register_site(sub, common):
    p = sub.add_parser("site", parents=[common],
                       help="the dashboard as a website: build it (site build) or write its password gate (site gate)")
    p.add_argument("action", choices=("build", "gate"))
    p.add_argument("--out", default=site.OUT, help="build: the folder to write, at the project root (default: site)")
    p.add_argument("--no-gate", dest="no_gate", action="store_true",
                   help="build: build even without the password gate, for a look on this computer only")
    p.add_argument("--force", action="store_true", help="gate: replace a gate that differs from the plugin's")
    p.set_defaults(func=cmd_site)


def cmd_publish_check(args):
    from holonlib import publish

    project = Project.find(args.root)
    result = publish.check(project, args.document, run_id=args.run, step_id=args.step,
                           without=split_ids(args.without), draft=args.draft)
    show(args, result, publish.report_lines(result))
    if not result["ok"]:
        raise SystemExit(1)


def register_publish_check(sub, common):
    p = sub.add_parser("publish-check", parents=[common],
                       help="before a document goes public: guard, no internal sentence word for word, every "
                            "number tile's source, every endorsement, no workshop parts left (reads only)")
    p.add_argument("document", help="the document's id")
    p.add_argument("--run", help="the flow to check against (default: the flow the document belongs to)")
    p.add_argument("--step", default="workshop", help="the step that holds the endorsements (default: workshop)")
    p.add_argument("--without", help="people the lead has decided to publish without, comma separated")
    p.add_argument("--draft", action="store_true",
                   help="a draft: only the guard, the word-for-word check and the stats' sources "
                        "(endorsements come later)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_publish_check)


def cmd_year_stats(args):
    """The year in numbers for a State of the Nation report, and its activity chart (reads only)."""
    from datetime import date

    from holonlib import yearstats

    project = Project.find(args.root)
    year = args.year or int(model.today()[:4])
    milestones = []
    for text in args.milestone or []:
        day, _, label = text.partition(":")
        try:
            parsed = date.fromisoformat(day.strip())
        except ValueError:
            parsed = None
        if parsed is None or not label.strip():
            raise Usage(f"a milestone is YYYY-MM-DD:what happened; {text!r} isn't one")
        if parsed.year != year:
            raise Usage(f"the milestone {text!r} isn't in {year}")
        milestones.append({"date": parsed.isoformat(), "label": label.strip()})
    chart = None
    if args.chart:
        chart = Path(args.chart)
        chart = (chart if chart.is_absolute() else project.root / chart).resolve()
        inside = project.root / ".imagineering"
        if chart == inside or inside in chart.parents:
            raise Refused(f"{args.chart} is inside .imagineering/, which holds only records and machinery: "
                          "write the chart beside the report, in the project's documents folder")
    result = yearstats.stats(project, year, repos=args.repo or None, milestones=milestones)
    if chart:
        chart.parent.mkdir(parents=True, exist_ok=True)
        chart.write_text(yearstats.chart_html(result), encoding="utf-8")
    lines = yearstats.report_lines(result)
    if chart:
        lines.append(f"The chart is in {chart}: paste it into the report in place of its chart: line, then "
                     "delete the file.")
    show(args, result, lines)


def register_year_stats(sub, common):
    p = sub.add_parser("year-stats", parents=[common],
                       help="the year in numbers: changes per week from git log of the project and its "
                            "sub-projects, documents, meeting notes and finished flows; --chart writes the "
                            "report's activity chart (reads only)")
    p.add_argument("--year", type=int, help="the year (default: this year)")
    p.add_argument("--repo", action="append", metavar="PATH",
                   help="a repository folder to count (repeatable; default: the project and its checked-out "
                        "sub-projects)")
    p.add_argument("--milestone", action="append", metavar="YYYY-MM-DD:label",
                   help="a turning point to pin on the chart (repeatable)")
    p.add_argument("--chart", metavar="FILE", help="write the chart as an HTML fragment to FILE, outside "
                   ".imagineering/ (a relative path is from the project's folder)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_year_stats)


def cmd_sotn_ready(args):
    from holonlib import readiness

    project = Project.find(args.root)
    result = readiness.check(project, args.run)
    show(args, result, readiness.report_lines(result))
    if not result["ok"]:
        raise SystemExit(1)


def register_sotn_ready(sub, common):
    p = sub.add_parser("sotn-ready", parents=[common],
                       help="is a State of the Nation flow ready for its workshop: answers, theme map, report v1, "
                            "the approved workshop page (reads only)")
    p.add_argument("run", help="the flow's id")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_sotn_ready)


def cmd_workshop_ready(args):
    from holonlib import workshopready

    project = Project.find(args.root)
    result = workshopready.check(project, args.run)
    show(args, result, workshopready.report_lines(result))
    if not result["ok"]:
        raise SystemExit(1)


def register_workshop_ready(sub, common):
    p = sub.add_parser("workshop-ready", parents=[common],
                       help="is a flow's workshop page ready for the room: recorded, filled, the questions word for "
                            "word, the project's theme, live, approved (reads only)")
    p.add_argument("run", help="the flow's id")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_workshop_ready)


def _workshop_page(project, args):
    from holonlib import directory, workshopready
    if getattr(args, "page", None):
        page = Path(args.page)
        page = page if page.is_absolute() else Path.cwd() / page
    else:
        run = project.require(args.run, "run")
        found = workshopready.workshops(project, run)
        files = directory.paths(found[0]) if found else []
        if not files:
            raise Refused(f"no workshop page recorded on {run['id']}: prepare it with plan-workshop")
        page = project.root / files[0]
    if not page.is_file():
        raise Refused(f"the workshop page {page} isn't there")
    return page


def cmd_workshop(args):
    from holonlib import workshoplive as live

    if args.page and args.run and not args.text:
        args.text, args.run = args.run, None  # with --page, the one positional is the text
    if not args.page and not args.run:
        raise Usage("give the flow's id, or --page with the page file")
    project = Project.find(args.root)
    page = _workshop_page(project, args)
    full = args.full
    if full == "-":
        full = sys.stdin.read()
    people = split_ids(args.by) if args.by else []
    try:
        if args.action == "serve":
            return live.serve(project.root, page, args.port)
        actions = {
            "say": lambda: live.say(page, args.person, args.gist, full, args.slide, args.step),
            "propose": lambda: live.propose(page, args.text, args.step, args.slide),
            "agree": lambda: live.agree(page, args.step, people, args.slide, args.text),
            "left-open": lambda: live.left_open(page, args.step, args.slide, args.text),
            "ask": lambda: live.ask(page, args.text, args.slide),
            "answer": lambda: live.answer(page, args.question, args.text, args.slide),
            "park": lambda: live.park(page, args.text, args.slide),
            "readback": lambda: live.note(page, args.card, args.text, args.item_type),
            "notice": lambda: live.notice(page, args.text),
            "close": lambda: live.close(page),
            "reset": lambda: live.reset(page),
            "summary": lambda: live.summary(page),
            "state": lambda: live.view(page),
        }
        result = actions[args.action]()
    except live.Refused as problem:
        raise Refused(str(problem))
    if args.action == "state":
        print(json.dumps(result, ensure_ascii=False, indent=1))
        return
    show(args, result, live.report_lines(args.action, result))


def register_workshop(sub, common):
    p = sub.add_parser("workshop", parents=[common],
                       help="hold a workshop live: serve its page, and put on screen what the room says, the "
                            "proposals and their yes, added questions, parked points; every change logged")
    p.add_argument("action", choices=["serve", "say", "propose", "agree", "left-open", "ask", "answer", "park",
                                      "readback", "notice", "close", "reset", "summary", "state"])
    p.add_argument("run", nargs="?", help="the flow's id (its workshop record gives the page)")
    p.add_argument("text", nargs="?", help="the proposal, question, point or item, as the room sees it")
    p.add_argument("--page", help="the page file, instead of the flow's workshop record")
    p.add_argument("--slide", help="the slide's id (default: the slide on screen)")
    p.add_argument("--step", help="the step's number on its slide, from 1")
    p.add_argument("--person", help="say: whose words, by id")
    p.add_argument("--gist", help="say: one or two lines in their words, for the screen")
    p.add_argument("--full", help="say: the full words (- reads them from standard input)")
    p.add_argument("--by", help="agree: everyone who said yes, comma separated ids")
    p.add_argument("--question", help="answer: the added question's id (q1, q2 ...)")
    p.add_argument("--card", choices=["agreed", "open", "todos", "more", "decisions"],
                   help="readback: which card: agreed and open hold the three key points each; todos; more for "
                        "everything else")
    p.add_argument("--type", dest="item_type",
                   choices=["decision", "direction", "announcement", "wording", "question", "todo"],
                   help="readback: what kind of item: a decision the room weighed, a direction, an announcement "
                        "nobody weighed, wording to polish later, a question, a to-do")
    p.add_argument("--port", type=int, default=8765, help="serve: the port (default 8765)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_workshop)


def cmd_chat_export(args):
    from holonlib import chatexport

    try:
        result = chatexport.convert(args.export, split_ids(args.people), args.out)
    except (chatexport.Refused, FileNotFoundError, ValueError) as problem:
        raise Refused(str(problem))
    show(args, result, chatexport.report_lines(result))


def register_chat_export(sub, common):
    p = sub.add_parser("chat-export", parents=[common],
                       help="read a team chat export (Telegram, WhatsApp) into plain text outside the repository, "
                            "only the members' messages, codes and contact details held back")
    p.add_argument("export", help="the export: a Telegram export folder or result.json, or a WhatsApp .txt")
    p.add_argument("--people", required=True, help="the team members' names as the chat shows them, comma separated")
    p.add_argument("--out", required=True, help="where to write the text: a scratch folder outside any repository")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_chat_export)


def cmd_documents_folder(args):
    from holonlib import docfolder

    if args.set:
        project = Project.find(args.root)
        who = log.who_am_i(project.root, args.who)
        why = need_why(args)
        try:
            change = docfolder.set_documents_folder(project, args.set)
        except docfolder.Refused as problem:
            raise Refused(str(problem))
        if change is None:
            print(f"The documents folder already is {docfolder.clean(args.set)}.")
            return
        project.save()
        project.log(who, "set the documents folder", [f"{project.short}:holon/{project.short}"], why, change=change)
        print(f"Documents go in {docfolder.clean(args.set)}/ from now on.")
        return
    root = find_root(args.root)
    slug = None
    if args.run:
        slug = docfolder.flow_slug(Project(root).require(args.run, "run")["id"])
    elif args.slug:
        slug = args.slug
    try:
        folder = docfolder.require(root)
        target = docfolder.flow_folder(root, slug) if slug else folder
    except docfolder.Refused as problem:
        raise Refused(str(problem))
    if args.make:
        (root / target).mkdir(parents=True, exist_ok=True)
    result = {"documents": folder, "folder": target, "viewer": docfolder.viewer_href(root, target)}
    show(args, result, [target])


def register_documents_folder(sub, common):
    p = sub.add_parser("documents-folder", parents=[common],
                       help="where a flow's documents go: <documents folder>/<flow>/ (never .imagineering/); "
                            "--set records the project's documents folder")
    p.add_argument("slug", nargs="?", help="a flow or area's short name: prints <documents folder>/<slug>")
    p.add_argument("--run", help="a flow's id: prints its folder, <documents folder>/<flow slug>")
    p.add_argument("--make", action="store_true", help="make the folder if it isn't there yet")
    p.add_argument("--set", metavar="FOLDER", help="record FOLDER (relative to the project) as its documents folder")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_documents_folder)


def cmd_move_documents(args):
    from holonlib import directory, docfolder

    project = Project.find(args.root)
    try:
        plan = docfolder.plan_moves(project.root, split_ids(args.ids) if args.ids else None)
    except docfolder.Refused as problem:
        raise Refused(str(problem))
    if not plan:
        print("No document keeps files in .imagineering/data/. Nothing to move.")
        return
    lines = [f"{record['id']}: {old} -> {new}" for record, moves in plan for old, new in moves]
    if args.dry_run:
        show(args, [{"id": r["id"], "moves": m} for r, m in plan], ["Would move:"] + lines)
        return
    who = log.who_am_i(project.root, args.who)
    why = need_why(args)
    targets = [new for _, moves in plan for _, new in moves]
    taken = [t for t in targets if (project.root / t.rstrip("/")).exists()] + \
        [t for t in set(targets) if targets.count(t) > 1]
    if taken:
        raise Refused("Nothing was moved: " + ", ".join(sorted(set(taken))) + " would be overwritten. Move those by "
                      "hand, or rename them first.")
    sources = set()
    for record, moves in plan:
        for old, new in moves:
            try:
                docfolder.move_file(project.root, old, new)
            except docfolder.Refused as problem:
                raise Refused(f"{problem} (records already moved are saved; run move-documents again for the rest)")
            sources.add((project.root / old.rstrip("/")).parent)
        record = project.get(record["id"])
        before = list(record.get("files") or [])
        renamed = dict(moves)
        after = []
        for entry in before:
            if isinstance(entry, dict) and entry.get("path") in renamed:
                after.append(dict(entry, path=renamed[entry["path"]]))
            elif isinstance(entry, str) and entry in renamed:
                after.append(renamed[entry])
            else:
                after.append(entry)
        record["files"] = after
        if "updated" in record:
            record["updated"] = model.today()
        project.save()
        project.log(who, "changed files", [record["id"]], why, change={"files": [before, after]})
    print("Moved:\n" + "\n".join(lines))
    left = sorted({p.relative_to(project.root).as_posix() for s in sources if s.is_dir()
                   for p in s.rglob("*") if p.is_file()})
    if left:
        print("Still in .imagineering/data/, in no record: " + ", ".join(left) + ". Move them beside the documents "
              "by hand (git mv) if they belong to them.")
    directory.write(project.root)


def register_move_documents(sub, common):
    p = sub.add_parser("move-documents", parents=[common],
                       help="move documents kept in .imagineering/data/ into the project's documents folder "
                            "(git mv, the records' files updated); only on the person's yes")
    p.add_argument("ids", nargs="?", help="the records to move, comma separated (default: every one)")
    p.add_argument("--dry-run", action="store_true", help="say what would move, and move nothing")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_move_documents)


EXTRA_COMMANDS = [register_timelog, register_subprojects, register_grow, register_publish_check, register_site, register_sotn_ready,
                  register_year_stats,
                  register_workshop_ready, register_workshop,
                  register_chat_export, register_documents_folder, register_move_documents]


# Commands that still run when the installed plugin is older than the release the project needs.
RUN_WHEN_OLDER = {"version", "doctor", "merge-driver", "pre-commit", "upgrade", "sync", "init", "registry"}


def refuse_older_plugin(args):
    """Refuse to work on a project that needs a newer plugin than this one (its .imagineering/release.json)."""
    plugin = sync.running_plugin()
    if args.command in RUN_WHEN_OLDER or not plugin:
        return
    try:
        root = find_root(args.root)
    except (FileNotFoundError, NotAProject):
        return
    if not (root / ".imagineering" / release.RELEASE_FILE).is_file():
        return
    theirs = release.identify(plugin)
    mine = release.filled(release.project_release(root), theirs)
    if release.relation(mine, theirs) == "older":
        raise Refused(f"This project needs Imagineering {release.label(mine)}, newer than the plugin installed here, "
                      f"{release.label(theirs)}. Update the plugin first. {release.update_steps(root)}")


def refresh_single_file(args):
    """Keep the single-file dashboard in step with the data after every command (it is cheap, and never fails one)."""
    if getattr(args, "func", None) in (cmd_merge_driver, cmd_publish_check, cmd_sotn_ready, cmd_workshop_ready, cmd_chat_export,
                                         cmd_year_stats):
        return
    try:
        root = find_root(getattr(args, "root", None) or ".")
    except Exception:  # noqa: BLE001 - not in a project, or not one yet
        return
    bundle.refresh(root)


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        merge_common(args)
        log.set_via(getattr(args, "via", None))
        refuse_older_plugin(args)
        args.func(args)
        refresh_single_file(args)
    except Usage as problem:
        print(f"holon.py: {problem}", file=sys.stderr)
        return 2
    except DataFileError as problem:
        print(f"{problem}\nA data file can't be read. Run holon.py check to see what to fix.", file=sys.stderr)
        return 1
    except (Refused, NotAProject, log.WhoError, ValueError) as problem:
        print(problem, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
