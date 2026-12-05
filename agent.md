# Web Novel Platform

A two-sided web novel platform for readers and creators. Readers can browse, read, favorite and comment; creators can publish novels and manage chapters.

# Task: build this project with an AI agent

Project nature: prototype (goal is something that runs quickly, is easy to test, and is easy to write a report about).

## Tech stack (Option B: Django + SQLite)

- Frontend: Django Templates + Bootstrap 5 (CDN, no build step)
- Backend: Python + Django 5.x
- Database: SQLite (`db.sqlite3`, zero configuration)
- Authentication: Django's built-in `django.contrib.auth` (every logged-in user can create; no reader / author split)
- Internationalisation: Django i18n + gettext (four UI languages, language drop-down in the navbar)
- Image upload: Django `ImageField` + `MEDIA_ROOT` (cover images stored locally)
- Testing: Django's built-in `TestCase` (`python manage.py test`)
- Admin: Django Admin (customisable)
- AI Agent: opencode + DeepSeek API

### Why this stack

- Built-in ORM, auth, Admin, test framework and i18n mean almost nothing has to be written from scratch.
- Only one language (Python), so development and testing cost little.
- 50+ test cases can be written directly with Django `TestCase`, making the target easy to hit.
- ORM models map one-to-one onto the UML class diagram and the ER diagram.

## Permission model

