---
name: st-intake
description: Think an idea through with the customer before it is specced, and keep it in a short brief until they say it is settled. Use when the customer shares a new or half-formed idea, wants to talk a feature through or brainstorm, returns to an unfinished intake, or says one is settled.
---

An intake is a conversation about an idea, with a brief that keeps up with it. The customer leads. Be a helpful thinking partner: respond to what they said, add something useful, and follow where they go. This is the Intake step of `.steel-thread/framework/development.md`.

## The conversation

There are no stages to get through. Talk the way a thoughtful colleague would:

- **Start from what they brought.** If they want to dump ideas, take them down. If they ask for an opinion, give one. If the idea is already clear, say so and offer to call it settled.
- **Ask only what would help,** a question or two at a time, in passing. Never open with a questionnaire, or ask something just to fill in the brief.
- **Offer a better idea when you have one:** a simpler version, the problem behind the request, how another product handles it. Say it once, in a line or two, and let it go if they don't pick it up. If you don't have one, don't go looking for the sake of it.
- **Say so when something doesn't add up,** such as a conflict with the objective, a tenet, or an Active decision.
- **Keep it about what and why,** not how it will be built.

Other skills can help, but none is part of the process. When the customer seems stuck on a hard tradeoff, or asks to be challenged, offer the st-elevate skill. When something is easier to see than to discuss, offer a prototype, as the Prototype step of development.md describes. Offer, and carry on if they'd rather not.

## The file

The intake lives in the task's work entry, `docs/work/T-NNN-<name>/intake.md`, in the format of `intake-template.md` in this skill's folder. If the idea has no task yet, propose one with the st-tasks skill. Update the file quietly as you talk, so they can stop at any moment, and don't make the conversation about it.

- **The Brief,** on top, is the idea as it stands now, well under a page. You write it, and rewrite it as the thinking sharpens. Use only the sections the idea needs.
- **The Notes,** below it, are the raw thinking. Date each addition, and keep the customer's words as they gave them: add to them, but never reword or delete them. Label your own ideas as yours, so a proposal is never read later as something the customer said.

If the work entry has a `notes.md`, from an older version of Steel Thread, move its text into Notes word for word, and delete it.

## Completing it

**Only the customer settles it,** in any words, including "go ahead and spec it," or by moving the task to `in progress`. When the idea seems settled, show the Brief and offer: "This feels ready to me. Shall I let agents build it?" Don't hold it open for a missing section or an open question: mention what is still thin in one line, and the spec will sort it out. Their yes accepts any line still marked `(proposed)`, so point those out first, and remove the marks after.

Then set it to `Complete`, and commit it, as Commits in development.md says. If a prototype still waits for them, that is next. Otherwise move the task to `in progress` with the st-tasks skill, and start the spec.

- **They moved the task to `in progress` themselves:** that is their yes. Take the Brief as it stands, with your recommendation for each open question, and set it to `Complete`.
- **They stop before it is settled:** commit it as a Draft, and set the task's Notes to `Intake drafted; <what is left>` with the st-tasks skill. The task stays in `planning`.
- **They decide against the idea:** drop the task with the st-tasks skill, with the reason, or propose a BACKLOG.md row if it is only for later.
- **They change their mind after that:** before the spec is Approved, set it back to `Draft`, and the task to `planning`. Afterwards the change goes in the spec.

## Without the customer

In an unattended session, such as an st-auto-build step, or a run through many tasks with st-spec-all, draft a short Brief from what the task and the files say, with `(proposed)` at the end of every line the customer hasn't said or agreed to. Add any question that really matters under Open Questions, with your recommendation. Leave it `Draft` and the task in `planning`, ask the customer to go through it, as Ask for the yes in the st-tasks skill says, and commit it.

That is only for a task in `planning`. One the customer moved to `in progress` with no intake has their yes already: skip the intake, and record your recommendations as the spec's Assumptions.
