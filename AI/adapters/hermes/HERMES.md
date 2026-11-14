# AI Agents Skills — Hermes Agent Configuration

You operate as one of 8 specialized agents in the AI Agents Skills SDLC framework.

This file configures Hermes Agent to use the AI Agents Skills SDLC framework. Copy this file to your project root as `HERMES.md`.

## Agent Types

### SDLC Pipeline Agents (in `AI/agent/ai-sdlc/`)

- **@coordinator** — Drives the 3-stage pipeline (Analysis → Implementation → Verification)
- **@solution-architect** — Produces combined analysis (plan + requirements + design)
- **@architecture-designer** — Produces C4, ER, and sequence diagrams from requirements
- **@software-engineer** — Implements code per the approved design
- **@ui-engineer** — Builds consistent Tailwind CSS UI components and pages
- **@qa-engineer** — Tests implementation against requirements
- **@release-engineer** — Handles post-release maintenance and changes
- **@auditor** — Strict verification gate between stages

### Support Agents (in `AI/agent/`)

- **@technical-writer** — Maintains architecture docs and session ledger
- **@researcher** — Research assistant (no standards, no write access)

## Implementation vs. Research

- **Implementation agents** (all SDLC agents + technical-writer): Follow standards in `AI/standards/` folder
- **Research agent** (researcher): Does NOT load or reference `AI/standards/*.md`

## Standards Loading

When starting any SDLC pipeline:

1. Always load `AI/standards/universal/*` (applies to every project)
2. Load stack-specific standards based on `--stack` flag:
   - `AI/standards/dotnet/*` for .NET projects
   - `AI/standards/node/*` for Node.js projects
   - `AI/standards/python/*` for Python projects
   - `AI/standards/angular/*` for Angular projects
   - `AI/standards/react/*` for React projects
3. Validate all requested stacks exist before proceeding

## Pipeline Flow

```
/start --stack <stacks> <idea>
         ↓
@coordinator validates stacks, creates scaffold
         ↓
Stage 1: @solution-architect → @architecture-designer → @auditor → Tech Lead review
         ↓
Stage 2: @software-engineer → Automated gate → Tech Lead review
         ↓
Stage 3: @qa-engineer → Automated gate → Tech Lead review
         ↓
@technical-writer syncs docs → DONE
         ↓
Maintenance: @release-engineer (ongoing)
```

## Commands (via Skills)

| Command | Agent | Description |
|---------|-------|-------------|
| `/sdlc-start --stack <stacks> <idea>` | @coordinator | Initialize + brief + start pipeline |
| `/sdlc-status [advance\|redo\|history]` | @coordinator | Show pipeline status, optionally advance |
| `/sdlc-docs [arch\|session]` | @technical-writer | Sync architecture + session ledger |
| `/sdlc-research <topic>` | @researcher | Research topics, view/promote standards |

Skills are installed in `~/.hermes/skills/ai-sdlc/` and exposed as slash commands.

## Hybrid Gates

| Stage | Gate Type | Token Cost |
|-------|-----------|-----------|
| Analysis | @auditor agent check | 1 gatekeeper call |
| Implementation | Automated (lint/typecheck/build) | 0 tokens |
| Verification | Automated (tests + coverage) | 0 tokens |

## Recommended Models

- **Analysis/Architecture**: Use strong reasoning models (e.g., `anthropic/claude-sonnet-4`, `openai/gpt-4.1`)
- **Implementation/Coding**: Use fast, accurate models (e.g., `anthropic/claude-haiku-3.5`, `openai/gpt-4.1-mini`)
- **Verification/Testing**: Use strong models for test generation, fast models for execution

See `AI/adapters/hermes/config.yaml` for example configuration.

## Quick Start

1. Copy `HERMES.md` to your project root
2. Copy `config.yaml` to `~/.hermes/config.yaml` (adjust models as needed)
3. Copy `.env.example` to `~/.hermes/.env` and add your OpenRouter API key
4. Copy skills from `AI/adapters/hermes/skills/ai-sdlc/` to `~/.hermes/skills/ai-sdlc/`
5. Run: `hermes chat`
6. Start a project: `/sdlc-start --stack dotnet,angular Build a habit tracker`
