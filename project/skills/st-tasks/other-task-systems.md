# Tasks in Another System

A project's tasks live in `docs/TASKS.md` unless its `.steel-thread/config.json` has a `tasks` setting. With one, the system it names is the only task list, and there is no `TASKS.md`. Read this before you change a task there, or set one up.

Steel Thread depends on no particular system. The system brings its own instructions for changing tasks, and a command that prints them in the format below.

## The Setting

```json
{
  "tasks": {
    "system": "GitHub Issues",
    "instructions": "gh issue --help, and the Issues section of docs/engineering/TOOLS.md",
    "list": "./scripts/list-tasks.sh",
    "statuses": { "Todo": "planning", "Doing": "in progress", "QA": "awaiting test" }
  }
}
```

| Key | Meaning |
| --- | --- |
| `system` | Its name, as you'd say it to the customer |
| `instructions` | Where to learn to change tasks in it: a skill, a document, or a command's help |
| `list` | The command that prints the tasks (List Format), run with the shell from the project root |
| `statuses` | Which of Steel Thread's statuses each of the system's stands for, by name or ID. Leave out any that already have the same name. |

It is the customer's file, so add or change the setting with their approval. A status the setting doesn't map stops the scripts with its name; ask the customer what it means, and add it. If the system has a status of its own for tasks that are stuck, map it to `blocked`: the scripts read such a task as `planning` and needing the customer. Never set it yourself.

## List Format

The command prints one JSON object on standard output, and exits 0:

```json
{
  "milestones": [
    {
      "name": "0.2 release",
      "tasks": [
        { "id": "T-012", "title": "Export filenames keep spaces", "status": "Doing", "statusId": "s2",
          "closed": false, "notes": "Exported filenames lose their spaces.\nAgent: Slice 1 of 2 done; slice 2 next" }
      ]
    }
  ]
}
```

- **Order is rank:** milestones in order, and the tasks in each, most important first. A system without milestones prints one, with no `name`.
- **Every task is there,** finished ones included, so a script can see that one was finished.
- `id` is text, unique, and never changes. It names the task's folder in `docs/work/`, so it has only letters, digits, `.`, `_`, and `-`: print issue 42 as `42` or `GH-42`, not `#42`.
- `title` is required.
- `status` is the system's own name for it, and `statusId` its ID, if it has one. Mapping by ID survives a rename. A task with no status is in `planning`.
- `closed` is `true` for a closed task: finished or dropped, whatever its status. Leave it out if the system has no such thing.
- `notes` is the text Steel Thread keeps on the task, Notes in SKILL.md. Print the field you write Notes to, with its line breaks: the scripts read the next step from the line that starts `Agent:`, or from all of it when there is none, and what the customer has to answer from the line that starts `Needs you:`.
- Other keys are ignored.

If the system's own command prints something else, write a small script in the project that converts it, and name that in `list`.

## Working With It

- **Follow the system's instructions** for how to read, add, and change a task. Look things up that way too, such as a task's full text or a new task's ID, and never open the file the system keeps them in: its layout is the system's own, and can change. SKILL.md's Format and Older Format sections, and what it says about rows and columns, are for `TASKS.md` only.
- **Steel Thread's rules on the work still hold:** what each status means, what goes in Notes, what needs the customer's approval, and when a task is finished. Where a skill says to set a status, set the one `statuses` maps to it.
- **Finish a task** by setting its done status, if there is one, and closing it, if the system closes tasks. **Drop a task** by closing it, and say why where the system lets you.
- **The current milestone** is the first with an unfinished task. A milestone is finished when every task in it is; there is nothing to mark.
- **Write Notes for the customer,** as SKILL.md says, with the next step last, on the `Agent:` line. Keep them in one field. When the step changes, replace that line, and the rest where it is no longer true. If that field also holds the customer's own text, use another, or ask.
- **Asking the customer:** when a skill says to mark a task as needing the customer, leaves an intake or a prototype for the customer to settle, or queues a proposal for their approval, also ask it on the task, if the system has comments: one question in each comment, with your recommendation, so the customer can answer each on its own. If the system can keep a comment marked until it is answered, such as by pinning it, do that for questions and proposals, and never for an update. The answer to a task in `planning` is moving it, as Ask for the yes in SKILL.md says; if they reply with a yes instead, move it for them. Before resuming a task that needs the customer, read the replies.
- **Leave the customer's own** labels, comments, and order alone.
- **Never fall back to TASKS.md.** If the system can't be reached, tell the customer.
- **Commits:** where a skill says to commit TASKS.md, commit the system's file if it is in this repository. Otherwise there is nothing to commit for it.

To read the list yourself, run `scripts/task_list.py` in this skill's folder: it prints the current milestone's tasks, with statuses already mapped, or only those in progress with `--in-progress`.

## Setting It Up

1. Ask the customer whether Steel Thread's tasks should live there, unless they've said so. Finding a tracker in use isn't an answer: it may be for something else.
2. Find or write the `list` command, and propose the setting, with each status mapped. Ask about any status whose meaning isn't plain.
3. Run `scripts/task_list.py`, and check what it prints against the system.
4. If the project runs auto-build, add the `list` command and the ones that change tasks to `allow` in the same file. Step sessions need them, and under Codex CLI's sandbox a system that needs the network can't be reached.
5. If `docs/TASKS.md` already has tasks, propose moving the unfinished ones, keeping their order and Notes. An ID that changes breaks the link to its `docs/work/` folder, so rename that folder to match. Then delete `TASKS.md`; git keeps it.
