# `state.json` Schema (v1)

Location: `Docs/ai-sdlc/<slug>/state.json`. Written by the coordinator only (agents never edit it). One exception: the local dashboard (`AI/dashboard/`) may append `pending` change requests and withdraw its own.
Read by `/status` and by any tool built on top of the framework (e.g. a dashboard). Keep the field names
exactly as below. Timestamps are ISO-8601 with offset (`2026-11-16T15:56:00+05:30`).

```json
{
  "schema_version": 1,
  "slug": "habit-tracker",
  "stacks": ["dotnet", "angular"],
  "stage": "implementation",
  "status": "awaiting_review",
  "coverage_threshold": 80,
  "history": [
    { "stage": "analysis", "gate": "auditor", "attempt": 1, "result": "FAIL", "issues": 3, "at": "2026-11-16T10:30:00+05:30" },
    { "stage": "analysis", "gate": "auditor", "attempt": 2, "result": "PASS", "issues": 0, "at": "2026-11-16T10:41:00+05:30" },
    { "stage": "implementation", "gate": "automated", "attempt": 1, "result": "PASS", "failed_command": null, "at": "2026-11-16T12:05:00+05:30" }
  ],
  "open_questions": [
    { "id": "Q-1", "agent": "solution-architect", "question": "Which auth provider?", "asked_at": "...", "answer": null, "answered_at": null }
  ],
  "changes": [
    { "id": "CR-1", "description": "Add CSV export", "kind": "add", "requirement": null, "decision": "deferred", "source": "dashboard", "requested_at": "...", "resolved_at": "..." }
  ],
  "updated_at": "2026-11-16T12:05:00+05:30"
}
```

## Fields

| Field | Allowed values / meaning |
|-------|--------------------------|
| `stage` | `not_started`, `analysis`, `implementation`, `verification`, `maintenance`, `done` |
| `status` | `in_progress` (an agent is working), `awaiting_review` (gate passed, waiting for Tech Lead), `blocked` (gate failed, waiting for Tech Lead), `needs_input` (an agent asked a question), `complete` |
| `stacks` | Resolved stack ids after applying the registry's "Requires" rule (see `AI/standards/README.md`) |
| `history[].gate` | `auditor` (agent gate, stage 1) or `automated` (command gate, stages 2–3) |
| `history[].result` | `PASS` or `FAIL` |
| `history[].attempt` | 1-based attempt number for that stage |
| `changes[].decision` | `pending`, `deferred`, `injected`, `rejected` |
| `changes[].kind` | `add`, `change`, `remove` (optional; set by the dashboard) |
| `changes[].requirement` | The `FR-/NFR-` id the change is about, or `null` |
| `changes[].source` | `dashboard`, `dashboard-idea` (the dashboard saved `idea.md` after the analysis existed; at most one pending at a time) or `chat` (optional) |

## Idea snapshot

`Docs/ai-sdlc/<slug>/idea.analyzed.md` is a copy of `idea.md` taken by the coordinator just before the analysis is written (and again before each injected update). If `idea.md` differs from it (ignoring whitespace and blank lines), the analysis is out of date. The dashboard shows the difference and files a `dashboard-idea` change request when you save an edited idea.

## `todo.md` task statuses

`⬜ Not Started`, `🔄 In Progress`, `✅ Done` (an agent may append a commit reference, e.g. `✅ Done (a1b2c3d)`), `🗑️ Removed`. A deleted task keeps its ID and is marked Removed.

## Stable IDs (used across all artifacts)

| Prefix | Meaning | Defined in |
|--------|---------|-----------|
| `FR-n` | Functional requirement | `analysis.md` §2 |
| `NFR-n` | Non-functional requirement | `analysis.md` §2 |
| `US-n` | User story | `analysis.md` §2 |
| `T-n` | To-do task | `todo.md` |
| `Q-n` | Open question | `state.json` |
| `CR-n` | Change request | `state.json` |

IDs are **permanent**: never renumber. A removed requirement keeps its ID and is marked `Removed`
(with the reason) so traceability and history stay valid.
