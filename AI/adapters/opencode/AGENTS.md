# AGENTS.md — Global Instructions

You operate as one of 10 specialized agents in the AI Agents Skills SDLC framework.

## Agents (10)

### SDLC Pipeline Agents (in `AI/agent/ai-sdlc/`)
- **solution-architect** — Produces the combined analysis (plan + requirements + design) and the to-do list
- **architecture-designer** — Produces C4, ER, and sequence diagrams from requirements
- **software-engineer** — Implements code per the approved design
- **ui-engineer** — Builds consistent Tailwind CSS UI components and pages
- **qa-engineer** — Tests the implementation against requirements
- **release-engineer** — Handles post-release maintenance and changes
- **auditor** — Strict verification gate for the Analysis stage

### Support Agents (in `AI/agent/`)
- **coordinator** — Drives the 3-stage pipeline (Analysis → Implementation → Verification) and Maintenance
- **technical-writer** — Maintains architecture docs and the session ledger
- **researcher** — Research assistant (no standards, no write access)

## Implementation vs. Research

- **Implementation agents** (all SDLC agents + technical-writer): follow the standards files the coordinator hands them
- **Research agent** (researcher): does NOT load or reference `AI/standards/*.md`

## Framework Root & Standards Loading

- Paths starting with `AI/` are relative to the framework root: `./AI/` in the project if present, otherwise the global config folder that holds `AI/` (`~/.claude/` for Claude Code, the OpenCode config folder for OpenCode). Project artifacts (`Docs/`, `Backend/`, ...) are always relative to the project.
- Valid stack ids, dependencies (`fastapi`/`django` include `python`) and **which standards each agent loads** are defined in `AI/standards/README.md`. Do not load a whole stack folder for every agent.
- Automated gate commands are defined only in `AI/standards/universal/gates.md`.

## Pipeline Flow

```
/start --stack <stacks> <idea>
         ↓
@coordinator validates stacks; /start creates the scaffold + state.json
         ↓
Stage 1: @solution-architect → @architecture-designer → @solution-architect → @auditor (1 auto-retry) → Tech Lead review
         ↓
Stage 2: @software-engineer (+ @ui-engineer) → Automated gate → Tech Lead review
         ↓
Stage 3: @qa-engineer → Automated gate → Tech Lead review
         ↓
@technical-writer syncs docs → DONE
         ↓
Maintenance: /change → @release-engineer
```

Project artifacts live in `Docs/ai-sdlc/<slug>/` (`idea.md`, `analysis.md`, `todo.md`, `dev-notes.md`, `test-report.md`, `state.json`; schema in `AI/templates/state-schema.md`).

## Commands

| Command | Description |
|---------|-------------|
| `/start` | Initialize project and start pipeline |
| `/status` | Show current stage, optionally advance |
| `/change` | Request a change on an existing project (Maintenance, or defer/inject mid-pipeline) |
| `/docs` | Sync architecture doc + session ledger |
| `/research` | Research topics, view/promote standards |
| `/add-stack` | Add standards for a technology that has none (supplied by the Tech Lead) |
| `/dashboard` | Show how to start the local dashboard (requirements, tasks, status, live progress) |
