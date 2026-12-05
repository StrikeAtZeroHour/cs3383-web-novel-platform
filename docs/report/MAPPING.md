# Final Report Marking Scheme — evidence map

This file maps the eight sections of `Final_Report_Marking_Scheme.docx` onto the actual deliverables of this project, so material can be taken straight into the report.

## Quick numbers

- Requirements: 39 (28 must + 9 should + 2 nice-to-have) **all implemented**, plus 16 v2 extensions
- Tests: **275**, `coverage --branch` **99.7%** (1,320 statements / 204 branches, 4 statements + 1 partial branch uncovered — optional `deep-translator` backend and its allow-list guard)
- Models: 16 custom tables (+ Django's built-in `auth_user`)
- Endpoints: about 60 (57 real URL patterns; HTML + 1 read-only JSON API group)
- Bug Reports: **12** (`docs/bug-reports/README.md`)
- UI languages: **4** (English / Traditional Chinese / Japanese / Russian, 307 catalogue entries each)
- Screenshots: **42** (`docs/screenshots/`, 7 pages × 3 widths × light/dark)

## Marking-section map

| Section (marks) | Project material | Location |
|---|---|---|
| **Summary and Requirements (10)** | 39 requirements A–G, scope, design decisions 1–14 | `agent.md` |
| **Project Plan (10)** | Tech stack, scope (in/out), constraints, definition of done, v2 extensions table | `agent.md`, `README.md` |
| **Analysis and Design (20)** | Use Case diagram, UML Class diagram, ER diagram, Sequence diagrams SD-1 to SD-12 | `docs/diagrams/01–04` |
| **Implementation (20)** | Three-layer apps (views/service/forms/models), `NovelService`, permission Strategy pattern, v2 modules; AI vs. human contribution notes | `src/accounts`, `src/novels`, `src/interaction` |
| **Test Cases (20)** | 275 tests (`manage.py test` / `pytest`), 99.7% branch coverage, behaviour map in `TEST_COVERAGE.md` | `src/*/tests.py`, `src/TEST_COVERAGE.md` |
| **Bug Report (10)** | 12 reports with reproduction / expected / actual / root cause / fix / verification | `docs/bug-reports/README.md` |
| **Weekly Activity (10)** | Needs each member's weekly log (template below) | To be filled in |

## Suggested report chapter → diagrams / evidence

- System architecture: `docs/diagrams/02-class-diagram.md` (including v2 classes)
- Database design: `docs/diagrams/03-er-diagram.md` (16 tables, FKs / indexes / constraints)
- Use cases: `docs/diagrams/01-use-case.md` (core + v2 use case tables)
- Dynamic behaviour: `docs/diagrams/04-sequence.md` (SD-1 to SD-12)
- UI design: "UI design system" section of `README.md` + `docs/screenshots/`
- Test strategy: `src/TEST_COVERAGE.md`, `src/.coveragerc`, `.github/workflows/test.yml`

## Weekly Activity template (each member fills this in)

| Week | Completed work | Related commit / feature | Member |
|---|---|---|---|
| W1 | Requirements and design, project skeleton | Initial commit | — |
| W2 | v2 features (progress / rankings / tags / volumes / drafts / notifications …) | `605c19c` | — |
| W3 | UI rework + dark mode | `4482ed9` | — |
| W4 | UI audit fixes, doc sync, screenshots, bug reports | `c5017ce` … | — |
| W5 | Japanese / Russian UI, realistic demo data, reply notifications | `c86512f` | — |

## Commands to regenerate the evidence

```powershell
# Tests + coverage
cd src
..\.venv\Scripts\python.exe -m coverage run --branch --rcfile=.coveragerc manage.py test
..\.venv\Scripts\python.exe -m coverage report -m
# Screenshots (needs puppeteer; script described in docs/screenshots)
```
