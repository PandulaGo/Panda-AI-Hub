---
name: sdlc-research
description: Research topics, view standards, or propose new standards.
version: 1.0.0
author: PandulaGo, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [SDLC, Research, Learning]
    category: software-development
    requires_toolsets: [web, file]
---

# SDLC Research Skill

This skill is a thin wrapper. The full, authoritative procedure is in `AI/command/research.md`
(relative to the framework root: `./AI/` in the project, see `AI/agent/coordinator.md` "Framework Root").

## What to do

1. Read `AI/command/research.md` and follow it exactly, using `$ARGUMENTS` as the command arguments.
2. Act as `@researcher` (agent prompt: `AI/agent/researcher.md`; for subagents
   in `AI/agent/ai-sdlc/`). Delegate to stage agents as the coordinator prompt describes.
3. Standards: load only the files the loading matrix in `AI/standards/README.md` gives each agent.
4. State: keep `Docs/ai-sdlc/<slug>/state.json` per `AI/templates/state-schema.md`.
5. The researcher never loads project standards (except when explicitly viewing them) and cannot write project files.

Do not duplicate or re-implement the steps here — if the command file and this skill ever disagree, the command file wins.
