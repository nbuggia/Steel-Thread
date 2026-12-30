---
name: st-tasks
description: Add, start, finish, reorder, and plan tasks and milestones in the project's task list - docs/TASKS.md, or the task system the project already uses. Use whenever the task list changes — another skill or the conversation produced work to track, a task's status changed, a milestone starts or ends — or when the customer asks to see, add, or reprioritize tasks.
---

TASKS.md is the project's plan: milestones in order, and tasks in priority order within them. It lives at `docs/TASKS.md`. Every change to it goes through this skill, so the format stays exact for the session start and the other skills that read it. If it does not exist, create it from `.steel-thread/framework/templates/TASKS.md`.

**If `.steel-thread/config.json` has a `tasks` setting,** the project keeps its tasks in another system instead. Read `other-task-systems.md` in this skill's folder before changing anything: it says which of the rules below still hold. Read it too when the customer wants to use such a system.

## Format

```markdown
# Tasks

## Milestone 1 — Data ✓ 2026-10-03

| ID | Task | Priority | Status | Notes |
| --- | --- | --- | --- | --- |
| T-001 | Import frost date table | high | done 2026-10-03 | a41c9e2 · D-002 |

## Milestone 2 — CLI

| ID | Task | Priority | Status | Notes |
| --- | --- | --- | --- | --- |
| T-002 | Write planting window calculator | high | in progress | Frost offset done; crop lookup next. |
| T-004 | Print the window as a calendar | high | awaiting test 2026-10-09 | 2 checks in docs/manual-tests/next-pass.md |
| T-003 | Add --zip flag | medium | open | Needs you: should it take non-US postal codes too? I recommend US only. |
| T-005 | Add --json output | low | open | |
```

- A milestone is a heading, `## Milestone N — Name`, followed by its table. The current milestone is the first one without a ✓.
- Each task is one row, in priority order. Priority is high, medium, or low.
- IDs are `T-` plus three digits. A new task takes the highest existing ID plus one. IDs are never reused or changed, so other files can cite a task by ID even after its title changes.
- Notes are one short phrase. Anything longer belongs in the task's work entry. Never put a `|` in a cell; write `\|` if one is unavoidable.

### Status

Status is exactly one of these values:

| Status | Meaning | Notes hold |
| --- | --- | --- |
| `open` | Not started, or still being planned: its intake or a prototype is Open | Nothing, or what it needs first, such as the intake or prototype to close. The st-spec-all skill writes `Spec approved; design next`, or for a task that needs none `No spec: Trivial, <criterion>` or `No spec: <why>`, and reads the `No spec` prefix on its next run. |
| `in progress` | Being worked on, with any intake and prototype it has Closed | What is in progress, such as the slice. The st-auto-build skill writes the next step, such as `Code done; review next`, and reads `review next` and `finish next`. |
| `awaiting test YYYY-MM-DD` | Code done, reviewed, and its Lasting Changes applied; only checks left for the customer's test pass, or proposals waiting for their answer, remain. The date is when it started waiting. | How many checks, in `docs/manual-tests/next-pass.md`, and `Proposals waiting` while any has no answer |
| `done YYYY-MM-DD` | Finished | The task's last code commit, if the project uses version control, and any D- and FM- IDs it added. Never a path into `docs/work/`. |
| `dropped YYYY-MM-DD` | No longer matters | Why |

### Needing the Customer

**It is not a status.** A task can need the customer at any point, and a status for it would hide how far the task has got. The task stays `open` or `in progress`, and its Notes say what it needs, after the words `Needs you:`. In TASKS.md the cell starts with them, and in another system a line does.

- **It means the work has stopped.** The skills and scripts skip an `open` or `in progress` task that says it, so write it only when nothing more can be done without the customer. For something they can answer later, use other words, such as `Needs your approval when it is built:`.
- **Never for an intake or a prototype to close.** Its own file says that it waits, and closing it is all the customer has to do; a mark here would keep the task skipped after that. Say it as `To close:` instead.
- **Keep the question on that line,** and take it out once the answer is in, or the task stays skipped.
- **An older list may still say `blocked`.** The scripts read it as `open`, needing what its Notes say. When you next change that task, set it to `in progress` if its work had started and `open` if not, and write what it needs after `Needs you:`.

### Writing Notes for the Customer

The customer reads Notes in the task list, without having seen the work. Write them so they make sense on their own:

- **Start with what changes for people using the product,** or what is wrong today.
- **Then say what you need from the customer,** if anything: the decision itself, not only where it is written. Start the line with `Needs you:` when the task can't go on without it, and with `To close:` when it is an intake or a prototype to close (Needing the Customer).
- **Use plain words.** Leave out rigor levels and step names, and explain a decision or a rule instead of citing only its number.
- **Put the agent's next step last,** on a line of its own that starts `Agent:`. That line is for the next session and the scripts, so phrases such as `Code done; review next` or `No spec: internal refactor` go there, and so do a finished task's commit and decision IDs.

