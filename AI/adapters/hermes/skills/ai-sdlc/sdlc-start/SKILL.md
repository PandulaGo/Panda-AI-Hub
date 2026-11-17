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

This skill is a thin wrapper. The full, authoritative procedure is in `AI/command/start.md`
(relative to the framework root: `./AI/` in the project, see `AI/agent/coordinator.md` "Framework Root").

## What to do

1. Read `AI/command/start.md` and follow it exactly, using `$ARGUMENTS` as the command arguments.
2. Act as `@coordinator` (agent prompt: `AI/agent/coordinator.md`; for subagents
   in `AI/agent/ai-sdlc/`). Delegate to stage agents as the coordinator prompt describes.
3. Standards: load only the files the loading matrix in `AI/standards/README.md` gives each agent.
4. State: keep `Docs/ai-sdlc/<slug>/state.json` per `AI/templates/state-schema.md`.

Do not duplicate or re-implement the steps here — if the command file and this skill ever disagree, the command file wins.
