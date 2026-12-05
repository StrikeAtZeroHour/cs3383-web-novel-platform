# ER Diagram (Entity-Relationship Diagram)

> Web Novel Platform — Database Design
> See [`02-class-diagram.md`](02-class-diagram.md) for the corresponding class design; see [`../../agent.md`](../../agent.md) for the requirements list.

> **Note**: This document describes the physical SQLite tables. Django system tables (`django_migrations`, `auth_permission`, `django_session`, `django_admin_log`, `auth_group`) are managed automatically by the framework and are not listed here.

## Legend

Mermaid `erDiagram` cardinality symbols are composed of **two characters at each end**, read as "left-end symbol → right-end symbol":

| Endpoint symbol | Meaning |
|---|---|
| `\|` | **Exactly 1** (exactly one) |
| `o` | **Can be 0** (zero) |
| `\|\|` | 1 and exactly 1 → `1` |
| `o\|` | 0 or 1 → `0..1` |
| `o{` | 0 or many → `0..*` |
| `\|{` | 1 or many → `1..*` |

| Combination | Meaning | Usage in this diagram |
|---|---|---|
| `\|\|--o\|` | One to zero or one | `AUTH_USER → ACCOUNTS_PROFILE` |
| `\|\|--o{` | One to zero or many | `USER → NOVEL`, `NOVEL → CHAPTER`, etc. |
| `\|o--o{` | Zero or one to zero or many | `COMMENT → COMMENT` (self-relation, `parent_id` nullable) |

> **Note**: In `||--o{`, the left end `||` means the parent side of the child record **is exactly 1**, while the right end `o{` means the child side of the parent record **can be 0**. Do not misread the left-end "exactly 1" as "zero".

> **Mermaid Syntax Note (Important)**
>
> A field definition in `erDiagram` **can only have three parts**: `type field_name "comment"`
>
> ❌ Incorrect syntax (causes Parse error):
> ```
> varchar username U "login name"
> bigint id PK "primary key"
> bigint author_id FK,N "to auth_user"
> ```
>
> ✅ Correct syntax:
> ```
> varchar username "login name"
> ```
>
> Information such as primary key, foreign key, uniqueness and NOT NULL **cannot be written in `PK` / `FK` / `U` / `N` markers** (Mermaid does not support them); it must instead be written into the comment string.
> Field comments always use English, because some renderers do not reliably support Chinese comments.

---

## ER Diagram

