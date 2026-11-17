---
name: sdlc-todo
description: View and update the project to-do list.
version: 1.0.0
author: PandulaGo, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [SDLC, Todo, Tasks, Tracking]
    category: software-development
    requires_toolsets: [terminal, file]
---

# SDLC Todo Skill

View, update, and manage the project to-do list. The to-do list is auto-generated from finalized requirements during Stage 1 (Analysis) and updated during Stage 2 (Implementation).

## When to Use

- User wants to see the current to-do list
- User wants to check progress on implementation
- User wants to update a to-do item's status
- User wants to add a new to-do item
- User says things like "show todo", "what's left to do", "mark item 3 as done"

Don't use for:
- Starting a new project (use `/sdlc-start` instead)
- Checking pipeline status (use `/sdlc-status` instead)
- Generating architecture diagrams (use `/sdlc-requirement-to-architecture-diagrams` instead)

## Prerequisites

- An SDLC project must exist with `Docs/ai-sdlc/<slug>/todo.md`
- Read/write access to `Docs/ai-sdlc/<slug>/todo.md`

## Quick Reference

| Usage | Description |
|-------|-------------|
| `/sdlc-todo` | Show full to-do list |
| `/sdlc-todo status` | Show progress summary |
| `/sdlc-todo done <#>` | Mark item as done |
| `/sdlc-todo start <#>` | Mark item as in progress |
| `/sdlc-todo add <item> <priority>` | Add a new item |
| `/sdlc-todo reset` | Reset all items to "Not Started" |

## Todo File Format

The to-do list is stored at `Docs/ai-sdlc/<slug>/todo.md`:

```markdown
# To-Do List — <project-slug>

| ID | Requirement | Item | Priority | Status |
|----|-------------|------|----------|--------|
| T-1 | FR-1 | Implement user registration endpoint | 🔴 High | ⬜ Not Started |
| T-2 | FR-2 | Implement login with JWT | 🔴 High | 🔄 In Progress |
| T-3 | FR-3 | Add role-based access control | 🟡 Medium | ⬜ Not Started |
| T-4 | FR-1 | Write unit tests for auth service | 🟡 Medium | ✅ Done |
| T-5 | FR-4 | Add password reset flow | 🟢 Low | ⬜ Not Started |

IDs (`T-n`) are permanent — never renumber. A deleted task keeps its ID and is marked `Removed`.
```

### Priority Levels

| Priority | Emoji | When to Use |
|----------|-------|-------------|
| High | 🔴 | Critical path, blocking other work, security-related |
| Medium | 🟡 | Important but not blocking, standard features |
| Low | 🟢 | Nice-to-have, deferred, polish |

### Status Values

| Status | Emoji | Meaning |
|--------|-------|---------|
| Not Started | ⬜ | Item has not been worked on |
| In Progress | 🔄 | Item is currently being worked on |
| Done | ✅ | Item is complete and verified |

## Procedure

### Show Full To-Do List

1. Read `Docs/ai-sdlc/<slug>/todo.md`
2. Display the full table
3. Show summary: "X/Y done (🔴 A/B, 🟡 C/D, 🟢 E/F)"

### Show Progress Summary

Display a compact progress view:
```
To-Do Progress: 3/12 done
  🔴 High: 1/4 done
  🟡 Medium: 2/6 done
  🟢 Low: 0/2 done

  Next up: #4 — Write unit tests for auth service (🟡 Medium)
```

### Mark Item as Done

1. Read `todo.md`
2. Find the row with the matching `#`
3. Update the Status column to `✅ Done`
4. Optionally append commit reference: `✅ Done (commit abc123)`
5. Write the file back
6. Report: "Marked item #N as Done"

### Mark Item as In Progress

1. Read `todo.md`
2. Find the row with the matching `#`
3. Update the Status column to `🔄 In Progress`
4. Write the file back
5. Report: "Marked item #N as In Progress"

### Add New Item

1. Read `todo.md`
2. Determine the next item number (max # + 1)
3. Append a new row with the given priority and status "⬜ Not Started"
4. Write the file back
5. Report: "Added item #N: <description> (🔴/🟡/🟢 <priority>)"

### Reset All Items

1. Read `todo.md`
2. Set all Status values to "⬜ Not Started"
3. Write the file back
4. Report: "Reset all items to Not Started"

## Auto-Generation Rules (Stage 1)

When `@solution-architect` finalizes requirements:
1. Each `FR-*` requirement becomes one or more to-do items with permanent IDs `T-1`, `T-2`, ...
2. Item description = FR title/description (concise)
3. Priority derived from:
   - NFR references (if FR links to performance/security NFR → High)
   - Business priority from `idea.md` (must-have → High, nice-to-have → Low)
   - Default: Medium
4. Items ordered by priority (High first), then by FR number
5. Status = "⬜ Not Started"

## Update Rules (Stage 2)

When `@software-engineer` implements a requirement:
1. Read `todo.md` to find the matching item
2. Update status: ⬜ → 🔄 (when starting work)
3. Update status: 🔄 → ✅ (when complete, with commit ref)
4. If a requirement is split into multiple tasks, add sub-items

## Verification Rules (Stage 3)

When `@qa-engineer` verifies:
1. Cross-reference `todo.md` with test results
2. Items without passing tests → flag as "Not Verified"
3. Final verdict (READY/NOT READY) considers todo completion
4. Items marked ✅ but failing tests → revert to 🔄

## Pitfalls

- **Stale todo.md**: Always read the current file before updating. Don't cache.
- **Missing file**: If `todo.md` doesn't exist, tell the user to run `/sdlc-start` first.
- **Invalid item number**: If `#` doesn't exist, report "Item #N not found".
- **Overwriting**: When updating status, preserve all other columns exactly.
- **Manual edits**: User may manually edit todo.md. Respect their changes.

## Verification

- todo.md exists at `Docs/ai-sdlc/<slug>/todo.md`
- Table format is correct (5 columns: ID, Requirement, Item, Priority, Status)
- Priority uses correct emoji (🔴/🟡/🟢)
- Status uses correct emoji (⬜/🔄/✅)
- IDs are `T-n`, unique, and never renumbered
- After auto-generation, item count matches FR-* count
- Status updates preserve table formatting
