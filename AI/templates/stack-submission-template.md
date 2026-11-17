# Stack Standards Submission

> Fill this in (or attach your existing coding-standards document) when a technology you want is not in
> `AI/standards/`. Implementation cannot start until these standards exist, because the agents build exactly
> to them. Anything left blank will be asked back. The framework will not invent standards for you.

## 1. Stack
- **Id** (short, lowercase, e.g. `vue`, `go`, `spring`):
- **Kind** (`backend` or `frontend`):
- **Language and framework + version** (e.g. Go 1.23, Vue 3.5 + TypeScript 5):
- **Requires another stack?** (e.g. a Python framework needs `python`; usually none):

## 2. Architecture and project structure
Folder layout, layers (e.g. controller → service → repository), where each kind of file lives, dependency direction
rules, how errors, configuration and logging are handled.

## 3. Naming and class/code conventions
Naming for files, classes/types, functions, variables, constants, tests; class design rules (size, responsibilities,
constructors/DI, immutability, interfaces); formatting; comments and docs.

## 4. Language/framework conventions
Idioms to use and avoid, async rules, validation, security rules (auth, secrets, input handling), data access,
API style, state management (frontend), accessibility (frontend).

## 5. Gate commands (run from `Backend/` or `Frontend/`)
All four must exit non-zero on failure.
- **lint**:
- **typecheck** (or "covered by build"):
- **build**:
- **test:coverage** (tests AND the 80% coverage threshold in one run):
- **Required dev tools/packages** (so the project setup can include them):
