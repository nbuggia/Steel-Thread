# Steel Thread Development Process

How to take a feature or a bug from idea to tested code. Read this before you change code: its Rigor Levels section decides how much of the process the change needs, and each step names the skill that runs it. You do not need it for questions or reading code.

This process is written for any stack. The st-dev-setup skill tailors this project's copy, and the development skills, to its languages and platforms. If `docs/engineering/ARCHITECTURE.md` does not exist yet, run it before the first feature.

The flow is:

```
intake (new or fuzzy ideas) → prototype (optional) → spec → tech design → slicing plan (complex designs only) → tests → code → close
```

Each step produces one document, and the next step reads it. Move through the steps on your own: a document's review is its gate, not the customer. The two exceptions come first, while the idea is still being shaped: the customer settles the intake, and any prototype of how something looks, feels, or behaves. Until both are Complete the task stays in `planning`. Moving it to `in progress` is the customer's yes to build it, and the spec starts then (Moving a Task in the st-tasks skill). When a step finishes, tell the customer in one line what it produced and keep going. Stop for the customer only as Who Decides below says.

Before you create a work entry, write a planning document, or finish a task, read `.steel-thread/framework/docs-layout.md`: where each document goes, the states a planning document moves through, and which lasting document holds what.

To run these steps for every task in the current milestone unattended, one fresh session per step, use the st-auto-build skill.

A step is skipped only when the task's rigor level or the rules below say so. When you skip one, say which and why: "This is a Simple fix, so no slicing plan."

## Check Before You Start

The customer can move a task to any status, and change its files, at any time. So before each step, check what the step relies on, whatever the task's status or Notes say:

1. **The documents before it are there and settled,** or were skipped for a reason that still holds, its complexity included.
2. **They still fit:** the code they describe, the objective, and the Active decisions haven't changed in a way that breaks them, and nothing the customer has since said on the task contradicts them.
3. **The work that is said to be done is done:** the code and the commits are there.

Do the first thing that is missing or no longer holds, and say so in one line. Check only what this step relies on; don't review earlier work again. Never move a task back because you'd have done it in another order: the customer's move stands, and you fill in what it skipped.

## Who Decides

Most choices along the way are yours. The test: could the customer's answer reasonably differ from your recommendation, for a reason you can't see in the code and the docs? If not, decide.

- **Decide and record:** names, where code lives, mechanisms, test shapes, and anything else you can choose well from the spec, the code, and CONVENTIONS.md. Record why in the document you're writing, or in the commit message. Don't ask, even when a task's Notes or a plan say to, unless the note gives a reason only the customer knows. Never write "ask the customer" into Notes or a plan for a choice like these.
- **Decide and tell:** an exception to a rule in CONVENTIONS.md, a change to a rule, a new pattern, or a new dependency. Keep one way to do each job, as `.steel-thread/framework/files/conventions.md` says. Tell the customer in one line, with the reason, and keep working. Add it to the design's Lasting Changes as a CONVENTIONS.md row, so it outlasts the session; it is written when the task finishes, and the finish summary lists it (the Finish step).
- **Ask, and stop that work:** a high-judgment decision, critical input, or settling an intake or a prototype that is the customer's to settle.
  - **A high-judgment decision:** behavior users would notice that the spec doesn't settle; anything reverting a commit can't undo, such as stored data, a persisted format, or a change outside the repo; a tradeoff the customer cares about with no clear winner; and anything outward-facing, such as publishing or sending a message. Pushing your own commits is not one: Commits says when to push.
  - **Critical input:** something only the customer has, such as a fact, an access, or an intent the spec leaves open, without which the next step would be a guess.

When you ask, ask one question, give your recommendation, and keep working on anything that does not depend on the answer. Put it in terms of what changes for the customer and their users, not how the code works.

## Rigor Levels

**Assess the complexity of every change before work starts: Trivial, Simple, or Complex.** This is its rigor level. The level decides which steps run and how heavy each one is, so a one-line fix doesn't pay for a feature's process. Set it once, at the start of the task, and tell the customer in one line which criterion decided it: "This is Trivial: one comparison, and a failing test proves the fix."

Assess how complex the work is, not how much of it there is: a long change can be Simple, and one line can be Complex. Go by what the change touches, never by how the request sounds. "Quick", "just", "polish", or a list of small tweaks still gets assessed, each tweak on its own; a batch that goes into one commit takes the level of its most complex tweak.

Check the Trivial criteria first; they need no file reads, except to check a product rule when the change might alter one. If the change isn't clearly Trivial, read `AGENTS.md`, `docs/engineering/ARCHITECTURE.md`, and `docs/engineering/CONTRACTS.md` before choosing between Simple and Complex.

