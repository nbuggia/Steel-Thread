---
name: st-whats-next
description: Recommend the single most valuable next step and give the customer what they need to start it. Sets up a new project one step at a time (objective, context, stack, milestones), and for an established project rebuilds where they left off and what to do next. Use when starting or resuming work, or when the customer asks what's next.
---

One job: recommend the single most valuable next step, and give the customer everything they need to start it right away. One recommendation, not a menu. Offer at most one alternative, and only when it is a real contender.

The customer's files live in `docs/`: PRD.md, CONTEXT.md, TASKS.md, BACKLOG.md, DECISIONS.md, and `engineering/CONVENTIONS.md`. Steel Thread's working files live in `.steel-thread/`. Starter files are in `.steel-thread/framework/templates/`, and the format and rules for each are in `.steel-thread/framework/files/` — read a file's rules before writing it.

## Step 1 — Read the state

Read the objective, `docs/CONTEXT.md`, `docs/TASKS.md` from the current milestone onward (skipping milestones marked ✓), the headings of `docs/DECISIONS.md` and the full entries for any Active decision that touches the work in flight, and the recent git log and uncommitted changes, including changes to `docs/`. Skip what this session has already read. Never ask the customer for something these files already answer.

If there is no objective or no CONTEXT.md, first look for one the project already has, as `files/prd.md` and `files/context.md` describe, and point to it.

Then find the first row that matches. A skipped objective counts as done, unless the customer asked for one:

| State | Next step |
| --- | --- |
| No objective | Setup: create the objective |
| No CONTEXT.md | Setup: capture context |
| No `docs/engineering/ARCHITECTURE.md` | Setup: tailor development |
| TASKS.md has no milestones | Setup: plan milestones and first tasks |
| The customer says the direction has changed | Reframe |
| The current task's code is finished, and it has a work entry | Finish the task |
| Tasks in the current milestone need an answer from the customer | Answer the open questions |
| The current task is in `planning`, and its intake is a Draft or its prototype waits for the customer | Settle the intake or prototype |
| `docs/pending-approvals.md` exists, or an unfinished task's Notes say `Proposals waiting` | Settle pending approvals |
| Tasks await a test pass, and either the current milestone has no other work left, three or more are waiting, or one has waited a week | Run the test pass |
| Planning or in-progress tasks in the current milestone | Resume |
| Every task in the current milestone is done or dropped | Close the milestone |
| Every milestone is done | Check against Done Means |

## Setup steps

A new project is set up one step at a time. Each step is a short conversation that produces one file. When a step is done, say what's next and offer to keep going: "The objective is written. Next is the project vocabulary — about five minutes. Keep going, or start working and do it later?"

In an existing project, read before you ask: the README, the docs, the code's structure, and recent version-control history. Draft each file from what they show, and interview only for what they can't answer — usually the outcome, done means, and not doing.

Use the st-elevate skill for every interview. Propose what you've captured before writing it: "Here's what I've got — does this look right before I write it?" One-tap approval. Never write placeholder text — if a section has nothing yet, leave it out.

### Create the objective

Say: "Let's set this project up. First: what is it for? I'll ask a few questions." If the customer would rather not, write the skipped form (see `files/prd.md`) and move to the next step.

Interview, in order:

1. **Outcome** — what does the product do, for whom, and why does it matter? Push for specificity. "A note-taking app" is not specific enough. "A Markdown editor that keeps one vault in sync across a writer's machines, with no server" is.
2. **Done means** — how will we know it's finished? Testable criteria, not activities.
3. **Not doing** — what is explicitly out of scope? Get at least two items. If the customer can't name any, the project isn't scoped yet — say so.
4. **Constraints** — deadlines, platforms, budgets, anything that cannot change.

Write `docs/PRD.md` from the template. Feature sections come later, as tasks close. At the same time, create whichever of these don't exist yet, from the templates: `docs/DECISIONS.md`, and `.steel-thread/customizations.md`. Never overwrite a file that exists.

If `docs/OBJECTIVE.md` exists from an older install, propose moving its sections into the PRD instead of interviewing (see `files/prd.md`).

Log any hard-to-reverse choice the interview surfaced in DECISIONS.md, with approval.

### Capture context

1. **Vocabulary** — what terms does the product's domain define? Which names should the code and the conversation share? What would someone get wrong without context, and what aliases should be avoided?
2. **Never do** — what should the agent never do on this project? What would be a serious mistake: a branch to never push to, data to never touch, a command to never run?

Write `docs/CONTEXT.md` from the template. For a small project, the customer may skip this — then write CONTEXT.md with just a Vocabulary heading, so this step isn't offered again, and fill it in as terms come up.

### Tailor development

Use the st-dev-setup skill. It learns the stack from the code, or from the objective's constraints for a new project, writes the engineering docs, and adapts the development process to the stack. Say why before starting: "This is a Tauri app, so I'll fit the design and test process to Rust, the WebView, and your targets. About ten minutes, mostly reading code."

### Plan milestones and first tasks

If the project shows signs of a task system already in use, such as issues cited in commits or a tasks file, ask once whether Steel Thread should keep its tasks there instead of in `docs/TASKS.md`: "You already track work in GitHub Issues. Should I keep our tasks there, or in a file in this repo?" If there, set it up as `other-task-systems.md` in the st-tasks skill's folder says.

Propose milestones based on the objective: typically one milestone per release of the product, each ending in something users can run. The first tasks are usually the first release's features, each starting with an intake (see `.steel-thread/framework/development.md`).

"Based on the objective, I'd suggest three releases — [names]. Does that feel right, or should we adjust?"

Then propose the first few tasks for the first milestone only. Later milestones get tasks when they start. Write what the customer approves with the st-tasks skill.

