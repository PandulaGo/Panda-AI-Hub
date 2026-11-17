# AI Agents Skills — Multi-Agent SDLC Framework

**Version 3.7.0** — see [CHANGELOG.md](./CHANGELOG.md) for the full version history.

A **Claude Code–first** multi-agent SDLC framework (OpenCode and Hermes adapters are optional) that runs a software idea through a 3-stage pipeline
(Analysis → Implementation → Verification) with hybrid verification gates, then keeps it maintained.
Naming, architecture, code style, testing, git and documentation conventions are defined once and applied
to every project.

## Why This Framework Exists

I have built several applications with AI coding tools and kept hitting the same limits: naming drifted
between projects, architecture decisions were forgotten, and documentation was whatever a session happened
to produce. This framework fixes **consistency**:

- Naming, architecture, code style, testing and git conventions are defined once in `AI/standards/`
- Every project gets the same folder structure and the same documentation set
- Every idea goes through the same disciplined, gated pipeline
- Tech stacks are validated before a project starts

I am new to framework-level tooling and I keep improving this as I learn; it is built on the SDLC.

**Reference application:** a web calculator, to be built with this framework. The inputs and a measurement log are in [`examples/calculator/`](./examples/calculator/); the link to the finished app goes here once it has been run.

## Architecture Overview

### 10 Agents

| Agent | Role | Mode | Location |
|-------|------|------|----------|
| `coordinator` | Drives the pipeline, enforces gates | primary | `AI/agent/` |
| `solution-architect` | Analysis: plan + requirements + design + to-do list | subagent | `AI/agent/ai-sdlc/` |
| `architecture-designer` | C4, ER and sequence diagrams | subagent | `AI/agent/ai-sdlc/` |
| `auditor` | Analysis-stage quality gate | subagent | `AI/agent/ai-sdlc/` |
| `software-engineer` | Implementation (backend + logic) | subagent | `AI/agent/ai-sdlc/` |
| `ui-engineer` | Consistent Tailwind CSS UI | subagent | `AI/agent/ai-sdlc/` |
| `qa-engineer` | Testing and validation | subagent | `AI/agent/ai-sdlc/` |
| `release-engineer` | Maintenance and changes | subagent | `AI/agent/ai-sdlc/` |
| `technical-writer` | Architecture docs + session ledger | primary + subagent | `AI/agent/` |
| `researcher` | Research (no standards, no write access) | primary | `AI/agent/` |

### 3-Stage Pipeline

```
/start --stack dotnet,angular <idea>
         ↓
/start validates stacks, creates scaffold + state.json
         ↓
Stage 1: @solution-architect → @architecture-designer → @solution-architect
         → @auditor gate (1 automatic retry) → Tech Lead review
         ↓
Stage 2: @software-engineer (+ @ui-engineer) → lint → typecheck → build → Tech Lead review
         ↓
Stage 3: @qa-engineer → test:coverage gate → Tech Lead review
         ↓
@technical-writer syncs docs → DONE
         ↓
Maintenance: /change → @release-engineer
```

### Hybrid Gates (saves tokens)

| Stage | Gate | Cost |
|-------|------|------|
| Analysis | `@auditor` agent check; 1 automatic retry on FAIL | 1–2 auditor calls |
| Implementation | Automated: `lint` → `typecheck` → `build` | 0 tokens |
| Verification | Automated: `test:coverage` (tests + 80% coverage) | 0 tokens |

Exact commands per stack are in `AI/standards/universal/gates.md` (one source of truth).

### 7 Commands

| Command | Agent | Description |
|---------|-------|-------------|
| `/start --stack <stacks> <idea>` | coordinator | Detect slug, scaffold the project, capture the idea, start Analysis |
| `/status [advance\|redo\|history]` | coordinator | Show pipeline status; `advance` approves the current stage |
| `/change <description>` | coordinator | Bug fix / enhancement / new feature on an existing project |
| `/docs [arch\|session]` | technical-writer | Sync architecture doc and session ledger |
| `/research <topic>` | researcher | Research, view or promote standards |
| `/dashboard` | coordinator | Shows how to start the local dashboard |
| `/add-stack <id>` | coordinator | Add standards for a technology that has none (you supply them; required before work can start) |

## Dashboard

A small local web page that shows what the agents are doing, so you are no longer working blind. It needs only
Python 3 (no packages) and listens on `127.0.0.1` only.

