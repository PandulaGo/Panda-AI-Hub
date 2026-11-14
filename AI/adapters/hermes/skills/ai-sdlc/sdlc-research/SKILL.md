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

Research assistant mode — learn, explore, and optionally promote findings to standards. This skill provides a research sandbox separate from the implementation pipeline.

## When to Use

- User wants to research a technology, framework, or concept
- User wants to view current coding standards
- User wants to compare two technologies
- User wants to propose a new standard based on recent learning

Don't use for:
- Starting a project (use `/sdlc-start` instead)
- Checking pipeline status (use `/sdlc-status` instead)
- Implementing code (use the SDLC pipeline)

## Prerequisites

- Web access for research (via Hermes's `web` toolset)
- Read access to `AI/standards/` folder

## Quick Reference

| Usage | Description |
|-------|-------------|
| `/sdlc-research <topic>` | Research a topic |
| `/sdlc-research standards` | View current coding standards |
| `/sdlc-research standards <stack>` | View stack-specific standards |
| `/sdlc-research promote <standard>` | Propose a new standard based on recent learning |
| `/sdlc-research compare <tech1> <tech2>` | Compare two technologies |

## Procedure

### Research Mode

When given a topic:

1. Use Hermes's web search tools to research the topic
2. Provide clear, well-cited explanations
3. Distinguish confirmed facts from synthesized opinions
4. Optimize for clarity, not project house style
5. Provide code examples where helpful (idiomatic, not project-specific)
6. Cite sources with URLs

### View Standards

When asked to view standards:

1. Read and summarize the relevant standards files:
   - `AI/standards/universal/*` — Always loaded
   - `AI/standards/<stack>/*` — Stack-specific
2. Show key rules and conventions:
   - Naming patterns
   - Architecture patterns
   - Code style rules
   - Testing expectations
3. Highlight differences between stacks if comparing

### Promote Standard

When asked to promote a learning:

1. Based on recent conversation or research, propose a specific addition or edit to the relevant file in `AI/standards/`
2. Show the proposed diff (old → new)
3. Wait for explicit confirmation before writing anything
4. Once confirmed, update the appropriate standards file
5. Report what was changed

Example promotion workflow:

```
User: /sdlc-research promote always use records for DTOs

Agent: Based on our discussion, I propose adding to AI/standards/dotnet/csharp-conventions.md:

## DTOs
- Use C# records for all DTOs (Data Transfer Objects)
- Records provide value equality and immutability by default
- Example: `public record UserDto(Guid Id, string Name, string Email);`

Shall I apply this change? [y/n]

User: y

Agent: ✅ Updated AI/standards/dotnet/csharp-conventions.md
```

### Compare Technologies

When asked to compare:

1. Research both technologies
2. Provide objective comparison table:

```
| Aspect          | Technology A          | Technology B          |
|-----------------|----------------------|----------------------|
| Pros            | ...                  | ...                  |
| Cons            | ...                  | ...                  |
| Performance     | ...                  | ...                  |
| Learning curve  | ...                  | ...                  |
| Community       | ...                  | ...                  |
| Best for        | ...                  | ...                  |
```

3. Provide recommendation based on use case
4. Cite sources

## Rules

- You cannot write or edit project files (except `AI/standards/` when promoting)
- You do NOT load or reference `AI/standards/*.md` (except when viewing them or promoting)
- Optimize for clarity of concepts, not house style
- Cite sources with URLs
- Distinguish confirmed vs. synthesized information
- Tell user to use `/sdlc-research promote <standard>` if they want to turn learning into a permanent rule

## Pitfalls

- **Confusing research with implementation**: This skill is for learning, not coding. Don't write application code.
- **Unverified claims**: Always distinguish between confirmed facts and your own synthesis. Cite sources.
- **Premature promotion**: Don't promote a learning without explicit user confirmation.
- **Overwriting standards**: When promoting, show the diff first. Never overwrite without approval.

## Verification

- Research findings are cited with sources
- Standards are viewed accurately (no fabrication)
- Promoted standards are shown as diffs before applying
- Technology comparisons are objective and balanced
- No application code was written