```mermaid
erDiagram
    AUTH_USER {
        bigint id "primary key"
        varchar username "login name, unique"
        varchar email "email"
        varchar password "hashed password"
        boolean is_staff "staff flag"
        boolean is_superuser "superuser flag"
        boolean is_active "account enabled"
        datetime date_joined "joined at"
    }

    ACCOUNTS_PROFILE {
        bigint id "primary key"
        bigint user_id "FK to auth_user, unique, 1-to-1"
        varchar nickname "display name"
        varchar avatar "avatar path"
        text bio "biography"
        boolean email_verified "email verified flag"
        datetime created_at "created"
        datetime updated_at "updated"
    }

    NOVELS_CATEGORY {
        bigint id "primary key"
        varchar name "english label, unique (UI text via gettext)"
    }

    NOVELS_TAG {
        bigint id "primary key"
        varchar name "tag name, unique"
    }

    NOVELS_VOLUME {
        bigint id "primary key"
        bigint novel_id "FK to novels_novel, not null, on_delete=CASCADE"
        varchar title "volume title"
        int order "volume order"
    }

    NOVELS_NOVEL {
        bigint id "primary key"
        bigint author_id "FK to auth_user, not null, on_delete=CASCADE"
        bigint category_id "FK to novels_category, not null, on_delete=PROTECT"
        varchar title "novel title, not null"
        varchar cover "cover path"
        text summary "summary"
        varchar status "ongoing or completed, not null"
        boolean is_published "published flag, not null, default false"
        int view_count "total views, default 0"
        int word_count "total words, default 0"
        datetime created_at "created"
        datetime updated_at "updated"
    }

    NOVELS_NOVEL_TAGS {
        bigint id "primary key"
        bigint novel_id "FK to novels_novel"
        bigint tag_id "FK to novels_tag"
    }

    NOVELS_CHAPTER {
        bigint id "primary key"
        bigint novel_id "FK to novels_novel, not null, on_delete=CASCADE"
        bigint volume_id "FK to novels_volume, nullable, on_delete=SET_NULL"
        varchar title "chapter title, not null"
        text content "chapter body, not null"
        int order "chapter order, not null, unique per novel"
        boolean is_active "soft delete flag, not null"
        boolean is_draft "draft flag, default false"
        datetime scheduled_at "scheduled publish time, nullable"
        int view_count "chapter views, default 0"
        int word_count "chapter words, default 0"
        datetime created_at "created"
        datetime published_at "chapter created time"
    }

    INTERACTION_FAVORITE {
        bigint id "primary key"
        bigint user_id "FK to auth_user, not null, on_delete=CASCADE"
        bigint novel_id "FK to novels_novel, not null, on_delete=CASCADE"
        datetime created_at "created"
    }

    INTERACTION_COMMENT {
        bigint id "primary key"
        bigint user_id "FK to auth_user, not null, on_delete=CASCADE"
        bigint chapter_id "FK to novels_chapter, not null, on_delete=CASCADE"
        bigint parent_id "FK to interaction_comment, nullable, on_delete=CASCADE, multi-level reply"
        text content "comment body, not null"
        boolean is_active "soft delete flag, not null"
        boolean is_spoiler "spoiler flag, default false"
        datetime created_at "created"
    }

    INTERACTION_COMMENT_LIKES {
        bigint id "primary key"
        bigint comment_id "FK to interaction_comment"
        bigint user_id "FK to auth_user"
    }

    INTERACTION_RATING {
        bigint id "primary key"
        bigint user_id "FK to auth_user, not null, on_delete=CASCADE"
        bigint novel_id "FK to novels_novel, not null, on_delete=CASCADE"
        int score "score 1 to 5, not null"
        datetime created_at "created"
        datetime updated_at "updated when score changes"
    }

    INTERACTION_READINGPROGRESS {
        bigint id "primary key"
        bigint user_id "FK to auth_user, not null, on_delete=CASCADE"
        bigint novel_id "FK to novels_novel, not null, on_delete=CASCADE"
        bigint chapter_id "FK to novels_chapter, not null, on_delete=CASCADE"
        datetime updated_at "last read at"
    }

    INTERACTION_NOTIFICATION {
        bigint id "primary key"
        bigint recipient_id "FK to auth_user, not null, on_delete=CASCADE"
        varchar kind "reply or new_chapter"
        varchar message "message text"
        varchar url "target url"
        boolean is_read "read flag"
        datetime created_at "created"
    }

    INTERACTION_FOLLOW {
        bigint id "primary key"
        bigint follower_id "FK to auth_user, not null"
        bigint author_id "FK to auth_user, not null"
        datetime created_at "created"
    }

    INTERACTION_REPORT {
        bigint id "primary key"
        bigint reporter_id "FK to auth_user, not null"
        bigint novel_id "FK to novels_novel, nullable"
        bigint comment_id "FK to interaction_comment, nullable"
        bigint discussion_id "FK to interaction_discussion, nullable"
        text reason "report reason"
        varchar status "open, resolved or rejected"
        datetime created_at "created"
    }

    INTERACTION_DISCUSSION {
        bigint id "primary key"
        bigint user_id "FK to auth_user, not null, on_delete=CASCADE"
        bigint novel_id "FK to novels_novel, nullable, on_delete=SET_NULL"
        bigint chapter_id "FK to novels_chapter, nullable, on_delete=SET_NULL"
        varchar title "discussion title"
        text body "discussion body"
        boolean is_active "soft delete flag, not null"
        datetime created_at "created"
        datetime updated_at "updated"
    }

    INTERACTION_DISCUSSION_LIKES {
        bigint id "primary key"
        bigint discussion_id "FK to interaction_discussion"
        bigint user_id "FK to auth_user"
    }

    INTERACTION_DISCUSSIONREPLY {
        bigint id "primary key"
        bigint discussion_id "FK to interaction_discussion, not null, on_delete=CASCADE"
        bigint user_id "FK to auth_user, not null, on_delete=CASCADE"
        bigint parent_id "FK to interaction_discussionreply, nullable, on_delete=CASCADE, threaded"
        text content "reply body, not null"
        boolean is_active "soft delete flag, not null"
        datetime created_at "created"
    }

    INTERACTION_DISCUSSIONREPLY_LIKES {
        bigint id "primary key"
        bigint discussionreply_id "FK to interaction_discussionreply"
        bigint user_id "FK to auth_user"
    }

    INTERACTION_OUTLINEITEM {
        bigint id "primary key"
        bigint novel_id "FK to novels_novel, not null, on_delete=CASCADE"
        varchar title "outline title"
        text body "outline notes"
        int order "order"
    }

    %% ---- Relationships ----
    AUTH_USER ||--o| ACCOUNTS_PROFILE : "has"
    AUTH_USER ||--o{ NOVELS_NOVEL : "authors"
    NOVELS_CATEGORY ||--o{ NOVELS_NOVEL : "categorizes"
    NOVELS_NOVEL ||--o{ NOVELS_VOLUME : "has"
    NOVELS_VOLUME |o--o{ NOVELS_CHAPTER : "groups"
    NOVELS_NOVEL ||--o{ NOVELS_CHAPTER : "contains"
    NOVELS_NOVEL ||--o{ NOVELS_NOVEL_TAGS : "tagged"
    NOVELS_TAG ||--o{ NOVELS_NOVEL_TAGS : "labels"
    NOVELS_CHAPTER ||--o{ INTERACTION_COMMENT : "has"
    INTERACTION_COMMENT |o--o{ INTERACTION_COMMENT : "replies"
    INTERACTION_COMMENT ||--o{ INTERACTION_COMMENT_LIKES : "liked_by"
    AUTH_USER ||--o{ INTERACTION_COMMENT : "writes"
    AUTH_USER ||--o{ INTERACTION_FAVORITE : "saves"
    NOVELS_NOVEL ||--o{ INTERACTION_FAVORITE : "favorited_by"
    AUTH_USER ||--o{ INTERACTION_RATING : "rates"
    NOVELS_NOVEL ||--o{ INTERACTION_RATING : "rated_by"
    AUTH_USER ||--o{ INTERACTION_READINGPROGRESS : "reads"
    NOVELS_NOVEL ||--o{ INTERACTION_READINGPROGRESS : "tracked_by"
    AUTH_USER ||--o{ INTERACTION_NOTIFICATION : "receives"
    AUTH_USER ||--o{ INTERACTION_FOLLOW : "follows"
    AUTH_USER ||--o{ INTERACTION_REPORT : "submits"
    NOVELS_NOVEL ||--o{ INTERACTION_OUTLINEITEM : "planned_by"
    AUTH_USER ||--o{ INTERACTION_DISCUSSION : "starts"
    NOVELS_NOVEL |o--o{ INTERACTION_DISCUSSION : "about"
    NOVELS_CHAPTER |o--o{ INTERACTION_DISCUSSION : "about"
    INTERACTION_DISCUSSION ||--o{ INTERACTION_DISCUSSION_LIKES : "liked_by"
    AUTH_USER ||--o{ INTERACTION_DISCUSSION_LIKES : "likes"
    INTERACTION_DISCUSSION ||--o{ INTERACTION_DISCUSSIONREPLY : "has"
    INTERACTION_DISCUSSIONREPLY |o--o{ INTERACTION_DISCUSSIONREPLY : "replies"
    AUTH_USER ||--o{ INTERACTION_DISCUSSIONREPLY : "writes"
    INTERACTION_DISCUSSIONREPLY ||--o{ INTERACTION_DISCUSSIONREPLY_LIKES : "liked_by"
    AUTH_USER ||--o{ INTERACTION_DISCUSSIONREPLY_LIKES : "likes"
    INTERACTION_DISCUSSION |o--o{ INTERACTION_REPORT : "reported"
```