```bash
cd /path/to/your-project                       # the folder that contains Docs/ai-sdlc/
python /path/to/AI/dashboard/server.py         # prints a URL and opens your browser
python /path/to/AI/dashboard/server.py --demo  # try it on a bundled sample project first
```

| Tab | Shows |
|-----|-------|
| Overview | Pipeline stages with gate results, what needs your attention (blocked gate, agent questions, pending changes, coverage gaps) |
| Requirements | Every `FR-`/`NFR-` with its design component, task progress, built status and test result; gaps highlighted |
| Tasks | Board (Not started / In progress / Done) with search and filters; start, finish, edit, add, delete, restore |
| Verification | Test totals, coverage vs threshold, traceability matrix, bugs |
| Diagrams | The C4 / ER / sequence diagrams from `Docs/diagrams/` |
| Files / Activity | Any artifact rendered readably; gate history, agent questions, change requests |

The page refreshes itself every couple of seconds, so you can watch tasks move while `@software-engineer` works.

**Editing rules (so the agents and you never fight over a file):**
- **Idea first:** with no project yet, the dashboard opens on a "Start here: describe your idea" box. Create project writes `Docs/ai-sdlc/<slug>/idea.md` and `state.json` (same slug rule as `/start`). Then run `/start` in Claude Code: it reads the idea, asks which backend/frontend technology you want, creates the rest of the scaffold and begins Analysis.
- **Guided steps:** a 9-step road map (start, choose technologies, describe the idea, analysis, your approvals, implementation, verification) with the current step highlighted. With no project yet, the dashboard opens on the full list so you know what to do from the very beginning.
- **What to do next:** the Overview starts with one plain-language next step (review a stage, answer an agent, decide a change, add missing standards) and a button that copies the command to paste into Claude Code.
- **Stacks tab:** the technologies this project uses, whether each has standards (and gate commands), and which technologies are registered. A technology without standards is flagged red and you are pointed to `/add-stack`.
- **Diagrams tab:** a diagram that exists only as Mermaid source (no image rendered) is still shown, with an install hint.
- **Idea tab:** edit `idea.md` (your plain-language requirements) in the page. Before the analysis exists, it simply feeds the
  analysis. After it exists, saving a difference files one pending change request; run `/status` in Claude Code and the coordinator
  asks you to defer or inject, then the architect updates `analysis.md`, design and tasks **in place** (IDs never renumbered,
  untouched requirements stay as they are). Wording-only edits are reported as "no requirement impact".
- Task edits are written to `todo.md`. **Delete is soft**: the task keeps its ID and is marked `🗑️ Removed` (restorable), and
  agents skip it. The previous file is saved as `.todo.md.bak`.
- If an agent changed `todo.md` after your page loaded it, your save is refused and the page reloads, so nothing is overwritten.
- **Requirements are never edited directly.** "Request change" adds a `pending` change request (`CR-n`) to `state.json`; the
  coordinator asks you to **defer** or **inject** it at the next pause, and keeps design, tests and traceability consistent.
- Safety: localhost only, foreign Host/Origin headers rejected, no external network calls, no data leaves your machine.

## Install

The framework is one folder, `AI/`. For Claude Code a small installer turns it into native subagents and slash
commands; nothing else is needed.

### Claude Code — global install (recommended: one copy for every project)

```bash
git clone https://github.com/PandulaGo/PandAI-Hub && cd PandAI-Hub
python AI/scripts/install_claude.py --global
```
This copies `AI/` to `~/.claude/AI/` and writes 9 subagents to `~/.claude/agents/` and 7 commands to
`~/.claude/commands/`. Open any project in Claude Code and run:

```
/start --stack react Build a calculator
```
Standards and agents are shared by all projects; each project only gets its own `Docs/ai-sdlc/<slug>/`.
Re-run the installer after you edit anything in `AI/` or `AI/adapters/claude/models.json`.

### Claude Code — project install (pin a version per project)

Put `AI/` in the project (copy or git submodule), then `python AI/scripts/install_claude.py --target .`.
This writes `.claude/agents/`, `.claude/commands/` and `CLAUDE.md` inside the project. Project-level agents
override global ones of the same name, and a project-local `AI/` overrides `~/.claude/AI/`.

### How it works in Claude Code

- **The main session is the coordinator.** It must pause for your approval after every stage and ask you
  questions; subagents cannot ask you anything. `/start`, `/status`, `/change` tell the main session to read
  `AI/agent/coordinator.md` and call the stage subagents with the Agent tool.
- **Subagents** (generated, do not edit by hand): solution-architect, architecture-designer, auditor,
  software-engineer, ui-engineer, qa-engineer, release-engineer, technical-writer, researcher.
