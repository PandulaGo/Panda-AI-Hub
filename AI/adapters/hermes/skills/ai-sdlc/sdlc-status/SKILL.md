---
name: sdlc-status
description: Show current SDLC pipeline status and optionally advance.
version: 1.0.0
author: PandulaGo, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [SDLC, Pipeline, Status]
    category: software-development
    requires_toolsets: [terminal, file]
---

# SDLC Status Skill

Show the current state of the SDLC pipeline and optionally advance to the next stage, re-run the current stage, or view gate history.

## When to Use

- User wants to check pipeline progress
- User wants to advance the pipeline to the next stage
- User wants to re-run the current stage
- User wants to see the gate history

Don't use for:
- Starting a new project (use `/sdlc-start` instead)
- Syncing documentation (use `/sdlc-docs` instead)

## Prerequisites

- An SDLC project must exist (created via `/sdlc-start`)
- `Docs/ai-sdlc/<slug>/state.json` must be present

## Quick Reference

| Usage | Description |
|-------|-------------|
| `/sdlc-status` | Show current state |
| `/sdlc-status advance` | Advance to next stage |
| `/sdlc-status redo` | Re-run current stage |
| `/sdlc-status history` | Show full gate history |
| `/sdlc-status <project-slug>` | Check a different project's status |

## Procedure

### 1. Determine the Project Slug

Same logic as `/sdlc-start` — git remote origin name, falling back to folder name.

UNLESS `$ARGUMENTS` explicitly names a different project slug to check.

### 2. Read State

Read `Docs/ai-sdlc/<slug>/state.json` and report:

```
Project: habit-tracker
Current Stage: 2/3 — Implementation
Gate History:
  ✅ Analysis — PASS (2026-01-15 10:30)
  🔄 Implementation — IN PROGRESS
  ⬜ Verification — NOT STARTED

Artifacts:
  ✅ analysis.md (2.3 KB)
  🔄 dev-notes.md (in progress)
  ⬜ test-report.md (not started)

Last Updated: 2026-01-15 11:45
```

### 3. Handle Actions

#### If `advance`:

1. Check current stage
2. Run next stage's agent:
   - Stage 1 (Analysis): Run `AI/agent/ai-sdlc/solution-architect.md`
   - Stage 2 (Implementation): Run `AI/agent/ai-sdlc/software-engineer.md`
   - Stage 3 (Verification): Run `AI/agent/ai-sdlc/qa-engineer.md`
3. Run gate:
   - Stage 1: Agent-based gate (`AI/agent/ai-sdlc/auditor.md`)
   - Stage 2: Automated gate (lint/typecheck/build)
   - Stage 3: Automated gate (tests + coverage)
4. Update `state.json` with gate result
5. Stop and report result — do NOT proceed further automatically

#### If `redo`:

1. Check current stage
2. Re-run current stage's agent
3. Run gate again
4. Update `state.json` with new gate result
5. Stop and report result

#### If `history`:

Show full gate history from `state.json` with timestamps:

```
Gate History for habit-tracker:
  ✅ Analysis — PASS (2026-01-15 10:30) — 1 retry
  ✅ Implementation — PASS (2026-01-15 14:20) — 2 retries
  ⬜ Verification — NOT STARTED
```

#### If no action:

Just show status (Step 2).

## Pitfalls

- **No project found**: If `state.json` doesn't exist, prompt the user to run `/sdlc-start` first.
- **Auto-advance**: Never auto-advance without explicit `advance` command. Always pause for Tech Lead review.
- **Overwriting artifacts**: When re-running a stage, preserve previous artifacts unless explicitly overwritten.

## Verification

- Current stage is clearly reported
- Artifacts are listed with existence status and size
- Gate history shows timestamps and pass/fail status
- After `advance` or `redo`, the gate result is reported
- `state.json` is updated after any action