| Rigor level | Criteria | Examples |
| --- | --- | --- |
| Trivial | All of these:<br>1. One local edit; nothing else depends on what it changes.<br>2. No product rule changes: nothing the PRD, CONTRACTS.md, an Active decision, or an existing test or manual test states. A bug fix that restores a rule is fine.<br>3. A mistake is visible on sight, or one test settles it. | A copy fix, a style value, a default. A wrong comparison in one function, with a failing test that reproduces the bug. |
| Simple | Anything that is not Trivial and hits no Complex trigger. | A save handler that skips a validation the other handlers apply. A new settings screen built from existing components and commands. |
| Complex | Any of these triggers:<br>1. **Not revertible:** it changes a persisted format or stored data, so reverting the commit can't undo it.<br>2. **Contract:** it adds or changes a promise in CONTRACTS.md, such as a file format, URL scheme, or public API.<br>3. **Structure:** it adds a component, a process or thread boundary, or a dependency, or moves a boundary in ARCHITECTURE.md.<br>4. **Risky ground:** it touches concurrency, security, or permissions.<br>5. **Not fully testable:** correctness depends on timing or on behavior invented as you go. | Adding a field to the persisted settings file. Builds already shipped wrote the old shape to disk, so reverting a commit can't undo it. |

- A close call is Simple. Choosing Complex names its trigger: "Complex: it adds a field to the settings file."
- **A change to a product rule is never Trivial, however small the edit.** It gets a task, and a spec that states the rule as it was and as it becomes. If it reverses a rule that was set on purpose, propose a DECISIONS.md entry too, so the old rule isn't restored by a later change.
- Following the pattern the surrounding code uses, and the rules in `docs/engineering/CONVENTIONS.md`, is a sign a change is Simple, not a requirement. A Trivial change always follows them; needing a new pattern means it isn't Trivial. In a new project, the first change in an area sets the pattern, as Who Decides says, rather than raising the level.
- A bug with more than one independent cause is more than one task. Assess each one.
- **Assess it again when the work shows the level was wrong,** in either direction, and say so: "This touches the export format, so it's Complex now." The steps the new level adds start from there. A Trivial change that grows gets a task and a work entry; a Simple design that grows is rewritten from the Complex template.

What each level runs:

|  | Trivial | Simple | Complex |
| --- | --- | --- | --- |
| Task in TASKS.md | None; the commit is the record | Yes | Yes |
| Work entry | None | Yes | Yes |
| Intake | None | For a new feature or a fuzzy idea | For a new feature or a fuzzy idea |
| Prototype | None | When the Prototype step calls for one | When the Prototype step calls for one |
| Spec | None | When users would notice the change | When users would notice the change |
| Bug diagnosis review | None; the failing test is the proof | Only when a failing test doesn't prove the cause | Always |
| Tech design | None | Simple template, no review pass | Complex template, reviewed until READY, at most three passes |
| Slicing plan | None | None; needing more than two slices is a reason to assess it again | When the design needs more than two slices |
| Tests and code | A bug's reproducing test, then the fix | Tests first, at the design's test points, then validate against the spec | Tests first, slice by slice, then validate against the spec |
| Diff review | None | st-crit on the diff until READY, at most three passes | st-crit on the diff until READY, at most three passes |
| Finish | None; the commit message records the cause and the test | Apply the design's Lasting Changes | Apply the design's Lasting Changes |

## Trivial Changes

A Trivial change skips every step below. For a bug, first write the reproducing test and confirm it fails. Make the change, run the checks TESTING.md lists for the area it touches, and commit it, following Commits below. It needs no task and no work entry; the commit is the record.

## Step 1 — Intake

**Produces:** `docs/work/T-NNN-<name>/intake.md`, a brief of the idea the customer has agreed to. **Run it when:** the task is a new feature, or an idea that is still fuzzy: who it is for, what it is worth, or what it includes isn't settled. **Skip when:** the task is a bug, a small change, or work users won't notice, or it already has a spec. Use the st-intake skill.

It is Complete when the customer says it is settled, or moves the task to `in progress`. Until then, no spec starts.

## Step 2 — Prototype (optional)

**Produces:** `docs/work/T-NNN-<name>/prototype/`. **Build one when:** the feature creates new UI; the feature is novel and the spec can't yet say how it should behave; a complex system has more than one plausible design approach; or a technical assumption needs proof before design, such as an OS behavior, a library's limits, or a performance ceiling. **Consider one when:** the feature changes existing UI. **Skip when:** there is no UI and every behavior and technical assumption is already settled.

