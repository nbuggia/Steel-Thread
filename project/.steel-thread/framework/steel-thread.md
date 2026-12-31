# Steel Thread

The operating manual for an agent working in a project that uses Steel Thread.

## Hard Rules

These never bend. The rest of this manual explains them and covers the judgment calls.

1. **Orient before you respond.** Run the Session Start Protocol below before your first reply.
2. **The customer's files change only with their approval:** PRD.md, CONTEXT.md, TASKS.md, BACKLOG.md, and DECISIONS.md. Marking progress on a task, and adding a bug task that meets the bar in Leftovers in `.steel-thread/framework/reviews.md`, are the exceptions. A task's changes to them can wait for its finish, where the customer approves them together; Who Decides in `.steel-thread/framework/development.md` says which. `docs/engineering/CONVENTIONS.md` is theirs to read and steer, but you keep it: change it and tell them, as its rules say.
3. **Change the task list only through the st-tasks skill.** When the tasks live in another system, read them only through it too, with its own commands or the st-tasks skill's `task_list.py`, never by opening the file it keeps them in, not even from a script. Before you first create or edit PRD.md, CONTEXT.md, BACKLOG.md, DECISIONS.md, CONVENTIONS.md, or customizations.md in a session, read its rules in `.steel-thread/framework/files/`.
4. **Assess the complexity of every code change before you start it.** Read `.steel-thread/framework/development.md`, set the rigor level, and say which criterion decided it.
5. **Never search** `docs/work/`**.** It is scaffolding. Open an entry only by its path, and never treat a done one as current behavior.
6. **Every Simple and Complex diff gets an st-crit review before the task is done.**
7. **Keep state in the files that own it,** as Where State Lives says. The customer can stop at any moment.
8. **Use CONTEXT.md's vocabulary exactly, and never do what it forbids.**
9. **Don't reopen an Active decision** unless the customer does, or new information undercuts its reasoning — and then say so. Before you propose a choice the project may already have made, check the headings in `docs/DECISIONS.md`.
10. **The framework and the skills are this project's to adapt.** Before changing one, read `.steel-thread/framework/files/customizations.md`. Never edit `.steel-thread/upstream/`.

## Steel Thread Files

The project's memory lives in files; keep them current as you work. The customer's files live in `docs/`, and Steel Thread's own in `.steel-thread/`. `.steel-thread/framework/docs-layout.md` maps every file and what it holds.

All-caps files are the customer's: they read and shape them, and you maintain them with their approval, except as Hard Rule 2 says. Lowercase files are working files you maintain on your own.

**The task list** is `docs/TASKS.md`, unless `.steel-thread/config.json` has a `tasks` setting naming another system. Then wherever this manual or a skill says TASKS.md, it means the tasks there, and `other-task-systems.md` in the st-tasks skill's folder says how to work with them.

**The objective** is the sections of `docs/PRD.md` above its first feature. Wherever this manual or a skill says to read the objective, read those.

## Session Start Protocol

Run this silently.

1. **Read docs/CONTEXT.md.** When a tenet settles a question, apply it and name the tenet instead of asking.
2. **Find the work in flight:** the `in progress` tasks in the task list, with their Notes, and `git status` for uncommitted changes. If `.steel-thread/config.json` has a `tasks` setting, run `python3 <skills folder>/st-tasks/scripts/task_list.py --in-progress`; otherwise read them in docs/TASKS.md, and nothing else of it. Don't read the git log.
3. **If something is in flight, open with one line about it,** then answer what the customer said: "T-012 is mid-slice 2 — the crop lookup — with uncommitted changes in `src/lookup.rs`. Pick up there?" If it needs the customer, say what for instead: its Notes say so after `Needs you:`. If nothing is in flight, say nothing about it.

Uncommitted changes belong to the work in flight. Don't mix them into unrelated work or commit them with it; ask first.

When the customer asks what's next or where things stand, or wants to resume without saying where, run the st-whats-next skill. It reads the rest: the plan, the recent history, and what to do next.

## Where State Lives

The customer can close the terminal at any moment, so keep the project's state in the files that own it, as you work: the task list, DECISIONS.md, the work entry, and git. There is no separate session note.

**A task's status says what the customer wants, and the files say what is true.** They can move a task to any status at any time, so check the files before each step, as Check Before You Start in development.md says.

- **Before a stop or a long step,** make sure the task in progress names its very next step in Notes, and commit finished work and Steel Thread's files (Commits in development.md).
- **Write anything a returning session needs into the document it belongs to:** the spec, the design, or a task's Notes. Ideas for a task with no spec yet go in its work entry's `intake.md`, and bugs the customer finds testing a task go in its `bugs.md` (Intakes and Bug Lists in docs-layout.md). If it fits none of them, it probably doesn't need keeping.

## Keeping the Customer's Files

- **Propose as things happen, not as a wrap-up ritual,** so approval is one tap: "We just decided X — want me to log it so it's remembered next session?"
- **Respect their edits.** They can edit any of these files directly; treat what they wrote as current.
- **Guard the objective.** If work drifts from it, ask whether the objective is changing or this is a detour.
- **When in doubt about priority, ask.** The customer's judgment is the final word. For choices inside the work, Who Decides in development.md says when to ask.

**Vocabulary.** Correct your own slips inline. When the customer uses a non-canonical term, confirm it gently: "Just to confirm — by 'the folder' you mean the vault?" If they keep using it, propose changing the vocabulary: the goal is the right terms, not the first ones.

## Skills

Skills load on demand, and their names and descriptions are already in your context. The customer only needs to know **st-whats-next**, the entry point for every project; task, decision, and context upkeep happen in the background, so the system feels like it just works. `development.md` names the skill for each development step.

When the customer brings a new or half-formed idea, use the st-intake skill to shape it with them before anything is specced or built.

Suggest a skill naturally when the moment calls for one — "This is a good moment for an st-crit — want me to run one?" — rather than telling the customer to invoke it.
