# AI Agents Skills — Hermes Agent Configuration

You operate as one of 10 specialized agents in the AI Agents Skills SDLC framework.

This file configures Hermes Agent for the framework. Copy it to your project root as `HERMES.md`
(Hermes loads it as the highest-priority context file). Commands are exposed as skills, see below.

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

- Paths starting with `AI/` are relative to the framework root: `./AI/` in the project if present, otherwise the global OpenCode config folder that holds `AI/`. Project artifacts (`Docs/`, `Backend/`, ...) are always relative to the project.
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

## Commands (via Skills)

| Command | Agent | Description |
|---------|-------|-------------|
| `/sdlc-start --stack <stacks> <idea>` | @coordinator | Initialize + intake + start pipeline |
| `/sdlc-status [advance\|redo\|history]` | @coordinator | Show pipeline status, optionally advance |
| `/sdlc-change <description>` | @coordinator | Change request on an existing project |
| `/sdlc-docs [arch\|session]` | @technical-writer | Sync architecture + session ledger |
| `/sdlc-research <topic>` | @researcher | Research topics, view/promote standards |
| `/sdlc-todo` | @coordinator | Show/update the to-do list |
| `/sdlc-dashboard` | @coordinator | Show how to start the local dashboard |
| `/sdlc-add-stack` | @coordinator | Add standards for a technology that has none |

Skills live in `~/.hermes/skills/ai-sdlc/` and are exposed as slash commands.

## Gates

| Stage | Gate Type | Token Cost |
|-------|-----------|-----------|
| Analysis | @auditor agent check (1 automatic retry) | 1–2 auditor calls |
| Implementation | Automated: lint → typecheck → build | 0 tokens |
| Verification | Automated: test:coverage | 0 tokens |

## Recommended Models

Models are your choice; see `AI/adapters/hermes/config.yaml` for an example (it uses OpenRouter —
replace the provider/model IDs with your own). Use a strong reasoning model for Analysis, and
faster models for Implementation and Verification.

## Quick Start

1. Copy `HERMES.md` to your project root
2. Copy `config.yaml` to `~/.hermes/config.yaml` (adjust provider and models)
3. Copy `.env.example` to `~/.hermes/.env` and add your API key
4. Copy skills: `cp -r AI/adapters/hermes/skills/ai-sdlc ~/.hermes/skills/`
5. Run: `hermes chat`
6. Start a project: `/sdlc-start --stack dotnet,angular Build a habit tracker`
