# Changelog

All notable changes to the AI Agents Skills SDLC Framework.

---

## [3.7.0] - 2026-11-17

### Added
- **Idea first.** The dashboard's first screen has a "Start here: describe your idea" box that creates `Docs/ai-sdlc/<slug>/` with `idea.md` and `state.json` (slug computed with the same rule as `/start`: git remote name, else folder name). Refuses an existing project (409) and ideas under 20 characters.
- `/start` resumes such a project (not_started): fills in missing scaffold, uses the saved idea without the intake questions, reads technologies from it before asking.

### Changed
- Guided steps reordered: create project → describe idea → choose technologies (requirements before technology).

---

## [3.6.0] - 2026-11-17

### Added (dashboard)
- **Guided steps** from the very beginning: 9 steps (start, choose technologies, describe idea, analysis, approve, implementation, approve, verification, finish), each marked done, current or to-do from `state.json`, `idea.md` and the standards check; who acts (you or the agents) and the command to use.
- With no project yet, the dashboard opens on the full step list instead of a bare "No project found".

---

## [3.5.0] - 2026-11-17

### Added (dashboard)
- **What to do next** card on the Overview with a button that copies the command (`/status advance`, `/add-stack <id>`, `/status`, `/change`, `/start`): covers stage approvals, blocked gates, agent questions, pending changes and idea drift.
- **Stacks tab**: technologies used by the project with standards status, the registered technologies, and a red flag plus attention item when a technology has no standards or gate commands.
- Diagrams that exist only as `.mmd` are shown (source plus install hint) instead of being invisible.
- Validator checks the stacks and next-step output on the sample.

---

## [3.4.0] - 2026-11-17

### Added
- **Technology selection is now a question, not a flag.** `/start` finds the backend/frontend technologies in the idea or asks
  the Tech Lead; `--stack` is optional. An alias table in `AI/standards/README.md` maps names (ASP.NET, Express...) to stack ids.
- **No standards, no work.** A technology without `AI/standards/<id>/` stops the run with a clear message; no scaffold is
  created, no similar stack is substituted, and there is no "continue without standards" option.
- `/add-stack <id>` + `AI/templates/stack-submission-template.md`: the Tech Lead submits architecture, naming/class,
  language conventions and the four gate commands; the coordinator organizes them into `AI/standards/<id>/`, adds the registry and
  gates rows, runs the validator and asks for review. It never invents standards. (Hermes skill `sdlc-add-stack` added.)

---

## [3.3.1] - 2026-11-17

### Fixed
- Idea changes now update the Mermaid diagrams too: the architect reports `DIAGRAMS-AFFECTED`, the coordinator sends only those to the architecture-designer, which edits and re-renders just those diagrams.

---

## [3.3.0] - 2026-11-17

### Added
- **Idea tab** in the dashboard: edit `idea.md` (the plain-language requirements) with stale-save protection, a `.idea.md.bak`
  backup, and your typing preserved across live refreshes.
- `idea.analyzed.md`: a snapshot the coordinator copies before the analysis is written. A difference means the analysis is
  out of date; the dashboard shows the diff, an Idea tab badge and an attention item.
- Saving an edited idea after the analysis exists files **one** pending change request (`source: "dashboard-idea"`),
  refreshed on further saves and withdrawn automatically if the idea is edited back to match.
- Coordinator section "Idea Changes" (defer or inject; wording-only changes can just refresh the snapshot) and architect
  section "Updating after an idea change" (edit `analysis.md` in place from the diff; `NO-REQUIREMENT-IMPACT` reply;
  removed requirements keep their IDs; reopening ✅ tasks needs your OK). `/status` also reports idea drift.
- Validator checks the idea-change wiring and the sample's baseline.

---

## [3.2.0] - 2026-11-17

### Changed
- **Claude Code is now the primary platform.** README, install steps and model guidance are written around Claude;
  OpenCode and Hermes remain as optional adapters.
- `AI/scripts/install_claude.py` rewritten: `--global` (copies `AI/` to `~/.claude/AI/` and writes agents and commands to
  `~/.claude/`) or `--target <project>`; generated agents now carry `name`, `description`, `tools` and `model`.
