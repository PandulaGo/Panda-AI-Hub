# Automated Gates

Single source of truth for the commands the coordinator, @qa-engineer, and @release-engineer run
as automated gates. Agents must not invent their own commands — use this table.

## Gate Definitions

| Gate | Stage | Commands (all must exit 0) |
|------|-------|----------------------------|
| Implementation gate | 2 | `lint` → `typecheck` → `build` |
| Verification gate | 3 | `test:coverage` (tests AND coverage threshold in one run) |

Run each command from the stack's folder (`Backend/` for backend stacks, `Frontend/` for frontend stacks).
If a project has both, run the gate for each and report both results.

## Commands per Stack

| Stack | lint | typecheck | build | test:coverage |
|-------|------|-----------|-------|---------------|
| `dotnet` | `dotnet format --verify-no-changes` | _(covered by build)_ | `dotnet build -warnaserror` | `dotnet test /p:CollectCoverage=true /p:Threshold=80 /p:ThresholdType=line` |
| `node` | `npm run lint` | `npm run typecheck` | `npm run build` | `npm run test:coverage` |
| `react` | `npm run lint` | `npm run typecheck` | `npm run build` | `npm run test:coverage` |
| `angular` | `npm run lint` | `npm run typecheck` | `npm run build` | `npm run test:coverage` |
| `python` (incl. `django`, `fastapi`) | `python -m flake8 .` | `python -m mypy .` | `python -m compileall -q .` | `python -m pytest --cov --cov-fail-under=80` |

## Required Project Setup

- **Node / React / Angular** projects MUST define these exact `package.json` script names:
  `lint`, `typecheck`, `build`, `test`, `test:coverage`. Same names in every project — that is the consistency rule.
- `test:coverage` MUST fail (non-zero exit) when coverage is below the threshold. Configure the threshold
  in the test tool's config (Jest/Vitest `coverageThreshold`, Karma `check.global`), not in the script string.
- **.NET** projects need the `coverlet.msbuild` package for the coverage threshold.
- **Python** projects need `flake8`, `mypy`, `pytest`, and `pytest-cov` in dev dependencies.
- Default threshold is **80%** line coverage. A per-project override goes in `state.json` (`coverage_threshold`)
  AND in the tool config; they must agree.

## Reporting a Gate Result

- Record in `state.json` history: stage, gate name, `result` (`PASS`/`FAIL`), `at` timestamp, and for a FAIL
  the failing command and its exit code.
- When showing a failure to the Tech Lead, include only the **last ~40 lines** of output (saves tokens).
- A gate that cannot run (missing script, missing tool) is a **FAIL** with reason `gate-not-runnable` —
  never a silent PASS.