---

## Table Definitions

The following tables are the **authoritative specification**: primary keys (PK), foreign keys (FK), uniqueness (U) and NOT NULL (N) are all defined here.

### 1. `auth_user` (built into Django)

Django's authentication table. This project **reuses it directly** without modifying its structure.

| Field | Type | Constraint | Description |
|---|---|---|---|
| `id` | `bigint` | **PK**, AUTO | Primary key |
| `username` | `varchar(150)` | **U**, N | Login name |
| `email` | `varchar(254)` | | Email |
| `password` | `varchar(128)` | N | Hashed password (`pbkdf2_sha256$...`) |
| `is_staff` | `boolean` | N | Whether the user can log in to Admin |
| `is_superuser` | `boolean` | N | Whether the user is a superuser |
| `is_active` | `boolean` | N | Whether the account is enabled |
| `date_joined` | `datetime` | N | Registration time |

> By default Django also includes `first_name`, `last_name` and `last_login`; this project does not use the name fields and uses `Profile.nickname` instead.

### 2. `accounts_profile`

| Field | Type | Constraint | Description |
|---|---|---|---|
| `id` | `bigint` | **PK**, AUTO | Primary key |
| `user_id` | `bigint` | **FK** → `auth_user.id`, **U**, N, `on_delete=CASCADE` | One-to-one relation |
| `nickname` | `varchar(50)` | | Display name |
| `avatar` | `varchar(100)` | | Avatar path (`ImageField`, nullable) |
| `bio` | `text` | | Personal bio |
| `created_at` | `datetime` | N, auto_now_add | Creation time |
| `updated_at` | `datetime` | N, auto_now | Update time |

