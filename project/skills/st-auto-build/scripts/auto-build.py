#!/usr/bin/env python3
"""Work the current milestone's tasks unattended, one step per fresh agent session.

    python3 auto-build.py [--plan] [--max-tasks N] [--max-steps N]
                        [--max-minutes N] [--step-minutes N]
                        [--agent claude|codex|kiro] [--trust-all] [--project DIR]

The st-auto-build skill's SKILL.md is the source of truth: how the task and the
step are chosen (Choosing the Next Step), what a session does (Running One
Step), the config, and the permissions. This script implements them. It keeps
no state of its own: every decision is made from the task list, the task's
work entry, and git, so a run can stop at any step boundary and the next run
picks up from the files. The list is docs/TASKS.md, or another system the
config names; st-tasks's scripts/task_list.py reads either.

After each step it checks that the session committed and left a clean tree,
then pushes. When a task is finished it runs the config's deploy command.
It stops on a failed check, a rejected push, a failed deploy, a step that
made no progress, or a cap. While it runs it keeps the computer awake, on
macOS and Linux, and on macOS a review, finish, or deploy waits for an
unlocked screen. Python 3.8 or later, standard library only.
"""

import argparse
import json
import os
import plistlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

# st-tasks is installed beside this skill. No __pycache__: it would leave the
# working tree dirty, which stops the run.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "st-tasks" / "scripts"))
try:
    import task_list
except ImportError:
    sys.exit("auto-build needs the st-tasks skill, with its scripts/task_list.py, installed beside it.")

AGENT_DIRS = {"claude": ".claude/skills", "codex": ".agents/skills", "kiro": ".kiro/skills"}

# Steps that may drive the app's own UI, such as native UI tests, and so need an
# unlocked screen on macOS; a deploy waits too, since building an installer can.
UNLOCKED_STEPS = ("review", "finish")
UNLOCK_POLL_SECONDS = 60

# Commands every step session may run, besides reading and editing files.
GIT_ALLOWED = ["git add", "git commit", "git status", "git diff", "git log", "git show",
               "git rev-parse", "git ls-files", "mkdir"]


class Stop(Exception):
    """Ends the run, with the reason printed in the report."""


# ---------------------------------------------------------------- reading files

def frontmatter(path):
    """The frontmatter of a Markdown file, as a dict of lowercased keys, or None."""
    if not path.is_file():
        return None
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    out = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" in line:
            key, _, value = line.partition(":")
            out[key.strip().lower()] = value.strip()
    return out


def doc_status(path):
    """The first word of a document's status: line, lowercased; "none" if it doesn't exist."""
    fm = frontmatter(path)
    if fm is None:
        return "none"
    words = fm.get("status", "").split()
    return words[0].lower() if words else "unknown"


def answered(readme):
    """Whether a prototype README's Answer section has anything in it but comments."""
    text = re.sub(r"<!--.*?-->", "", readme.read_text(encoding="utf-8", errors="replace"), flags=re.S)
    level = None
    for line in text.splitlines():
        heading = re.match(r"^(#+)\s+(.*?)\s*$", line)
        if level is None:
            if heading and heading.group(2).lower() == "answer":
                level = len(heading.group(1))
            continue
        if heading and len(heading.group(1)) <= level:
            break
        if line.strip():
            return True
    return False


# A document the customer has settled. "closed" is the older word for it.
COMPLETE = ("complete", "closed")


def prototype_state(folder):
    """"none"; "draft", still to build or answer; "waiting", answered but not
    complete, so the customer has to try it; or "complete". A README with no
    status: line, from before prototypes had one, is complete once it has an Answer."""
    if not folder.is_dir():
        return "none"
    readme = folder / "README.md"
    if not readme.is_file():
        return "draft"
    status = doc_status(readme)
    if status in COMPLETE:
        return "complete"
    if not answered(readme):
        return "draft"
    return "complete" if status == "unknown" else "waiting"


def intake_state(folder):
    """"none", "draft", or "complete". Anything but Complete is a draft: only the
    customer settles one. A notes.md with no spec is an intake from an older version."""
    status = doc_status(folder / "intake.md")
    if status == "none":
        old = (folder / "notes.md").is_file() and not (folder / "spec.md").is_file()
        return "draft" if old else "none"
    return "complete" if status in COMPLETE else "draft"


def slice_counts(path):
    """(slices, slices not Done) in a slicing plan, from each slice's Status row."""
    if not path.is_file():
        return 0, 0
    statuses = re.findall(r"^\|\s*Status\s*\|\s*([A-Za-z]+)", path.read_text(encoding="utf-8"), re.M)
    return len(statuses), sum(1 for s in statuses if s.lower() != "done")


