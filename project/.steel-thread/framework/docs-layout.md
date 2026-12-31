# Steel Thread Docs Layout

Where the project's documents and Steel Thread's own files live, and what each lasting document holds. Read this when you need to find a file, and before you create a work entry, write a planning document, close a task, or create or edit a document in `docs/engineering/`. The process that produces these documents is in `.steel-thread/framework/development.md`.

## File Structure

```
docs/
  PRD.md                        ← the objective, and product intent per feature area
  CONTEXT.md                    ← vocabulary, tenets, what you must never do
  TASKS.md                      ← milestones and tasks, in priority order, unless config.json names another system
  BACKLOG.md                    ← future features, not yet committed work
  DECISIONS.md                  ← log of decisions and why they were made
  pending-approvals.md          ← proposals auto-build queued for the customer, while any wait; only when the task system has no comments
  manual-tests/                 ← human-run checks, by product area
    <area>.md
    next-pass.md                ← checks waiting for the customer's next test pass
  work/                         ← scaffolding, never searched: one folder per task
    T-014-first-save-filename/
      intake.md                 ← the idea, shaped with the customer: a brief, and their raw notes
      prototype/                ← what the brief or spec couldn't settle by talking
      spec.md                   ← the behavior delta
      design.md
      slices.md
      bugs.md                   ← what the customer found testing it, if anything
    T-015-export-spaces/        ← a folder even when it holds one document
      design.md
    T-009-file-conflicts/       ← a done task; history only
  engineering/                  ← project-wide technical reference
    ARCHITECTURE.md             ← what is there
    CONVENTIONS.md              ← how to make a change here, and why
    CONTRACTS.md                ← promises to users' files and other systems
    TESTING.md                  ← how to check a change
    COMMON-FAILURE-MODES.md     ← traps hit here or known for the stack
    REVIEW-PATTERNS.md
.steel-thread/
  config.json                   ← the customer's settings: auto-build's deploy command, allowed commands, and push,
                                  and the task system, if it isn't TASKS.md
  customizations.md             ← what this project changed in Steel Thread, and why
  review-log.md                 ← each diff review finding and what happened to it
  framework/                    ← Steel Thread itself; customize it for this project
    steel-thread.md                 ← the operating manual, read every session
    files/                      ← formats and rules for each customer file, one per file
    development.md              ← the software development process, from spec to tests
    reviews.md                  ← how reviews run and how their findings are settled
    docs-layout.md              ← this file
    templates/                  ← starter files used during setup
  upstream/                     ← owned by the installer — never edit
```

Automated tests live where the stack's tooling expects them; TESTING.md says where each kind is. Manual tests and CONTRACTS.md are created the first time a task needs one.

Rules:

- A work entry is named after its task in TASKS.md: `T-NNN-<short-name>`, or that system's own ID in place of `T-NNN` if the tasks live elsewhere. Every work entry has a task; propose one with the st-tasks skill if it doesn't.
- A work entry is always a folder, even when it holds a single document, so adding a second one never moves the first.
- `docs/work/` holds every task's work entry, open and done. Finishing a task leaves its folder in place.
- Never search `docs/work/`. It is scaffolding, and the installer lists it in `.ignore` so search tools skip it. Open an entry only by its path: the open task you are working on, or a done one for history — why something was built the way it was, when DECISIONS.md and the lasting documents don't say, or when the customer asks. Never use a done entry as current behavior; current behavior is in the code, the tests, and the lasting documents.
- Nothing lasting links into `docs/work/`: no code comment, test, lasting document, or done task. Cite a task ID, D-NNN, FM-NNN, or commit instead. Until a task is done, its Notes in TASKS.md may name its folder.

## Planning Docs Are Scaffolding

**Planning docs are inputs to one task. When the task is done, everything the next change needs is in the code, the tests, and the lasting documents.** From then on, nothing relies on or links to that task's planning docs; they are kept only as history.

The planning docs are a task's intake, prototype, spec, tech design, slicing plan, and bug list, with their review findings. While the task is open they can be rewritten freely, except the customer's own words in the intake's Notes and the bug list: there is no history to keep, because none of them is a record. The design's Lasting Changes list everything that lasts; finishing the task applies them, and leaves the folder in `docs/work/` as history.

Behavior is intended or accidental:

