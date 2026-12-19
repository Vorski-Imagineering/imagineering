"""The year in numbers: counts of what a project did in a year, and a weekly activity chart for its report.

`holon.py year-stats` reads the Git history of the project and of each sub-project checked out here, and the
project's records; it writes nothing but the chart file it is asked for. The State of the Nation researcher
puts the counts in the baseline's "Year in numbers", and the report's tiles and chart come from them, so no
number is drawn or counted by hand.

- **Changes**: commits (not merges) by their author date, grouped by ISO week (Monday first), for the
  project's folder and each sub-project folder that is its own Git repository. A sub-project that is not
  checked out here is named as "not counted".
- **Records**: documents created in the year, meeting notes held in the year, and flows started in the year
  that are finished.
"""

import html
import subprocess
from datetime import date, timedelta
from pathlib import Path

from . import subprojects

MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
#: The chart's colours, in source order: the report template's theme variables.
COLOURS = ("var(--r-accent)", "var(--r-ok)", "var(--r-warn)", "var(--r-muted)")
OTHER = "other"


def weeks_of(year):
    """The Monday of every ISO week that holds a day of the year, as YYYY-MM-DD."""
    first = date(year, 1, 1)
    monday = first - timedelta(days=first.weekday())
    last = date(year, 12, 31)
    found = []
    while monday <= last:
        found.append(monday.isoformat())
        monday += timedelta(days=7)
    return found


def week_of(day):
    return (day - timedelta(days=day.weekday())).isoformat()