- Coordinator framework-root lookup also checks `~/.claude/AI/`.

### Added
- `AI/adapters/claude/models.json`: one Claude model per agent (`opus`, `sonnet`, `haiku`, `fable`, `inherit`); defaults put
  opus on analysis, sonnet on the auditor and engineering agents, haiku on documentation. The `model` frontmatter field and
  its values were checked against the current Claude Code subagent docs.
- Validator checks `models.json` (coverage, valid values, auditor differs from author) and test-generates the Claude agents.

### Notes
- The main session remains the coordinator because it must pause for approval and ask questions (subagents cannot).
- Not yet run end to end in a real Claude Code project.

---

## [3.1.1] - 2026-11-17

### Added
- `examples/calculator/`: filled intake, step-by-step run instructions and a `RUN-LOG.md` for recording measured tokens,
  retries and problems when the reference calculator is run through the pipeline. The app itself has not been
  generated yet; it must be run with your own OpenCode models.

---

## [3.1.0] - 2026-11-17

### Added
- **Local dashboard** (`AI/dashboard/`): dependency-free Python server + single HTML page showing pipeline status and gates,
  requirements with traceability (design component → tasks → built → tested), a task board, test report, diagrams, files,
  gate history, agent questions and change requests. Live refresh, light/dark, mobile friendly. `--demo` runs on a bundled sample.
- Task editing from the dashboard (status, priority, text, requirement, add, delete, restore) with atomic writes, a
  `.todo.md.bak` backup, and refusal of stale saves if an agent changed the file first.
- Requirement changes from the dashboard are **change requests**: appended to `state.json` `changes` as `pending`
  (`kind`, `requirement`, `source` fields added to the schema); the coordinator handles them at the next pause (defer/inject).
- `/dashboard` command (and Hermes `sdlc-dashboard` skill) with the start instructions.
- `🗑️ Removed` task status; `@software-engineer` and the coordinator skip removed tasks and ask before implementing a
  task that has no requirement reference.
- Validator checks the dashboard files and parses the bundled sample project as a regression test.

### Changed
- Only the coordinator writes `state.json`, now with one documented exception: the dashboard appends/withdraws change requests.

---

## [3.0.1] - 2026-11-16

Fixes for problems found in a review of v3.0.0. No new pipeline stages.

### Fixed
- **Subagents on free-tier models.** `architecture-designer`, `software-engineer`, `ui-engineer`, `release-engineer`
  and `auditor` were `mode: subagent` on `big-pickle`/`beam-free`, which fail with "free tier can only be used
  from within OpenCode". They now use paid models (`qwen3.6-plus`, `deepseek-v4-pro`, `deepseek-v4-flash`).
  `technical-writer` is `mode: all` on a paid model because the coordinator calls it.
- **Unconfirmed model IDs.** `deepseek-v4.1-flash` replaced with `deepseek-v4-flash`. `kimi-k3` and `beam-free`
  remain only on primary agents and are flagged for verification (`AI/scripts/models.txt`).
- **Documented stack examples failed validation** (`python,fastapi,react` had no `fastapi` folder). `django/` and
  `fastapi/` are now their own stack folders; they auto-include `python`. Python `architecture.md` was split in three.
- **Two artifact paths** (`Docs/sdlc/` vs `Docs/ai-sdlc/`). Everything now uses `Docs/ai-sdlc/<slug>/`.
- **Scaffold defined in two places.** `/start` is the only owner; the coordinator no longer creates it.
  The scaffold now also creates `.gitignore`, `.dockerignore` and `state.json` from templates.
- **Install location.** The adapter said "copy to project root" with relative paths, forcing a copy of `AI/` in every
  project. Global install (recommended) and project-local install are both documented, with a framework-root rule.
- **Claude adapter** had missing headings and listed agents Claude Code does not read. It is now generated by
  `AI/scripts/install_claude.py`. Hermes README path (`skills/sdlc` → `skills/ai-sdlc`) fixed; Hermes skills are
  thin wrappers over `AI/command/*.md`.
- **`scaffold/env.txt`** contained settings from an unrelated project (report manager/worker, a certificate
  password default). Replaced with a generic template.