def load_milestones(root):
    """The milestones in the project's task list, as st-tasks reads it."""
    try:
        return task_list.load(root)
    except task_list.TaskListError as e:
        raise Stop(str(e))


def find_task(milestones, task_id):
    return next((t for m in milestones for t in m["tasks"] if t["id"] == task_id), None)


def task_state(root, task):
    """Everything the step choice reads about one task."""
    folder = None
    work = root / "docs" / "work"
    if work.is_dir():
        for d in sorted(work.iterdir()):
            if d.is_dir() and (d.name == task["id"] or d.name.startswith(task["id"] + "-")):
                folder = d
                break
    state = dict(task, folder=folder, spec="none", design="none", rigor="", slices_planned=0,
                 plan="none", slices=0, pending=0, intake="none", prototype="none")
    if folder:
        state["spec"] = doc_status(folder / "spec.md")
        design = frontmatter(folder / "design.md")
        if design is not None:
            state["design"] = doc_status(folder / "design.md")
            state["rigor"] = design.get("rigor", "").lower()
            planned = re.match(r"\d+", design.get("slices", ""))
            state["slices_planned"] = int(planned.group()) if planned else 0
        state["plan"] = doc_status(folder / "slices.md")
        state["slices"], state["pending"] = slice_counts(folder / "slices.md")
        state["intake"] = intake_state(folder)
        state["prototype"] = prototype_state(folder / "prototype")
    return state


def waiting_on(s):
    """What a task in Planning waits for from the customer, or None when a run may
    work it. Only the status holds a task back: In progress is the customer's yes,
    whatever its documents say. In Planning a run does two things: assess a task
    nobody has looked at, and build a prototype that was asked for."""
    if not s["status"].startswith("planning"):
        return None
    if s["design"] == "none" and s["intake"] == "draft":
        return "its intake is ready to go through"
    if s["prototype"] == "waiting":
        return "its prototype is ready to try"
    if next_step(s) == "prototype":
        return None
    # An assessed task that is still in Planning was put back by the customer.
    assessed = re.search(r"\bassessed:", s["notes"].lower())
    if (next_step(s) == "assess" and not assessed
            and s["intake"] == "none" and s["prototype"] == "none"):
        return None
    return "move it to In progress to let agents build it"


def next_step(s):
    """The step for a workable task: SKILL.md's Choosing the Next Step table."""
    notes = s["notes"].lower()
    if s["design"] == "approved":
        if s["rigor"] == "complex" and s["slices_planned"] > 2 and s["plan"] != "approved":
            return "slice"
        if s["plan"] == "approved" and s["pending"]:
            return "build"
        if re.search(r"\bfinish next\b", notes):
            return "finish"
        if re.search(r"\breview next\b", notes) or (s["plan"] == "approved" and s["slices"]):
            return "review"
        return "build"
    if s["design"] != "none":
        return "design"
    if s["prototype"] == "draft":
        return "prototype"
    if s["spec"] == "approved":
        return "design"
    if s["spec"] != "none":
        return "spec"
    if notes.startswith("no spec: trivial"):
        return "trivial"
    if notes.startswith("no spec"):
        return "design"
    return "assess"


def finished(status):
    return status.startswith("done") or status.startswith("awaiting test")


def workable(status):
    return status.startswith(("planning", "in progress"))


def pick_task(root, rows):
    """The first in-progress task, else the first in Planning that a run may work
    (waiting_on), skipping any that needs the customer."""
    for prefix in ("in progress", "planning"):
        for t in rows:
            if (t["status"].startswith(prefix) and not t["needs"]
                    and not waiting_on(task_state(root, t))):
                return t
    return None


def unchanged(before, after):
    return all(before[k] == after[k] for k in ("status", "notes", "needs"))


def fingerprint(s):
    keys = ("status", "notes", "needs", "spec", "design", "plan", "pending", "intake", "prototype")
    return tuple(s[k] for k in keys)


# ---------------------------------------------------------------------- git

def git(root, *args, check=True):
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise Stop("git %s failed: %s" % (" ".join(args), r.stderr.strip()))
    return r.stdout.strip()


def dirty(root):
    r = subprocess.run(["git", "status", "--porcelain"], cwd=root, capture_output=True, text=True)
    return r.stdout.rstrip()


def head(root):
    return git(root, "rev-parse", "HEAD", check=False) or None