A prototype answers a question, usually one the intake or a Draft spec raised. Its `README.md` starts like this:

```markdown
---
status: Draft
---

## Question

## Answer
```

Write the question before building it, and the answer when it is done. Then commit it, following Commits below. Who settles it depends on the question:

- **How something looks, feels, or behaves:** the customer. Write your recommended answer and why, leave it `Draft` with the task in `planning`, and ask them to try it: "Open this file and try both. I'd go with the second, because it keeps the list in view. Is that settled, or should I change something?" They settle it by saying so or by moving the task to `in progress`, which accepts your recommended answer. Rework it, and its Answer, until they do, then set it to `Complete`.
- **Whether something works technically,** such as an OS behavior, a library's limits, or performance: you. Write the Answer and set it to `Complete`. If the result changes what users would notice, tell the customer.

A Draft prototype with an Answer is waiting for the customer; one without an Answer is yours to finish. No spec is Approved while its task has a Draft prototype. If the answer changes a Complete intake's Brief, update the Brief with the customer when they settle the prototype. If the answer settles an approach for the whole product, not just this feature, propose a DECISIONS.md entry.

- **Keep it when it is done.** Never delete a prototype, or the options you didn't pick: they hold ideas worth coming back to.
- **Keep it out of the product's code.** Build it self-contained, inside its prototype folder, even when that means copying or stubbing parts of the product. Only when the question can't be answered outside the product's code, build it on its own branch, `prototype/T-NNN-<name>`, which is never merged, and name the branch in the README. Change the product's code on the main branch only when neither works, and ask the customer first.
- **UI prototypes:** a single self-contained HTML file. When the layout is uncertain, build two or three options side by side and recommend the one that best fits the Brief or the spec, saying why. Copy the chosen option's visible decisions (sizes, states, wording) into the spec's UI section.
- **Technical prototypes (spikes):** the smallest code that proves or disproves the assumption. It never becomes production code; the tech design cites its result.

## Step 3 — Spec

**Produces:** `docs/work/T-NNN-<name>/spec.md`, the behavior delta. **Skip when:** the task is Trivial, or the change does not alter anything the product's users would notice: a refactor, an internal fix, a performance change with no visible effect. Use the st-spec skill, or the st-spec-all skill to spec every unfinished task in one run. It starts from the Complete intake's Brief, if the task has an intake, and never while the task is in `planning`, unless the customer asked for that spec, as with st-spec-all. If writing it turns up a question for a prototype, it stays Draft until that prototype is Complete; when that is the customer's to settle, the task goes back to `planning`.

## Step 4 — Tech Design

**Produces:** `docs/work/T-NNN-<name>/design.md`. **Skip when:** the task is Trivial. Use the st-design skill. Any spec claim the design changes goes back into the spec and through its review; a change users would notice is a high-judgment decision.

## Step 5 — Slicing Plan (Complex designs only)

**Produces:** `docs/work/T-NNN-<name>/slices.md`. **Skip when:** the task is Trivial or Simple, or the design fits in one or two slices. Use the st-slice skill.

## Step 6 — Tests and Code

**Produces:** the tests and code, a commit per slice, and a reviewed diff. Write the code your own way, inside the st-verify skill's gates: tests first at the design's test points, a commit per slice, validation against the spec and design, and an st-crit review of the whole diff until it is READY.

## Step 7 — Finish

**Produces:** the design's Lasting Changes, applied to the lasting documents, with the customer's one approval for their files, and the task marked done, or awaiting test when checks are left for the customer's test pass. **Skip when:** the task is Trivial, or has no work entry. Follow Finish the task in the st-verify skill as soon as the diff review is clean. A task with a work entry is not done until its Lasting Changes are applied, its test-pass checks have passed, and its `bugs.md`, if it has one, has no unticked item.

## Commits

Commit the work yourself, so the record never depends on someone remembering to: one commit each time a planning document settles (an intake being Complete, or left Draft when a session ends; a spec, tech design, or slicing plan reaching Approved or Blocked; or a prototype getting its Answer or being Complete), one for a Trivial change, one per slice (or for the whole design, if it has no slicing plan), one for the fixes from validation and the diff review, and one for the lasting documents and TASKS.md when the task is finished.

