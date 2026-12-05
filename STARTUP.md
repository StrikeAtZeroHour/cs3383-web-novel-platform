# How to Run

## One step

Double-click `run-local.cmd`.

You can also run it from a terminal:

```powershell
.\run-local.cmd
```

---

## What it does

1. Switches to `src/` and uses the project's `.venv`
2. Checks `requirements.txt` and installs anything missing
3. Applies database migrations (`migrate`)
4. Starts the development server

All of this happens in one window; you do not need to type any command.
The shipped `src/db.sqlite3` already contains the demo data (9 novels, 37
chapters, multilingual comments); re-seed it with `python manage.py seed_demo`
or compile the UI catalogues with `src/tools/compile_po.py` whenever needed
(see `ENVIRONMENT.md`).

---

## Once it is running

| Page | URL |
|---|---|
| Home page | <http://127.0.0.1:8000/> |
| Admin panel | <http://127.0.0.1:8000/admin/> |

Press `Ctrl + C` to stop the server.

---

## Demo accounts

| Account | Password | Role |
|---|---|---|
| `admin` | `admin12345` | Superuser (can open the admin panel) |
| `alice` | `demo12345` | Regular user (author) |
| `bob` | `demo12345` | Regular user (author) |
| `carol` | `demo12345` | Regular user (author) |
| `dave` | `demo12345` | Regular user (author) |
| `erin` | `demo12345` | Regular user (reader) |
| `frank` | `demo12345` | Regular user (reader) |

---

## Advanced

```powershell
.\run-local.cmd 8080           # use a different port
.\start-server.cmd --no-deps   # skip the dependency check for a faster start
```

To run tests, compile catalogues, reset the database and so on, see `ENVIRONMENT.md`.
