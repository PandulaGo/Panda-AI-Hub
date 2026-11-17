---
description: Request a change, bug fix, or small enhancement on an existing project (Maintenance stage)
agent: coordinator
---
Handle a change to a project that already has artifacts in `Docs/ai-sdlc/<slug>/`.

## Usage

```
/change <description of the bug fix, enhancement, or new feature>
```

## Step 1 — Determine the project slug

Same as `/start` (git remote origin name, falling back to the folder name), unless `$ARGUMENTS` names a different project.
If `Docs/ai-sdlc/<slug>/state.json` does not exist, tell the user to run `/start` first and STOP.

## Step 2 — Classify the change

Read `state.json` and `analysis.md` (requirements and design only), then classify:

| Class | Examples | Route |
|-------|----------|-------|
| **Small** | bug fix, dependency update, refactor, performance fix, small enhancement inside current design | @release-engineer (Stage 4) |
| **Major** | new feature, architecture change, breaking API change, major schema change | Ask: re-run Analysis for the new scope (`injected`), or handle as a small patch that may drift from the design? |

If the project is still mid-pipeline (`stage` is `analysis`, `implementation` or `verification`), do not use Maintenance:
follow "Handling Changes" in `AI/agent/coordinator.md` (defer vs inject) instead.

## Step 3 — Run it

1. Add a `changes` entry in `state.json` (`CR-n`, `decision: pending`), then set it when the user decides.
2. Small change: call @release-engineer with the change description, the artifact history, and its standards files.
   Run the gates from `AI/standards/universal/gates.md`. If they fail, show the last ~40 lines and ask: fix manually or retry?
3. Major change: if the user chooses to re-run Analysis, back up `analysis.md` as `analysis.pre-change.md`, call
   @solution-architect to update requirements/design/todo (new IDs, never renumbered), run the Analysis gate, then PAUSE for review.
4. After success, call @technical-writer to sync `Docs/architecture-and-api-reference.md`.
5. Report: what changed, which `FR-/NFR-` IDs were affected, gate result.

## Rules

- Never absorb a major change silently — always ask
- Pause for Tech Lead approval before finishing a major change
- Keep `state.json` `stage: "maintenance"` once the first change starts after `done`
