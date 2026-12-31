#!/usr/bin/env python3
"""Read the project's task list, wherever it is kept.

    python3 task_list.py [--in-progress | --rows] [--project DIR]

The list is docs/TASKS.md, unless .steel-thread/config.json has a "tasks"
setting. Then it is what that setting's "list" command prints, in the format
other-task-systems.md in this skill's folder defines. That file is the source
of truth; this script implements it. It only reads.

By default it prints the current milestone and its tasks. --in-progress prints
only the tasks in progress, for session start. --rows prints every unfinished
task as id, title, priority, status, notes, separated by 0x1f, for
spec-queue.sh; the notes of one that needs the customer start "Needs you:". auto-build.py imports load() and current().

Python 3.8 or later, standard library only.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

STAGES = ["planning", "in progress", "awaiting test", "done", "dropped"]
# What an older TASKS.md or config.json says for planning.
OLD_PLANNING = "open"
# What an older TASKS.md, or another system's own status, may say for a task that
# needs the customer. It is read as planning, never kept (Needing the Customer in SKILL.md).
STUCK = "blocked"
NEEDS = "needs you:"
LIST_SECONDS = 60


class TaskListError(Exception):
    """The list can't be read; the message says why and what to fix."""


def setting(root):
    """The config's "tasks" setting, or None when the list is docs/TASKS.md."""
    path = Path(root) / ".steel-thread" / "config.json"
    if not path.is_file():
        return None
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        raise TaskListError(".steel-thread/config.json isn't valid JSON: %s" % e)
    tasks = config.get("tasks") if isinstance(config, dict) else None
    if tasks is None:
        return None
    if not isinstance(tasks, dict) or not isinstance(tasks.get("list"), str) or not tasks["list"].strip():
        raise TaskListError('.steel-thread/config.json: "tasks" needs a "list" command.')
    statuses = tasks.get("statuses", {})
    if not isinstance(statuses, dict):
        raise TaskListError('.steel-thread/config.json: "tasks.statuses" must map each status to a stage.')
    for name, stage in statuses.items():
        if stage not in STAGES + [STUCK, OLD_PLANNING]:
            raise TaskListError('.steel-thread/config.json: "tasks.statuses" maps "%s" to "%s", which isn\'t '
                                "one of: %s." % (name, stage, ", ".join(STAGES + [STUCK])))
    return tasks


def load(root):
    """The milestones in order: dicts of name, finished, and tasks.

    Each task is a dict of id, title, priority, status, notes, and needs. Its
    status starts with one of STAGES; one from TASKS.md may carry a date. needs
    is what a planning or in-progress task can't go on without, or "".
    """
    root = Path(root)
    tasks = setting(root)
    if tasks is not None:
        return from_command(root, tasks)
    path = root / "docs" / "TASKS.md"
    if not path.is_file():
        raise TaskListError("No docs/TASKS.md in %s" % root)
    return from_markdown(path.read_text(encoding="utf-8"))


def current(milestones):
    """The first milestone that isn't finished, or None."""
    return next((m for m in milestones if not m["finished"]), None)


def unfinished(task):
    return not task["status"].startswith(("done", "dropped"))


def renamed(stage):
    """The stage under today's name."""
    return re.sub(r"^%s\b" % OLD_PLANNING, "planning", stage)


def one_line(value):
    return " ".join(str(value or "").split())


def stage_and_needs(stage, notes):
    """The stage to go by, and what the task needs from the customer, or ""."""
    # Formatting before the words, such as bold or a bullet, doesn't hide them.
    lines = [line.strip().lstrip("*_- ") for line in str(notes or "").splitlines()]
    marked = [i for i, line in enumerate(lines) if line.lower().startswith(NEEDS)]
    said = one_line(" ".join(lines[i][len(NEEDS):].lstrip("*_ ") for i in marked))
    if marked and not said:  # the question is under the words
        for line in lines[marked[0] + 1:]:
            if line.lower().startswith("agent:"):
                break
            said = one_line(said + " " + line)
    unsaid = "an answer; its notes don't say which"
    if stage.startswith(STUCK):
        return "planning", said or one_line(notes) or unsaid
    if stage.startswith(("planning", "in progress")) and marked:
        return stage, said or unsaid
    return stage, ""


# ------------------------------------------------------------------ TASKS.md

def split_row(line):
    """The cells of a Markdown table row, keeping escaped pipes."""
    cells = line.strip().replace("\\|", "\x01").strip("|").split("|")
    return [c.strip().replace("\x01", "|") for c in cells]


def from_markdown(text):
    milestones = []
    for line in text.splitlines():
        if line.startswith("## "):
            milestones.append({"name": line[3:].strip(), "finished": "✓" in line, "tasks": []})
        elif milestones and re.match(r"^\|\s*T-\d+\s*\|", line):
            cells = split_row(line) + [""] * 4
            notes = "|".join(split_row(line)[4:])
            stage, needs = stage_and_needs(renamed(cells[3].lower()), notes)
            milestones[-1]["tasks"].append({
                "id": cells[0], "title": cells[1], "priority": cells[2],
                "status": stage, "notes": notes, "needs": needs})
    return milestones