- **Intended behavior is a promise.** Behavior is a promise if a test whose name states it checks it, a manual test covers it, CONTRACTS.md lists it, or a code comment explains it.
- **Anything else is an accident,** and can change. What a test asserts along the way, such as a snapshot or exact wording, is not a promise unless the test's name says so.

So a test's name is a behavior statement in users' terms, and a change that breaks a promise is a change users would notice.

**Current behavior** is rebuilt from the promises, never from a planning doc. To learn how an area behaves today, read its feature section in `docs/PRD.md`, its tests by name, its manual tests, CONTRACTS.md, and the comments in the code it runs through.

## Intakes and Bug Lists

Two optional files in a work entry hold what the customer said, before the spec and after the build. Either of you can create or add to them. Keep the customer's words in an intake's Notes and a bug list as they wrote or said them: add to them, but never reword or delete them. Screenshots go in the same folder.

**`intake.md` holds an idea while it is shaped, before its spec.** Its Brief is the idea as it stands now, and its Notes are the raw thinking behind it. When the customer shares ideas for a task with no Approved spec, write them there instead of leaving them in the conversation. The st-intake skill owns its format and runs the conversation. Its Notes are separate from the task's Notes in the task list.

- **The spec starts only once the customer has settled it.**
- **It is input to the spec, never a substitute for one.** No design or code starts from it.
- **A `notes.md`** is an intake from an older version of Steel Thread that hasn't been shaped yet. With no spec, treat it as a Draft intake; st-intake moves it into an `intake.md`.
- **Once the spec is Approved, the spec wins** wherever the two differ, and the intake is history. A later change of mind goes in the spec.

**`bugs.md` holds what the customer finds using a task's build, until the task is done.** One checkbox per item, with its outcome added after an arrow:

```markdown
# T-014 Bugs

- [x] The dialog opens behind the main window. ![](dialog.png) → fixed
- [x] It should remember the last folder I picked. → T-021
- [ ] Pressing Escape clears the name I typed.
```

- **An unticked item is unfinished work.** A task is never `done` or `awaiting test` while it has one. Bugs from the Customer in the st-verify skill says how to settle each.
- **It is only for a task that isn't done and has a work entry.** Any other bug goes in TASKS.md as its own task, unless it is Trivial. Never keep a bug list for the whole project: it would be a second task list.

## Document States

An intake, spec, tech design, or slicing plan records its state on a `status:` line in its frontmatter, and a prototype in its `README.md`'s. `bugs.md` has no status. A prototype with no `status:` line is from an older version of Steel Thread: it is Complete if its Answer is filled in, and Draft if not. Older documents say `Open` for Draft and `Closed` for Complete; the scripts read both.

**Open and closed are words for tasks, never for documents.** An open task can still be worked on, in whatever status it has; a closed one is `done` or `dropped`, and nothing more happens to it.

| Document | States |
| --- | --- |
| Intake, prototype | Draft → Complete |
| Spec, tech design, slicing plan | Draft → Approved, or Blocked |
| Slice, inside a slicing plan | Pending → Done, or Blocked |

What each state means:

- **Draft** — being written, shaped, or built. Nothing downstream may rely on it. An intake waits for the customer; so does a prototype once its Answer is written.
- **Complete** — settled, so the spec can start from it. The customer settles an intake, and a prototype of how something looks, feels, or behaves, by telling you or by moving the task to `in progress`; you then set the line. You settle a technical prototype. The line only describes the document: whether agents may build the task is its status (Moving a Task in the st-tasks skill).
- **Approved** — it passed its review and has no open `[NEEDS DECISION]` markers, so the next step can start from it. You set it.
- **Pending** — the slice has not started.
- **Done** — the slice is finished.
- **Blocked** — the document or slice cannot proceed without the customer: a high-judgment decision or critical input. Say why on the next line, starting `Blocked:`. A task has no such status: it keeps its own, and its Notes say `Needs you:` (Needing the Customer in the st-tasks skill).

Rules:

