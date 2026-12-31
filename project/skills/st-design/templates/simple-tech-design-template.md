---
task: T-NNN
rigor: Simple
status: Draft / Approved / Blocked
date created: YYYY-MM-DD
---

# Tech Design: Bug or Feature Name

\[Keep this under \~40 lines. If it needs more, or any Complex trigger in `.steel-thread/framework/development.md` applies, change the task's rigor level and rewrite this from the Complex template.\]

## Summary

\[What changes and why, in three to five lines. For a bug: the symptom, the root cause and its evidence, and the reproducing test. Include the settled scope.\]

## Approach

\[The files and functions the change touches, the existing code whose pattern it follows, by file, and the CONVENTIONS.md rules it must meet. For any departure from that pattern, one line on why. If that code breaks a rule, say so and whether this change fixes it. Name any new pattern or exception; if it replaces an existing way to do the job, say how every use moves to it. If it takes two slices, name them in one line each.\]

## Test Points

| Test (named for the behavior it proves) | Kind (unit / integration / UI / manual) | Spec rules proved |
| --- | --- | --- |
|  |  |  |

\[For each operation that crosses a boundary, such as a file save or an IPC call, add a row for the existing UI or integration test that already covers that path end to end, or write "none, because…".\]

## Risks

\[Only the failure modes from COMMON-FAILURE-MODES.md that apply, and how the change handles each. Remove this section if none apply.\]

## Lasting Changes

\[What this change adds to the lasting documents. st-verify applies these when the task is finished; anything not listed is lost then. Write "None." when it adds nothing.\]

| Change | Goes to |
| --- | --- |
|  | ARCHITECTURE.md / CONTRACTS.md / COMMON-FAILURE-MODES.md / DECISIONS.md / PRD.md / BACKLOG.md |
