# TODO

Open work only; finished items are in git history. Decided so far: Steel Thread is a development process that includes memory, not a memory tool with an optional process, and it is for individual developers, not teams.

## Review findings

From the st-crit reviews of 2026-10-28 (coding-only) and 2026-10-29 (does the framework achieve its objectives), in suggested order.

- [ ] **H3 — Add a minimal git workflow.** A short Git section in development.md: a branch or worktree per task, and PR and CI as TESTING.md configures them. Commits today only says "commit on the current branch."
- [ ] **Positioning follow-ups.** Write a README around the process, saying it is for individual developers. Replace "persistent project memory and task management" in this repo's AGENTS.md and in `project/AGENTS.md`. Fold any of the manual's old Philosophy section worth keeping into the README (removed from steel-thread.md in 0.27.0; see git history).
- [ ] **M3 — Let TASKS.md status edits skip st-tasks.** Hard rule 3 in steel-thread.md still routes every TASKS.md change through st-tasks. Allow changing a task's status directly; keep st-tasks for adding, planning, and reprioritizing.
- [ ] **M3 — Split st-elevate from st-crit.** st-elevate is interactive and about intent; st-crit is adversarial and about work products. Remove Challenge and "diagnosis" from st-elevate (its description, modes, and challenge guidance). Change development.md's "ask one question" (line 20) to "resolve what's blocking in one st-elevate session."
- [ ] **M4 — Confirm Kiro's search honors `.ignore`** before docs-layout.md claims it. (The no-subagent review fallback, the agent's own CLI as reviewer, shipped in 0.36.0.)
- [ ] **Watch the questions still asked mid-task.** 0.32.0 made new patterns and rule changes decide-and-tell, and stopped asking at a task's finish. A task can still stop to ask about behavior users would notice that the spec doesn't settle, stored data or a persisted format, a tradeoff with no clear winner, and anything outward-facing (Who Decides in development.md), plus the findings reviews.md escalates. Each ask must now be put in terms of what changes for the customer. On the next few features, note every question the customer gets mid-task: if any is still technical, tighten the rule that produced it. Also check st-dev-setup's Step 5, which still walks the customer through CONVENTIONS.md's rules, and the Leftovers bar in reviews.md, against what review-log.md shows was dropped.
- [ ] **M2 — Fix "user" vs. "customer" in st-design.** st-spec defines users as whoever consumes the change and the customer as the person you're working with; st-design uses "the user" for the customer (§2, §3, the Simple-ready check, and External Review).

## Development

Ideas for the process, not yet specs. What's already covered: bugs (development.md's Bugs: diagnose with confidence, probe when unsure, size it), spec framing (st-spec's For / Not for, Use Cases, Not Doing, and splitting), UI prototypes with side-by-side options, and commits with messages at every rigor level.

- **Diagnose:** pull in Matt Pocock's diagnose skill and pick what to keep. Define confidence levels and what each one leads to (instrument more, or fix). Stress-test the root cause and fix with st-elevate at Complex rigor. Ask before creating a task.
- **UI mocks:** keep the options not chosen in the prototype's appendix, write redlines into the spec's UI section, and keep a central record of the product's UI conventions.
- **Retro:** bring back a retro (archived in `library/st-retro/`) that reviews design sessions and `review-log.md`, audits the files for drift and duplication, and proposes cuts.

## Framework

- **st-auto-build follow-ups** (built in 0.36.0 from `research/auto-build.md`). Run it on a real project with each agent, and fix what the first runs show. Confirm Kiro CLI's non-interactive and trust flags (`kiro-cli chat --no-interactive --trust-all-tools` is unverified), and whether it has a command list narrow enough to drop the `--trust-all` requirement. Codex sessions run with the network off, so a reviewer CLI can't reach its API there and reviews fall back to self-review; decide whether to turn the network on for Codex or have the script run reviews as their own sessions. A deploy that fails is not retried by the next run.
- Eval harness: scenarios that drive real agent CLIs against a test project and check what each run leaves behind. Design and prior art in `research/evaluation.md`. Start with cold resume, a Trivial bug, and stop-then-resume on another machine, on Claude Code.
- Friction log, after Warp's `suggestion-box` (archived in `library/warp-common-skills/`). When Steel Thread's process gets in an agent's way, such as an unclear or conflicting rule, a step that cost effort with no value, or context it had to rebuild, the agent appends one short entry to a file in `.steel-thread/history/` without interrupting the work: category, what happened, the impact, and a suggested change. Keep Warp's limits: only friction actually seen, only causes that would recur, at most three entries a session, and no secrets or user content. A retro reads the log and proposes framework changes.
- Switching agents moves only `st-*` skills to the new agent's folder (install.sh), so a project's convention skills stay behind in the old folder. Move the skills without the `st-` prefix too, or tell the customer which ones to move.
- After 1.0.0: add agent-facing release notes (what changed in each version, and why) to `project/.steel-thread/framework/`, and have st-update read them so it can carry Steel Thread's intent into heavily customized files.
- Let a project keep its tasks in another system without Steel Thread depending on any one of them. TASKS.md stays the default. Add a general rule to st-tasks (follow that system's own instructions; Steel Thread's rules on the work still hold), and a setting naming a command that prints the task list in a documented form, for `auto-build.py`, `spec-queue.sh`, and the Session Start Protocol (steel-thread.md).
