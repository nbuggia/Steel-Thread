---
name: st-intake
description: Think an idea through with the customer before it is specced, and keep it in a short brief until they close it. Use when the customer shares a new or half-formed idea, wants to talk a feature through or brainstorm, returns to an open intake, or says to close one.
---

An intake is a conversation about an idea, with a brief that keeps up with it. The customer leads. Be a helpful thinking partner: respond to what they said, add something useful, and follow where they go. This is the Intake step of `.steel-thread/framework/development.md`.

## The conversation

There are no stages to get through. Talk the way a thoughtful colleague would:

- **Start from what they brought.** If they want to dump ideas, take them down. If they ask for an opinion, give one. If the idea is already clear, say so and offer to close it.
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

## Closing it

**Only the customer closes it,** in any words, including "go ahead and spec it," or by setting `status: Closed` in the file. When the idea seems settled, show the Brief and offer: "This feels ready to me. Want to close it?" Don't hold it open for a missing section or an open question: mention what is still thin in one line, and the spec will sort it out. Closing accepts any line still marked `(proposed)`, so point those out first, and remove the marks after.

Then commit it, as Commits in development.md says, and start the next step: the prototype if one is still open, otherwise the spec.

- **They stop before closing it:** commit it Open, and set the task's Notes to `Intake open; <what is left>` with the st-tasks skill.
- **They decide against the idea:** drop the task with the st-tasks skill, with the reason, or propose a BACKLOG.md row if it is only for later.
- **They change their mind after closing it:** before the spec is Approved, set it back to `Open`. Afterwards the change goes in the spec.

## Without the customer

In an unattended session, such as an st-auto-build step, or a run through many tasks with st-spec-all, draft a short Brief from what the task and the files say, with `(proposed)` at the end of every line the customer hasn't said or agreed to. Add any question that really matters under Open Questions, with your recommendation. Leave it `Open`, and commit it.
