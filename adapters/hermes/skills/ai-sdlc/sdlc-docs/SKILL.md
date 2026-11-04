---
name: sdlc-docs
description: Sync architecture docs and session continuity ledger.
version: 1.0.0
author: PandulaGo, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [SDLC, Documentation, Architecture]
    category: software-development
    requires_toolsets: [terminal, file]
---

# SDLC Docs Skill

Sync all project documentation in one command — architecture & API reference and session continuity ledger. This skill ensures documentation reflects the actual state of the codebase.

## When to Use

- User wants to update architecture documentation to match current code
- User wants to record what happened in the current session
- User wants to sync all documentation before ending a session
- User is switching machines and needs session continuity

Don't use for:
- Starting a new project (use `/sdlc-start` instead)
- Checking pipeline status (use `/sdlc-status` instead)
- Research or learning (use `/sdlc-research` instead)

## Prerequisites

- An SDLC project must exist (created via `/sdlc-start`)
- Read access to the codebase
- Write access to `Docs/` folder

## Quick Reference

| Usage | Description |
|-------|-------------|
| `/sdlc-docs` | Sync architecture + session ledger |
| `/sdlc-docs arch` | Sync architecture doc only |
| `/sdlc-docs session` | Update session ledger only |

## Procedure

### Responsibility 1 — Architecture & API Reference

Sync `Docs/architecture-and-api-reference.md` against the current source code:

1. Inspect the ACTUAL codebase:
   - Directory tree
   - Models, entities, DTOs
   - Routes, controllers, endpoints
   - Services, repositories
   - Frontend components, pages, routes
2. Update the architecture doc to reflect what IS, not what was planned
3. If it diverges from `Docs/ai-sdlc/<slug>/analysis.md`, note the divergence explicitly
4. Do not restructure the template — fill it out as designed
5. Include:
   - System overview
   - Architecture diagram (if applicable)
   - API endpoints (request/response formats)
   - Database schema (if applicable)
   - Key design decisions

### Responsibility 2 — Session & Machine Continuity Ledger

Update `Docs/context-ledger.md`:

1. Run `git status`, `git log -n 5`, and `git diff` to see what changed this session
2. Append a new session block to the TOP of the ledger
3. Never delete or rewrite past entries
4. Include:
   - **Date/Time**: When the session occurred
   - **What was done**: Summary of work completed
   - **Files modified/created**: List of changed files with brief description
   - **Current state**: working / blocked / complete
   - **Next actions**: What should happen next (for machine switching)
   - **Blockers**: If any, what's preventing progress

Example ledger entry:

```markdown
## 2026-01-15 — Session #3

### What was done
- Implemented user authentication endpoints (POST /api/auth/login, POST /api/auth/register)
- Added JWT token generation and validation
- Created User entity and UserRepository

### Files modified/created
- `Backend/Controllers/AuthController.cs` (created)
- `Backend/Services/AuthService.cs` (created)
- `Backend/Entities/User.cs` (created)
- `Backend/Repositories/UserRepository.cs` (created)
- `Configurations/appsettings.backend.json` (modified — added JWT settings)

### Current state
Working — authentication endpoints complete, but tests not yet written

### Next actions
- Write unit tests for AuthService
- Write integration tests for AuthController
- Implement password reset flow

### Blockers
None
```

## Rules

- If `$ARGUMENTS` is "arch", do Responsibility 1 only
- If `$ARGUMENTS` is "session", do Responsibility 2 only
- If no `$ARGUMENTS`, do both
- The ledger is repo-wide, not tied to any single project slug
- If nothing meaningful changed, say so plainly
- Never touch application source code

## Pitfalls

- **Stale documentation**: Always inspect the actual codebase, not just the plan. Documentation must reflect reality.
- **Overwriting ledger entries**: Never delete or rewrite past ledger entries. Always append to the top.
- **Empty sessions**: If nothing changed, report "No meaningful changes this session" rather than fabricating work.
- **Wrong project**: If multiple projects exist, ensure you're updating the correct project's documentation.

## Verification

- Architecture doc matches the actual codebase structure
- Ledger contains a new entry for this session
- Ledger entries are chronological (newest first)
- No source code files were modified
- Divergences between plan (`analysis.md`) and implementation are noted