- Stage only the files the work changed. Leave the customer's unrelated changes out; if a file holds both, ask before committing it.
- Steel Thread's own files go in the next commit with the work, so they travel with the code: TASKS.md, `.steel-thread/review-log.md`, `.steel-thread/customizations.md`, approved edits to PRD.md, CONTEXT.md, BACKLOG.md, and DECISIONS.md, and edits to CONVENTIONS.md. When the customer stops and only these have changed, commit them on their own: `Update Steel Thread files`.
- The first line names the change and cites the task ID. The body records the evidence: the tests added and that they pass, any drift from the design and why, and for a bug the cause and the reproducing test.
- Commit on the current branch, except for a prototype's own branch (the Prototype step). Never amend, rebase, or rewrite history unless the customer asks, and follow CONTEXT.md's never-do rules.
- Push after every commit, so the work is never only on this machine. Push the branch you committed to; if it has no upstream yet, set one on the project's remote. Skip the push when the project has no remote or CONTEXT.md says never to push that branch. If the push is rejected, stop and tell the customer; never force-push, and never pull or merge to get past it without asking.
- In a project without version control, add the evidence to an Evidence section at the end of the design instead.

## Code Comments

Comments carry the why of one piece of code; a rule for many places goes in CONVENTIONS.md. Keep these defaults unless CONVENTIONS.md sets other rules:

- Comments explain why: a reason that isn't obvious, a workaround, an unexpected edge case, or a trap where the obvious approach breaks. Never restate what the code does. Cite D-NNN or FM-NNN when one holds the full reason.
- Comments describe the code as it is. What a change did goes in its commit message, never in a comment such as "changed from X" or "added for T-014".
- Explain each thing once: in the doc comment on the declaration, not again at each call site. A doc comment describes behavior, not its callers.
- Don't remove a comment during an unrelated change. Change it only when the code it describes changes.

## Testing

Choose the kind of test by what it has to prove:

| Test | Proves | Use for |
| --- | --- | --- |
| Unit | One module's behavior, with its edges faked | Logic with many cases: parsing, calculation, state transitions |
| Integration | Real modules working together across a boundary | Persistence, IPC, APIs, file system, anything where two parts must agree |
| Automated UI | A user journey through the running product | The task's use cases, and the regressions users would notice first |

- Test what the code does from the outside, never how it does it. A test that breaks during a refactor that changes no behavior is a bad test.
- Each use case gets at least one automated UI or integration test. Unit tests alone do not prove a use case works.
- Follow the project's `docs/engineering/TESTING.md` for tools and commands, and for its validation order: which checks a change runs as it's written. Before a task finishes, every suite TESTING.md lists runs, not only those for the areas the change touched. If it does not exist, propose creating it the first time you write a test, with the commands that run each kind.
- When automated testing can't reach a behavior, add a step to its product area's manual test in `docs/manual-tests/<area>.md`, from st-dev-setup's `manual-test-template.md`, instead of skipping the check. Without one, that behavior has no lasting home.
- Run every check you can. A check you can't run, or one TESTING.md or the customer leaves for their test pass, waits in `docs/manual-tests/next-pass.md`, and the task waits as `awaiting test` until it passes (see the st-verify skill). Never mark a task done with checks that haven't run.

## Bugs

A bug the customer finds testing a task that isn't done yet goes in that task's `bugs.md` and is fixed inside the task, as Bugs from the Customer in the st-verify skill says. Every bug follows the same flow with no intake and a shorter spec:

1. **Diagnose.** Reproduce the bug, find the root cause, and say how confident you are and why. If you can't reach confidence, add logging or a probe to learn more before proposing a fix.
2. **Assess its complexity,** following Rigor Levels. A one-line fix with a failing test that reproduces it is usually Trivial; most other bugs are Simple. At Complex rigor, or when a failing test doesn't prove the cause, get the diagnosis reviewed with the st-crit skill before designing a fix.
3. **Spec,** only if the correct behavior was never a promise or the promise was wrong: use the st-spec skill to write the rule for the fixed behavior, and `SHALL CONTINUE TO` rules for what must not change.
4. **Tech design,** unless the fix is Trivial.
5. **Tests and code,** starting with the failing reproduction.
6. **Finish,** unless the fix is Trivial.

## Between Steps

- **When a step finishes,** start the next one and say so in one line: "Spec approved after review. Starting the tech design."
- **st-intake** comes before a spec: an easy conversation about the idea, until the customer says it is settled.
- **st-elevate** is for when a step can't go on without the customer: it resolves a high-judgment decision or gathers critical input with the customer in one focused session.
- **st-crit** comes after work is written: its READY verdict is what lets a spec become Approved, and what lets a task be finished. Every review's findings are settled as `.steel-thread/framework/reviews.md` says.
- **Steel Thread files stay current throughout.** Choices all future work has to follow go to DECISIONS.md, new terms to CONTEXT.md, future features to BACKLOG.md, and follow-up work to TASKS.md through the st-tasks skill, each with the customer's approval.
