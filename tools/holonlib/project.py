"""A project's records, loaded together and saved in the one fixed layout."""

from pathlib import Path

from . import datafile, directory, layout, log, model

HOLON = layout.HOLON
RUNS = layout.RUNS
PEOPLE = layout.PEOPLE
FOLDERS = (layout.CHECKINS, layout.ARTIFACTS, layout.PROJECT / "processes",
           layout.PROJECT / "types", layout.PROJECT / "prompts")
HUMAN_FOLDERS = (Path("Documents"), Path("Transcripts"), Path("Research"))
# Names a repository may already use for each of them, matched without regard to case.
FOLDER_ALIASES = {"Documents": ("documents", "docs", "doc"), "Transcripts": ("transcripts",),
                  "Research": ("research",)}
LEGACY_DOCUMENT_FOLDERS = ("plan",)


def existing_folder(root, aliases):
    """The repository's own folder with one of these names, whatever its case (an exact match first)."""
    folders = [p.name for p in Path(root).iterdir() if p.is_dir() and not p.name.startswith(".")]
    for alias in aliases:
        exact = [f for f in folders if f == alias]
        loose = [f for f in folders if f.lower() == alias.lower()]
        if exact or loose:
            return (exact or loose)[0]
    return None


def document_folders(root):
    """The folders a new project's documents go in: the repository's own where it has them, else the standard
    ones. Returns (folders, notes on which of the repository's folders are used)."""
    folders, notes = [], []
    for standard in HUMAN_FOLDERS:
        name = standard.name
        found = existing_folder(root, (name,) + FOLDER_ALIASES[name])
        folders.append(found or name)
        if found and found != name:
            notes.append(f"Using your {found}/ for {name.lower()}.")
    for legacy in LEGACY_DOCUMENT_FOLDERS:
        found = existing_folder(root, (legacy,))
        if found and found not in folders:
            folders.append(found)
            notes.append(f"Using your {found}/ for documents too.")
    return folders, notes


class NotAProject(Exception):
    pass


class Refused(Exception):
    """A change the data rules don't allow; the message says why, in plain words."""


def _reorder(record, order):
    keys = [k for k in order if k in record] + sorted(k for k in record if k not in order)
    return {k: record[k] for k in keys}


def tidy_run(run):
    """Put a run's nested steps and parts into their fixed key order."""
    for i, step in enumerate(run.get("steps") or []):
        step["people"] = [_reorder(p, model.ORDER["part"]) for p in step.get("people") or []]
        run["steps"][i] = _reorder(step, model.ORDER["step"])
    return run


def find_root(start):
    """The nearest compact or legacy Imagineering project folder."""
    try:
        return layout.find_root(start)
    except FileNotFoundError as error:
        raise NotAProject(str(error)) from error


def artifact_path(type_id, root=None):
    return layout.artifact(root or ".", type_id)