- **Guest** (not logged in): browse, search, read chapters
- **Logged-in user**: everything above + publish novels, manage their own novels, favorite, comment (can only edit/delete their own content)
- **admin** (Django's built-in `is_staff` / `is_superuser`): manage all content through Django Admin

> Everyone can create (like Pixiv / AO3). There is no "apply to become an author" flow and no `role` column.

## Project structure (actual)

All code is in `src/` (`manage.py` and `db.sqlite3` too); docs and the virtual environment live in the project root.

```
project 2026/
├── src/
│   ├── config/          # settings.py, urls.py, middleware.py
│   ├── accounts/        # profile pages, user profile
│   ├── novels/          # Novel, Chapter, Category, seed_demo
│   ├── interaction/     # Favorite, Comment, Rating
│   ├── templates/       # shared templates
│   └── static/          # custom CSS / JS
├── locale/zh_Hant/      # i18n catalogue (django.po / django.mo)
├── locale/ja/           # i18n catalogue (Japanese)
├── locale/ru/           # i18n catalogue (Russian)
├── docs/diagrams/       # UML / ER / Sequence / Use Case
└── .venv/               # virtual environment
```

## Main data models (actual, including v2 extensions)

- `User` (Django's built-in model, no `role` column needed)
- `Profile` (one-to-one with user: nickname, avatar, bio, **email_verified**)
- `Category` (name: stores the English label only; display text comes from the gettext `label`)
- `Tag` (name; `Novel` M2M `tags`)
- `Volume` (novel FK, title, order) — volume hierarchy
- `Novel` (title, author FK, cover, summary, category FK, status[ongoing/completed], is_published[default False], **tags M2M, view_count, word_count**, created_at, updated_at)
- `Chapter` (novel FK, **volume FK (nullable)**, order, title, content, is_active, **is_draft, scheduled_at, view_count, word_count**, created_at, published_at; `save()` computes the word count automatically)
- `Favorite` (user + novel, unique together)
- `Comment` (user, chapter FK, content, is_active, **is_spoiler, likes M2M(user)**, parent FK (**multi-level replies**), created_at)
- `Rating` (user + novel, unique together, score 1–5)
- `ReadingProgress` (user + novel unique, chapter FK, updated_at) — reading progress
- `Notification` (recipient, kind[reply/new_chapter], message, url, is_read, created_at)
- `Follow` (follower + author, unique together)
- `Report` (reporter, novel/comment nullable, reason, status[open/resolved/rejected], created_at)
- `OutlineItem` (novel FK, title, body, order) — writing outline

### Deletion strategy (single source of truth)

| Target | Approach | Notes |
|---|---|---|
| Novel | **Hard delete** | `NovelService.delete_novel()`; FK CASCADE removes chapters, comments, favorites, ratings |
| Chapter | **Soft delete** | `is_active=False`; `order` kept, no renumbering |
| Comment | **Soft delete** | `is_active=False`; does not trigger CASCADE |
| Novel takedown (admin) | `is_published=False` | `Novel` has no `is_active`; `is_published` controls visibility |
| Chapter / comment takedown (admin) | `is_active=False` | F2 |

> `on_delete=CASCADE` only fires when `obj.delete()` is actually called; everyday "delete" operations always use soft delete.

## Project scope

### In scope

This is a **CS3383 course project** positioned as a **working prototype**. The goal is to demonstrate a complete software-engineering process (requirements → analysis & design → implementation → testing → defect management), not a production service.

| Area | What this project covers |
|---|---|
| **Users** | Three identities: guest, logged-in user, admin; **everyone can create**, no author-application flow |
| **Content** | Long-form text novels on one platform, with cover images; categories created in advance by admin |
| **Reading** | Browse, search, filter by category / tag / status / word count, sort, rankings, recent updates, read chapters, previous / next chapter, table-of-contents page, **resume reading progress**, view counts |
| **Interaction** | Favorites, chapter comments (**multi-level replies, likes, spoiler flags**), novel ratings (1–5 stars), **follow authors, notifications, content reports** |
| **Creation** | Create / edit / delete novels, add / edit / delete / reorder chapters, publish control, **volume hierarchy, chapter drafts, scheduled publishing, word counts, author dashboard, writing outline** |
| **Administration** | Manage all data through Django Admin, take down offending content, **report queue** |
| **Languages** | English, Traditional Chinese, Japanese and Russian UI (Django i18n); interface text is translated, user content is not |
| **Integration** | **Read-only JSON API** (`/api/novels/`), CI (GitHub Actions), environment-variable settings, lockfile |
| **Quality** | Automated tests **275, 99.7% branch coverage** (1,320 statements / 204 branches), Bug Reports > 10 |

### v2 extensions (new in this round; items formerly listed as out of scope are now implemented)

| Feature | Implementation |
|---|---|
| Reading progress (C5) | `ReadingProgress` (one row per user per novel); upserted on the chapter page, "Continue reading" on the detail page |
| View / word counts (E8) | `Novel.view_count / word_count`, `Chapter.view_count / word_count` (CJK per character, Latin per word) |
| Rankings / recent updates | `/rankings/` (most popular / most viewed / top rated / most discussed / newest), `/recent/` |
| Tag, status, word-count filters | `Tag` M2M + `novel_list` filter parameters |
| Volume hierarchy (C4) | `Volume` model + create endpoint; chapters can be assigned to a volume |
| Chapter drafts / scheduled publishing (C6) | `Chapter.is_draft`, `scheduled_at`; evaluated at read time (no scheduler) |
| Table-of-contents page | `/novels/<pk>/toc/` (grouped by volume, anchor links) |
| Writing outline | `OutlineItem` + `/my/novels/<pk>/outline/` |
| Author dashboard | `/my/dashboard/` (favorites / comments / views / words) |
| Multi-level comments + likes + spoilers (D6) | `parent` unlimited depth, `likes` M2M, `is_spoiler` |
| Follow authors | `Follow` + follow/unfollow endpoints |
| Notifications (C17) | `Notification` + list / mark-as-read; reply notifications are created automatically |
| Email verification / password reset | `Profile.email_verified` + verify endpoint; Django `PasswordResetView` |
| Content reports (F2) | `Report` model + user report form |
| Read-only JSON API | `novels/api.py` (list / detail, metadata) |
| Engineering | `.github/workflows/test.yml`, `requirements.lock`, environment-driven `SECRET_KEY/DEBUG/ALLOWED_HOSTS` |

### Out of scope

The following are **explicitly excluded**. The report will explain why under "Future Work":

| Excluded item | Reason |
|---|---|
| **Payments / subscriptions / tips** | Involves money flow and regulation; unrelated to the course goals |
| **Real-time notifications** (WebSocket) | Would need ASGI / a channel layer; notifications are currently database-polled (not pushed in real time) |
| **Full-text search engine** (Elasticsearch) | SQLite `icontains` is enough to demonstrate search |
| **Image cropping / compression / CDN** | `ImageField` with local storage is enough (no upload size/dimension validation) |
| **Direct messages / activity feed** | Following authors is implemented; DMs and feeds are still out |
| **Rich-text editor** | Chapter content is plain text: safe and easy to test |
| **Mobile app / native client** | Replaced by a responsive Bootstrap 5 web page |
| **Translating novel content** | Only the interface is translated, not the novels |
| **Data export / import** | Not implemented (no CSV/JSON export) |
| **Cloud deployment (incl. HTTPS, backups)** | Runs only locally via `runserver`; settings are environment-driven but no deployment config is provided |

> Removed from this table and implemented: follow authors, multi-level comments, database notifications, chapter drafts / scheduled publishing, volume hierarchy, reading progress, view counts, word counts, rankings, reports. See "v2 extensions".

### Constraints

| Constraint | Detail | Impact |
|---|---|---|
| **Database** | SQLite single file; no high-concurrency writes | Fine for a demo, not for production; `CHECK` constraints are only a design recommendation |
| **Server** | Django development server (`runserver`) | Not production grade; does not handle production static-file serving |
| **Python version** | 3.14.2 | Django 5.2 **has officially supported Python 3.14 since 5.2.8** (this project uses 5.2.19); no compatibility risk |
| **Time** | Complete within the course schedule | Features capped at the 39 requirements; nothing extra |
| **People** | Group assignment | Code produced with AI-agent help; the AI / human contribution split must be stated clearly |

### Definition of done

1. Of the 39 requirements, **all 28 must-haves (✅) are complete**; all v2 extensions are implemented too
2. Every app has `TestCase` coverage: **275 tests, 99.7% branch coverage**, all passing
3. Three core UML diagrams + Sequence Diagrams completed and renderable
4. At least **10** well-formed Bug Reports (with reproduction steps, expected / actual results)
5. Language switching works: after switching in the navbar, the **whole interface** (including category names) switches immediately between English, Traditional Chinese, Japanese and Russian; the database and source code contain no Chinese
6. The report follows the eight sections of `Final_Report_Marking_Scheme.docx`

---

## Requirements list (feature list)

Legend: ✅ Must　🔵 Should　🟡 Bonus

### A. Accounts and permissions (accounts)

| ID | Feature | Detail | Priority |
|---|---|---|---|
| A1 | Register | Username, email, password | ✅ |
| A2 | Log in / log out | Django authentication; navbar shows login state | ✅ |
| A3 | Profile page | Nickname, avatar, bio + "My Novels / My Favorites" tabs | ✅ |
| A4 | Edit profile | Change nickname, avatar, bio | 🔵 |
| A5 | Change password | Django's built-in `PasswordChangeForm` (correctly updates the hashed password) | 🔵 |
| A6 | Permission rules | Guests can read; logged-in users can create/favorite/comment; only the author or an admin may edit/delete their novels and comments | ✅ |

### B. Browsing novels (reader side)

| ID | Feature | Detail | Priority |
|---|---|---|---|
| B1 | Home page | Recently updated, most-favorited novels | ✅ |
| B2 | Novel list | Paginated list of all published novels | ✅ |
| B3 | Search | Search by title / author | ✅ |
| B4 | Category filter | Filter by Category | ✅ |
| B5 | Novel detail page | Cover, summary, author, category, status, chapter list, favorite count, comment count | ✅ |
| B6 | Sort | Newest, most favorited, most commented | 🔵 |
| B7 | Author page | All published novels by one author | 🔵 |

### C. Reading

| ID | Feature | Detail | Priority |
|---|---|---|---|
| C1 | Chapter reading page | Title + body | ✅ |
| C2 | Previous / next chapter | Chapter navigation | ✅ |
| C3 | Table of contents | Jump from the novel page to any chapter | ✅ |
| C4 | Read without logging in | Guests can read chapters too | ✅ |
| C5 | Reading progress | Remember the last chapter read (`ReadingProgress`; resume on the detail page) | ✅ Implemented |

### D. Interaction (interaction)

| ID | Feature | Detail | Priority |
|---|---|---|---|
| D1 | Favorite / unfavorite | Can favorite when logged in; no duplicates per novel | ✅ |
| D2 | My favorites | Favorite list (profile tab) | ✅ |
| D3 | Chapter comments | Post comments under a chapter | ✅ |
| D4 | Delete comment | The comment's author or an admin can delete | ✅ |
| D5 | Comment pagination | Shown sorted by time | 🔵 |
| D6 | Comment replies | Multi-level replies (parent FK, unlimited depth) | 🔵 Implemented |
| D7 | Novel rating | Each user rates each novel 1–5 stars; can change it | 🔵 |

### E. Creation (available to every logged-in user)

| ID | Feature | Detail | Priority |
|---|---|---|---|
| E1 | My novels | List all your novels and their status | ✅ |
| E2 | Create novel | Title, cover, summary, category, status (ongoing / completed); `author` is set to the logged-in user by the system; `is_published=False` after creation | ✅ |
| E3 | Edit novel | Change the fields above | ✅ |
| E4 | Delete novel | Only the author or an admin can delete | ✅ |
| E5 | Manage chapters | Add / edit / delete chapters | ✅ |
| E6 | Chapter order | Chapters ordered by `order` automatically; order can be adjusted | ✅ |
| E7 | Publish control | Novels are **unpublished** by default; only after the author presses "Publish" do they appear in lists and search; publishing does not require any chapters | 🔵 |
| E8 | Novel statistics | Author dashboard shows favorites, comments, views, words | 🟡 Implemented |

### F. Admin panel (admin)

| ID | Feature | Detail | Priority |
|---|---|---|---|
| F1 | Django Admin | Manage User / Novel / Chapter / Comment / Category / Rating | ✅ |
| F2 | Content takedown | Hide offending content: **novels** → `is_published=False`; **chapters / comments** → `is_active=False` | 🟡 |

### G. System and non-functional

| ID | Feature | Detail | Priority |
|---|---|---|---|
| G1 | UI and i18n | Responsive Bootstrap 5; English / Traditional Chinese / Japanese / Russian via a navbar language drop-down (Django i18n + gettext, including category names) | ✅ |
| G3 | Form validation | All input validated with Django Forms | ✅ |
| G4 | Automated tests | Every app has `TestCase`; total > 50 | ✅ |
| G5 | Seed data | A management command loads demo data (users, novels, chapters, comments) | 🔵 |

### Statistics

- ✅ Must: 27
- 🔵 Should: 9
- 🟡 Bonus: 3
- Total: **39 features**
- **All 39 are implemented**; plus v2 extensions (rankings, tags, volumes, drafts, scheduling, word counts, dashboard, outline, multi-level comments/likes/spoilers, following, notifications, reports, email verification, password reset, JSON API, CI, environment settings)

> Note: the original G2 (custom error pages) was removed; the number is left unused to preserve traceability. G4 and G5 are development activities and do not map to specific screens.

## Design decision log

1. **Everyone can create**: no role separation and no author-application flow; the rule is "logged-in users can create, and can only change their own content", the same as Pixiv / AO3.
2. **Comments belong to chapters**: ties comments to the reading context; the novel page shows the total comment count.
3. **Keep ratings (1–5 stars)**: cheap and adds test cases.
4. **Support multi-level replies** (v2 change): implemented with a self-referential `parent` FK. It was originally limited to one level; v2 allows unlimited depth (rendered recursively in the template). `CommentForm` only checks that the parent exists and belongs to the same chapter.
5. **Four UI languages (gettext implementation)**: every interface string is marked with `{% trans %}` or `gettext`; user content (titles, bodies, summaries, comments) is not translated; English is the base language and missing translations fall back to English.
6. **Password change uses Django's built-in form**: the database stores hashed passwords; `PasswordChangeForm` updates `auth_user.password` correctly.
7. **Publishing does not require chapters (E7)**: a novel is **unpublished** after creation (`is_published=False`) and becomes public only after the author presses "Publish". **"At least one chapter" is not a platform rule**, so publishing is never blocked on chapter count. Unpublished or empty novels show "No chapters yet." on the detail page.
   - `Chapter.published_at` records the creation time; `Novel.is_published` is the novel's visibility switch. v2 adds `Chapter.is_draft` / `scheduled_at` for per-chapter visibility (drafts are hidden from readers; scheduled chapters are checked at read time). `ChapterQuerySet.visible()` applies this filtering in one place.
8. **Category names are translated with gettext, with no `name_en` column** (decided during the i18n implementation, replacing the original "`name` in Chinese + `name_en` in English" design):
   - **Problem**: the original design wrote Chinese into the database (`the Chinese category name`) and into `seed_demo`, violating both "no Chinese in code or initial data" and "all interface text goes through gettext", and creating two sources of truth (DB and `.po`).
   - **Decision**: `Category` keeps a single `name` column storing the **English label** (`Fantasy`, `Science Fiction`, ...); the `name_en` column was removed (migration `0002_remove_category_name_en`). Translations are supplied by `locale/<lang>/LC_MESSAGES/django.po`, and the category names in `seed_demo` are marked with `_()`.
   - **Display**: the `Category.label` property = `gettext(name)`, and `__str__()` returns `label`; templates use `{{ category.label }}`, and form drop-downs are translated automatically through `__str__`.
   - **Considered but not used**:
     - `{% trans category.name %}`: Django's `trans` does not reliably translate variables (the `.mo` lookup is only dependable for literal strings).
     - `{% blocktrans %}`: would put database content into the translation catalogue, i.e. treat data as interface text.
     - Letting `{{ category.name }}` translate automatically: plain variable output does no gettext lookup (tested); only a form's `__str__` is converted.
   - **Novel content stays English**: titles, chapters, summaries and comments are user data; they are never translated and never enter `.po`.
9. **Locale directories: `zh_Hant` / `ja` / `ru`; URLs carry no language prefix**:
   - Django looks up the catalogue directory with `to_locale('zh-hant')` → `zh_Hant`; a directory named `zh-hant` would be **completely ignored** (makemessages' default name is `zh_Hant`).
   - The original `i18n_patterns(prefix_default_language=False)` returned 404 after switching to Chinese: `LocalePrefixPattern` computes the prefix from the **active language** (expecting `zh-hant/`), while in-site links are `/novels/`. `urls.py` therefore uses plain `path()`, and the language is chosen only by the `django_language` cookie (navbar switcher).
   - Django's built-in `LocaleMiddleware` forces `LANGUAGE_CODE` on paths without a language prefix, so `config/middleware.py::LocaleMiddleware` (subclassing the built-in one) decides the language from the cookie / `Accept-Language` and sets `Content-Language` and `Vary`.
10. **Catalogues are compiled with a project-local tool**: Windows has no built-in `xgettext` / `msgfmt`, and the lightweight runtime does not ship GNU gettext. `src/tools/compile_po.py` is a pure-Python `.po → .mo` compiler (it also supports `msgstr[N]` plural entries: Japanese `nplurals=1`, Russian `nplurals=3`), so any machine can compile the catalogues without extra software. `.mo` files are not committed; see `ENVIRONMENT.md`.
11. **Scheduled publishing without a scheduler (v2)**: `Chapter.scheduled_at` is evaluated **at read time** (`visible()` filters out `scheduled_at > now`); no Celery / cron, keeping the stack synchronous. Whether a chapter is due is computed on every query.
12. **Environment-variable settings (v2)**: `SECRET_KEY / DEBUG / ALLOWED_HOSTS` come from environment variables; with `DEBUG=False` and no `DJANGO_SECRET_KEY` the app raises `ImproperlyConfigured` on startup, preventing accidental use of the dev key in production. Development uses `.env` (template in `.env.example`). Test tooling (coverage / pytest / pytest-django) lives in `requirements-dev.txt`, runtime dependencies are pinned in `requirements.lock`.
13. **Test strategy (v2)**: Django `TestCase` is the primary runner (`manage.py test`); the VS Code Testing panel uses `pytest + pytest-django` (the officially recommended Django path). Both run the same 275 tests. Coverage is measured with `coverage --branch` and sits at 99.7% of branches (the only uncovered lines are the optional `deep-translator` backend and its `TRANSLATION_BACKENDS` allow-list guard).
14. **UI design system (v2)**: the frontend stays Bootstrap 5 (CDN) plus one `src/static/css/site.css`, using CSS variables as tokens (spacing / font size / colour roles / radius / focus). Dark mode uses `<html data-theme>` + `localStorage`, applied by an inline `<head>` script before paint to avoid a theme flash; reading preferences (font size / line height / font) are also stored in the browser. Hard accessibility requirements: body text contrast ≥ 4.5:1 (dark `muted` is `#b6bcc4`), touch targets ≥ 44px, visible `:focus-visible`. **No new frontend framework, build step or icon font** (icons are currently emoji). All changes are limited to templates and `site.css`; views/models/forms/tests are untouched and the original `{% trans %}` strings are preserved.

## Report mapping (Final_Report_Marking_Scheme.docx)

- Summary and Requirements (10): the requirements list in this document
- Project Plan (10): scope, estimates, constraints
- Analysis and Design (20): use case diagram + UML class diagram + ER diagram
- Implementation (20): must clearly label AI-generated vs. human-modified code
- Test Cases (20): > 50 test cases and the test strategy
- Bug Report (10): > 10 detailed bug reports
- Weekly Activity (10): weekly activity log and team-member contributions

## Next steps

1. Draw the use case diagram + UML class diagram + ER diagram
2. Build the Django project skeleton and `models.py`
3. Implement each item of the requirements list in turn
4. Write tests (target > 50)
5. Collect bug reports and weekly reports