When setup is complete, go straight to Resume and recommend the first task.

## Reframe

When the customer says the direction, scope, or definition of done has changed:

- Run the objective interview again, focused on what changed — not what you already know
- Propose edits to the objective rather than rewriting it
- Log the change in DECISIONS.md, superseding earlier decisions it overturns
- Do not reset TASKS.md. Propose new milestones or tasks the new direction needs, through the st-tasks skill, and flag open tasks that no longer serve the objective
- Then continue with Resume

## Resume

This is the moment the customer would otherwise spend reconstructing where they were. Do that work for them.

### Rebuild where they left off

1. Start from the current task in TASKS.md and its Notes, its slicing plan, `bugs.md`, or `intake.md` if it has one, and the recent git log. Unticked items in `bugs.md` are the next step: use Bugs from the Customer in the st-verify skill.
2. Read the Active decisions that touch that task.
3. Open the actual files the in-flight work lives in, and check for uncommitted changes. Files may have changed outside the session.
4. If the Notes and the files disagree, trust the files, say so, and correct the Notes: "T-002's Notes say calculate_window() has no logic, but it's half written — the frost offset is done, the crop lookup isn't."

### Choose the next step

Default to the current task, as the st-tasks skill defines it: the first task in the current milestone that is in progress, or else in planning. Recommend something else only when it is clearly better, and say why in one sentence:

- **Work is half done** — finishing it beats starting something new
- **A question can be settled now** — if a task needs the customer to decide something and the objective or existing decisions already point to the answer, propose making it
- **Something higher priority can go on again** — a high task further down that is now workable
- **The task list has stopped making sense** — if it is long, tangled, or drifting from the objective, recommend stepping back to reprioritize instead

### Present it

Keep it short enough to read in thirty seconds. Use this shape, leaving out any line with nothing in it:

"**Where you left off:** T-002 Write planting window calculator.
**Done so far:** the frost offset — `calculate_window()` in src/window.py returns the right start date.
**Still to do:** the crop lookup, and the end of the window.
**Keep in mind:** D-002 — US zip codes only. Open question from last time: should the window clip at the first fall frost?
**Next step:** add the crop lookup table to src/window.py. That's the smallest piece that gets a real answer out of the function.

Want to start there?"

The next step must be concrete and small enough to start immediately — a specific file, function, section, or question. Not "continue working on T-002."

## Finish the task

A task's code is finished. Say so in one line, "T-014's code is done, so the next step is finishing it — applying its design's Lasting Changes to the docs," and use the st-verify skill: it validates the code and reviews the diff first if that hasn't happened yet. Then come back to Choose the next step.

## Answer the open questions

Tasks are waiting on the customer, often parked by an st-auto-build run. For each task in the current milestone whose Notes say `Needs you:`, or whose status is still `blocked` or one mapped to it, read its Notes and open its work entry's documents by path for their `[NEEDS DECISION]` markers and `Blocked:` lines. Resolve them all in one st-elevate session, grouped by task, each with your recommendation, asking first the questions whose answers settle the most. Put each one in terms of what changes for the customer and their users.

Move each answer into its document, with a `Why:` line, remove the marker, and take out the task's mark with the st-tasks skill, as Mark a task as needing the customer there says. Commit it all. Then come back to Choose the next step, or offer another st-auto-build run if the customer uses it.

## Settle the intake or prototype

The next step is the customer's: the task stays in `planning` until they settle it. Look at the milestone's other planning tasks too, and say how many are waiting the same way, since each one is work st-auto-build can't do until then.

- **A Draft intake,** or a `notes.md` with no spec yet: use the st-intake skill to pick it up where it stands. Say where the idea is and what is left: "The offline mode idea is mostly there; what's left is whether the first version syncs."
- **A Draft prototype with an Answer:** say what question it answers, how to open it, and which answer you recommend. When they settle it, bring the answer into the intake's Brief or the spec, and move the task to `in progress`.

## Settle pending approvals

An st-auto-build run queued proposals for the customer, as comments on their tasks or in `docs/pending-approvals.md`. `task_list.py --rows`, in the st-tasks skill's `scripts` folder, shows the Notes of every milestone's unfinished tasks. Say how many proposals, for which tasks, and use Pending Approvals in the st-auto-build skill to settle them in one message.

## Run the test pass

Checks have piled up in `docs/manual-tests/next-pass.md`, or nothing else in the milestone can move until they run. First look in each waiting task's work entry for a `bugs.md` with unticked items: the customer has already found something, so settle those first, with Bugs from the Customer in the st-verify skill. Then say how many tasks and checks are waiting and roughly how long they'll take, and offer to walk the customer through them: "Three tasks are waiting on your test pass — 7 checks, about 15 minutes. Want to run them now?" If they'd rather keep going, recommend the next task instead. Tell them that anything else they notice goes in the task's `bugs.md`, typed in themselves or told to you. When they report back, use Record a Test Pass in the st-verify skill.

## Close the milestone

Every task in the current milestone is done or dropped.

- Summarize what the milestone produced, in two or three lines
- Mark the milestone complete with the st-tasks skill
- Propose the next milestone. If `docs/BACKLOG.md` has Next rows, offer to plan the next release from them, with the st-spec skill. Otherwise propose the first few tasks for the next milestone, with the st-tasks skill

## Check against Done Means

Every milestone is done. Go through each Done Means criterion in the objective, or the success criteria of the file it points to, and say whether the work meets it, with evidence. If there are no criteria, summarize what the project produced instead. Then recommend one of: a new milestone for what is missing, or calling the project done.

## After the recommendation

If the customer picks something else, that's their call — help them start it, and set that task to `in progress` with the st-tasks skill, unless its intake or a prototype is still a Draft: that is settled first.
