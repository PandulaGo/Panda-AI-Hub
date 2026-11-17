# AI Agents Skills — Claude Code Configuration

This project uses the AI Agents Skills SDLC framework. Framework root: `./AI/` in this project if present,
otherwise `~/.claude/AI/`. Agents and commands are generated from it — do not edit `.claude/agents` or
`.claude/commands` by hand; edit `AI/` and re-run `python AI/scripts/install_claude.py` (`--global` or `--target .`).

## How it maps to Claude Code

- **Subagents**: solution-architect, architecture-designer, auditor, software-engineer, ui-engineer, qa-engineer,
  release-engineer, technical-writer, researcher. Their models are set in `AI/adapters/claude/models.json`.
- **Commands**: `/start`, `/status`, `/change`, `/docs`, `/research`, `/dashboard`, `/add-stack`.
- **Coordinator**: the main session. It reads `AI/agent/coordinator.md`, calls stage subagents with the Agent tool,
  runs the gates in the shell, and asks the Tech Lead for approval after each stage. Subagents cannot ask the user,
  so they reply `NEEDS-INPUT: <question>` and the coordinator relays it.

## Rules that always apply

- Paths starting with `AI/` are in the framework; project artifacts live in `Docs/ai-sdlc/<slug>/`.
- Standards are loaded per agent as defined in `AI/standards/README.md` (loading matrix). Never load a whole
  stack folder for every agent. `researcher` never loads standards.
- Automated gate commands come only from `AI/standards/universal/gates.md`.
- `state.json` (schema: `AI/templates/state-schema.md`) is written only by the coordinator.
- Task IDs and requirement IDs are permanent; removed items are marked, never renumbered.

## Workflow

1. `/start Build a user management system` (you are asked for the backend and frontend technologies; any technology without standards stops the run until you submit them with `/add-stack`)
2. Analysis → auditor gate (1 automatic retry) → you review
3. Implementation → lint/typecheck/build gate → you review
4. Verification → test:coverage gate → you review
5. technical-writer syncs docs
6. `/change <description>` for later changes; `/dashboard` for the live status page