def push(root, config):
    """Push the current branch, setting an upstream if it has none. False if skipped."""
    if config.get("push", True) is False:
        return False
    remotes = git(root, "remote").split()
    if not remotes:
        return False
    branch = git(root, "rev-parse", "--abbrev-ref", "HEAD")
    upstream = subprocess.run(["git", "rev-parse", "--abbrev-ref", "@{u}"], cwd=root,
                              capture_output=True, text=True).returncode == 0
    if upstream:
        args = ["push"]
    else:
        args = ["push", "-u", "origin" if "origin" in remotes else remotes[0], branch]
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    if r.returncode != 0:
        raise Stop("The push was rejected; nothing was forced, pulled, or merged.\n" + r.stderr.strip())
    return True


# -------------------------------------------------------------------- agents

def detect_agent(root):
    named = root / ".steel-thread" / "upstream" / "agent"
    if named.is_file():
        agent = named.read_text().strip()
        if agent in AGENT_DIRS:
            return agent
    found = [a for a, d in AGENT_DIRS.items() if (root / d / "st-auto-build").is_dir()]
    if len(found) == 1:
        return found[0]
    if not found:
        raise Stop("st-auto-build isn't installed in any agent's skills folder.")
    raise Stop("More than one agent has st-auto-build installed; pass --agent.")


def agent_command(agent, root, prompt, allow, trust_all, last_message):
    if agent == "claude":
        if trust_all:
            return ["claude", "-p", prompt, "--dangerously-skip-permissions"]
        tools = ["Read", "Edit", "Write", "Glob", "Grep", "Skill", "Agent", "Task", "TodoWrite"]
        for cmd in GIT_ALLOWED + allow:
            tools += ["Bash(%s)" % cmd, "Bash(%s *)" % cmd]
        return ["claude", "-p", prompt, "--permission-mode", "acceptEdits", "--allowedTools", *tools]
    if agent == "codex":
        base = ["codex", "exec", "-C", str(root), "-o", str(last_message)]
        if trust_all:
            return base + ["--dangerously-bypass-approvals-and-sandbox", prompt]
        # The workspace-write sandbox makes .git read-only; sessions must commit.
        git_dirs = {str(Path(root, git(root, "rev-parse", d)).resolve())
                    for d in ("--git-dir", "--git-common-dir")}
        roots = "[" + ", ".join(json.dumps(d) for d in sorted(git_dirs)) + "]"
        return base + ["-s", "workspace-write", "-c", 'approval_policy="never"',
                       "-c", "sandbox_workspace_write.writable_roots=" + roots, prompt]
    if agent == "kiro":
        if not trust_all:
            raise Stop("Kiro CLI has no command list narrow enough for an unattended shell; "
                       "run with --trust-all inside a container or VM.")
        # Unconfirmed flags: check them against `kiro-cli chat --help`.
        return ["kiro-cli", "chat", "--no-interactive", "--trust-all-tools", prompt]
    raise Stop("Unknown agent: " + agent)


def step_prompt(step, s):
    where = " (%s)" % s["folder"].name if s["folder"] else ""
    return ("Use the st-auto-build skill to run one unattended step: `%s` for %s %s%s. "
            "Nobody is watching this session: follow the skill's Running One Step rules, "
            "commit your work but don't push it, and make your last line "
            "`AUTO-BUILD: <one-line result>`." % (step, s["id"], s["title"], where))