A cell in TASKS.md has room for one phrase and no lines, so there Notes hold only what the table above says, without `Agent:`. In another task system, the field has room for all of it, in one to four sentences:

```text
"Show in Files" opens the side panel even when you chose to have the file list open as a popup. It will open the popup instead, on that file's row.
Needs your approval: this reverses the earlier decision that it always opens the side panel.
Agent: Code done; review next
```

The current task is the first row in the current milestone that is `in progress`, or else the first that is `open`. Tasks that need the customer or are awaiting test are skipped: neither has work the agent can do.

## Changes

Adding tasks and milestones needs the customer's approval; ask in one line as the work comes up, never as a wrap-up list: "I noticed X needs doing — want me to add it?" Changing a task's status or Notes needs no approval, and neither does adding a bug task that meets the bar in Leftovers in `.steel-thread/framework/reviews.md`; tell the customer in the task's finish summary.

- **Add a task:** add its row to the milestone it serves, in priority order: after the open tasks of the same or higher priority, before lower ones, with status `open`. A task belongs to exactly one milestone. Before adding, check that no unfinished task already covers it.
- **Start a task:** set it to `in progress`, with what is in progress in Notes. Keep the very next step there as the work moves, since it is what a returning session resumes from.
  - **Not while its intake or a prototype is Open.** Shaping those is planning, so the task stays `open` until every one it has is Closed. If one is opened or reopened before the tech design starts, set the task back to `open`.
  - **A task that needs neither,** such as a simple bug fix, starts right away. The Intake and Prototype steps of `.steel-thread/framework/development.md` say which tasks need one; never add one only to pass this check.
- **Mark a task as needing the customer:** keep its status, and write what it needs in Notes after `Needs you:`, with your recommendation (Needing the Customer). **When they answer,** take that out, put the next step back, set a status that is still `blocked`, or one mapped to it, to `open` or `in progress`, and say which decision or event cleared it. An intake or a prototype waiting for the customer to close it gets no such mark: the task stays `open`, with what to close in Notes.
- **Wait for a test pass:** set it to `awaiting test` with today's date, when the st-verify skill leaves checks for the customer's test pass.
- **Finish a task:** set it to `done` with today's date, and replace Notes with what the task produced.
  - A task that has a work entry (`docs/work/T-NNN-*/`) is finished only once its design's Lasting Changes are applied, its test-pass checks have passed, the proposals in its comments are settled, and its `bugs.md`, if it has one, has no unticked item. If not, use the st-verify skill first, which comes back here.
  - A Trivial change (see Rigor Levels in development.md) needs no task; its commit is the record, so don't propose one. If it already has a task, that task is finished when its work is, as is any other task with no work entry.
- **Drop a task:** set it to `dropped` with today's date, and say why in Notes.
- **Reprioritize:** change the priority or move the row within its milestone. The customer can also reorder by editing the file; treat what they wrote as current.
- **Add a milestone:** propose it from the objective or the work ahead, with a one-line purpose: "It sounds like the next milestone is the 0.2 release — does that fit?" Give it tasks only when it starts. A milestone is usually a product release, planned from `docs/BACKLOG.md` (see the st-spec skill); when a backlog row becomes a task, delete the row in the same change.
- **Finish a milestone:** when every task in it is `done` or `dropped`, append ` ✓ YYYY-MM-DD` to its heading. A task awaiting test keeps its milestone open.

Never delete a row or move a task between milestones; the file is the full history.

## Older Format

Milestones used to be called phases. If headings in TASKS.md say `## Phase N — Name`, treat them as milestones, and change `Phase` to `Milestone` in all of them with your next change to the file. Keep the numbers, names, and ✓ dates.

Before the table format, tasks were checkbox lines (`- [ ] T-NNN Title · priority`) with indented detail lines. If TASKS.md still uses them, convert it before your first change, and show the customer the result for approval, since it is their file:

- `- [x] … · done YYYY-MM-DD` becomes `done YYYY-MM-DD`, or `dropped YYYY-MM-DD` if its detail line says it was dropped.
- `- [ ]` with a detail line describing work under way becomes `in progress`; otherwise `open`. A `Blocked:` line becomes Notes that start with `Needs you:`. A detail line that says the code is done and only the customer's tests are left becomes `awaiting test`, with its checks added to `docs/manual-tests/next-pass.md` (see the st-verify skill).
- Detail lines become Notes, shortened to one phrase.

## Reading It Back

When the customer asks to see the tasks, show the current milestone and the next one, not the finished ones. Lead with what is in progress, needs them, and is awaiting test. If the list is long, tangled, or drifting from the objective, say so and offer to step back and prioritize it together.
