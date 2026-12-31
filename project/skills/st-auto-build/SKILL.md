---
name: st-auto-build
description: Work through the current milestone's tasks unattended, running each task's next development step (spec, prototype, tech design, slicing plan, code, review, finish) in a fresh agent session with the existing skills, one feature at a time, and running the project's deploy command when a feature is finished. Assesses new tasks, leaves alone the ones still in planning, parks a task that needs the customer, and moves on to the next. Use when the customer wants to run auto-build, work the task list unattended, or set auto-build up; and in a session auto-build started to run one step.
---

Auto-build runs `.steel-thread/framework/development.md` for every workable task in the current milestone, without the customer. A Python script drives it: it picks the next step from the files, starts a new agent session for that step, checks what the session left behind, pushes, and moves on. Each session runs one step and ends, so no session carries another step's context.

This skill has three jobs:

- **Set up and start a run** for the customer: Before a Run, below.
- **Run one step** in a session the script started: Running One Step. The prompt says so.
- **Settle pending approvals** when the st-whats-next skill sends the customer here: Pending Approvals.

## Before a Run

Check, and fix what you can:

1. **The project is set up:** `docs/PRD.md` with an objective, `docs/CONTEXT.md`, `docs/engineering/ARCHITECTURE.md`, and a task list with milestones (`docs/TASKS.md`, or the system the config's `tasks` names). If not, use the st-whats-next skill first.
2. **The config exists:** `.steel-thread/config.json` (Config, below). If it doesn't, write it now, as st-dev-setup's Configure Auto-build step says.
3. **The working tree is clean.** Uncommitted changes belong to work in flight; ask the customer what to do with them. Auto-build refuses to start without a clean tree.

Then show the plan: run the script with `--plan`, and tell the customer in two or three lines which tasks it will work, in order, what step each is at, which need an answer from them, and which wait for them in `planning`. If many are waiting, offer to go through those first, with the st-intake skill: a run can't work them.

Start the run from the customer's terminal, not from inside this session: it runs for hours, and the agent's own command timeout would cut it short. The script is in this skill's folder, in whichever agent folder this project uses:

```sh
python3 .claude/skills/st-auto-build/scripts/auto-build.py
python3 .agents/skills/st-auto-build/scripts/auto-build.py
python3 .kiro/skills/st-auto-build/scripts/auto-build.py
```

Options:

| Option | Does |
| --- | --- |
| `--plan` | Print each task's next step and exit, changing nothing |
| `--max-tasks N` | Stop after N tasks are finished |
| `--max-steps N` | Stop after N steps |
| `--max-minutes N` | Stop at the first step boundary after N minutes |
| `--step-minutes N` | Stop a step that runs longer than N minutes (default 90) |
| `--agent claude\|codex\|kiro` | Which agent to run, if more than one is installed |
| `--trust-all` | Let sessions do anything, with no permission checks; only inside a container or VM |

It stops between steps, never mid-step, so stopping loses nothing: every step ends in a pushed commit. The next run starts from the files.

While it runs, it keeps the computer from sleeping and the screen from locking: with `caffeinate` on macOS, and `systemd-inhibit` on Linux, where closing a laptop's lid doesn't suspend it either. Either lets go when the run ends, even if it's killed. On other systems, set the computer not to sleep for the run. On macOS, a review or finish step, and a deploy, first wait while the screen is locked, since native UI tests and building an installer need it unlocked; the run prints that it's waiting.

**Without the script,** run the same steps by hand: in a fresh session for each step, find the task and step as Choosing the Next Step says, and run that step's skill. The customer is there, so ask as the skill says rather than following the unattended rules.

## Config

`.steel-thread/config.json` is the customer's file. The installer never creates or replaces it.

```json
{
  "deploy": "./scripts/release.sh",
  "allow": ["npm test", "npm run lint", "npx prettier --check"],
  "push": true
}
```

| Key | Meaning |
| --- | --- |
| `deploy` | The command that ships a finished feature, run with the shell from the project root. The customer's own, such as a release script. Leave it out to skip deploys. Setting it is the customer's standing approval to run it after every finished feature. |
| `allow` | The commands step sessions may run, besides reading and editing files and committing: every command TESTING.md lists, and any build or format command a change needs. Each entry allows that command with any arguments. |
| `tasks` | The system the project keeps its tasks in, if it isn't `docs/TASKS.md`. Its format is in `other-task-systems.md` in the st-tasks skill's folder. `allow` then also needs the commands that list and change those tasks. |
| `push` | `false` when CONTEXT.md says never to push the branch auto-build works on. Default `true`. |

The script passes the deploy step `ST_TASK` (the task ID) and `ST_COMMIT` (the commit it deploys) in the environment.

## Permissions

A step session has nobody to approve its actions, so the script grants only what a step needs, up front, with the agent's own options:

- **Always:** read and edit files in the project; `git add`, `commit`, `status`, `diff`, `log`, `show`; and starting a reviewer (a subagent, or the agent's own CLI).
- **From the config:** the commands in `allow`.
- **Never:** pushing and deploying. The script does both, after checking the step.

How each agent is run:

- **Claude Code:** non-interactive, accepting edits, with an allowed-tools list built from the above.
- **Codex CLI:** non-interactive in its workspace-write sandbox, with `.git` made writable so sessions can commit. Codex has no per-command list: the sandbox is the boundary, writes stay in the project, and the network is off. A reviewer CLI can't reach the network there, so reviews fall back as `.steel-thread/framework/reviews.md` says.
- **Kiro CLI:** needs `--trust-all`; it has no command list narrow enough for an unattended shell. Its flags are not yet confirmed.

`--trust-all` turns every check off, for a run in a container or VM. The script warns before using it.

## Choosing the Next Step

The script and a by-hand run choose the same way, from files alone.

**The task.** In the current milestone of the task list (in TASKS.md, the first heading without ✓; in another system, the first with an unfinished task), the first `in progress` task, or else the first in `planning` that a run may work, below. Skip `awaiting test`, `done`, and `dropped`, and any task that needs the customer: its Notes say `Needs you:`, or an older list still has it `blocked`. Finish a task, to `done` or `awaiting test`, before starting the next; a task that comes to need the customer is left for them, keeping its status, and the next task starts. Nothing else tests that: once the mark is gone, the task is worked again.

**The status alone says whether a run may build a task.** `in progress` is the customer's yes, even when its intake or prototype is still a Draft. In `planning`, a run works a task only to:

- **assess it,** when nobody has: it has no intake, prototype, spec, or design, and its Notes say neither `Assessed:` nor `No spec`; or
- **build a prototype that was asked for:** its README has no Answer yet.

It skips every other task there: one with a Draft intake or a prototype to try, and one the customer put back. Moving the task to `in progress` is all they have to do; the next run picks it up. The plan and the report list these tasks, with what each waits for.

**The step,** from the task's Notes and its work entry, `docs/work/T-NNN-*/`. The first row that matches:

| State | Step | What the session does |
| --- | --- | --- |
| Design Approved, Complex, its `slices:` more than two, no Approved slicing plan | `slice` | st-slice |
| Approved slicing plan with slices not Done | `build` | The next slice, with st-verify's Each slice |
| Design Approved, Notes say `finish next` | `finish` | st-verify's Finish the task |
| Design Approved, Notes say `review next`, or every slice Done | `review` | st-verify's After the last slice |
| Design Approved | `build` | The whole design, or the next slice, with st-verify's Each slice |
| A design that isn't Approved | `design` | st-design |
| A Draft prototype with no Answer | `prototype` | Development.md's Prototype step |
| Spec Approved | `design` | st-design |
| A spec that isn't Approved | `spec` | st-spec |
| Notes start `No spec: Trivial` | `trivial` | Trivial Changes in development.md |
| Notes start `No spec` | `design` | st-design |
| Anything else | `assess` | Assess its complexity, then draft its intake, spec it, or make it |

## Running One Step

The prompt names the step and the task. Nobody is watching this session, and nobody will answer a question. Run that one step and end.

- **Start fresh.** Read what the step's skill says to read, and the task's Notes. Nothing else from earlier steps is in your context, and nothing needs to be.
- **Check what the step relies on first,** as Check Before You Start in development.md says. The customer may have moved the task or changed its files since the last step, and the script goes by the status, the documents' `status:` lines, and Notes, without judging what they say. If something is missing or no longer holds, do that instead of the step you were given, set Notes to match, and end.
- **Do only this step.** When it is done, don't start the next one: the next session does.
- **Set the next step in Notes,** with the st-tasks skill, so the next session finds it. Outside TASKS.md it goes on the `Agent:` line, and the rest of Notes is for the customer: keep it true, in plain words, as Writing Notes for the Customer there says. The steps are `Design approved; code next`, `Slice 2 of 3 done; slice 3 next`, `Code done; review next`, `Review READY; finish next`.
- **Commit, and don't push.** Commit as Commits in development.md says; auto-build pushes after checking the step. Leave the working tree clean: a step that ends with uncommitted changes stops the run. So does one that neither commits nor changes the task.
- **End with one line:** `AUTO-BUILD: <what this step produced>`, such as `AUTO-BUILD: T-014 spec Approved; the review tightened two rules.` The script prints it.

### Each step

**Before a `build`, `review`, or `finish` step,** see whether the customer sent the task back from `awaiting test` or `done`. Go by its Notes: they still hold what a finished task's do, such as its checks, `Proposals waiting`, or its last code commit, and no next step such as `review next`, `finish next`, `Slice …`, or `Bugs …`. That means it isn't right. Read their comments since then, add what they say is wrong to `bugs.md`, in their words, and set Notes to `Bugs from testing; N left in bugs.md`, so that no later step takes it as sent back again. If neither says, mark the task as needing the customer with the st-tasks skill, asking what is wrong, and end; never finish it again unchanged.

Then check the work entry for a `bugs.md`. If it has unticked items, this step is to sort and fix those instead, as Bugs from the Customer in the st-verify skill says. When none is left, set Notes to `Bugs fixed; review next`, and end; the review is the next session's. An item only the customer can settle is asked like any other question, below.

- **assess:** assess the task's complexity by Rigor Levels in development.md. Record it in Notes, on the `Agent:` line where there is one, as `Assessed: <level>, <why>`, before the next step, unless `No spec` below says it. If the task is in `planning` and has nothing for the customer to settle, move it to `in progress` (Moving a Task in the st-tasks skill). Trivial: make the change as Trivial Changes says, commit it, and mark the task done with the st-tasks skill. No change users would notice: write `No spec: <why>` in Notes and end. A new feature or a fuzzy idea in `planning`, by development.md's Intake step: draft the intake as Without the customer in the st-intake skill says, leave the task in `planning`, and end. Never settle it yourself. Otherwise write the spec, as `spec` below: a task the customer moved to `in progress` has their yes, so it needs no intake first.
- **spec:** st-spec, with its review. A Draft intake or prototype Answer of a task that is `in progress` is accepted as it stands: use your recommendation for what it leaves unsettled, list those under Assumptions, and set it to `Complete`. When it is Approved, set Notes to `Spec approved; design next`. If it needs a prototype, leave the spec Draft, write the prototype's README with its Question, set Notes to `Spec drafted; prototype next`, set the task to `planning` if the customer has to judge the prototype, and end. Split tasks, new CONTEXT.md terms, and DECISIONS.md entries the spec proposes are queued (below); spec the part that keeps this task's ID.
- **prototype:** build it as development.md's Prototype step says, and write its Answer. If it is a technical one, or the task is `in progress`, which accepts your Answer, set it to `Complete` and Notes to `Prototype complete; spec next`. Never move the task: one in `planning` may have been put back. If it is the customer's to settle and the task is in `planning`, leave it a Draft, set Notes to `Prototype ready for the customer to try; spec next`, leave the task in `planning`, and ask them to try it, as Ask for the yes in the st-tasks skill says, with the file to open. Then end.
- **design:** st-design, with its review passes. At Complex rigor, its frontmatter's `slices:` field gives the number of slices §12 lays out.
- **slice:** st-slice, with its review.
- **build:** st-verify's Each slice, for one slice, or for the whole design if it has no slicing plan. After the last one, set Notes to `Code done; review next`.
- **review:** st-verify's After the last slice: validate against the spec and design, then review the diff until READY. Set Notes to `Review READY; finish next`.
- **finish:** st-verify's Finish the task. Its one approval is queued (below), not asked; mark the task as that section says.
- **trivial:** Trivial Changes in development.md, then mark the task done with the st-tasks skill.

### When a skill says to ask the customer

Settle it by what the question is:

- **Critical input or a high-judgment decision** (Who Decides in development.md), a finding `.steel-thread/framework/reviews.md` sends to the customer, a spec mismatch users would notice, or an action the permissions refused: ask the customer, and leave the task for them. Mark the question in the document it belongs to, `[NEEDS DECISION: <question>]`, and add a `Blocked:` line, as st-spec-all does. Finish everything that doesn't depend on it. Mark the task as needing the customer with the st-tasks skill, with the question and your recommendation in Notes after `Needs you:`, in terms of what changes for the customer and their users. Commit, and end.
- **An approval of something you propose:** a DECISIONS.md entry, a CONTEXT.md term, a PRD.md change, a BACKLOG.md row, a new task, or a split: queue it for the customer (Pending Approvals, below) and keep going. None of these change the code, so the work doesn't wait for them.
- **Something to tell the customer,** such as a new pattern or a decision you made: put it in the commit message and your `AUTO-BUILD:` line.

## Pending Approvals

What an unattended step proposes waits where the customer already answers questions. If the task system has comments, that is a comment on the task it came from. If it has none, as in TASKS.md, it is `docs/pending-approvals.md`.

**Write each proposal to make sense on its own,** since the customer hasn't seen the work:

1. In plain words: what it is, what a yes changes, and your recommendation with its reason. Explain a decision or a rule instead of citing only its number.
2. Last, after a line that says `Exact text:`, what goes into the file, in full, or a new task's title, milestone, and description. The customer approves it as written.

**As comments:** put one proposal in each, asked as Asking the customer in `other-task-systems.md` in the st-tasks skill's folder says. In a shell command, put the text in single quotes, with each apostrophe written as `'\''`: in double quotes, the shell runs whatever is in backticks.

A finished task leaves the customer's view, and its proposals with it. So a task that would be marked `done` with a proposal unanswered, from this step or an earlier one, is marked `awaiting test` instead. While a task is `awaiting test` with any unanswered, its Notes tell the customer how many there are, and the `Agent:` line starts `Proposals waiting`, which the report and the st-whats-next skill look for.

**In the file:** create it from `pending-approvals-template.md` in this skill's folder when the first proposal is queued, with one section per task and one checkbox per proposal.

**To settle them,** when the st-whats-next skill sends the customer here:

1. Read the file, if there is one, and the comments of each task whose Notes say `Proposals waiting`. A comment the customer has answered is settled by that answer; if the answer is a question, reply to it.
2. Show the rest in one message, grouped by task, each with your recommendation. When the customer answers one here instead of on its task, reply to its comment with what they decided, so the task holds the record.
3. Write the approved ones into their files, as each file's rules in `.steel-thread/framework/files/` say, and add approved tasks with the st-tasks skill.
4. Once all of a task's are settled, take `Proposals waiting` out of its Notes, and mark it `done` unless checks for its test pass remain. In the file, remove its section, and delete the file once it has none.

Commit it all as `Settle pending approvals`.
