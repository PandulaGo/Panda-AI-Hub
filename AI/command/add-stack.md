---
description: Add standards for a technology that is not yet in AI/standards (you provide the standards)
agent: coordinator
---
Add a new stack to the framework. **The Tech Lead supplies the standards; you only organize them.** Never invent,
guess or "fill in" coding/class standards, and never copy another stack's rules and rename them.

## Usage

```
/add-stack <id> [path-to-standards-doc]
```
The submission can be the filled-in `AI/templates/stack-submission-template.md`, an existing coding-standards
document (pasted, attached, or a file path), or a mix.

## Steps

1. Resolve the framework root (see `AI/agent/coordinator.md`, "Framework Root"). New standards are written there:
   with a global install they apply to every project; with a project-local `AI/` only to this project. Tell the
   Tech Lead which one.
2. If `$ARGUMENTS` has no id or no material: show `AI/templates/stack-submission-template.md`, ask the Tech Lead to
   submit it, and STOP.
3. Check the submission is **complete**. All of these must be present, from the Tech Lead's own words:
   - id, kind (`backend`/`frontend`), language + framework + version, `Requires` (or none)
   - architecture and project structure
   - naming and class/code conventions
   - language/framework conventions (including security rules)
   - the four gate commands (`lint`, `typecheck` or "covered by build", `build`, `test:coverage`)
   For anything missing, ask the Tech Lead (AskUserQuestion when it fits). Do not proceed on gaps.
4. Reject an id that already exists in `AI/standards/` (ask: replace it, or pick another id).
5. Create `AI/standards/<id>/`:
   - `architecture.md` (project structure and layering)
   - `naming.md` (not for a framework stack that requires a base)
   - `<id>-conventions.md` (language/framework conventions)
   Preserve the Tech Lead's rules and wording; restructure into these files, and add short code examples ONLY if
   the submission contains them.
6. Add a row to the **Stack Registry** in `AI/standards/README.md` (id, kind, requires, files) and a row to
   **Commands per Stack** in `AI/standards/universal/gates.md` using the submitted commands.
7. Run `python <framework-root>/AI/scripts/validate_framework.py` and fix any error it reports for the new stack.
8. Show the Tech Lead a summary (files created, registry and gates rows) and ask them to **review the standards**.
   Until they confirm, the stack counts as not yet approved: do not start a project with it.
9. After confirmation, tell them to run `/start --stack <stacks> <idea>` again. With a Claude Code global install,
   also re-run `python AI/scripts/install_claude.py --global` only if agents/commands changed (standards need no reinstall).

## Rules

- The standards come from the Tech Lead. If they ask you to "just write standards for X", reply that the
  framework needs their own class and coding standards, offer the template, and offer `/research <X>` to gather
  public conventions they can then review, edit and submit.
- Never start the pipeline from this command.
