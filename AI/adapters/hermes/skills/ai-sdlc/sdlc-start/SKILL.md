---
name: sdlc-start
description: Initialize project and start the 3-stage SDLC pipeline.
version: 1.0.0
author: PandulaGo, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [SDLC, Pipeline, Project Init]
    category: software-development
    requires_toolsets: [terminal, file]
---

# SDLC Start Skill

Initialize a new SDLC project, capture the idea, validate tech stacks, create the project scaffold, and kick off the 3-stage pipeline (Analysis → Implementation → Verification).

## When to Use

- User wants to start a new software project with the SDLC framework
- User provides a project idea and tech stack(s)
- User says things like "start a project", "initialize SDLC", "build a [thing]"

Don't use for:
- Checking pipeline status (use `/sdlc-status` instead)
- Research without starting a project (use `/sdlc-research` instead)

## Prerequisites

- The AI Agents Skills framework must be in the project root (or a parent directory)
- At least one valid tech stack must exist in `AI/standards/` (dotnet, node, python, angular, react)
- Write access to create project scaffold files

## Quick Reference

| Usage | Description |
|-------|-------------|
| `/sdlc-start --stack <stacks> <idea>` | Initialize and start pipeline |
| `--stack dotnet,angular` | .NET backend + Angular frontend |
| `--stack node,react` | Node.js backend + React frontend |
| `--stack python,fastapi,react` | Python FastAPI backend + React frontend |

## Procedure

### 1. Parse Arguments

Extract `--stack` value (comma-separated) and the project idea text.

If `$ARGUMENTS` is empty or lacks `--stack`, prompt the user:

```
Usage: /sdlc-start --stack <stacks> <idea>

Example: /sdlc-start --stack dotnet,angular Build a habit tracker

Available stacks: dotnet, node, python, angular, react
```

### 2. Validate Stacks

Parse the `--stack` argument and check each stack exists in `AI/standards/`:

```
AI/standards/dotnet/   → ✅ .NET
AI/standards/node/     → ✅ Node.js
AI/standards/python/   → ✅ Python
AI/standards/angular/  → ✅ Angular
AI/standards/react/    → ✅ React
```

If any stack is missing, STOP and report:

```
ERROR: No standards defined for: [missing-stack]

To add support:
1. Create AI/standards/[missing-stack]/ folder
2. Add required files:
   - architecture.md
   - naming.md
   - [framework]-conventions.md
3. Retry /sdlc-start

Available stacks: dotnet, node, python, angular, react
```

Never proceed without valid stacks.

### 3. Determine Project Slug

1. Run `git rev-parse --is-inside-work-tree`
   - If fails: use current directory name, warn user
2. If git repo: `git remote get-url origin`
   - If succeeds: take last path segment, strip `.git`
   - If fails: `git rev-parse --show-toplevel`, use basename
3. Sanitize: lowercase, replace spaces/underscores with hyphens, strip non-alphanumeric
4. Report: `Detected project slug: <slug> (from git remote origin)`

### 4. Check for Existing Project

If `Docs/ai-sdlc/<slug>/` already exists:
- If `state.json` stage is `"not_started"`: resume from Analysis
- If `state.json` stage is anything else: report current stage, ask before proceeding
- Do NOT overwrite existing artifacts

### 5. Create Project Scaffold

If not exists, create:

```
Backend/                (+ .gitkeep)
Frontend/               (+ .gitkeep)
Tests/                  (+ .gitkeep)
Scripts/                (+ .gitkeep)
Configurations/
  .env
  appsettings.backend.json
  appsettings.frontend.json
Docs/
  architecture-and-api-reference.md   (seed from template, unfilled)
  context-ledger.md                   (seed from template, unfilled)
  diagrams/                           (empty, for architecture diagrams)
  ai-sdlc/
    <slug>/
      idea.md
      todo.md
      state.json
```

### 6. Capture the Idea

If the idea text is empty or looks like a template prompt:
1. Show the user the structured intake template from `AI/templates/idea-intake-template.md`
2. Ask them to reply with it filled in
3. STOP — do not proceed to pipeline yet

Once you have a filled-in version:
1. Write it into `Docs/ai-sdlc/<slug>/idea.md`
2. Update `state.json`: `{ "slug": "<slug>", "stage": "analysis", "history": [] }`

### 7. Start the Pipeline

1. Load standards for requested stacks:
   - Always load `AI/standards/universal/*`
   - Load stack-specific standards based on `--stack` flag
2. Read `AI/agent/ai-sdlc/solution-architect.md` and `AI/agent/coordinator.md`
3. Run @solution-architect with idea + standards → produces `analysis.md` (requirements)
4. Run @architecture-designer → produces C4, ER, sequence diagrams in `Docs/diagrams/`
5. Run @solution-architect again → completes design section, generates `todo.md`
6. Run @auditor gate on analysis
5. Pause for Tech Lead review
6. Follow the pipeline flow in `AI/agent/coordinator.md`
7. Pause for Tech Lead approval after each stage

## Pitfalls

- **Missing stacks**: Always validate stacks before proceeding. Never skip validation.
- **Overwriting artifacts**: Check for existing project state. Never overwrite without confirmation.
- **Empty idea**: Don't proceed with an empty idea. Prompt for the structured intake template.
- **Git not initialized**: Fall back to directory name, but warn the user.

## Verification

- Project scaffold created at expected paths
- `Docs/ai-sdlc/<slug>/idea.md` contains the filled-in idea
- `Docs/ai-sdlc/<slug>/state.json` exists with stage = "analysis"
- Standards for requested stacks are loaded
- Pipeline has started (or paused for Tech Lead review)