# ------------------------------------------------------------- another system

def next_step_or_all(notes):
    """The part of a task's notes the scripts and a new session need.

    The rest is written for the customer (Writing Notes for the Customer in
    SKILL.md), so its words mustn't be read as a step.
    """
    for line in reversed(str(notes or "").splitlines()):
        if line.strip().lower().startswith("agent:"):
            return one_line(line.strip()[len("agent:"):])
    return one_line(notes)


def stage_of(task, statuses):
    """The stage a printed task is at: closed, then its status's ID, then its name."""
    by_name = {name.strip().lower(): stage for name, stage in statuses.items()}
    named = one_line(task.get("status"))
    stage = None
    for key in (one_line(task.get("statusId")), named):
        if key and stage is None:
            stage = by_name.get(key.lower())
    if stage is None and named.lower() in STAGES + [STUCK, OLD_PLANNING]:
        stage = named.lower()
    if task.get("closed") is True:
        return "dropped" if stage == "dropped" else "done"
    if stage is None and not named:
        return "planning"
    if stage is None:
        raise TaskListError('%s has the status "%s", which "tasks.statuses" in .steel-thread/config.json '
                            "doesn't map to a stage. Ask the customer which it is, and add it."
                            % (task["id"], named))
    return renamed(stage)


def from_command(root, tasks):
    command = tasks["list"]
    try:
        r = subprocess.run(command, shell=True, cwd=str(root), stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=LIST_SECONDS)
    except subprocess.TimeoutExpired:
        raise TaskListError("The task list command took over %d seconds: %s" % (LIST_SECONDS, command))
    if r.returncode != 0:
        raise TaskListError("The task list command failed (exit %d): %s\n%s"
                            % (r.returncode, command, r.stderr.decode("utf-8", "replace").strip()))
    try:
        data = json.loads(r.stdout.decode("utf-8"))
    except ValueError as e:
        raise TaskListError("The task list command didn't print valid JSON (%s): %s" % (e, command))
    if not isinstance(data, dict) or not isinstance(data.get("milestones"), list):
        raise TaskListError('The task list command printed no "milestones" list: %s' % command)

    milestones, seen = [], set()
    for m in data["milestones"]:
        if not isinstance(m, dict) or not isinstance(m.get("tasks"), list):
            raise TaskListError('The task list command printed a milestone with no "tasks" list: %s' % command)
        rows = []
        for t in m["tasks"]:
            if not isinstance(t, dict) or not isinstance(t.get("id"), str) or not one_line(t.get("title")):
                raise TaskListError('The task list command printed a task without a text "id" and "title": %s'
                                    % command)
            # The ID names the task's folder in docs/work/.
            if not re.match(r"^[A-Za-z0-9][A-Za-z0-9._-]*$", t["id"]):
                raise TaskListError('The task ID "%s" can\'t name a folder; use only letters, digits, '
                                    '".", "_", and "-".' % t["id"])
            if t["id"] in seen:
                raise TaskListError("The task list command printed %s twice." % t["id"])
            seen.add(t["id"])
            stage, needs = stage_and_needs(stage_of(t, tasks.get("statuses", {})), t.get("notes"))
            rows.append({"id": t["id"], "title": one_line(t["title"]), "priority": "",
                         "status": stage, "notes": next_step_or_all(t.get("notes")), "needs": needs})
        # Nothing marks a milestone finished here; it has work left or it doesn't.
        milestones.append({"name": one_line(m.get("name")) or "(no milestone)",
                           "finished": not any(unfinished(t) for t in rows),
                           "tasks": rows})
    return milestones


# --------------------------------------------------------------------- output

def main():
    ap = argparse.ArgumentParser(description="Print the project's task list, wherever it is kept.")
    which = ap.add_mutually_exclusive_group()
    which.add_argument("--in-progress", action="store_true", help="only the tasks in progress")
    which.add_argument("--rows", action="store_true", help="every unfinished task, for scripts")
    ap.add_argument("--project", default=".", help="the project root (default: here)")
    args = ap.parse_args()
    try:
        milestones = load(args.project)
    except TaskListError as e:
        sys.exit(str(e))

    if args.rows:
        for m in milestones:
            for t in m["tasks"]:
                if not m["finished"] and unfinished(t):
                    if t["needs"]:
                        t = dict(t, notes="Needs you: " + t["needs"])
                    print("\x1f".join(t[k].replace("\t", " ")
                                      for k in ("id", "title", "priority", "status", "notes")))
        return

    def show(t):
        status = t["status"] + (", needs the customer" if t["needs"] else "")
        text = t["needs"] or t["notes"]
        print("  %s  %s: %s%s" % (t["id"], status, t["title"], " — " + text if text else ""))

    if args.in_progress:
        for m in milestones:
            for t in m["tasks"]:
                if t["status"].startswith("in progress"):
                    show(t)
        return
    m = current(milestones)
    print("Current milestone: %s" % (m["name"] if m else "none"))
    for t in m["tasks"] if m else []:
        show(t)


if __name__ == "__main__":
    # Never leave a __pycache__ or an encoding error behind.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