- When a subagent needs a decision it replies `NEEDS-INPUT: ...`; the coordinator asks you and re-invokes it.
- Automated gates (lint, typecheck, build, test:coverage) run in your shell using only `AI/standards/universal/gates.md`.

### Optional: OpenCode

1. Copy `AI/` next to your global `opencode.jsonc` (e.g. `~/.config/opencode/`) and merge
   `AI/adapters/opencode/opencode.jsonc` into it (paths are relative to that file). Or put both in the project root.
2. Copy `AI/adapters/opencode/AGENTS.md` to the project root (or to the global OpenCode config folder, e.g. `~/.config/opencode/`): OpenCode loads `AGENTS.md` only from there.
3. Set `OPENCODE_GO_API_KEY` in the environment; confirm model IDs with `curl https://opencode.ai/zen/v1/models`
   and list them in `AI/scripts/models.txt`.
4. Run `python AI/scripts/validate_framework.py` (must report 0 errors).

### Hermes Agent

```bash
cp AI/adapters/hermes/HERMES.md /path/to/project/HERMES.md
cp AI/adapters/hermes/config.yaml ~/.hermes/config.yaml      # example uses OpenRouter — change provider/models
cp AI/adapters/hermes/.env.example ~/.hermes/.env            # add your API key
cp -r AI/adapters/hermes/skills/ai-sdlc ~/.hermes/skills/
```
Hermes skills are thin wrappers around `AI/command/*.md`. Unrelated example skills are in `AI/adapters/hermes/extras/`.

## Models

