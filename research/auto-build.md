# Auto-build — Draft Requirements

Status: Built in 0.36.0 as `st-automode`, renamed `project/skills/st-auto-build/` in 0.37.0. Decisions from the 2026-12-11 and 2026-12-12 reviews are folded in. Where the build differs from this draft:

- **Kiro CLI needs `--trust-all`.** It has no command list narrow enough for an unattended shell, and its flags are unconfirmed.
- **Codex makes `.git` writable.** Its workspace-write sandbox makes `.git` read-only, so sessions couldn't commit; the script adds the git directory to the sandbox's writable roots. The network stays off, so reviews there fall back to self-review.
- **Complex designs record their slice count** in a `slices:` frontmatter field, so the script can tell whether a slicing plan is due.
- **Steps leave their next step in Notes** (`Code done; review next`, `Review READY; finish next`), which the script reads to tell the build, review, and finish steps apart.
- **Session logs go to the system temp folder,** so they never dirty the working tree.
- **The reviews fallback** in reviews.md is the agent's own CLI, for every review, attended or not.

## Summary

Auto-build works through the tasks in TASKS.md on its own, running each task's next development step with the existing skills: spec, prototype, tech design, slicing plan, code, and finish. It finishes one feature before starting the next. Each step runs in a fresh agent session, so no session carries the previous step's context. When a feature is finished, auto-build runs the project's deploy command, if the project has one. When a task needs the customer, auto-build records the question where st-whats-next will show it and moves on to the next task that isn't blocked.

It ships as a skill, `st-auto-build`, with a Python script that drives the loop.

## Why

Today the customer starts each step, or each task, by hand. Moving between steps is already automatic inside one session (development.md: "Move through the steps on your own"), but a whole feature in one session fills the context window, and the later steps work from a crowded, partly stale context. Every step already reads what it needs from files and leaves its result in files and a commit, so a fresh session per step loses nothing and saves tokens.

## Users

- **The customer**, starting a run and coming back to finished features and to the questions and approvals waiting for them.
- **The agent sessions auto-build starts**, each running one step.

## Use Cases

1. **Run the queue.** The customer starts auto-build. It picks the first workable task in the current milestone, runs each of its remaining steps in its own session, finishes it, deploys it, and moves to the next task, until no workable task is left.
2. **Park a blocked task.** A step needs critical input or a high-judgment decision. The session records the question on the task and blocks it; auto-build moves to the next task that isn't blocked. The customer sees the question the next time they run st-whats-next.
3. **Resume.** The customer stops a run, or it is killed. The next run starts from what the files and git show, never from a state file of its own. A task the customer has unblocked since comes back in its priority order.
4. **Report.** At the end of a run, the customer sees what each task got to, the deploys, the questions waiting on them, the approvals waiting on them, and the checks waiting for a test pass.

## Behavior

### Starting