- **A step starts only from a settled document.** A spec is written from a Complete intake and Complete prototypes, if the task has them, a tech design from an Approved spec, and a slicing plan from an Approved design. A prototype the spec itself called for is the exception: it runs while the spec is still Draft, and the spec is Approved only after it is Complete.
- **Going back is allowed, and must be said out loud.** If a later step shows an Approved document is wrong, revise it, set it back to Draft, tell the customer why, and block only the work that depends on the part that changed.
- **A task's documents finish together, when the task is done.** There is no Done state for a document: finishing the task applies the design's Lasting Changes, and the folder stays behind as history.

## Where information lives

Each lasting document answers one question, and each fact lives in exactly one of them; the others link to it.

**Describe the code's shape; don't copy it.** Say what a type, module, or folder is for and what it groups, and name the file that defines it: "Each open document's state lives in `DocumentState` (`src/store/documents.ts`): its location, content, and save status." Field lists, signatures, and file trees go stale with every edit, and the next change trusts the stale copy. A contract in CONTRACTS.md is the exception: there the exact shape is the promise.

|  | ARCHITECTURE.md | CONVENTIONS.md | DECISIONS.md |
| --- | --- | --- | --- |
| **Answers** | What is there? | How do I make a change here, and why that way? | Why is it this way, and what was rejected? |
| **Voice** | Describes: "The Rust core owns all file access." | Instructs, with the reason: "Never read files from UI code; add a command. The core checks every path." | Explains: "We chose X over Y because…" |
| **Holds** | The stack and key dependencies, components, boundaries, where state lives, data flow, persistence, and which component implements each contract | The patterns every change follows, by area: each rule, why it exists, where it applies, and a short example written for the rule; with a changelog | Choices future work must follow that are expensive to undo or likely to be argued again, with what was rejected |
| **Belongs here if** | You would draw it on a diagram | A reviewer would flag a violation in a diff | Someone will propose the opposite, and the answer is "we considered that" |
| **Changes by** | Editing in place; it always describes now | Editing in place with a changelog line, at a task's finish for what the customer was told along the way | Appending; an old entry is superseded, never edited |

DECISIONS.md never states the current rule; the other two do, and cite the decision for the full reason. One fact can touch all three without repeating itself:

- **ARCHITECTURE.md:** "Tauri 2 app: a Rust core and a WebView UI. All file access is in the core."
- **CONVENTIONS.md:** "UI code never touches the filesystem; add a command in `commands.ts` (D-003)."
- **DECISIONS.md:** "D-003 · Tauri over Electron. Why: bundle size and memory. Rejected: Electron, which ships a second runtime."

CONVENTIONS.md is the customer's to read and steer, and yours to keep: you decide a new pattern, a rule change, or an exception, and tell them. `.steel-thread/framework/files/conventions.md` has its format and rules.

The neighbors:

- **Tests** hold behavior. Each test's name states the behavior it proves, in users' terms, and suites are grouped by product area.
- **Manual tests** hold behavior that automation can't reach, by product area, in `docs/manual-tests/<area>.md`. A person runs them, often the customer. Checks waiting for the customer's next run are queued in `docs/manual-tests/next-pass.md`, which the st-verify skill keeps.
- **CONTRACTS.md** holds the promises other systems and users' files rely on: file formats, on-device filenames, URL schemes, update feeds, public APIs. ARCHITECTURE.md names the component that implements each one.
- **PRD.md** holds the objective, and product intent per feature area: who it is for, why it matters, what it doesn't do, and what done means. `.steel-thread/framework/files/prd.md` has its format.
- **Convention skills** hold the steps for one recurring kind of change, such as adding a feature flag, or the rules for one area of the code, such as UI or logging; the rules a skill's steps rely on stay in CONVENTIONS.md. They live in the agent's skills folder, named without the `st-` prefix, so Steel Thread updates never touch them. A skill that keeps project paths in its examples can be copied to another project on the same stack.
- **Code comments** hold the why of non-obvious code, including traps where the obvious approach breaks, citing D-NNN or FM-NNN. They describe the code as it is now; what a change did belongs in its commit message.
- **TESTING.md** says how to check a change: the kinds of test, where each lives, their tools, and the commands that run them.
- **COMMON-FAILURE-MODES.md** records traps the project has hit, or that its stack is known for.
- **BACKLOG.md** holds future features; **CONTEXT.md** holds the vocabulary, tenets, and never-do rules.

If the project already has docs in a different layout, do not reorganize them unasked. Propose the move once, as a task, and follow the existing layout until the customer agrees.