**Constraints**

- `UNIQUE(user_id)` — OneToOne guarantees that each user has exactly one Profile

### 3. `novels_category`

| Field | Type | Constraint | Description |
|---|---|---|---|
| `id` | `bigint` | **PK**, AUTO | Primary key |
| `name` | `varchar(50)` | **U**, N | English category name (e.g. `Fantasy`); a single copy is stored, no translations |

> **i18n decision**: Categories do not have separate Chinese/English columns. `name` stores only the English label, while the interface display text is provided by the
> gettext translation catalog (`locale/zh_Hant/LC_MESSAGES/django.po`); when the interface language
> is Chinese it shows the Chinese word for fantasy, and in English it shows “Fantasy”. The database therefore contains no Chinese.

**Constraints**

- `UNIQUE(name)`

### 4. `novels_novel`

| Field | Type | Constraint | Description |
|---|---|---|---|
| `id` | `bigint` | **PK**, AUTO | Primary key |
| `author_id` | `bigint` | **FK** → `auth_user.id`, N, `on_delete=CASCADE` | Author |
| `category_id` | `bigint` | **FK** → `novels_category.id`, N, `on_delete=PROTECT` | Category (required; categories cannot be deleted arbitrarily) |
| `title` | `varchar(200)` | N | Novel title |
| `cover` | `varchar(100)` | | Cover path (nullable) |
| `summary` | `text` | | Summary |
| `status` | `varchar(20)` | N, default `ongoing` | Only the two values `ongoing` / `completed` (`choices` validation); empty strings are not allowed |
| `is_published` | `boolean` | N, default `False` | Whether the work is publicly visible (`False` = unpublished / taken down) |
| `view_count` | `int` | N, default `0` | Novel view count (v2) |
| `word_count` | `int` | N, default `0` | Total word count of the novel (v2) |
| `created_at` | `datetime` | N, auto_now_add | Creation time |
| `updated_at` | `datetime` | N, auto_now | Update time |