class Project:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.holon_path = layout.holon(self.root)
        self.runs_path = layout.runs(self.root)
        self.people_path = layout.people(self.root)
        self.artifacts_path = layout.artifacts(self.root)
        _, holon = datafile.read(self.root / self.holon_path)
        if not holon:
            raise NotAProject(f"{self.root} has no project data; start a project there first")
        self.holon = holon[0]
        self.runs = datafile.read(self.root / self.runs_path)[1]
        self.people = datafile.read(self.root / self.people_path)[1]
        self.artifacts = {}
        for path in sorted((self.root / self.artifacts_path).glob("*/records.js")):
            self.artifacts[path.parent.name] = datafile.read(path)[1]
        for type_id in self.holon.get("types") or []:
            self.artifacts.setdefault(type_id, [])

    @classmethod
    def find(cls, start):
        return cls(find_root(start))

    @property
    def short(self):
        return self.holon["short"]

    def records(self):
        """Every (kind, record): runs, people and artifacts."""
        for run in self.runs:
            yield "run", run
        for person in self.people:
            yield "person", person
        for type_id in sorted(self.artifacts):
            for record in self.artifacts[type_id]:
                yield "artifact", record

    def get(self, record_id):
        for _, record in self.records():
            if record.get("id") == record_id:
                return record
        return None

    def kind_of(self, record_id):
        for kind, record in self.records():
            if record.get("id") == record_id:
                return kind
        return None

    def require(self, record_id, kind=None):
        record = self.get(record_id)
        if record is None or (kind and self.kind_of(record_id) != kind):
            what = {"person": "No one", "run": "No run"}.get(kind, "Nothing")
            hint = " Add them first." if kind == "person" else ""
            raise Refused(f"{what} with the id {record_id} in this project.{hint}")
        return record

    def new_id(self, kind, title, slug=None):
        base = model.slugify(slug or title)
        taken = {r.get("id") for _, r in self.records()}
        n = 1
        while True:
            candidate = base if n == 1 else f"{base}-{n}"
            record_id = candidate if kind == "person" else model.make_id(self.short, kind, candidate)
            if record_id not in taken:
                return record_id
            n += 1

    def add_artifact(self, record):
        type_id = record["type"]
        self.artifacts.setdefault(type_id, []).append(record)
        types = self.holon.setdefault("types", [])
        if type_id not in types:
            types.append(type_id)
            types.sort()

    def save(self):
        datafile.write(self.root / self.holon_path, "holon", [self.holon], order=model.ORDER["holon"])
        datafile.write(self.root / self.runs_path, "runs", [tidy_run(r) for r in self.runs], order=model.ORDER["run"])
        datafile.write(self.root / self.people_path, "people", self.people, order=model.ORDER["person"])
        for type_id, records in self.artifacts.items():
            datafile.write(self.root / layout.artifact(self.root, type_id), f"artifacts/{type_id}", records,
                           order=model.ORDER["artifact"])
        directory.write(self.root)

    def log(self, who, did, on, why, change=None, checkin=None):
        return log.append_action(self.root, who, did, on, why, change=change, checkin=checkin)


def init(root, name, short, kind, who, why, description=None, parent=None, notes=None):
    """Create a project's records and folders. Never overwrites; returns True if anything was made. A
    repository's own document folders (research/, docs/ ...) are used rather than added beside, and notes (a
    list) gets a line for each."""
    root = Path(root)
    model.slugify(short)  # a short name must be usable in ids
    if model.ID_RE.match(f"{short}:x/x") is None:
        raise Refused(f"{short!r} can't be a short name: use lower-case letters, digits and hyphens")
    if kind not in model.KINDS_OF_REPO:
        raise Refused(f"kind must be one of {', '.join(model.KINDS_OF_REPO)}")
    _, existing = datafile.read(root / layout.HOLON)
    if existing:
        if existing[0].get("short") != short:
            raise Refused(f"This folder is already the project {existing[0].get('short')!r}.")
        made = False
        human = [Path(f) for f in existing[0].get("document_folders") or []] or list(HUMAN_FOLDERS)
    else:
        folders, found = document_folders(root)
        human = [Path(f) for f in folders]
        if notes is not None:
            notes += found
        holon = {"name": name, "short": short, "kind": kind, "description": description, "parent": parent,
                 "children": [], "github": None, "types": [], "plugin_version": None,
                 "schema_version": None, "migrations": []}
        if folders != [f.name for f in HUMAN_FOLDERS]:
            holon["document_folders"] = folders
        datafile.write(root / layout.HOLON, "holon", [holon], order=model.ORDER["holon"])
        made = True
    for path, data_name in ((layout.RUNS, "runs"), (layout.PEOPLE, "people"), (layout.ACTIONS, "actions")):
        if not (root / path).exists():
            datafile.write(root / path, data_name, [])
            made = True
    for folder in list(FOLDERS) + human:
        target = root / folder
        if not target.exists():
            target.mkdir(parents=True)
            (target / ".gitkeep").write_text("", encoding="utf-8")
            made = True
    if made:
        log.append_action(root, who, "started the project" if existing == [] else "added missing project files",
                          [f"{short}:holon/{short}"], why)
    return made