def run_step(agent, root, step, s, allow, trust_all, log_path, timeout):
    """Run one session; return its AUTO-BUILD: line, or a note that it gave none."""
    last_message = log_path.with_suffix(".last.txt")
    cmd = agent_command(agent, root, step_prompt(step, s), allow, trust_all, last_message)
    if not shutil.which(cmd[0]):
        raise Stop("%s isn't on PATH." % cmd[0])
    with open(log_path, "w", encoding="utf-8") as log:
        try:
            r = subprocess.run(cmd, cwd=root, stdout=log, stderr=subprocess.STDOUT,
                               stdin=subprocess.DEVNULL, timeout=timeout)
        except subprocess.TimeoutExpired:
            raise Stop("%s %s ran past --step-minutes. Log: %s" % (s["id"], step, log_path))
    output = log_path.read_text(encoding="utf-8", errors="replace")
    if last_message.is_file():
        output += "\n" + last_message.read_text(encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise Stop("The %s session for %s exited with %d. Log: %s"
                   % (step, s["id"], r.returncode, log_path))
    lines = re.findall(r"AUTO-BUILD:\s*(.+)", output)
    return lines[-1].strip().strip("`") if lines else "%s %s done (no AUTO-BUILD: line)" % (s["id"], step)


def deploy(root, config, task_id, log_dir):
    command = config.get("deploy")
    if not command:
        return None
    commit = head(root)
    env = dict(os.environ, ST_TASK=task_id, ST_COMMIT=commit or "")
    log_path = log_dir / ("deploy-%s.log" % task_id)
    with open(log_path, "w", encoding="utf-8") as log:
        r = subprocess.run(command, shell=True, cwd=root, env=env, stdout=log,
                           stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    if r.returncode != 0:
        tail = log_path.read_text(encoding="utf-8", errors="replace").splitlines()[-20:]
        raise Stop("Deploy of %s failed (exit %d); nothing was rolled back, and the next run "
                   "won't retry it. Once it's fixed, run it by hand: %s\nLog: %s\n%s"
                   % (task_id, r.returncode, command, log_path, "\n".join(tail)))
    return commit[:7] if commit else "-"


# ---------------------------------------------------------------------- run

def preflight(root):
    needed = ["docs/PRD.md", "docs/CONTEXT.md", "docs/engineering/ARCHITECTURE.md"]
    try:
        if task_list.setting(root) is None:
            needed.append("docs/TASKS.md")
    except task_list.TaskListError as e:
        raise Stop(str(e))
    missing = [p for p in needed if not (root / p).is_file()]
    if missing:
        raise Stop("The project isn't set up (missing %s). Run st-whats-next first."
                   % ", ".join(missing))
    if subprocess.run(["git", "rev-parse", "--git-dir"], cwd=root,
                      capture_output=True).returncode != 0:
        raise Stop("Auto-build needs version control: every step ends in a commit.")
    if git(root, "rev-parse", "--abbrev-ref", "HEAD") == "HEAD":
        raise Stop("HEAD is detached; check out a branch first.")
    changes = dirty(root)
    if changes:
        raise Stop("Uncommitted changes belong to work in flight; commit or set them aside first:\n"
                   + changes)
    path = root / ".steel-thread" / "config.json"
    if not path.is_file():
        raise Stop("No .steel-thread/config.json. Run the st-auto-build skill in your agent to set it up.")
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        raise Stop(".steel-thread/config.json isn't valid JSON: %s" % e)
    allow = config.get("allow", [])
    if not isinstance(allow, list) or not all(isinstance(a, str) for a in allow):
        raise Stop('.steel-thread/config.json: "allow" must be a list of commands.')
    return config


def plan_lines(root, rows):
    lines = []
    for t in rows:
        if workable(t["status"]):
            s = task_state(root, t)
            waits = waiting_on(s)
            if t["needs"]:
                lines.append("  %s  %-9s %s: %s" % (t["id"], "needs you", t["title"], t["needs"]))
            elif waits:
                lines.append("  %s  %-9s %s: %s" % (t["id"], "waiting", t["title"], waits))
            else:
                lines.append("  %s  %-9s %s" % (t["id"], next_step(s), t["title"]))
    return lines


def report(root, milestone, results, deploys, reason, log_dir):
    print("\n== Auto-build stopped: %s" % reason)
    if results:
        print("\nSteps:")
        for line in results:
            print("  " + line)
    if deploys:
        print("\nDeployed:")
        for task_id, commit in deploys:
            print("  %s at %s" % (task_id, commit))
    try:
        milestones = load_milestones(root)
    except Stop:
        milestones = []  # already the reason, or the project isn't set up
    now = next((m for m in milestones if m["name"] == milestone), None) or task_list.current(milestones)
    if now:
        rows = now["tasks"]
        states = [(t, task_state(root, t)) for t in rows if workable(t["status"])]
        in_flight = [t for t, s in states if not waiting_on(s) and not t["needs"]]
        waiting = [(t, waiting_on(s)) for t, s in states if waiting_on(s) and not t["needs"]]
        needs = [t for t, s in states if t["needs"]]
        if in_flight:
            print("\nStill to do:")
            for t in in_flight:
                print("  %s %s: %s next" % (t["id"], t["title"], next_step(task_state(root, t))))
        if waiting:
            print("\nIn Planning, waiting for you (st-whats-next will walk you through them):")
            for t, waits in waiting:
                print("  %s %s: %s" % (t["id"], t["title"], waits))
        if needs:
            print("\nWaiting for your answer (st-whats-next will walk you through them):")
            for t in needs:
                print("  %s %s: %s" % (t["id"], t["title"], t["needs"]))
        # Pending Approvals in SKILL.md: a task system with comments holds them there.
        asking = [t for t in rows if task_list.unfinished(t)
                  and "proposals waiting" in t["notes"].lower()]
        if asking:
            print("\nProposals waiting for your approval, in the comments of:")
            for t in asking:
                print("  %s %s" % (t["id"], t["title"]))
    for path, what in (("docs/pending-approvals.md", "Proposals waiting for your approval"),
                       ("docs/manual-tests/next-pass.md", "Checks waiting for your test pass")):
        if (root / path).is_file():
            print("\n%s: %s" % (what, path))
    if log_dir.is_dir():
        print("\nLogs: %s" % log_dir)


def keep_awake():
    """Keep the computer from sleeping, and the screen from locking, until this
    process ends, so a run isn't cut off mid-step: `caffeinate` on macOS,
    `systemd-inhibit` on Linux, which also keeps a closed lid from suspending. Each watches this process's ID and lets go when
    it exits, even if it's killed. Returns the helper process, or None where
    neither tool is available."""
    pid = str(os.getpid())
    if sys.platform == "darwin" and shutil.which("caffeinate"):
        # Display, idle, disk, and system sleep.
        cmd = ["caffeinate", "-dims", "-w", pid]
    elif sys.platform.startswith("linux") and shutil.which("systemd-inhibit"):
        # `tail --pid` (GNU) exits when this process does, ending the inhibitor.
        # The lid too: some distributions (Fedora) ignore a sleep lock for it.
        cmd = ["systemd-inhibit", "--what=idle:sleep:handle-lid-switch", "--who=st-auto-build",
               "--why=Working tasks unattended", "--mode=block",
               "tail", "--pid=" + pid, "-f", "/dev/null"]
    else:
        return None
    try:
        return subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)
    except OSError:
        return None


def screen_locked():
    """True when macOS reports the console user's screen locked, from `ioreg`'s
    IOConsoleUsers[*].CGSSessionScreenIsLocked. Anywhere else, or when ioreg
    is missing, fails, or doesn't say, it counts as unlocked."""
    if sys.platform != "darwin" or not shutil.which("ioreg"):
        return False
    try:
        out = subprocess.run(["ioreg", "-n", "Root", "-d1", "-a"], capture_output=True,
                             timeout=30)
        data = plistlib.loads(out.stdout) if out.returncode == 0 else None
    except (OSError, subprocess.SubprocessError, ValueError, plistlib.InvalidFileException):
        return False
    users = data.get("IOConsoleUsers") if isinstance(data, dict) else None
    if not isinstance(users, list):
        return False
    return any(isinstance(u, dict) and u.get("CGSSessionScreenIsLocked") is True for u in users)


def wait_for_unlock(what, deadline):
    """Wait while the screen is locked, before `what` (such as `T-014 review`).
    No session is running, so nothing is left uncommitted. `deadline` is the
    monotonic time --max-minutes ends the run, or None."""
    if not screen_locked():
        return
    print("  waiting for the screen to be unlocked before %s" % what, flush=True)
    while screen_locked():
        left = None if deadline is None else deadline - time.monotonic()
        if left is not None and left <= 0:
            raise Stop("--max-minutes reached while waiting for the screen to be unlocked "
                       "before %s" % what)
        time.sleep(UNLOCK_POLL_SECONDS if left is None else min(UNLOCK_POLL_SECONDS, left))
    print("  screen unlocked", flush=True)


def main():
    ap = argparse.ArgumentParser(description="Work the current milestone's tasks unattended.")
    ap.add_argument("--plan", action="store_true", help="print each task's next step and exit")
    ap.add_argument("--max-tasks", type=int, help="stop after N tasks are finished")
    ap.add_argument("--max-steps", type=int, help="stop after N steps")
    ap.add_argument("--max-minutes", type=float, help="stop at the first step boundary after N minutes")
    ap.add_argument("--step-minutes", type=float, default=90, help="stop a step that runs longer")
    ap.add_argument("--agent", choices=sorted(AGENT_DIRS), help="the agent to run")
    ap.add_argument("--trust-all", action="store_true",
                    help="no permission checks; only inside a container or VM")
    ap.add_argument("--project", default=".", help="the project root (default: here)")
    args = ap.parse_args()

    root = Path(args.project).resolve()

    if args.plan:
        try:
            now = task_list.current(load_milestones(root))
        except Stop as e:
            sys.exit(str(e))
        print("Current milestone: %s" % (now["name"] if now else "none"))
        print("\n".join(plan_lines(root, now["tasks"] if now else [])) or "  Nothing to work.")
        return

    logs = Path(tempfile.gettempdir()) / "st-auto-build"
    log_dir = logs / root.name  # replaced by a fresh folder once the checks pass
    milestone, results, deploys = None, [], []
    started = time.monotonic()
    deadline = None if args.max_minutes is None else started + args.max_minutes * 60
    steps = tasks_finished = 0
    reason = "no workable task left in the current milestone"
    ok = True
    awake = keep_awake()

    try:
        config = preflight(root)
        agent = args.agent or detect_agent(root)
        if args.trust_all:
            print("WARNING: --trust-all turns off every permission check. "
                  "Use it only inside a container or VM.", file=sys.stderr)
        logs.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        log_dir = Path(tempfile.mkdtemp(prefix="%s-%s-" % (root.name, stamp), dir=str(logs)))

        now = task_list.current(load_milestones(root))
        if now is None:
            raise Stop("every milestone is done")
        milestone, rows = now["name"], now["tasks"]
        print("Auto-build on %s, milestone %s, with %s." % (root.name, milestone, agent))
        print("\n".join(plan_lines(root, rows)))
        push(root, config)  # anything committed but not yet pushed

        last_task, last_print, repeats = None, None, 0
        while True:
            if args.max_steps is not None and steps >= args.max_steps:
                raise Stop("--max-steps reached")
            if args.max_minutes is not None and time.monotonic() - started > args.max_minutes * 60:
                raise Stop("--max-minutes reached")

            # A finished milestone ends the run: the customer closes it and plans the next.
            now = task_list.current(load_milestones(root))
            if now is None or now["name"] != milestone:
                break
            task = pick_task(root, now["tasks"])
            if task is None:
                break
            s = task_state(root, task)
            step = next_step(s)
            if task["id"] == last_task and fingerprint(s) == last_print:
                repeats += 1
                if repeats >= 2:
                    raise Stop("%s made no progress in two steps (still `%s`)." % (task["id"], step))
            else:
                repeats = 0
            last_task, last_print = task["id"], fingerprint(s)

            before = head(root)
            steps += 1
            log_path = log_dir / ("%02d-%s-%s.log" % (steps, task["id"], step))
            print("\n[%s] %s %s: %s ..." % (datetime.now().strftime("%H:%M"), task["id"], step,
                                            task["title"]), flush=True)
            if step in UNLOCKED_STEPS:
                wait_for_unlock("%s %s" % (task["id"], step), deadline)
            line = run_step(agent, root, step, s, config.get("allow", []), args.trust_all,
                            log_path, args.step_minutes * 60)
            print("  " + line, flush=True)
            results.append(line)

            changes = dirty(root)
            if changes:
                raise Stop("The %s step for %s left uncommitted changes:\n%s"
                           % (step, task["id"], changes))
            after = find_task(load_milestones(root), task["id"])
            if after is None:
                raise Stop("%s is no longer in the task list. Log: %s" % (task["id"], log_path))
            status = after["status"]
            # A task kept outside the repository can move with nothing to commit.
            if head(root) == before and unchanged(task, after):
                raise Stop("The %s step for %s made no commit. Log: %s" % (step, task["id"], log_path))
            push(root, config)

            if finished(status):
                tasks_finished += 1
                if config.get("deploy"):
                    wait_for_unlock("%s deploy" % task["id"], deadline)
                commit = deploy(root, config, task["id"], log_dir)
                if commit:
                    deploys.append((task["id"], commit))
                    print("  deployed %s at %s" % (task["id"], commit), flush=True)
                if args.max_tasks is not None and tasks_finished >= args.max_tasks:
                    raise Stop("--max-tasks reached")
            elif after["needs"]:
                print("  %s needs an answer from you; moving on: %s" % (task["id"], after["needs"]), flush=True)
            else:
                waits = waiting_on(task_state(root, after))
                if waits:
                    print("  %s waits for you; moving on: %s" % (task["id"], waits), flush=True)
    except Stop as e:
        reason = str(e)
        ok = reason.startswith("--max-") or reason == "every milestone is done"
    except KeyboardInterrupt:
        reason, ok = ("interrupted. A step cut short may have left uncommitted changes; "
                      "commit or discard them before the next run"), False
    finally:
        if awake is not None:
            awake.terminate()
    report(root, milestone, results, deploys, reason, log_dir)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
