# Web Novel Platform — Project Guide

A two-sided web novel platform for readers and creators (CS3383 course project), built with Django + SQLite.

> **Extended features (v2)**: resume reading progress, view counts, rankings, recent updates, table of contents, filters by tag / status / word count, volume hierarchy, chapter drafts and scheduled publishing, word counts, author dashboard, writing outline, comment likes / spoilers / multi-level replies, on-demand translation (chapter comments, discussion posts and replies), automatic reply notifications, following authors, notifications, email verification, password reset, content reports, read-only JSON API, CI, environment-driven settings.
> The interface supports **four languages** (English / Traditional Chinese / Japanese / Russian); **275 tests** with **99.7% branch coverage**.

## Directory layout

```
project 2026/
├── src/                    ← all code lives here
│   ├── config/             project settings (settings.py, urls.py)
│   ├── accounts/           users, profiles, permission strategies
│   ├── novels/             novels, chapters, NovelService
│   ├── interaction/        favorites, comments, ratings
│   ├── templates/          HTML templates (Bootstrap 5)
│   ├── static/             CSS
│   ├── manage.py           Django management entry point
│   └── db.sqlite3          database (shipped with demo data)
├── docs/diagrams/          UML / ER / Sequence diagrams (Mermaid source + PNG)
├── locale/zh_Hant/         i18n catalogue (Traditional Chinese)
├── locale/ja/              i18n catalogue (Japanese)
├── locale/ru/              i18n catalogue (Russian)
├── .venv/                  Python virtual environment
├── run-local.cmd           one-click launcher (just double-click)
├── agent.md                requirements list and design decisions
├── ENVIRONMENT.md          environment version record
├── STARTUP.md              startup guide (detailed)
└── README.md               this file
```

## Quick start

> The easiest way: **double-click `run-local.cmd`** in the project root. It creates the environment, installs dependencies, migrates the database, loads the demo data, compiles the catalogues and starts the server. Full details are in **[`STARTUP.md`](STARTUP.md)**.

Manual setup (every `manage.py` command must run inside `src/`):

```powershell
# 1. Create and activate the virtual environment (from the project root; skip if .venv exists)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies (runtime in requirements.txt; coverage/pytest tooling in requirements-dev)
pip install -r src\requirements.txt

# 3. Enter the code directory
cd src

# 4. Create the tables
python manage.py migrate

# 5. Load the demo data (safe to repeat; it will not duplicate rows)
python manage.py seed_demo

# 6. Compile the catalogues (.mo is not committed; no GNU gettext needed)
foreach ($l in 'zh_Hant','ja','ru') { python -m tools.compile_po "..\locale\$l\LC_MESSAGES\django.po" }

# 7. Start the development server
python manage.py runserver
```

- Site: <http://127.0.0.1:8000/>
- Admin: <http://127.0.0.1:8000/admin/>

### Demo accounts

| Account | Password | Role |
|---|---|---|
| `admin` | `admin12345` | Superuser (can take content down) |
| `alice` | `demo12345` | Regular user (author) |
| `bob` | `demo12345` | Regular user (author) |
| `carol` | `demo12345` | Regular user (author) |
| `dave` | `demo12345` | Regular user (author) |
| `erin` | `demo12345` | Regular user (reader) |
| `frank` | `demo12345` | Regular user (reader) |

### Demo data

`seed_demo` builds a complete, repeatable demo dataset:

- **9 English novels, 72 chapters** — real, well-known books by their real authors, each retold here as an original reading guide (titles, authors and publication years are factual; the chapter text is written for this demo, not copied): *The Great Gatsby* (F. Scott Fitzgerald), *Animal Farm* (George Orwell), *Of Mice and Men* (John Steinbeck), *The Old Man and the Sea* (Ernest Hemingway), *Lord of the Flies* (William Golding), *The Turn of the Screw* (Henry James), *Frankenstein* (Mary Shelley), *The War of the Worlds* (H. G. Wells) and *The Time Machine* (H. G. Wells).
- **Multilingual comments** (English, Traditional Chinese, Japanese, Russian, Spanish, French, German, Korean, ...) so the "Translate" button on the chapter page and the discussion board has real content to translate.
- Discussion board (multi-level replies and likes), ratings, favorites, follows, reading progress, outlines, notifications and reports.
- **Idempotent**: re-running it never duplicates rows; for an existing novel it only tops up any missing chapters.

### Common commands

```powershell
cd src
python manage.py check                     # check settings
python manage.py makemigrations            # generate migrations
python manage.py test                      # run the tests (Django's built-in runner)
python manage.py createsuperuser           # create an admin
```

### Testing and coverage (VS Code)

**275 test cases** across `accounts` / `interaction` / `novels` / `config`. Two ways to run them:

```powershell
cd src
python manage.py test                      # option 1: Django runner
python -m pytest                           # option 2: pytest-django (for the VS Code Testing panel)
```

- Coverage: `python -m coverage run --rcfile=.coveragerc manage.py test` then `python -m coverage report`
- VS Code: install the recommended extension `littlefoxteam.vscode-python-test-adapter`; the **Testing** panel then lists every test.
- Developer tooling requires `pip install -r src\requirements-dev.txt`.
- Behaviour-to-test map: [`src/TEST_COVERAGE.md`](src/TEST_COVERAGE.md).

