---
name: st-spec-all
description: Go through every unfinished task in the project's task list and get each one's spec to Approved, building the prototypes the specs call for, so the work ahead is specified before coding starts. Assesses each task's complexity, decides which tasks need no spec, drafts an intake for each new idea, keeps going past anything only the customer can answer, and resolves all of those questions together at the end. Use when the customer wants every task specced, a release specified up front, or the spec backlog cleared.
---

Runs the Spec step of `.steel-thread/framework/development.md`, and the Intake and Prototype steps where they apply, for every unfinished task in turn. Each task's spec is written exactly as the st-spec skill writes one, with its review; this skill only decides the order, what to skip, and what to do when a task needs the customer, so one stuck task never stops the rest.

It stops at specs, with the intakes and prototypes behind them. Tech designs, code, and finishing tasks are not part of it.

## Step 1 — Build the queue

Run the queue script in this skill's folder, from the project root. The skill is installed in the folder of the agent this project uses, so the script is at whichever of these exists:

```sh
sh .claude/skills/st-spec-all/scripts/spec-queue.sh
sh .agents/skills/st-spec-all/scripts/spec-queue.sh
sh .kiro/skills/st-spec-all/scripts/spec-queue.sh
```

It reads the task list (`docs/TASKS.md`, or the system `.steel-thread/config.json` names) and each task's work folder, found by its task ID (opening by path, not searching `docs/work/`), and prints one row per unfinished task, in TASKS.md order, with an `action` column. Its header comment says what each column means. If you can't run it, build the same list by hand: the unfinished tasks of unfinished milestones, and for each one the `status:` line of its `intake.md`, `spec.md`, `design.md`, and `prototype/README.md`, and whether that README has an Answer.

The actions:

| Action | What this skill does |
| --- | --- |
| `assess` | Decide whether it needs a spec (step 2), then write it |
| `continue` | Pick up the Draft spec where it stands |
| `intake` | It is in `planning` with a Draft intake: skip it until step 4, where the customer settles it |
| `prototype` | Finish the prototype and write its Answer. If it is yours to settle, set it to `Complete` and write the spec |
| `try-prototype` | It is in `planning`, and its prototype has an Answer and waits for the customer: skip it until step 4 |
| `needs-you` | It can't go on without an answer from the customer: skip it until step 4, unless you can now answer it from the files |
| `done`, `no-spec`, `past-spec` | Nothing |

Tell the customer the plan in two or three lines: how many tasks will be specced, how many are already done or past their spec, and which need an answer from the customer or wait for them to settle an intake or prototype. Then start; the customer asked for the whole list, so don't ask before each task.

## Step 2 — Decide whether a task needs a spec

Assess the complexity of each `assess` task by Rigor Levels in `.steel-thread/framework/development.md`. Record it in Notes, on the `Agent:` line where there is one, as `Assessed: <level>, <why>`, unless `No spec` below says it. If the task is in `planning`, had never been assessed, has no intake or prototype, and needs neither, move it to `in progress`, as Moving a Task in the st-tasks skill says. Then apply the Spec step's skip rule:

- **Trivial:** it needs no spec, design, or work entry, and its development is the change and one commit. Keep the task; the customer added it, and it is finished when its commit is. Write `No spec: Trivial, <the criterion that decided it>` in its Notes with the st-tasks skill, such as `No spec: Trivial, one local edit`, and move on.
- **No change users would notice** (a refactor, an internal fix, a performance change with no visible effect): it needs no spec, but still gets a tech design. Write `No spec: <the reason>` in its Notes, such as `No spec: internal refactor`, and move on.
- **A new feature or a fuzzy idea** in `planning` with no intake, by the Intake step: draft one as Without the customer in the st-intake skill says, which leaves the task in `planning`, and move on. It gets its spec in step 4, once the customer has settled it.
- **Anything else** gets a spec.

Either way the `No spec` prefix makes the next run skip the task, and `Trivial` tells the development step to go straight to the change. Don't make the change here; this skill stops at specs.

When you can't tell what the task means from its title, its Notes, and the files, that is critical input: ask as step 3 says.

