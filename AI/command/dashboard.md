---
description: Show how to start the local project dashboard (requirements, tasks, status, live progress)
agent: coordinator
---
Help the Tech Lead start the local dashboard for the current project. Do NOT start the server yourself
(it keeps running and would block this session).

1. Resolve the framework root as described in `AI/agent/coordinator.md` ("Framework Root").
2. Check `Docs/ai-sdlc/` exists in the project root. If not, say there is no project yet and suggest `/start`.
3. Tell the user to open a **separate terminal in the project root** and run (using the real absolute path):

   ```
   python "<framework-root>/AI/dashboard/server.py"
   ```
   It prints a URL (default `http://127.0.0.1:8765`) and opens the browser. Use `--port 9000` to change the port,
   `--no-open` to skip opening the browser, `--demo` to try it on a bundled sample project.
4. Explain briefly what it shows (a "What to do next" card with a copy-able command, pipeline, idea, stacks and their standards, requirements, tasks, tests, diagrams, activity) and that:
   - task edits and deletes made there are written to `todo.md` (delete = marked Removed, ID kept)
   - with no project yet, the first screen has a "describe your idea" box that creates the project; then run `/start`
   - the **Idea** tab edits `idea.md` (your plain-language requirements). Saving after the analysis exists files a pending change request; run `/status` in Claude Code and the coordinator asks defer or inject, then the architect updates `analysis.md`, design and tasks in place
   - other requirement changes are submitted as pending change requests, which the coordinator asks the user to defer or inject at the next pause
5. Mention it needs only Python 3 (no packages) and listens on 127.0.0.1 only.