### Translation (i18n)

All interface text (including category names) is translated with gettext; neither the code nor the database contains Chinese. The interface supports **English (`en`), Traditional Chinese (`zh-hant`), Japanese (`ja`) and Russian (`ru`)**:

```powershell
cd src
# Recompile (no GNU gettext needed; uses the project-local compile_po.py)
foreach ($l in 'zh_Hant','ja','ru') { python -m tools.compile_po "..\locale\$l\LC_MESSAGES\django.po" }
```

- Catalogues: `locale/zh_Hant`, `locale/ja`, `locale/ru` at `LC_MESSAGES/django.po` (307 entries each).
  The Traditional Chinese directory **must be named `zh_Hant`** (Django finds it with `to_locale()`).
- Plural forms: Japanese `nplurals=1`, Russian `nplurals=3`; `compile_po.py` supports `msgstr[N]`.
- Category names: the database stores English only (`Fantasy`); the template uses `{{ category.label }}` to
  show the localised category label or `Fantasy` depending on the interface language.
- Novel content (titles, chapters, summaries) is user data and is **not translated**; comments, discussion
  posts and their replies can instead be translated on demand into the current interface language with the
  "Translate" button.
- Language switching: the navbar menu writes the `django_language` cookie; site URLs carry no language prefix.
- Adding a language: add the code to `settings.LANGUAGES`, create `locale/<code>/LC_MESSAGES/django.po`,
  compile it with `tools.compile_po`, and add the matching service code to
  `interaction/translation.py::_LANGUAGE_MAP`.

## Tech stack

| Item | Version |
|---|---|
| Python | 3.14.2 |
| Django | 5.2.19 |
| SQLite | bundled with Python |
| Pillow | 13.0.0 |
| Translation tooling | project-local `src/tools/compile_po.py` (no GNU gettext needed) |
| Frontend | Bootstrap 5 (CDN) |
| i18n | Django i18n + gettext (en / zh-hant / ja / ru) |

See [`ENVIRONMENT.md`](ENVIRONMENT.md) for detailed versions and compatibility notes.

## UI design system

The frontend uses **Bootstrap 5.3.3 (CDN) + one custom stylesheet, `src/static/css/site.css`**, with no build step and no new dependencies.

| Aspect | Approach |
|---|---|
| Design tokens | CSS variables in `site.css`: spacing (`--space-*`), font sizes (`--text-*`), colour roles (`--ink/--muted/--accent/--surface/--line`), radii, focus ring |
| Dark mode | `<html data-theme="dark">`; preference stored in `localStorage['inkwell-theme']`; an inline `<head>` script applies it before first paint to **avoid a flash**; toggled by ◐ in the navbar |
| Reader | Toolbar adjusts font size / line height / font / theme (stored in `localStorage['inkwell-reader']`); reading progress bar at the top; line height 1.75, measure 38rem (about 60–75 characters) |
| Accessibility | Body text contrast ≥ 4.5:1 (dark `--muted:#b6bcc4`); touch targets for likes/deletes ≥ 44×44px; visible `:focus-visible` outline (never removed) |
| Components | Cards, status badges (`status-ongoing/completed` tokens), chips, ranking medals, `surface-card` forms, empty states |

Dark-mode colours and contrast can be measured in the browser DevTools; reading preferences are stored client-side only and need no backend.

## Design documents

| Document | Contents |
|---|---|
| [`STARTUP.md`](STARTUP.md) | **How to run**, demo accounts, troubleshooting |
| [`agent.md`](agent.md) | 39 requirements, project scope, design decisions |
| [`docs/diagrams/01-use-case.md`](docs/diagrams/01-use-case.md) | Use Case diagram (26 use cases) |
| [`docs/diagrams/02-class-diagram.md`](docs/diagrams/02-class-diagram.md) | UML class diagram |
| [`docs/diagrams/03-er-diagram.md`](docs/diagrams/03-er-diagram.md) | ER diagram (including v2 tables) |
| [`docs/diagrams/04-sequence.md`](docs/diagrams/04-sequence.md) | Sequence diagrams (SD-1 to SD-12) |

## Important notes

- All documentation (`*.md`) is written in English. Chinese/Japanese/Russian text appears only as (a) user-facing UI translations in `locale/*/LC_MESSAGES/django.po`, (b) intentional multilingual demo comments in `seed_demo.py`, and (c) CJK test data in `tests.py`; it is never used for source code, comments, identifiers or the database schema.
- The "Translate" button (on chapter comments **and** on discussion posts and replies) calls an external translation service (Google Translate's public endpoint) and needs a network connection.
- `opencode.json` contains a plaintext API key and is listed in `.gitignore`; check that it is not tracked before pushing to GitHub.
- `db.sqlite3` is committed on purpose so the demo data ships with the repository; `media/` and `*.mo` are not tracked.
- Documentation (`*.md`, `docs/`) is in the project root; code is in `src/`.
