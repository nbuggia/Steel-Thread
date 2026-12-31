---
name: st-verify
description: The gates around writing a Simple or Complex task's code from its Approved design — tests first, a commit per slice, validation against the spec and design, the diff review — then finishing the task by applying the design's Lasting Changes, and marking it done once the customer's test pass succeeds. Use once a task's design is Approved and before writing its code, when resuming work on a slice, when asked to implement a planned change, when a task's code is done but its Lasting Changes aren't applied, or when the customer reports the results of a test pass or bugs they found testing a task.
---

This is the Tests and Code step and the Finish step of `.steel-thread/framework/development.md`. A Trivial change doesn't use this skill; follow Trivial Changes there. Start only from an Approved design, or an Approved slicing plan at Complex rigor.

Write the code your own way. This skill adds the checks before, between, and after. Work one slice at a time, or the whole design if it has no slicing plan, and read the sections of `docs/engineering/CONVENTIONS.md`, and the convention skills, for the areas the slice touches. Follow those rules and the patterns the surrounding code uses; a departure the design doesn't give a reason for goes in the commit message with one. Where the code you're following breaks a rule, follow the rule, not the code. A new pattern or exception the design doesn't list follows `.steel-thread/framework/files/conventions.md`: keep one way to do each job, tell the customer in one line, and add a Lasting Changes row.

## Each slice

1. **Tests first,** at the test points the design chose, each named for the behavior it proves, following Testing in development.md. Run them and confirm they fail for the right reason. For a bug, the reproduction from its diagnosis is the first test.
2. **Code until they pass,** then run the checks TESTING.md lists for the areas the slice touches. Don't re-run a check on code that hasn't changed since it passed.
3. **Spec coverage:** every spec rule the slice covers has a test whose name states it, or a manual test.
4. **Commit the slice,** following Commits in development.md, then update the task's Notes with the next slice.
5. **Drift that changes a lasting fact,** such as a different component or boundary, a new practice, or a rejected alternative someone will propose again, gets a row in the design's Lasting Changes. Other drift goes only in the commit message.

## After the last slice

**Validate against the spec and design.** Run every suite TESTING.md lists, not only the checks for the areas the change touched, unless TESTING.md leaves one to CI. Name each suite you ran, and each you skipped with why, in the task's finish commit (step 6 of Finish the task). List every commitment: each spec rule, limit, edge case, and contract, and each design decision a reviewer would check, such as a boundary or a persisted format. For each one, confirm the code does it, from a passing test that exercises it or from the code path itself; a test's name alone is not proof. For each mismatch:

- **Fix the code** when the spec is right. That is yours to do.
- **Fix the spec** when the implementation found something better, or the rule was wrong. A change users would notice is a high-judgment decision: put every such mismatch to the customer in one message, with your recommendation. Revise the spec, and send it back through review only if a use case changed.

**Review the diff.** Use the st-crit skill, as a senior reviewer for this stack, on the change's whole diff against its base, with the spec and design. Fix what it finds with the smallest change that resolves each finding, or settle it with the customer as above, re-run the checks for what changed, and commit the fixes, following Commits in development.md. Then run a follow-up pass on the diff of the fixes alone, with the findings. Repeat until the verdict is READY, at most three passes, as Passes in `.steel-thread/framework/reviews.md` says.

As each finding is resolved, append one line to `.steel-thread/review-log.md`, creating it if needed, so the customer can later see whether the review earns its cost. Record what happened, not whether it was worth it:

```
2026-11-03 · T-012 · MAJOR · No test for an empty vault · fixed
```

The outcome is one of `fixed` (the code or tests changed), `spec changed`, `rejected`, or `accepted risk`. A review with no findings gets one line with `CLEAN` in place of the severity, finding, and outcome. Ideas aren't logged until the task finishes; they go in the design's Reviewer Feedback table as IDEA rows, adding the table to a Simple design if it has none.

When the verdict is READY and no mismatch is open, finish the task.

## Finish the task

This is development.md's Finish step. **Skip when:** the task is Trivial, or has no work entry. A task with a work entry is not done until its design's Lasting Changes are applied. If its `bugs.md` has an unticked item, settle it first, as Bugs from the Customer below says.

