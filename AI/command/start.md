---
description: Initialize project, capture idea, and start the SDLC pipeline
agent: coordinator
---
Start a new SDLC project. This is the ONE place that creates the project scaffold.

## Usage

```
/start [--stack <stacks>] <idea or description>
```

`<stacks>` is a comma-separated list of stack ids from `AI/standards/README.md`. `--stack` is optional: if you leave
it out, the coordinator finds the technologies in your idea or asks you for them.

### Examples
```
/start --stack dotnet,angular Build a user management system with login, registration, and role-based access control
/start --stack node,react Create a REST API for order management with CRUD operations
/start Build a blog platform with posts and comments        (you will be asked which backend and frontend)
```
`fastapi` and `django` automatically include `python`; writing `python,fastapi` also works.

## Step 0 — Resolve framework root and technologies (nothing is created until this passes)

1. Resolve the framework root as described in `AI/agent/coordinator.md` ("Framework Root").
2. If `Docs/ai-sdlc/<slug>/idea.md` already exists, read it first: it may name the technologies. Resolve the stacks exactly as in `AI/agent/coordinator.md` ("Technology Selection and Stack Validation"):
   from `--stack`, else from the technologies named in the idea / `idea.md`, else **ask the Tech Lead** for the
   backend and the frontend technology (a frontend-only or backend-only project is fine).
3. Every technology must have a folder `AI/standards/<id>/`. If one does not, **STOP**: tell the Tech Lead plainly
   that there are no standards for it, that class and coding standards must come from them before any work starts,
   and point them to `/add-stack <id>` and `AI/templates/stack-submission-template.md`. Do not create anything, do not
   offer to continue without standards, and do not substitute a similar stack unless the Tech Lead explicitly
   chooses a supported one themselves.

## Step 1 — Determine the project slug

1. `git rev-parse --is-inside-work-tree`
   - If it fails: use the current directory name, and warn the user
2. If inside a git repo: `git remote get-url origin`
   - If it succeeds: take the last path segment, strip `.git`
   - If it fails: `git rev-parse --show-toplevel`, use its basename
3. Sanitize: lowercase, replace spaces/underscores with hyphens, strip non-alphanumeric characters (keep hyphens)
4. Report: `Detected project slug: habit-tracker (from git remote origin)`

## Step 2 — Check for an existing project (idempotency)

If `Docs/ai-sdlc/<slug>/` already exists:
- `state.json` stage `not_started` (e.g. the project was created from the dashboard with an idea already written): continue with Step 3 (create anything missing), then Step 4 — an existing usable `idea.md` is used as is; do not ask the intake questions again
- Any other stage: report the current stage (as `/status` would) and ask before doing anything
- Never overwrite existing artifacts

## Step 3 — Create the project scaffold (only what is missing)

Create each item only if it does not already exist. Source files are in `AI/templates/`.

```
Backend/                              (+ .gitkeep)
Frontend/                             (+ .gitkeep)
Tests/                                (+ .gitkeep)
Scripts/                              (+ .gitkeep)
Configurations/
  .env                                (from templates/scaffold/env.txt)
  appsettings.backend.json            (from templates/scaffold/appsettings.backend.json)
  appsettings.frontend.json           (from templates/scaffold/appsettings.frontend.json)
.gitignore                            (from templates/scaffold/gitignore.txt)
.dockerignore                         (from templates/scaffold/dockerignore.txt)
Docs/
  architecture-and-api-reference.md   (seed from templates/architecture-and-other-details.md, unfilled)
  context-ledger.md                   (seed from templates/context-ledger.md, unfilled)
  diagrams/                           (+ .gitkeep, filled by @architecture-designer)
  ai-sdlc/
    <slug>/
      idea.md                         (written in Step 4)
      idea.analyzed.md                (snapshot copied by the coordinator before the analysis is written)
      todo.md                         (empty placeholder; filled in Stage 1)
      state.json                      (from templates/scaffold/state.json, with slug and stacks filled in)
```

`analysis.md`, `dev-notes.md` and `test-report.md` are created by the stage agents, not by the scaffold.
Skip `Frontend/` or `Backend/` only if the stack list has no stack of that kind.

## Step 4 — Capture the idea

If `$ARGUMENTS` (after removing `--stack ...`) is empty or does not look like a filled-in template:
1. Show the structured intake template from `AI/templates/idea-intake-template.md`
2. Ask the user to reply with it filled in
3. STOP — do not start the pipeline yet

Once you have a usable idea:
1. Write it to `Docs/ai-sdlc/<slug>/idea.md`
2. Update `state.json`: `stage: "analysis"`, `status: "in_progress"`, `stacks` = resolved list, `updated_at` = now

## Step 5 — Start the pipeline

Hand over to the coordinator flow in `AI/agent/coordinator.md` (Stage 1: Analysis). Follow its state.json,
gate and pause rules.

## Rules

- Validate stacks first, before creating anything
- Never skip the structured intake (unless a usable idea is already in `idea.md`, e.g. written in the dashboard; read the technologies from it before asking)
- Never overwrite existing artifacts without confirmation
- Always report the slug detection result
- Always pause for Tech Lead approval after each stage
