# Standards Registry & Loading Matrix

Single source for (1) which stacks exist, (2) which stacks depend on which, and (3) which standards
each agent loads. Loading only what an agent needs keeps token cost down — do NOT load
`AI/standards/<stack>/*` wholesale for every agent.

## Stack Registry

| Stack id | Kind | Requires | Files |
|----------|------|----------|-------|
| `dotnet` | backend | — | architecture, naming, csharp-conventions, efcore-conventions, aspnet-conventions |
| `node` | backend | — | architecture, naming, typescript-conventions, express-conventions |
| `python` | backend (base) | — | architecture, naming, python-conventions |
| `django` | backend (framework) | `python` | architecture, django-conventions |
| `fastapi` | backend (framework) | `python` | architecture, fastapi-conventions |
| `angular` | frontend | — | architecture, naming, angular-conventions |
| `react` | frontend | — | architecture, naming, react-conventions |

### Aliases (names the Tech Lead may use → stack id)

| Says | Stack id |
|------|----------|
| .NET, dotnet, C#, ASP.NET, ASP.NET Core, EF Core | `dotnet` |
| Node, Node.js, Express, TypeScript API | `node` |
| Python | `python` |
| FastAPI | `fastapi` |
| Django | `django` |
| Angular | `angular` |
| React, React.js, Next.js (React part only), Vite + React | `react` |

If a name is not here, it has no standards: the Tech Lead must submit them (`/add-stack`). A name that only
*sounds* close (e.g. Vue vs React) is never mapped automatically.

Rules:
- A stack id is valid if `AI/standards/<id>/` exists. `universal` is always loaded and is not a stack id.
- A framework stack (`django`, `fastapi`) **auto-includes its required base** — `--stack fastapi,react` loads
  `python` + `fastapi` + `react`. Listing `python` explicitly is also fine.
- Exactly one backend stack (or backend base + one framework) and at most one frontend stack per project.
  Two backends (e.g. `django,fastapi`) is an error — ask the Tech Lead which one.
- Adding a stack: run `/add-stack <id>` (the Tech Lead supplies the standards using `AI/templates/stack-submission-template.md`). Manually: create `AI/standards/<id>/` with `architecture.md`, `naming.md`
  (not required for framework stacks), and `<framework>-conventions.md`; add a row above and a row in
  `universal/gates.md`.

## File Kinds

| Code | Files |
|------|-------|
| `PS` | `universal/project-structure.md` |
| `CS` | `universal/code-style.md` |
| `TEST` | `universal/testing.md` |
| `GIT` | `universal/git.md` |
| `API` | `universal/api-design.md` |
| `GATES` | `universal/gates.md` |
| `S-ARCH` | `<stack>/architecture.md` |
| `S-NAME` | `<stack>/naming.md` |
| `S-CONV` | `<stack>/*-conventions.md` |

## Loading Matrix

| Agent | Universal | Stack files | Stacks |
|-------|-----------|-------------|--------|
| @solution-architect | PS, API | S-ARCH | all |
| @architecture-designer | API | S-ARCH | all |
| @auditor | PS, API | S-ARCH | all |
| @software-engineer | PS, CS, TEST, GIT, API | S-ARCH, S-NAME, S-CONV | all |
| @ui-engineer | CS | S-ARCH, S-NAME, S-CONV | frontend only |
| @qa-engineer | TEST, GATES | S-NAME | all |
| @release-engineer | PS, CS, TEST, GIT, API, GATES | S-ARCH, S-NAME, S-CONV | all |
| @coordinator | GATES | — | — |
| @technical-writer | — | — | — |
| @researcher | — (never loads standards) | — | — |

The coordinator resolves the project's stack list once (applying the Requires rule), then hands each agent
the exact file paths from this matrix. An agent that finds it needs a file not listed should ask via
`NEEDS-INPUT`, not read the whole folder.