def _is_own_repo(folder):
    """True when the folder is the top of its own Git repository (not a folder inside another one)."""
    try:
        prefix = subprocess.run(["git", "-C", str(folder), "rev-parse", "--show-prefix"], capture_output=True,
                                text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return False
    # No path from the top of a work tree: it is the top (a bare repository or a .git folder is no work tree).
    return prefix.returncode == 0 and not prefix.stdout.strip() and _in_work_tree(folder)


def _in_work_tree(folder):
    """True when the folder is inside a Git work tree (its own, or a larger repository's)."""
    try:
        inside = subprocess.run(["git", "-C", str(folder), "rev-parse", "--is-inside-work-tree"],
                                capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return False
    return inside.returncode == 0 and inside.stdout.strip() == "true"


def commits_per_week(folder, year):
    """{week Monday: number of commits authored in that week of the year that touched the folder}."""
    try:
        log = subprocess.run(["git", "-C", str(folder), "log", "--no-merges", "--date=iso-strict",
                              "--format=%ad", "--", "."], capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return {}
    if log.returncode != 0:  # a repository with no commits yet
        return {}
    counts = {}
    for line in log.stdout.split():
        try:
            day = date.fromisoformat(line[:10])
        except ValueError:
            continue
        if day.year == year:
            week = week_of(day)
            counts[week] = counts.get(week, 0) + 1
    return dict(sorted(counts.items()))


def default_repos(project):
    """[(name, folder)] to count, and the names of listed sub-projects that are not checked out here."""
    repos, missing = [(project.short, project.root)], []
    _, entries = subprojects.listed(project.root, project.holon)
    for entry in entries:
        path = entry.get("path")
        folder = (project.root / path) if path else None
        if folder is not None and folder.is_dir() and _is_own_repo(folder):
            repos.append((entry.get("name") or Path(path).name, folder))
        else:
            missing.append(entry.get("name") or path or "a sub-project")
    return repos, missing


def _in_year(value, year):
    return isinstance(value, str) and value[:4] == str(year)


def records(project, year):
    documents = [a for a in project.artifacts.get("document") or [] if _in_year(a.get("created"), year)]
    notes = [a for a in project.artifacts.get("meeting-notes") or []
             if _in_year(a.get("held_on") or a.get("created"), year)]
    flows = [r for r in project.runs if _in_year(r.get("started"), year) and r.get("band") == "finished"]
    return {"documents": len(documents), "meeting notes": len(notes), "finished flows": len(flows)}


def _relative(project, folder):
    folder = Path(folder).resolve()
    try:
        rel = folder.relative_to(project.root)
        return rel.as_posix() if rel.parts else "."
    except ValueError:
        return str(folder)


def stats(project, year, repos=None, milestones=()):
    """The year in numbers as a dict; reads only. `repos` is a list of folders (default: the project's own
    folder and each checked-out sub-project); `milestones` is [{"date", "label"}]."""
    if repos is None:
        named, missing = default_repos(project)
    else:
        named, missing = [], []
        for folder in repos:
            folder = Path(folder)
            folder = (folder if folder.is_absolute() else project.root / folder).resolve()
            named.append((project.short if folder == project.root else folder.name, folder))
    sources = []
    for name, folder in named:
        # The project's own folder may sit inside a larger repository; any other folder counts only as a
        # repository of its own, so no commit is counted twice.
        if not (_in_work_tree(folder) if Path(folder).resolve() == project.root else _is_own_repo(folder)):
            missing.append(name)
            continue
        per_week = commits_per_week(folder, year)
        sources.append({"name": name, "path": _relative(project, folder), "per_week": per_week,
                        "total": sum(per_week.values())})
    return {"year": year, "weeks": weeks_of(year), "sources": sources, "records": records(project, year),
            "not counted": missing, "milestones": sorted(milestones, key=lambda m: m["date"])}


def report_lines(result):
    year = result["year"]
    lines = [f"Year in numbers, {year}:"]
    for source in result["sources"]:
        n = source["total"]
        lines.append(f"- {n} change{'s' if n != 1 else ''} to {source['name']} "
                     f"(git log of {source['path']}, commits authored in {year})")
    finds = {"documents": "holon find --type document, created in", "meeting notes":
             "holon find --type meeting-notes, held in", "finished flows":
             "holon find --type run --band finished, started in"}
    for name, n in result["records"].items():
        lines.append(f"- {n} {name} ({finds[name]} {year})")
    if result["not counted"]:
        lines.append(f"Not counted (not checked out here as a repository of its own): {', '.join(result['not counted'])}")
    if result["milestones"]:
        lines.append("Milestones: " + "; ".join(f"{m['date']} {m['label']}" for m in result["milestones"]))
    return lines


# The chart.

def _day_mon(iso):
    day = date.fromisoformat(iso)
    return f"{day.day} {MONTHS[day.month - 1]}"


def _series(sources):
    """[(name, per_week, colour)]: the first four sources in order, each in its own colour, and the fifth and
    later summed as "other" in the last colour."""
    series = [(s["name"], s["per_week"], colour) for s, colour in zip(sources, COLOURS)]
    if len(sources) > len(COLOURS):
        other = {}
        for source in sources[len(COLOURS):]:
            for week, n in source["per_week"].items():
                other[week] = other.get(week, 0) + n
        series.append((OTHER, dict(sorted(other.items())), COLOURS[-1]))
    return series


def _changes(n):
    return f"{n} change{'s' if n != 1 else ''}"


def chart_html(result):
    """One HTML fragment: the weekly bar chart (inline SVG, stacked by source), its legend, milestone pins,
    and the numbers behind it in a folded table. Colours are the report's theme variables."""
    year, weeks = result["year"], result["weeks"]
    series = _series(result["sources"])
    e = html.escape
    title_id = f"year-chart-{year}-title"
    totals = [sum(per_week.values()) for _, per_week, _ in series]
    if not sum(totals):
        return (f'<figure class="year-chart">\n  <p class="year-chart-empty">No changes recorded in {year}.</p>\n'
                f'</figure>\n')
    left, top, bar, gap, height = 30, 44, 9, 3, 120
    step = bar + gap
    width = left + step * len(weeks) + 8
    peak = max(sum(per_week.get(w, 0) for _, per_week, _ in series) for w in weeks)
    scale = height / peak
    base = top + height
    out = [f'<figure class="year-chart">',
           f'  <svg role="img" aria-labelledby="{title_id}" viewBox="0 0 {width} {base + 24}" '
           f'preserveAspectRatio="xMidYMid meet">',
           f'    <title id="{title_id}">Changes per week in {year}, by source</title>',
           f'    <line class="axis" x1="{left}" y1="{base}" x2="{width - 4}" y2="{base}" '
           f'style="stroke:var(--r-rule)"/>',
           f'    <text class="tick" x="{left - 4}" y="{top + 4}" text-anchor="end">{peak}</text>',
           f'    <text class="tick" x="{left - 4}" y="{base}" text-anchor="end">0</text>']
    month = None
    for i, week in enumerate(weeks):
        x = left + i * step
        thursday = date.fromisoformat(week) + timedelta(days=3)
        if thursday.year == year and thursday.month != month:
            month = thursday.month
            out.append(f'    <text class="tick" x="{x}" y="{base + 18}">{MONTHS[month - 1]}</text>')
        y = base
        for name, per_week, colour in series:
            n = per_week.get(week, 0)
            if not n:
                continue
            h = max(n * scale, 1)
            y -= h
            out.append(f'    <rect x="{x}" y="{y:.1f}" width="{bar}" height="{h:.1f}" style="fill:{colour}">'
                       f'<title>{e(name)}, week of {_day_mon(week)}: {_changes(n)}</title></rect>')
    for k, milestone in enumerate(result.get("milestones") or []):
        try:
            day = date.fromisoformat(milestone["date"])
        except (KeyError, TypeError, ValueError):
            continue
        if week_of(day) not in weeks:
            continue
        x = left + weeks.index(week_of(day)) * step + bar / 2
        label_y = 14 + (k % 2) * 16  # alternate rows, so neighbouring labels don't overlap
        # A label late in the year ends at its line, so it stays inside the chart.
        anchor = f'x="{x - 3}" text-anchor="end"' if x > width / 2 else f'x="{x + 3}"'
        out.append(f'    <g class="milestone"><line x1="{x}" y1="{label_y + 3}" x2="{x}" y2="{base}" '
                   f'style="stroke:var(--r-ink);stroke-dasharray:2 2"/><text {anchor} y="{label_y}">'
                   f'{e(milestone["label"])}</text><title>{_day_mon(day.isoformat())}: {e(milestone["label"])}'
                   f'</title></g>')
    out.append('  </svg>')
    legend = "".join(f'<span class="key"><span class="swatch" style="background:{colour}"></span>{e(name)}: '
                     f'{_changes(total)}</span> ' for (name, _, colour), total in zip(series, totals))
    out.append(f'  <figcaption>Changes per week in {year}. {legend.strip()}</figcaption>')
    out.append('  <details class="web-only">')
    out.append('    <summary>The numbers behind the chart</summary>')
    head = "".join(f'<th scope="col">{e(name)}</th>' for name, _, _ in series)
    out.append(f'    <table>\n      <thead><tr><th scope="col">Week of</th>{head}</tr></thead>\n      <tbody>')
    for week in weeks:
        counts = [per_week.get(week, 0) for _, per_week, _ in series]
        if any(counts):
            cells = "".join(f"<td>{n}</td>" for n in counts)
            out.append(f'        <tr><th scope="row">{_day_mon(week)} {week[:4]}</th>{cells}</tr>')
    out.append('      </tbody>\n    </table>\n  </details>\n</figure>\n')
    return "\n".join(out)