**Claude Code** — one model per agent, set in `AI/adapters/claude/models.json` (`opus`, `sonnet`, `haiku`, `fable`,
or `inherit` to use your main session's model), then re-run the installer:

| Agent | Default | Why |
|-------|---------|-----|
| solution-architect | opus | Analysis quality drives everything after it |
| auditor | sonnet | A different model than the author, so review is not a model agreeing with itself |
| architecture-designer, software-engineer, ui-engineer, qa-engineer, release-engineer, researcher | sonnet | Strong at routine implementation and tests |
| technical-writer | haiku | Doc sync is cheap, mechanical work |

The main session (coordinator) uses whatever model you chose for the session. If you want to spend less,
change `solution-architect` to `sonnet`; if a stage keeps failing its gate, raise that agent to `opus`.
The installer and `validate_framework.py` reject unknown model values.

**OpenCode (optional)** — free-tier models (e.g. `big-pickle`, `beam-free`) can only be an agent you talk to
directly, never a subagent; subagents must use paid models. `validate_framework.py` enforces this and checks IDs
against `AI/scripts/models.txt`.

## Standards

```
AI/standards/
├── README.md               # Stack registry + which agent loads which files (loading matrix)
├── universal/              # project-structure, code-style, testing, git, api-design, gates
├── dotnet/                 # architecture, naming, csharp, efcore, aspnet
├── node/                   # architecture, naming, typescript, express
├── python/                 # architecture, naming, python-conventions        (base)
├── django/                 # architecture, django-conventions                (needs python)
├── fastapi/                # architecture, fastapi-conventions               (needs python)
├── angular/                # architecture, naming, angular-conventions
└── react/                  # architecture, naming, react-conventions
```

Stack ids are the folder names. `fastapi` and `django` automatically include `python`.
Agents receive only the files the loading matrix assigns them — not whole folders.

```
/start --stack fastapi,react Build a blog       → loads python + fastapi + react   ✅
/start --stack vue Build a blog                 → ERROR: No standards defined for: vue
```

### Supported Combinations

| Backend | Frontend | `--stack` |
|---------|----------|-----------|
| .NET | Angular / React | `dotnet,angular` / `dotnet,react` |
| Node.js (Express) | Angular / React | `node,angular` / `node,react` |
| Python + Django | Angular / React | `django,angular` / `django,react` |
| Python + FastAPI | Angular / React | `fastapi,angular` / `fastapi,react` |

### Adding a stack

1. Create `AI/standards/<id>/` with `architecture.md`, `naming.md` (not needed for a framework stack) and `<framework>-conventions.md`
2. Add a row to the registry in `AI/standards/README.md` and a row in `AI/standards/universal/gates.md`
3. Run `python AI/scripts/validate_framework.py`

## Project Structure (identical in every project)

```
project-root/
├── Backend/  Frontend/  Tests/  Scripts/
├── Configurations/          # .env (git-ignored), appsettings.backend.json, appsettings.frontend.json
├── .gitignore  .dockerignore
└── Docs/
    ├── architecture-and-api-reference.md
    ├── context-ledger.md
    ├── diagrams/            # C4, ER, sequence (.mmd + .png)
    └── ai-sdlc/<slug>/      # idea.md, analysis.md, todo.md, dev-notes.md, test-report.md, state.json
```

`AI/` itself is in the project root only for a project-local install.

## Artifacts, IDs and State

- `Docs/ai-sdlc/<slug>/state.json` records stage, status, gate history, open questions and change requests.
  Only the coordinator writes it; its schema is `AI/templates/state-schema.md`.
- Stable IDs are never renumbered: `FR-n`, `NFR-n`, `US-n` (requirements), `T-n` (tasks), `Q-n`, `CR-n`.
  A removed item keeps its ID and is marked `Removed`.
- Mid-pipeline changes: the coordinator stops and asks you to **defer** or **inject** the change; it never absorbs it silently.

## Quick Start

```
/start --stack dotnet,angular Build a habit tracking app with daily check-ins
```
The slug is taken from your git remote (never typed). Then: review each stage → `/status advance` →
Implementation → Verification → `/docs` → later changes with `/change`.

## File Reference

| Path | Purpose |
|------|---------|
| `AI/agent/coordinator.md`, `technical-writer.md`, `researcher.md` | Support agents |
| `AI/agent/ai-sdlc/*.md` | Pipeline agents |
| `AI/command/{start,status,change,docs,research}.md` | Slash commands (single source for all tools) |
| `AI/standards/` | Standards, registry and loading matrix |
| `AI/templates/` | Intake, analysis, architecture, ledger, `state-schema.md`, `scaffold/` |
| `AI/adapters/claude/` | `CLAUDE.md` and `models.json` (per-agent Claude model) |
| `AI/adapters/opencode/`, `hermes/` | Optional OpenCode and Hermes adapters |
| `AI/dashboard/server.py`, `index.html` | Local dashboard (`sample/` is the demo project) |
| `AI/scripts/validate_framework.py` | Offline consistency check (run after every edit) |
| `AI/scripts/install_claude.py` | Generates Claude Code agents/commands (`--global` or `--target`) |
| `examples/calculator/` | Inputs and run log for the reference app (intake, how to run, token/problem log) |
| `docs/` | Articles and extra documentation |

## Known Limitations / Roadmap

- No deployment/CI stage yet (Dockerfile, pipeline, release checklist)
- Dashboard: no editing of requirements (by design, change requests only), no answering agent questions from the page, no authentication (localhost only)
- Stack standards are large (about 6–11k tokens per stack); the loading matrix limits who reads what, but they could be slimmed
- Claude Code adapter is generated and checked offline, but has not yet been run end to end on a real project; the reference calculator run will be the first real test
- OpenCode model IDs (`kimi-k3`, `beam-free`) are unverified for your account
- Token savings from v3 are estimated, not yet measured — the reference app will provide real numbers

## Version History

| Version | Key Changes |
|---------|-------------|
| 3.7.0 | Requirements first: create a project from the dashboard, then `/start` asks the technologies |
| 3.6.0 | Guided start-to-finish steps in the dashboard (also shown before any project exists) |
| 3.5.0 | Dashboard covers everything: next-step card, Stacks tab, unrendered-diagram fallback |
| 3.4.0 | Technology asked from the user; unknown technology stops until the user submits standards (`/add-stack`) |
| 3.3.1 | Idea changes also update affected Mermaid diagrams |
| 3.3.0 | Dashboard Idea tab; `idea.analyzed.md` snapshot; idea edits after analysis become change requests the architect applies in place |
| 3.2.0 | Claude Code first: global/project installer, per-agent Claude models (`models.json`), main-session coordinator, OpenCode/Hermes optional |
| 3.1.1 | Reference-app kit (`examples/calculator/`) |
| 3.1.0 | Local dashboard, `/dashboard`, soft-delete tasks, dashboard change requests |
| 3.0.1 | Fixes: subagent models, stack ids, loading matrix, one artifact path, state schema, gates file, `/change`, adapters, validator |
| 3.0.0 | 10 role-named agents, 3 stages, hybrid gates, layered standards, tool-agnostic |
| 2.1.x | Token usage reductions; free-tier subagent restriction |
| 2.0.0 | Multi-agent 6-stage pipeline |
| 1.0.0 | Initial single-agent setup |

## License

MIT — see [LICENSE](./LICENSE).