**Constraints**

- `CHECK(status IN ('ongoing', 'completed'))` — Django `choices` validation
- `tags` — M2M to `novels_tag` (via the intermediary table `novels_novel_tags`)
- Indexes: `author_id`, `category_id`, `is_published`, `-updated_at`

### 4b. `novels_tag` / `novels_volume` (v2)

| Table | Field | Type | Constraint |
|---|---|---|---|
| `novels_tag` | `id` | `bigint` | PK |
| | `name` | `varchar(50)` | U, N |
| `novels_volume` | `id` | `bigint` | PK |
| | `novel_id` | `bigint` | FK → `novels_novel`, N, CASCADE |
| | `title` | `varchar(200)` | N |
| | `order` | `int` | N, default 1 |

### 5. `novels_chapter`

| Field | Type | Constraint | Description |
|---|---|---|---|
| `id` | `bigint` | **PK**, AUTO | Primary key |
| `novel_id` | `bigint` | **FK** → `novels_novel.id`, N, `on_delete=CASCADE` | Owning novel |
| `title` | `varchar(200)` | N | Chapter title |
| `content` | `text` | N | Chapter body |
| `order` | `int` | N | Chapter order (starting from 1) |
| `is_active` | `boolean` | N, default `True` | Soft delete / takedown |
| `volume_id` | `bigint` | Nullable, **FK** → `novels_volume.id`, `on_delete=SET_NULL` | Owning volume (v2) |
| `is_draft` | `boolean` | N, default `False` | Draft (hidden from readers, v2) |
| `scheduled_at` | `datetime` | Nullable | Scheduled publish time (evaluated on read, v2) |
| `view_count` | `int` | N, default `0` | Chapter view count (v2) |
| `word_count` | `int` | N, default `0` | Chapter word count (computed automatically in `save()`, v2) |
| `created_at` | `datetime` | N, auto_now_add | Creation time |
| `published_at` | `datetime` | N, default now | **Chapter creation time**, written as `now()` by `NovelService.create_chapter()`; visibility is determined separately by `is_draft` / `scheduled_at` |

**Constraints**

- `UNIQUE(novel_id, order)` — Chapter order numbers within the same novel must not repeat
- Index: `(novel_id, order)` (composite index for sorting on the table-of-contents page)
- **Soft delete does not reorder**: takedown/deletion only sets `is_active=False` and keeps the original `order`, avoiding violations of the unique constraint
- **`on_delete=CASCADE` only takes effect on hard delete**; routine deletions are always soft deletes (see the “Deletion Strategy” in `agent.md`)
- Reader visibility is filtered uniformly by `ChapterQuerySet.visible()`: `is_active=True and is_draft=False and (scheduled_at is null or <= now)`

### 6. `interaction_favorite`

| Field | Type | Constraint | Description |
|---|---|---|---|
| `id` | `bigint` | **PK**, AUTO | Primary key |
| `user_id` | `bigint` | **FK** → `auth_user.id`, N, `on_delete=CASCADE` | User who favorited |
| `novel_id` | `bigint` | **FK** → `novels_novel.id`, N, `on_delete=CASCADE` | Favorited novel |
| `created_at` | `datetime` | N, auto_now_add | Favorite time |

**Constraints**

- `UNIQUE(user_id, novel_id)` — A user can favorite the same novel only once

### 7. `interaction_comment`

| Field | Type | Constraint | Description |
|---|---|---|---|
| `id` | `bigint` | **PK**, AUTO | Primary key |
| `user_id` | `bigint` | **FK** → `auth_user.id`, N, `on_delete=CASCADE` | Commenter |
| `chapter_id` | `bigint` | **FK** → `novels_chapter.id`, N, `on_delete=CASCADE` | Owning chapter |
| `parent_id` | `bigint` | **FK** → `interaction_comment.id`, Nullable, `on_delete=CASCADE` | Parent comment (**multi-level replies**, v2) |
| `content` | `text` | N | Comment content |
| `is_active` | `boolean` | N, default `True` | Soft delete / takedown |
| `is_spoiler` | `boolean` | N, default `False` | Spoiler flag (v2) |
| `likes` | M2M | `interaction_comment_likes` ↔ `auth_user` | Likes (v2) |
| `created_at` | `datetime` | N, auto_now_add | Comment time |