- Auto-build SHALL refuse to start with uncommitted changes, and say which files. They belong to work in flight (steel-thread.md).
- Auto-build SHALL refuse to start unless the project is set up: an objective, CONTEXT.md, ARCHITECTURE.md, and TASKS.md with milestones (st-whats-next's state table).
- Before the first step, auto-build SHALL tell the customer the plan in two or three lines: the tasks it will work, in order, what step each is at, and which are blocked.

### Choosing the work

- Auto-build SHALL work the tasks of the current milestone in TASKS.md, in priority order, as st-tasks picks the current task: the first `in progress`, else the first `open`. It SHALL NOT work BACKLOG.md rows; they aren't committed work.
- Auto-build SHALL finish a task before starting the next. A task is finished when it is `done` or `awaiting test`; a test pass never holds back the next task (st-verify).
- When the current task becomes `blocked`, auto-build SHALL move to the next task that isn't blocked. It SHALL NOT unblock a task on its own.
- Auto-build SHALL skip `blocked`, `awaiting test`, and `dropped` tasks.
- When the current milestone has no workable task left, auto-build SHALL stop and report. It SHALL NOT close the milestone or plan the next one; both need the customer.

### Running a step

- Each step SHALL run in a new agent session, started by the script in the agent's non-interactive mode, with a prompt naming the task and the one skill to run.
- The script SHALL decide the next step from files alone: the task's status and Notes in TASKS.md, the `status:` lines of `spec.md`, `design.md`, and `slices.md`, and whether the prototype's README has an Answer. This extends `spec-queue.sh` from st-spec-all to every step.

| Task state | Step | Skill |
| --- | --- | --- |
| Not sized | Size it; a Trivial change is made and committed in the same session | development.md |
| Needs a spec, none Approved | Spec | st-spec |
| Prototype with no Answer | Prototype | st-spec (development.md step 2) |
| Spec Approved or not needed, no Approved design | Tech design | st-design |
| Complex design needing more than two slices, no Approved plan | Slicing plan | st-slice |
| Slices left to build | Code one slice, or the whole design if it has no plan | st-verify, Each slice |
| All slices built | Validate and review the diff | st-verify, After the last slice |
| Review READY | Finish the task | st-verify, Finish the task |
| Finished | Deploy | the project's deploy command, run by the script |

- Each step session SHALL end by committing its work, as Commits in development.md says. It SHALL NOT push: the step prompt overrides Commits' push rule for the run, so no session needs network access or push rights.
- After each step, the script SHALL check that the step's document moved to a new status or the task moved on, that a new commit exists, and that the working tree is clean. Then it SHALL push. If the push is rejected, it SHALL stop, as Commits says; never force-push, pull, or merge.
- If a check fails, auto-build SHALL stop and report what was missing. It SHALL NOT retry a step silently.
- If two steps in a row leave the task in the same state, auto-build SHALL stop: the loop is making no progress.

### Questions for the customer

- A step session SHALL NOT wait for an answer; nobody is there to give one. When it reaches critical input or a high-judgment decision, it SHALL record the question as st-spec-all does: a `[NEEDS DECISION: …]` marker in the document, a `Blocked:` line, and the task blocked with st-tasks, with the question and its recommendation in Notes, put in terms of what changes for the customer and their users. Then it commits and ends.
- Findings reviews.md escalates to the customer, and spec mismatches users would notice (st-verify), SHALL be recorded the same way.
- st-whats-next SHALL show blocked tasks' questions, all together, before recommending other work. *(Needs a new row in its state table.)*

### Approvals at finish

- st-verify's one approval for PRD.md, BACKLOG.md, and DECISIONS.md changes (Finish the task, step 3) SHALL NOT stop the run. In auto-build, the finish step SHALL write its proposals to `docs/pending-approvals.md`, one section per task, mark the task finished, and go on. None of these change the code.
- `docs/pending-approvals.md` follows the shape of `docs/manual-tests/next-pass.md`: created when the first proposal is queued, a section removed when the customer settles it, and the file deleted when it has no sections.
- st-whats-next SHALL offer to settle pending approvals, in one message, when the file exists.

### Deploying

- When a task is finished, the script SHALL run the deploy command from the project's config, from the project root, and record the task ID and commit it deployed in the run's report.
- The deploy command SHALL be the customer's own, such as an existing release script. Auto-build knows nothing about environments or build channels; it runs the command and reads its exit code.
- A project with no deploy command SHALL skip the deploy and say so in the report; auto-build still runs.
- The customer sets the deploy command during onboarding. Configuring it is the standing approval: deploying is outward-facing, which Who Decides otherwise makes a question every time.
- A failed deploy SHALL stop the run, with the command's output. Auto-build SHALL NOT roll back.
- The script runs the deploy, never an agent session, so no session needs permission to deploy.

### Reviews

- Every review runs in a fresh context; reviews.md already requires it. Auto-build needs no rule of its own.
- reviews.md's fallback for an agent with no subagents becomes: start the agent's own CLI in non-interactive mode as the reviewer, with only what the calling skill lists. Self-review stays as the last resort, and the review says the gate is weaker. This works in all three agents, interactive or not. *(Standard-process change; also closes TODO's M4.)*

### Permissions

A step session runs with nobody to approve its actions, so it gets only what a step needs, granted up front with the agent's own options:

| Need | How |
| --- | --- |
| Read and edit files in the project | Always |
| Run the project's checks | Commands listed in the config's `allow` |
| `git add`, `git commit`, `git status`, `git diff`, `git log` | Always |
| Start the agent's own CLI, for a review | Always |
| Push | Never: the script pushes after checking the step |
| Deploy | Never: the script deploys |

- **Claude Code:** `claude -p --permission-mode acceptEdits --allowedTools "Bash(git add:*)" …`, built from the table and `allow`.
- **Codex CLI:** `codex exec --sandbox workspace-write --ask-for-approval never`. Codex has no per-command list, so its sandbox is the boundary: writes stay in the project, and the network is off.
- **Kiro CLI:** non-interactive chat with a trusted-tools list. The exact flags are unconfirmed; Kiro isn't installed here.
- A step that hits a denied action SHALL treat it as critical input: record what it needed on the task, block it, and end.
- `--trust-all` SHALL grant everything, for a run inside a container or VM. The script SHALL warn before using it, and never use it by default.

### Limits

- The customer MAY cap a run by number of tasks, number of steps, or wall-clock time. Auto-build SHALL stop at a cap between steps, never mid-step.
- Stopping between steps loses nothing: every step ends in a pushed commit.

### Reporting

- After each step, auto-build SHALL print one line: the task, the step, and its result ("T-014: spec Approved; the review tightened two rules.").
- At the end of a run, auto-build SHALL report, in a minute's reading: tasks finished and deployed, tasks still in flight and their next step, blocked tasks and their questions, pending approvals, and checks waiting for a test pass.

### Agents

- The script SHALL support Claude Code, Codex CLI, and Kiro CLI. It reads which agent the project uses from where the skills are installed, as st-spec-all's queue script does.
- The skill SHALL work without the script, run by hand one step at a time, for machines where Python isn't available.

## Not Doing

- Working BACKLOG.md rows, closing milestones, or planning the next release.
- Answering its own blocking questions, or unblocking a task.
- Running the customer's test pass.
- Knowing about deploy targets, environments, or rollbacks.
- Working more than one task at a time.

## Contracts

- The `st-auto-build` skill, with `scripts/auto-build.py`: Python 3, standard library only.
- Command line: the caps, the agent if more than one is installed, and `--trust-all`.
- Project config, `.steel-thread/config.json`, owned by the customer and never replaced by the installer:

```json
{
  "deploy": "./scripts/release.sh",
  "allow": ["npm test", "npm run lint", "cargo test"]
}
```

- `docs/pending-approvals.md`, as above.

## Onboarding

- st-dev-setup SHALL find the project's deploy command, or ask for it, and the check commands from TESTING.md, and write `.steel-thread/config.json`. Asking is one question: "When a feature is finished, what command ships it? Auto-build will run it after every finished feature." No answer leaves `deploy` out.
- The installer SHALL create no config file, and SHALL leave an existing one alone.

## Changes to Existing Files

- **st-verify:** Finish step 3 writes to `docs/pending-approvals.md` when run by auto-build.
- **st-whats-next:** state-table rows for blocked tasks' questions and for pending approvals.
- **reviews.md:** the CLI-as-reviewer fallback.
- **st-dev-setup:** writes `.steel-thread/config.json`.
- **install.sh:** installs the new skill; never touches the config.

## Commit and Push Check of the Stage Skills

Auto-build depends on every step ending in a commit. Push was covered everywhere a commit was, through Commits in development.md. Commits were not: the spec, prototype, tech design, and slicing plan rode along in the next code commit, so a session that stopped after one left it uncommitted.

Fixed in 0.35.0: Commits in development.md now names a commit each time a planning document settles; st-spec, st-design, and st-slice end with that commit, Approved or Blocked; development.md's step 2 commits a prototype when its Answer is written; and st-verify's review-fix commit cites Commits.

## Decisions

- **The script pushes,** after checking each step, so no session needs push rights and a rejected push is handled in one place.
- **The config is JSON,** which Python's standard library reads on any version; TOML would need Python 3.11.
