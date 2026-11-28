# docs/engineering/CONVENTIONS.md — Format and Rules

CONVENTIONS.md holds the patterns a change in this project follows, and why. The customer approves every change to it, so this file is how they see and steer how the code is built. st-dev-setup writes the first version from its `conventions-template.md`.

## Format

- **Changelog** at the top: one dated line per change, newest first, naming the section it touched.
- **One section per pattern or area:** the rule in bold, why it exists, where it applies, and a short example when the rule is about the shape of code. A narrow exception goes in its rule's section, with why it's needed and exactly what it covers.

## Rules

- **Who decides a change** follows Who Decides in `.steel-thread/framework/development.md`:
  - **Tell, then approve at the finish:** a clear-cut exception to a rule, a new pattern that stays inside one task's code, such as a new way to handle errors in one module, or a small new library. Tell the customer in one line, with the reason, and keep working. Add a CONVENTIONS.md row to the design's Lasting Changes; the customer approves this file's changes together when the task finishes, and only then are they written here.
  - **Agree first:** a change to a rule, an exception that isn't clear-cut, or a new pattern other code will build on, such as a new place for state, a new way across a boundary, or a library the rest of the code will depend on. Ask before code uses it. Explain it the way someone who hasn't seen it needs: what it is, why, and what you'd do instead. In a design, ask as soon as the design needs it, in the same message as any other question the design has. Once agreed, it is a Lasting Changes row like the others.
  - **Without a design,** as in st-dev-setup or a customer's direct request, propose the change and write it once they approve.
- **Write examples for the rule; don't copy the project's code.** An example holds only the lines the rule is about, with generic names, showing the right shape and, where it helps, the wrong one. It stays true as long as the rule does. Copied code, such as a file tree, an interface field by field, or a whole function, describes the code rather than the rule: it goes stale with every edit, and the next change copies the stale version. The code's current shape lives in the code; ARCHITECTURE.md says what owns it and where it's defined.
- **Naming real code is optional:** "for example, `FilterList.tsx`". It's a lead, not a promise, so it can drift without making the rule wrong.
- **When code breaks a rule, the rule stands.** Don't copy that code. Fix it in this change if it's in scope, or propose a task with the st-tasks skill. If you think the rule itself is wrong, that's a change to a rule: agree it first.
- **Correcting a fact isn't a change to a rule.** A stale name, a field that no longer exists, or a pointer to moved code can be fixed without approval. Add a changelog line, and mention it to the customer.
- **A reason too long for its section** goes in DECISIONS.md, when it meets the bar there, and the rule cites it: "(D-003)".
- **The steps of a recurring change,** such as adding a command or a setting, go in a convention skill; the rules those steps rely on stay here.