**Constraints**

- Multi-level replies (relaxed in v2): `parent` may point to any active comment in the same chapter, with no limit on nesting depth; `CommentForm.clean()` only validates that the parent comment exists (application layer)
- **Soft delete does not trigger CASCADE**: deleting a comment always sets `is_active=False`; `on_delete=CASCADE` only takes effect when `obj.delete()` is called
- **When a parent comment is soft-deleted**: child replies are also set to `is_active=False` (handled by the view)
- Indexes: `chapter_id`, `parent_id`, `(chapter_id, created_at)`

### 8b. New Tables in v2 (Interaction / Authoring Support)

| Table | Key Fields | Constraint |
|---|---|---|
| `interaction_readingprogress` | user_id, novel_id, chapter_id, updated_at | **UNIQUE(user_id, novel_id)** — one record per user per novel |
| `interaction_notification` | recipient_id, kind, message, url, is_read, created_at | — |
| `interaction_follow` | follower_id, author_id, created_at | **UNIQUE(follower_id, author_id)** |
| `interaction_report` | reporter_id, novel_id(nullable), comment_id(nullable), discussion_id(nullable), reason, status, created_at | status ∈ open/resolved/rejected |
| `interaction_outlineitem` | novel_id, title, body, order | — |
| `interaction_comment_likes` | comment_id, user_id | M2M intermediary table |
| `interaction_discussion` | user_id, novel_id(nullable), chapter_id(nullable), title, body, is_active, created_at, updated_at | Discussion board post (v2 community) |
| `interaction_discussion_likes` | discussion_id, user_id | M2M intermediary table |
| `interaction_discussionreply` | discussion_id, user_id, parent_id(nullable), content, is_active, created_at | Multi-level replies (v2 community) |
| `interaction_discussionreply_likes` | discussionreply_id, user_id | M2M intermediary table |

### 8. `interaction_rating`

| Field | Type | Constraint | Description |
|---|---|---|---|
| `id` | `bigint` | **PK**, AUTO | Primary key |
| `user_id` | `bigint` | **FK** → `auth_user.id`, N, `on_delete=CASCADE` | Rater |
| `novel_id` | `bigint` | **FK** → `novels_novel.id`, N, `on_delete=CASCADE` | Rated novel |
| `score` | `int` | N | 1–5 stars |
| `created_at` | `datetime` | N, auto_now_add | Rating time |
| `updated_at` | `datetime` | N, auto_now | Last modification time (supports D7 “ratings can be edited”) |

**Constraints**

- `UNIQUE(user_id, novel_id)` — Each user has only one record per novel
- `CHECK(score >= 1 AND score <= 5)`

---

## Constraint Summary

> **Unified validation note**: `Novel.status` (`choices`), `Rating.score` (`clean()`) and parent-comment existence (`CommentForm.clean()`) are **all validated at the application layer**; Django's `choices` does not generate a DB CHECK.
> The `CHECK(...)` in the table below represents the **recommended database specification** (which can be added if PostgreSQL is used later); the default SQLite + Django implementation guarantees them via `clean()` / `choices`.

