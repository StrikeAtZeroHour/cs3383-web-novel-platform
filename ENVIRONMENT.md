# Tech stack and system environment versions

> Records the tech stack and the versions actually tested for this project (Web Novel Platform).
> Checked on: 2026-11-25
> Environment status: ✅ installed and passing smoke tests

## Operating system

| Item | Version |
|---|---|
| OS | Windows 11 (Build 10.0.26200) |
| Shell | PowerShell |

## Core tech stack

| Category | Technology | Version | Purpose |
|---|---|---|---|
| Language | Python | **3.14.2** | Backend language |
| Backend framework | Django | **5.2.19** | Web framework (ORM / Auth / Admin / i18n / TestCase) |
| Database | SQLite | **3.50.4** (bundled with Python) | Development and demo database |
| Image handling | Pillow | **13.0.0** | `ImageField` cover-image upload |
| Frontend styling | Bootstrap | 5.x (CDN) | Responsive UI, no build step |
| Template engine | Django Templates | Built-in | Server-side rendering |
| i18n | Django i18n + gettext | Django built-in + gettext **1.0** support | UI switching between English / Traditional Chinese / Japanese / Russian; `.po` ↔ `.mo` compilation |
| Test framework | Django `TestCase` (unittest) | Built-in | Automated tests, 275 cases |

## Python packages (actually installed in the `.venv` virtual environment)

```
asgiref==3.13.0
Django==5.2.19
pillow==13.0.0
pip==26.3
sqlparse==0.6.1
tzdata==2026.6
```

## Developer tools (already present on this machine)

| Tool | Version | Notes |
|---|---|---|
| pip | 26.3 (inside the virtual environment) | The system Python needs `python -m pip` |
| Git | 2.52.0.windows.1 | Version control |
| Python 3.14 | 3.14.2 | Runs Django and the project-local catalogue compiler |
| Node.js | v24.12.0 | **Not required by this project**; listed for reference only |
| VS Code | Installed | Recommended editor |
| AI Agent | opencode + DeepSeek API | Development assistance |

## Internationalisation catalogues

The `.po` catalogues are maintained by hand and compiled to `.mo` (the file the site actually reads) by a project-local tool. **GNU gettext is not required**: `src/tools/compile_po.py` is a pure-Python `.po → .mo` compiler that also handles plural forms (`msgstr[N]`).

- Catalogues: `locale/zh_Hant`, `locale/ja`, `locale/ru` (307 entries each).
- Directory names must be the `to_locale()` form: `zh-hant` → `zh_Hant`; plain `ja` / `ru` need no special case.
- `.mo` files are not committed (`.gitignore` contains `*.mo`), so a fresh checkout must compile them once (the launcher does this automatically).

### i18n workflow

```powershell
cd src

# 1. Compile every catalogue (.mo is what the site reads)
foreach ($l in 'zh_Hant','ja','ru') {
  ..\.venv\Scripts\python.exe -m tools.compile_po "..\locale\$l\LC_MESSAGES\django.po"
}

# 2. Optional: sanity-check the output (should report every message compiled)
```

- Add a new UI language by adding it to `settings.LANGUAGES`, creating `locale/<code>/LC_MESSAGES/django.po`, compiling it with `compile_po`, and adding the Google Translate code to `interaction/translation.py::_LANGUAGE_MAP`.
- Plural forms: Japanese `nplurals=1`, Russian `nplurals=3`; every entry must keep its `%(name)s` placeholders.
- Known limitation: editing a catalogue by hand does not update the `#:` source-line comments; that is cosmetic only.

## Virtual environment

- Location: `project 2026/.venv`
- Activation (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

- Outside the virtual environment, call the interpreter directly (**must be in `src/`** first, because all code lives there):

```powershell
cd src
..\.venv\Scripts\python.exe manage.py runserver
```

> The project uses a `src/` layout: the code (`config/`, `accounts/`, `novels/`, `interaction/`, `templates/`, `static/`) plus `manage.py` and `db.sqlite3` all live under `src/`; docs and `.venv` stay in the project root.

## Smoke test results (2026-11-25)

| Check | Result |
|---|---|
| `django-admin startproject` | ✅ |
| `manage.py migrate` (all built-in migrations) | ✅ OK |
| `manage.py check` | ✅ no issues |
| Create user + password hash verification | ✅ `pbkdf2_sha256`, verification True |
| Real SQLite writes / reads | ✅ |
| i18n switching (zh-hant / en / ja / ru) | ✅ category shows a localised label / `Fantasy` / a Japanese label / a Russian label; 307 UI strings per catalogue |
| Template rendering | ✅ |
| `runserver` + HTTP request (Admin login page) | ✅ HTTP 200 |
| Pillow `ImageField` dependency | ✅ 13.0.0 available |

## Notes

1. Python 3.14.2 is the current stable release. **Django 5.2 has officially supported Python 3.14 since 5.2.8** (official support matrix: 3.10–3.14); this project uses 5.2.19, a fully supported combination, so there is no compatibility risk.
   - Reference: <https://docs.djangoproject.com/en/5.2/faq/install/>
2. SQLite ships with Python; no extra installation or database server is needed.
3. Django's built-in features map directly onto what the report needs: ORM → ER / class diagram, TestCase → test cases, Admin → admin panel, i18n → multi-language UI.
4. Bootstrap 5 is loaded from a CDN; no npm or frontend build step is required.