- `architecture-designer` asked the user questions directly; subagents now use `NEEDS-INPUT`.
- `solution-architect` can now edit (needed for targeted revisions after a gate failure).
- Agent counts corrected: the framework has **10** agents (v3.0.0 text said 8 and 10→8).

### Added
- `AI/standards/README.md`: stack registry and **loading matrix** (each agent loads only its files, not whole folders).
- `AI/standards/universal/gates.md`: exact lint/typecheck/build/test:coverage commands per stack; fixed
  `package.json` script names; coverage threshold mechanism.
- `AI/templates/state-schema.md` and `scaffold/state.json`; stable IDs (`FR-`, `NFR-`, `US-`, `T-`, `Q-`, `CR-`).
- `/change` command and Maintenance routing; defer-vs-inject handling of mid-pipeline changes (restored from v2).
- One automatic retry of the Analysis gate (revision edits only what the auditor flagged).
- `AI/scripts/validate_framework.py` (offline consistency check) and `AI/scripts/install_claude.py`.
- `LICENSE` (MIT), `.gitignore`; `medium-article-v3.md` moved to `docs/`.

### Changed
- `/status advance` only works when `status` is `awaiting_review`.
- Hermes `config.yaml` marked as an OpenRouter example; Discord example skills moved to `AI/adapters/hermes/extras/`.
- Token savings claimed for v3.0.0 are **estimated**, not measured.

### Migration
Replace your `AI/` folder and `opencode.jsonc` agents block, then run `python AI/scripts/validate_framework.py`.
Existing projects: rename `Docs/sdlc/<slug>/` to `Docs/ai-sdlc/<slug>/` if you created it, and add the new fields
from `AI/templates/state-schema.md` to `state.json`.

---

## [3.0.0] - 2026-10-25

### Major Changes

#### Architecture Simplification
- **Role-based agent names** (10 agents: planner + requirements + designer merged into `solution-architect`; `architecture-designer` and `ui-engineer` added)
- **Pipeline stages reduced: 6 → 3** (Analysis → Implementation → Verification)
- **Commands reduced: 9 → 4** (`/start`, `/status`, `/docs`, `/research`)
- **Artifacts reduced: 6 → 3** per project (`analysis.md`, `dev-notes.md`, `test-report.md`)

#### Agent Renames
| Old Name | New Name | Reason |
|----------|----------|--------|
| orchestrator | coordinator | Clearer pipeline coordination role |
| planner + requirements + designer | solution-architect | Merged into single analysis stage |
| developer | software-engineer | Professional title, distinguishes from qa-engineer |
| tester | qa-engineer | Professional title |
| maintainer | release-engineer | Clearer post-release role |
| gatekeeper | auditor | More professional verification role |
| _(new)_ | architecture-designer | Diagrams (C4, ER, sequence) |
| _(new)_ | ui-engineer | Consistent Tailwind UI |
| doc-agent | technical-writer | Professional title |
| learn | researcher | Noun-based name, moved outside ai-sdlc/ |

#### Hybrid Gates
- **Stage 1 (Analysis):** Agent-based gate (@auditor) — checks document quality
- **Stage 2 (Implementation):** Automated gate (lint/typecheck/build) — 0 token cost
- **Stage 3 (Verification):** Automated gate (tests + coverage) — 0 token cost
- **Token savings:** estimated reduction in gate-related token usage (not measured)
- **No gate retries** — fail fast, manual review by Tech Lead

#### Standards Restructure
- **Layered standards:** Universal (always loaded) + Stack-specific (loaded per `--stack` flag)
- **Stack validation:** Framework validates stacks exist before starting pipeline
- **Standards-first approach:** New tech stacks must be defined before use
- **5 tech stacks supported:**
  - `.NET` (ASP.NET + EF Core) — 5 standards files
  - `Node.js` (Express + TypeScript) — 4 standards files
  - `Python` (Django + FastAPI) — 5 standards files
  - `Angular` — 3 standards files
  - `React` — 3 standards files