## Step 3 — Spec each task, in queue order

For each task, use the st-spec skill from its step 1, with these changes for working through a list:

- **Keep the status and Notes true.** When the spec is Approved, set Notes to `Spec approved; design next`, with the st-tasks skill. Leave a task that the customer put back in `planning` there: write its spec, since they asked for every task, but only they let agents build it.
- **Build on the specs ahead of it.** Earlier tasks in the queue may already have Approved specs that change the same area, and their code isn't written yet. Open each one that touches this task's area by its path, and add what it changes to Current Behavior, citing it: "After T-012: a new document's first save asks for a filename — T-012's spec, B.1." If an earlier spec is still blocked and this task depends on its answer, skip this task too; it comes back in step 4.
- **Don't stop for the customer.** Settle everything you can yourself, as st-spec says, and record each default you chose under Assumptions. When a gap is critical input or a high-judgment decision, mark it `[NEEDS DECISION: …]`, finish everything that doesn't depend on it, set the spec to `Blocked` with a `Blocked:` line, mark the task as needing the customer with the st-tasks skill, and go on to the next task.
- **Build the prototypes the specs call for,** in the same work entry, as development.md's Prototype step describes: the Question first, and the Answer when it is done. Settle a technical one yourself and finish the spec from it. Leave one that is the customer's to settle as a Draft, its spec too, set the task to `planning`, and go on to the next task; both come back in step 4.
- **Hold what needs the customer's approval for step 4:** new tasks from a split (write the spec for the part that keeps this task's ID and title meanwhile), DECISIONS.md entries a spec proposes, and new CONTEXT.md terms. Don't ask one at a time.
- **Review every spec** as st-spec's step 4 says, with a reviewer in a fresh context each time. Running many specs in one session is no reason to review your own.
- **Start each task fresh.** Read what st-spec's step 1 says to read for this task, not what you remember from the last one. Everything a task needs is in its files.
- **Commit each task when its spec is Approved or Blocked:** its spec, its intake or prototype, and TASKS.md, as Commits in development.md says, with a first line like `T-014: Spec first-save filename`. The customer can stop at any moment, and the next run of this skill picks up from the queue.

After each task, tell the customer in one line what it produced: "T-014: spec Approved; the review tightened two rules." or "T-015: needs you to say whether exports keep comments — I'll ask with the rest at the end."

## Step 4 — Resolve what's left with the customer

When the queue is through, gather everything that waits on the customer: each Draft intake and prototype, each blocked spec's `[NEEDS DECISION]` markers, the proposed splits, DECISIONS.md entries, and CONTEXT.md terms. Resolve them together in one st-elevate session, grouped by task, with your recommendation for each. Ask the questions whose answers settle the most first; one answer often settles several tasks.

Take the intakes and prototypes one at a time instead, since each needs the customer's full attention: go through an intake with the st-intake skill, and have them try a prototype. When they settle one, move its task to `in progress`, and write or finish its spec. They can leave any of them for later.

Then, for each task the answers settle: take out its `Needs you:` with the st-tasks skill, move each answer into the spec's rules with a `Why:` line, and finish the spec through its review. Add the approved new tasks with the st-tasks skill and spec them too. If an answer changes a spec that later specs built on, set those back to Draft, update them, and review the changed rules.

Run the queue script again. Anything still `assess`, `continue`, or `prototype` has been missed; finish it. Anything still `intake` or `try-prototype` is the customer's to settle when they're ready. Anything still `needs-you` waits, with what it needs in its Notes.

## Step 5 — Report

Keep it short enough to read in a minute:

- **Specs approved:** each task with its Summary's first sentence.
- **Prototypes:** each one's Question and Answer, in a line.
- **No spec needed:** each task with the reason, Trivial ones first.
- **In Planning, waiting for you:** each Draft intake and prototype, with what is left to settle.
- **Still needs you:** each task and what it needs.
- **Assumptions worth a look:** the defaults that change most what users would notice, at most five, so the customer can challenge them before code is written.

Then recommend the next step as the st-whats-next skill would: usually the tech design of the current task.
