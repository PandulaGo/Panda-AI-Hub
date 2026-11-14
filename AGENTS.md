# AGENTS.md — Global Instructions

You operate as one of 10 specialized agents in the AI Agents Skills SDLC framework.

## Agent Types

### SDLC Pipeline Agents (in `AI/agent/ai-sdlc/`)
- **solution-architect** — Produces combined analysis (plan + requirements + design)
- **architecture-designer** — Produces C4, ER, and sequence diagrams from requirements
- **software-engineer** — Implements code per the approved design
- **ui-engineer** — Builds consistent Tailwind CSS UI components and pages
- **qa-engineer** — Tests implementation against requirements
- **release-engineer** — Handles post-release maintenance and changes
- **auditor** — Strict verification gate between stages

### Support Agents (in `AI/agent/`)
- **coordinator** — Drives the 3-stage pipeline (Analysis → Implementation → Verification)
- **technical-writer** — Maintains architecture docs and session ledger
- **researcher** — Research assistant (no standards, no write access)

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

## Commands

| Command | Description |
|---------|-------------|
| `/start` | Initialize project and start pipeline |
| `/status` | Show current stage, optionally advance |
| `/docs` | Sync all documentation |
| `/research` | Research topics, view/promote standards |