#### Tool-Agnostic Design
- Agent prompts use plain text references (no tool-specific syntax)
- Standards files are universal markdown
- Adapters for different AI tools:
  - `AI/adapters/opencode/opencode.jsonc`
  - `AI/adapters/claude/CLAUDE.md`
  - `AI/adapters/hermes/` (HERMES.md, config.yaml, .env.example, skills)

#### Structural Changes
- `AI/agent/SDLC AI/agent/` renamed to `AI/agent/ai-sdlc/`
- Support agents (`technical-writer`, `researcher`) moved outside `ai-sdlc/`
- Root `opencode.jsonc` removed — use adapters instead
- All agents now use professional role-based names

### New Files
- `AI/standards/universal/project-structure.md`
- `AI/standards/universal/api-design.md`
- `AI/standards/dotnet/csharp-conventions.md`
- `AI/standards/dotnet/efcore-conventions.md`
- `AI/standards/dotnet/aspnet-conventions.md`
- `AI/standards/node/architecture.md`
- `AI/standards/node/naming.md`
- `AI/standards/node/typescript-conventions.md`
- `AI/standards/node/express-conventions.md`
- `AI/standards/python/architecture.md`
- `AI/standards/python/naming.md`
- `AI/standards/python/python-conventions.md`
- `AI/standards/python/django-conventions.md`
- `AI/standards/python/fastapi-conventions.md`
- `AI/standards/angular/architecture.md`
- `AI/standards/angular/naming.md`
- `AI/standards/angular/angular-conventions.md`
- `AI/standards/react/architecture.md`
- `AI/standards/react/naming.md`
- `AI/standards/react/react-conventions.md`
- `AI/agent/coordinator.md`
- `AI/agent/ai-sdlc/solution-architect.md`
- `AI/agent/ai-sdlc/software-engineer.md`
- `AI/agent/ai-sdlc/qa-engineer.md`
- `AI/agent/ai-sdlc/release-engineer.md`
- `AI/agent/ai-sdlc/auditor.md`
- `AI/agent/technical-writer.md`
- `AI/agent/researcher.md`
- `AI/command/start.md`
- `AI/command/status.md`
- `AI/command/docs.md`
- `AI/command/research.md`
- `AI/templates/analysis-output-template.md`
- `AI/adapters/opencode/opencode.jsonc`
- `AI/adapters/claude/CLAUDE.md`

### Removed Files
- `AI/agent/SDLC AI/agent/` directory (replaced by `AI/agent/ai-sdlc/`)
- `AI/agent/doc-agent.md` (moved to `AI/agent/technical-writer.md`)
- `AI/agent/learn.md` (moved to `AI/agent/researcher.md`)
- `AI/command/sdlc-init.md`, `sdlc-brief.md`, `sdlc-start.md`, `sdlc-next.md`, `sdlc-status.md`
- `AI/command/docs-sync.md`, `wrap-session.md`, `promote-standard.md`, `standards.md`
- Root `opencode.jsonc` (use adapters instead)

### Migration Guide

#### For Existing Projects
1. Copy adapter config to your project root:
   ```bash
   cp AI/adapters/opencode/opencode.jsonc /your/project/opencode.jsonc
   ```
2. Update any references to old agent names in your workflows
3. Run `/start` to re-initialize with new structure

#### For New Projects
1. Clone this repository
2. Copy adapter to your project root
3. Run `/start --stack <stacks> <idea>`

---

## [2.1.2] - 2026-09-23
- Confirmed platform restriction: free-tier models cannot be subagents. Stage agents moved to paid models.

## [2.1.1] - 2026-09-22
- General token reductions: leaner standards files, targeted edits on revision passes.

## [2.1.0] - Previous

### Qwen/DeepSeek Usage Reduction
- Consolidated gatekeeper agents (deepseek + qwen → single big-pickle)
- Input trimming strategy for stage agents
- Model-specific optimization for lighter stages

---

## [2.0.0] - Previous

### Multi-Agent Pipeline
- Introduced 6-stage pipeline (Planning → Requirements → Design → Development → Testing → Maintenance)
- Added verification gates between stages
- Multiple specialized agents
- State tracking via state.json

---

## [1.0.0] - Initial

### Single-Agent Setup
- Initial SDLC framework
- Basic documentation templates
- Single agent handling all stages