| Table | Constraint Type | Content | Actual Implementation |
|---|---|---|---|
| `accounts_profile` | UNIQUE | `(user_id)` | DB (OneToOne) |
| `novels_category` | UNIQUE | `(name)` | DB |
| `novels_novel` | CHECK | `status IN ('ongoing','completed')` | Application layer `choices` |
| `novels_chapter` | UNIQUE | `(novel_id, order)` | DB |
| `interaction_favorite` | UNIQUE | `(user_id, novel_id)` | DB |
| `interaction_rating` | UNIQUE | `(user_id, novel_id)` | DB |
| `interaction_rating` | CHECK | `score BETWEEN 1 AND 5` | Application layer `clean()` |
| `interaction_comment` | Application layer | Parent comment must exist and be in the same chapter (multi-level) | `CommentForm.clean()` |
| `novels_novel_tags` | UNIQUE | `(novel_id, tag_id)` | DB (M2M) |
| `interaction_readingprogress` | UNIQUE | `(user_id, novel_id)` | DB |
| `interaction_follow` | UNIQUE | `(follower_id, author_id)` | DB |
| `interaction_comment_likes` | UNIQUE | `(comment_id, user_id)` | DB (M2M) |
| `interaction_discussion_likes` | UNIQUE | `(discussion_id, user_id)` | DB (M2M) |
| `interaction_discussionreply_likes` | UNIQUE | `(discussionreply_id, user_id)` | DB (M2M) |
| `interaction_discussion` | Application layer | The specified chapter must belong to the specified novel | `DiscussionForm.clean()` |
| `interaction_discussionreply` | Application layer | Parent reply must exist and belong to the same discussion | `DiscussionReplyForm.clean()` |
| `interaction_discussion` | Index | `(is_active, -created_at)` | DB |

## Foreign Key Deletion Strategy

| Foreign Key | `on_delete` | Rationale |
|---|---|---|
| `Profile.user` | `CASCADE` | Account deleted → profile deleted together |
| `Novel.author` | `CASCADE` | Account deleted → their novels deleted together |
| `Novel.category` | `PROTECT` | A referenced category cannot be deleted, preventing novels from losing their category |
| `Chapter.novel` | `CASCADE` | Novel deleted → chapters deleted together |
| `Comment.chapter` | `CASCADE` | Chapter deleted → comments deleted together |
| `Comment.user` | `CASCADE` | Account deleted → their comments deleted together |
| `Comment.parent` | `CASCADE` | Parent comment deleted → replies deleted together |
| `Favorite.user` / `.novel` | `CASCADE` | Either side deleted → favorite record deleted |
| `Rating.user` / `.novel` | `CASCADE` | Either side deleted → rating record deleted |
| `Volume.novel` | `CASCADE` | Novel deleted → volumes deleted together |
| `Chapter.volume` | `SET_NULL` | Volume deleted → chapter retained, volume set to null |
| `ReadingProgress.user/.novel/.chapter` | `CASCADE` | Either side deleted → progress deleted |
| `Notification.recipient` | `CASCADE` | User deleted → notification deleted |
| `Follow.follower/.author` | `CASCADE` | Either side deleted → follow deleted |
| `Report.reporter` | `CASCADE` | Reporter deleted → report deleted |
| `Report.novel/.comment` | `CASCADE` | Target deleted → report deleted (nullable) |
| `OutlineItem.novel` | `CASCADE` | Novel deleted → outline deleted |
| `Discussion.user` | `CASCADE` | Account deleted → their discussions deleted |
| `Discussion.novel` | `SET_NULL` | Novel deleted → discussion retained, novel set to null |
| `Discussion.chapter` | `SET_NULL` | Chapter deleted → discussion retained, chapter set to null |
| `DiscussionReply.discussion` | `CASCADE` | Discussion deleted → replies deleted together |
| `DiscussionReply.user` | `CASCADE` | Account deleted → their replies deleted |
| `DiscussionReply.parent` | `CASCADE` | Parent reply deleted → child replies deleted together |
| `Report.discussion` | `CASCADE` | Discussion deleted → report deleted (nullable) |

## Index Recommendations