1. **Apply the Lasting Changes.** Write each row of the design's Lasting Changes into the document it names, describing what was actually built. Create what doesn't exist yet: CONTRACTS.md from st-dev-setup's `contracts-template.md`, or the feature's PRD section in the format `.steel-thread/framework/files/prd.md` gives. Nothing else from the planning docs needs saving: the spec's rules already live in the tests and manual tests you just validated, and the evidence is in the commit messages.
2. **Settle the leftovers.** Take every IDEA, Reviewer Idea, and open DEFER from the task's reviews through Leftovers in `.steel-thread/framework/reviews.md`, and log each outcome.
3. **Get one approval.** The engineering docs, CONVENTIONS.md included, are yours to update. PRD.md, BACKLOG.md, and DECISIONS.md are the customer's: propose all of this task's changes to them, the backlog ideas from step 2, and any row you'd drop, in one message. If there are none, don't ask. When st-auto-build runs this step unattended, queue them as Pending Approvals in that skill says, and go on.
4. **Check for links.** Search the project, outside `docs/work/`, `.steel-thread/`, and the agent's skills folder, for `docs/work` and this entry's folder name. Code, tests, lasting documents, and TASKS.md cite a task ID, D-NNN, FM-NNN, or commit instead.
5. **Queue the checks left for the customer,** if any (see below), in `docs/manual-tests/next-pass.md`, creating it from `next-pass-template.md` in this skill's folder if needed: one section for this task, one line per check.
6. **Mark the task** with the st-tasks skill: `awaiting test`, with the number of checks in Notes, if step 5 queued any; `awaiting test` too if a proposal queued for the customer has no answer yet, as Pending Approvals in the st-auto-build skill says; otherwise `done`, citing the task's last code commit, if the project uses version control, and the D- and FM- IDs the task added. Commit the lasting documents, next-pass.md, and TASKS.md (Commits in development.md).
7. **Tell the customer** in a few lines what changed in the lasting documents, each CONVENTIONS.md change among them, what went to BACKLOG.md, any bug tasks step 2 added, any suite you skipped and why, and which checks wait for their test pass. If they object to a CONVENTIONS.md change, propose a task to rework the code with the st-tasks skill. Then use the st-whats-next skill to recommend the next task.

The work entry stays in `docs/work/` as history.

### Checks left for the customer

Run every check you can before the task gets here. A check can wait for the customer's test pass only when you can't run it, such as a manual test or an automated test that needs their machine, devices, or accounts, or when TESTING.md or the customer says to leave it for their test pass. Waiting for a test pass never holds back the next task: the Lasting Changes are already applied, so the documents describe what was built, and the task closes when its checks pass.

## Record a Test Pass

When the customer reports what they ran, or ticks checks in next-pass.md, go through each task section in it:

- **Every check passed,** and the task's `bugs.md` has no unticked item: remove the section, and mark the task `done` with the st-tasks skill, citing its last code commit and the D- and FM- IDs it added. If its Notes say `Proposals waiting`, leave it `awaiting test` until those are settled.
- **A check failed:** the task's code has a bug. Remove the checks that passed, set the task to `in progress` with the failure in Notes, and fix it as a bug (Bugs in development.md), assessed and reviewed like any other, inside the same task and work entry. Then set the task back to `awaiting test` with today's date; the failed check stays queued for the next pass.
- **A check wasn't run:** leave it.
- **They moved the task themselves:** to `done` means it passed, so remove its section. Out of `awaiting test` and back to `in progress` means it isn't right: read their comments and `bugs.md` for what is wrong, and ask on the task if neither says.
- **They found something no check covers:** add it to the task's `bugs.md`, and settle it as Bugs from the Customer says.

Delete next-pass.md once it has no sections. Commit it with TASKS.md, and say in one line which tasks closed and which reopened.

## Bugs from the Customer

What the customer finds using a task's build goes in its work entry's `bugs.md`, in the format Notes and Bug Lists in `.steel-thread/framework/docs-layout.md` gives. They may write it themselves, or tell you: then add one item per problem, in their words, before fixing any. If the task was `awaiting test`, set it to `in progress` with the st-tasks skill, with `Bugs from testing; N left in bugs.md` in Notes.

Sort every unticked item before you fix one, since two may share a cause, and tell the customer in a few lines how you sorted them:

- **A bug:** the product doesn't do what the spec or an existing promise says, or is plainly broken. Fix it inside this task, as Bugs in development.md says, with its complexity assessed on its own.
- **A change to what was specced:** the build matches the spec, and the customer now wants something else. If it is small and serves this task's purpose, change the spec's rule first, then the code. Otherwise propose a task for it.
- **A new idea:** propose it for BACKLOG.md.

When you can't tell a bug from a change, check the spec, not the code. An item you can't reproduce or would turn down is the customer's to settle: say what you tried or why, and leave it unticked until they answer.

Tick an item, and add its outcome after an arrow, only when one of these is true:

- `→ fixed`: a test or a check you ran shows it. If only a person can judge the fix, also queue a check in next-pass.md.
- `→ T-NNN`: it is now that task.
- `→ backlog` or `→ not picked`: the customer decided on the idea.
- `→ proposed`: only in an unattended step, once the task or backlog row is queued as Pending Approvals in the st-auto-build skill says.
- `→ won't fix: <why>`: the customer agreed.

Commit each fix with its ticked item. When no item is unticked, review the fixes' diff as After the last slice says, unless all of them were Trivial. If the task's Lasting Changes were already applied, correct any the fixes made wrong, then mark the task again as step 6 of Finish the task says. Otherwise carry on from where the task was.
