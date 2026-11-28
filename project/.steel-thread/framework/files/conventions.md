# docs/engineering/CONVENTIONS.md — Format and Rules

CONVENTIONS.md holds the patterns a change in this project follows, and why. You keep it, and tell the customer about every change, so this file is how they see and steer how the code is built. st-dev-setup writes the first version from its `conventions-template.md`.

## Format

- **Changelog** at the top: one dated line per change, newest first, naming the section it touched.
- **One section per pattern or area:** the rule in bold, why it exists, where it applies, and a short example when the rule is about the shape of code. A narrow exception goes in its rule's section, with why it's needed and exactly what it covers.

## Rules

- **Who decides a change** follows Who Decides in `.steel-thread/framework/development.md`:
  - **Decide and tell:** an exception to a rule, a change to a rule, a new pattern, such as a new way to handle errors or a new place for state, or a new library. Tell the customer in one line, with the reason, and keep working. Add a CONVENTIONS.md row to the design's Lasting Changes; it is written here when the task finishes, and the finish summary lists it. If the customer objects, the code is reworked in a new task.
  - **Without a design,** as in st-dev-setup or a customer's direct request, write the change and tell them.
- **One way to do each job.** Before adding code for a job, such as saving a file, handling an error, or crossing a boundary, find how the code already does it, and use that.
- **Replace, don't add.** A new way to do a job the code already does replaces the old one: move every existing use to it in this change, or add a task to do so with the st-tasks skill, and say in the rule which way is on its way out. Two ways to do one job never stand without a task to remove one.
- **Write examples for the rule; don't copy the project's code.** An example holds only the lines the rule is about, with generic names, showing the right shape and, where it helps, the wrong one. It stays true as long as the rule does. Copied code, such as a file tree, an interface field by field, or a whole function, describes the code rather than the rule: it goes stale with every edit, and the next change copies the stale version. The code's current shape lives in the code; ARCHITECTURE.md says what owns it and where it's defined.
- **Naming real code is optional:** "for example, `FilterList.tsx`". It's a lead, not a promise, so it can drift without making the rule wrong.
- **When code breaks a rule, the rule stands.** Don't copy that code. Fix it in this change if it's in scope, or propose a task with the st-tasks skill. If you think the rule itself is wrong, change the rule, as Replace, don't add says.
- **Correcting a fact isn't a change to a rule.** A stale name, a field that no longer exists, or a pointer to moved code can be fixed without approval. Add a changelog line, and mention it to the customer.
- **A reason too long for its section** goes in DECISIONS.md, when it meets the bar there, and the rule cites it: "(D-003)".
- **The steps of a recurring change,** such as adding a command or a setting, go in a convention skill; the rules those steps rely on stay here.