| Table | Index Fields | Purpose |
|---|---|---|
| `novels_novel` | `author_id` | Author's novel list (B7, E1) |
| `novels_novel` | `category_id` | Category filtering (B4) |
| `novels_novel` | `is_published`, `-updated_at` | Homepage “latest updates” (B1) |
| `novels_novel` | `title` | Search (B3); **only effective for prefix queries `startswith`**; `contains` / `icontains` scan the full table, which is acceptable for the prototype |
| `novels_chapter` | `(novel_id, order)` | Chapter table of contents (C3) |
| `interaction_comment` | `(chapter_id, created_at)` | Chapter comment pagination (D3, D5) |
| `interaction_favorite` | `novel_id` | Favorite count statistics |
| `interaction_rating` | `novel_id` | Average rating calculation |
| `interaction_readingprogress` | `(user_id, novel_id)` UNIQUE | Resume-reading query (C5) |
| `interaction_follow` | `(follower_id, author_id)` UNIQUE | Follow query |
| `interaction_discussion` | `(is_active, -created_at)` | Discussion board listing (v2) |
| `interaction_discussionreply` | `(discussion_id, created_at)` | Discussion reply listing (v2) |
| `novels_chapter` | `scheduled_at` | Scheduled-publish visibility evaluation |

> **B6 “Most Favorited / Most Commented” sorting**: computed via `annotate(Count())` aggregation; data volume is small during the prototype phase, so there is no need to create separate counter columns or additional indexes for this.

> **`DEFAULT_AUTO_FIELD`**: This design assumes that `settings.py` sets `DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'` (the Django 5.x default), so all primary keys are `bigint`. If switched to `AutoField`, they would be `int`.

---

## Mapping to Django Apps

| Table | Django App | Model |
|---|---|---|
| `auth_user` | `django.contrib.auth` | `User` |
| `accounts_profile` | `accounts` | `Profile` |
| `novels_category` | `novels` | `Category` |
| `novels_novel` | `novels` | `Novel` |
| `novels_chapter` | `novels` | `Chapter` |
| `novels_tag` | `novels` | `Tag` |
| `novels_volume` | `novels` | `Volume` |
| `novels_novel_tags` | `novels` | (M2M) |
| `interaction_favorite` | `interaction` | `Favorite` |
| `interaction_comment` | `interaction` | `Comment` |
| `interaction_comment_likes` | `interaction` | (M2M) |
| `interaction_rating` | `interaction` | `Rating` |
| `interaction_readingprogress` | `interaction` | `ReadingProgress` |
| `interaction_notification` | `interaction` | `Notification` |
| `interaction_follow` | `interaction` | `Follow` |
| `interaction_report` | `interaction` | `Report` |
| `interaction_outlineitem` | `interaction` | `OutlineItem` |
| `interaction_discussion` | `interaction` | `Discussion` |
| `interaction_discussion_likes` | `interaction` | (M2M) |
| `interaction_discussionreply` | `interaction` | `DiscussionReply` |
| `interaction_discussionreply_likes` | `interaction` | (M2M) |

---

## Limitations of Mermaid ER

1. **Cannot mark `PK` / `FK` / `U`** — Mermaid's `erDiagram` does not support primary/foreign key annotation syntax.
   - Writing `bigint id PK "primary key"` directly causes a Parse error.
   - All primary key / foreign key / unique constraint information is defined by the “Table Definitions” and “Constraint Summary” above.
2. **Cannot express `CHECK` constraints** — these must be explained through the document tables.
3. If the report requires standard ER notation (rectangular tables + diamond relationships), the structure can be redrawn with draw.io.

### Verified

The Mermaid syntax in this section has been actually rendered with `@mermaid-js/mermaid-cli` (v12.2.0) and produces PNG output correctly.

---

## How to Preview

1. Open <https://mermaid.live> and paste the `mermaid` block above.
2. Or install the VS Code extension **Markdown Preview Mermaid Support** to preview directly.
3. Export: mermaid.live → `Actions` → `Download PNG / SVG`.

> **Vector version**: The same directory also provides `er-diagram.svg` (vector, no distortion when enlarged/printed), while `er-diagram.png` is kept as a preview thumbnail. The SVG is generated by `mmdc -i … -o er-diagram.svg`.
