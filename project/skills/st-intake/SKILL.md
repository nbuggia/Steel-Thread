---
name: st-intake
description: Shape a raw idea into a crisp brief with the customer, before any spec. Captures the idea in their words, finds the few pillars it stands on, offers stronger framings of it, prototypes what talking can't settle, and stays open until the customer closes it. Use when the customer shares a new or half-formed idea, wants to think a feature through or brainstorm, returns to an open intake, or says to close one.
---

An intake turns a raw idea into a brief clear enough to spec. It is a conversation: the customer brings the idea, you help them sharpen it and see past its first version, and they say when it is done. This is the Intake step of `.steel-thread/framework/development.md`.

It lives in the task's work entry, `docs/work/T-NNN-<name>/intake.md`, in the format of `intake-template.md` in this skill's folder:

- **The Brief,** on top, is the idea as it stands now. You write it, and rewrite it as the thinking sharpens. Keep it under a page.
- **The Notes,** below it, are the raw thinking. Date each addition, and keep the customer's words as they wrote or said them: add to them, but never reword or delete them. Label your own ideas as yours, so a proposal is never read later as something the customer said.

**Size it to the idea.** A new feature the customer has already thought through needs one message: the Brief, any framing worth offering, and a request to close it. A vague idea may take several sessions. Save as you go, so the customer can stop at any moment and come back.

It says what the idea is and why, never how it will be built.

## Step 1 — Capture

Every intake belongs to a task. Find it in the task list, or propose one with the st-tasks skill. If `intake.md` exists, pick it up where it stands. Otherwise create it, `status: Open`, and write down what the customer has said before asking anything.

If the work entry has a `notes.md`, from an older version of Steel Thread, move its text into Notes word for word, and delete it.

Then ground yourself: read the objective, CONTEXT.md and its tenets, the Active decisions that touch the idea, and, for a feature that exists, how it behaves today.

## Step 2 — Find the pillars

Fill in as much of the Brief as you can, then settle the gaps only the customer can fill with the st-elevate skill, in rounds, never one question at a time:

- **For:** who it is for, and the situation they are in.
- **Core value:** the one thing it must do for them to be worth building.
- **Pillars:** the three to five things that must be true for it to be good. A pillar is a real choice, one a reasonable person could make differently, and dropping it would make this a different product. "Works offline, always" is a pillar; "easy to use" is not.
- **First version:** the smallest version that delivers the core value for real, not a demo of it.
- **Not doing:** what it deliberately leaves out, with the reason.

If the pillars belong to separate features, propose a task for each with the st-tasks skill, each with its own intake, and say why.

## Step 3 — Uplevel

Once the pillars hold, step back from the idea as the customer framed it and look for a stronger one. Look through each of these, and keep only what is really better:

- **The problem behind it:** what are they trying to get done? Would solving that directly make this feature smaller, or unnecessary?
- **The simpler version:** what would it be if it had to do one thing, with no settings?
- **The best version anywhere:** how do the best products handle this, in this field or another? Look it up when you can.
- **The bigger win:** is there a small change that makes it far more valuable, or that makes other features unnecessary too?

Offer two or three framings in one message. For each, say in a line or two what changes, what the customer gains, and what it costs. Give your recommendation, and say so when it is the idea as it stands. A framing replaces the idea; it is never a list of features to add to it. If none is better than what they have, say that instead of inventing some.

The customer picks, mixes, or keeps their own. Rewrite the Brief to match, and list each framing they turned down under Considered, with their reason, so it isn't proposed again. Do this once per intake, unless they ask for more or the core value changes.

## Step 4 — Prototype what talking can't settle

Apply the criteria in the Prototype step of development.md. If they call for one, write its Question, build it in the same work entry, and list it under Open Questions. When it is answered, bring what it settled into the Brief.

## Step 5 — Close

The intake is ready to close when:

- every section of the Brief is specific to this idea,
- the Brief accounts for every idea of the customer's in Notes: taken in, under Not Doing, or under Considered, and
- the only open questions are ones a prototype or the spec will answer.

When it is ready, show the Brief, name each line still marked `(proposed)`, and ask: "Want me to close it, or is something still off?" Closing it accepts those lines, so remove the marks then.

**Only the customer closes it.** They can say so in any words, including "go ahead and spec it," or set `status: Closed` in the file themselves. Never close it because it looks finished to you. If they close it before it is ready, close it, and tell them in one line what is still thin; the spec will have to ask.

Then commit it, as Commits in development.md says, and start the next step: the prototype if one is still open, otherwise the spec. Propose any tenet, decision, or term that applies beyond this task for its own file.

- **They stop before it is closed:** commit it Open, and set the task's Notes to `Intake open; <what is left>` with the st-tasks skill.
- **They decide against the idea:** drop the task with the st-tasks skill, with the reason, or propose a BACKLOG.md row if it is only for later.
- **They change their mind after closing it:** before the spec is Approved, set it back to `Open` and rework it. Afterwards the change goes in the spec, and the intake is history.

## Without the customer

In an unattended session, such as an st-auto-build step, or a run through many tasks with st-spec-all, do what doesn't need them: steps 1 and 3, and a Brief drafted from the files, with `(proposed)` at the end of every line the customer hasn't said or agreed to. Put your questions under Open Questions, each with your recommendation, and the framings under Notes as yours. Leave it `Open`, and commit it.
