# UML Class Diagram

> Web Novel Platform — Domain Model
> Corresponds to the requirement list in [`../../agent.md`](../../agent.md); data-table design is in [`03-er-diagram.md`](03-er-diagram.md).

## Legend

| Symbol | Meaning |
|---|---|
| `<<external>>` | Django built-in class, not written by this project |
| `<<service>>` | Service Layer, encapsulates cross-model business flows |
| `<<strategy>>` | Strategy Pattern, swappable permission-decision strategies |
| `*--` | Composition (deleting the whole deletes the parts) |
| `--` | Association |
| `..>` | Dependency |
| `<\|--` | Inheritance / Realization |
| `"1" -- "*"` | One-to-many |
| `"1" -- "1"` | One-to-one |
| Standalone association class | `Favorite` / `Rating` carry the "many-to-many" relationship and extra attributes |

> **Naming conventions for foreign keys**
> This diagram uses **Django FK attribute names** in notation (e.g. `Novel.author`), while the actual database columns are `author_id`, `user_id`, `chapter_id` (see [`03-er-diagram.md`](03-er-diagram.md)).
> To avoid clashing with the `<field>_id` attribute that Django generates automatically, **model fields are always declared without an `_id` suffix**, for example:
> ```python
> author = models.ForeignKey(User, on_delete=models.CASCADE)   # ✅
> author_id = models.ForeignKey(User, on_delete=models.CASCADE) # ❌ conflicts with ORM attribute
> ```
> The `+int author_id` in the diagram is **the diagram's view of the database column**, used to match the ER diagram; when actually creating models, use `author`.

> **Composition (`*--`) semantics**
> `Novel *-- Chapter`, `Chapter *-- Comment` use the composition symbol because at the database level `on_delete=CASCADE` (cascading delete) is used.
> But F2 "take content offline" **is not deletion**: **works** use `is_published=False`; **chapters/comments** use `is_active=False` (soft delete), see the notes for each class.

---

## Class Diagram

```mermaid
classDiagram
    direction TB

    %% ================= External classes =================
    class User {
        <<external>>
        +int id
        +str username
        +str email
        +str password
        +bool is_staff
        +bool is_superuser
        +bool is_active
        +datetime date_joined
        +is_admin() bool
    }

    %% ================= Domain models =================
    class Profile {
        +int id
        +int user_id
        +str nickname
        +ImageField avatar
        +str bio
        +bool email_verified
        +datetime created_at
        +datetime updated_at
        +__str__() str
    }

    class Category {
        +int id
        +str name "english label, unique"
        +str label "property: gettext(name)"
        +__str__() str "returns label"
    }

    class Tag {
        +int id
        +str name "unique"
        +__str__() str
    }

    class Volume {
        +int id
        +int novel_id
        +str title
        +int order
        +__str__() str
    }

    class Novel {
        +int id
        +int author_id
        +int category_id
        +str title
        +ImageField cover
        +str summary
        +str status
        +bool is_published
        +int view_count
        +int word_count
        +tags
        +datetime created_at
        +datetime updated_at
        +get_chapter_count() int
        +get_next_order() int
    }

    class Chapter {
        +int id
        +int novel_id
        +int volume_id
        +str title
        +str content
        +int order
        +bool is_active
        +bool is_draft
        +datetime scheduled_at
        +int view_count
        +int word_count
        +datetime created_at
        +datetime published_at
        +count_words(text) int
        +save() void
        +get_absolute_url() str
        +get_next_chapter() Chapter
        +get_prev_chapter() Chapter
    }

    class Favorite {
        +int id
        +int user_id
        +int novel_id
        +datetime created_at
        +__str__() str
    }

    class Comment {
        +int id
        +int user_id
        +int chapter_id
        +int parent_id "multi-level"
        +str content
        +bool is_active
        +bool is_spoiler
        +likes
        +datetime created_at
        +get_replies() QuerySet
    }

    class Rating {
        +int id
        +int user_id
        +int novel_id
        +int score
        +datetime created_at
        +datetime updated_at
        +clean() void
    }

    class ReadingProgress {
        +int id
        +int user_id
        +int novel_id
        +int chapter_id
        +datetime updated_at
    }

    class Notification {
        +int id
        +int recipient_id
        +str kind
        +str message
        +str url
        +bool is_read
        +datetime created_at
    }

    class Follow {
        +int id
        +int follower_id
        +int author_id
        +datetime created_at
    }

    class Report {
        +int id
        +int reporter_id
        +int novel_id
        +int comment_id
        +int discussion_id
        +str reason
        +str status
        +datetime created_at
    }

    class Discussion {
        +int id
        +int user_id
        +int novel_id
        +int chapter_id
        +str title
        +str body
        +bool is_active
        +datetime created_at
        +datetime updated_at
        +get_reply_count() int
        +get_absolute_url() str
    }

    class DiscussionReply {
        +int id
        +int discussion_id
        +int user_id
        +int parent_id
        +str content
        +bool is_active
        +datetime created_at
        +get_replies() QuerySet
    }

    class OutlineItem {
        +int id
        +int novel_id
        +str title
        +str body
        +int order
    }

    %% ================= Service Layer =================
    class NovelService {
        <<service>>
        +publish(novel) void
        +unpublish(novel) void
        +create_chapter(novel, title, content) Chapter
        +reorder_chapter(chapter, new_order) void
        +delete_chapter(chapter) void
        +delete_novel(novel) void
    }

    class TranslationService {
        <<service>>
        +translate_text(text, target) str
        +target_language_code() str
    }

    class TranslationError {
        <<exception>>
    }

    TranslationService ..> TranslationError : raises
    TranslationService ..> Comment : translates
    TranslationService ..> Discussion : translates

    %% ================= Permission Strategy =================
    class PermissionStrategy {
        <<strategy>>
        +can_edit(obj, user) bool
    }

    class AuthorOrAdminStrategy {
        +can_edit(obj, user) bool
    }

    class CommentOwnerStrategy {
        +can_edit(obj, user) bool
    }

    %% ---- Domain relationships ----
    User "1" -- "0..1" Profile : has
    User "1" -- "0..*" Novel : authors
    Category "1" -- "0..*" Novel : categorizes
    Novel "1" -- "0..*" Tag : tagged
    Novel "1" *-- "0..*" Volume : has
    Volume "0..1" -- "0..*" Chapter : groups
    Novel "1" *-- "0..*" Chapter : contains
    Chapter "1" *-- "0..*" Comment : has
    Comment "0..1" -- "0..*" Comment : replies
    User "1" -- "0..*" Comment : writes

    User "1" -- "0..*" Favorite : saves
    Novel "1" -- "0..*" Favorite : favorited_by

    User "1" -- "0..*" Rating : rates
    Novel "1" -- "0..*" Rating : rated_by

    User "1" -- "0..*" ReadingProgress : reads
    Novel "1" -- "0..*" ReadingProgress : tracked_by
    User "1" -- "0..*" Notification : receives
    User "1" -- "0..*" Follow : follows
    User "1" -- "0..*" Report : submits
    Novel "1" -- "0..*" OutlineItem : planned_by

    User "1" -- "0..*" Discussion : starts
    Novel "0..1" -- "0..*" Discussion : about
    Chapter "0..1" -- "0..*" Discussion : about
    Discussion "1" *-- "0..*" DiscussionReply : has
    DiscussionReply "0..1" -- "0..*" DiscussionReply : replies
    User "1" -- "0..*" DiscussionReply : writes
    Discussion "0..1" -- "0..*" Report : reported

    %% ---- Service / Strategy relationships ----
    NovelService ..> Novel : operates on
    NovelService ..> Chapter : operates on

    PermissionStrategy <|-- AuthorOrAdminStrategy
    PermissionStrategy <|-- CommentOwnerStrategy
    AuthorOrAdminStrategy ..> Novel : guards
    AuthorOrAdminStrategy ..> Chapter : guards
    CommentOwnerStrategy ..> Comment : guards
```

---

## Class Descriptions

### `User` (`<<external>>`, Django `django.contrib.auth.models.User`)

- The account foundation of this project, using Django's built-in implementation directly (password hashing, login authentication, permissions).
- No extra role field: **everyone can create**, and `is_staff` / `is_superuser` distinguish admins.
- `id` is Django's auto-generated `BigAutoField` primary key (`DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'`).
- `is_admin()`: determines whether the user is an administrator; **the single source of truth for admin decisions**; the Strategy internals always call this method and do not read `is_staff` directly (corresponding requirements A6, F1).

### `Profile` (`accounts`)

- One-to-one (OneToOne) with `User`, storing platform-specific data: nickname, avatar, bio.
- Primary key `id`; foreign key `user` (DB column `user_id`).
- Corresponding requirements: A3 (personal homepage), A4 (edit personal data).

### `Category` (`novels`)

- Work classification; the works page can filter by category (G1).
- Primary key `id`; `name` has `unique=True` and stores only the English label (e.g. `Fantasy`).
- Display text is provided by the `label` property: `label = gettext(name)`, returned according to the current UI interface language
  "Fantasy" or the localized label in the current UI language. `__str__()` returns `label`, so form dropdowns and
  `__str__` displays are all translated automatically; templates use `{{ category.label }}`.
- Translations live in `locale/zh_Hant/LC_MESSAGES/django.po`, and neither the code nor the database contains Chinese.
- Corresponding requirements: B4 (category filter), F1 (Admin management), G1 (multilingual).

### `Novel` (`novels`)

- The work itself; `author` is an FK → `User`, `category` is an FK → `Category`.
- `status`: `ongoing` (serialized) / `completed` (completed), constrained by `choices`, **defaults to `ongoing`, empty strings not allowed**.
- `is_published`: **work publication flag** (corresponding to E7, F2). Defaults to `False` (unpublished) at creation, and becomes `True` after the author clicks "Publish". **The publish action is not placed on the model**, but handled by `NovelService.publish()`.
- ⚠️ **Publishing does not require any chapters**: "whether there are chapters" cannot be used as a publish condition. After a zero-chapter work is published, the details page displays "No chapters yet". Chapters separately have `is_draft` / `scheduled_at` controlling individual chapter visibility, but that is a separate matter from the work's `is_published`.
- `get_chapter_count()`: chapter count, used on the works page and listing.
- `get_next_order()`: computes the next chapter number.
- **Maintenance of `updated_at`**: `auto_now=True` only updates when **saving `Novel` itself**. When adding/deleting chapters, `NovelService.create_chapter()` / `delete_chapter()` also execute `novel.save(update_fields=['updated_at'])`, otherwise "latest update" (B1) and the index `(is_published, -updated_at)` would not reflect chapter changes.
- Favorite count / comment count / average rating **are not computed on the model**, but done by the view layer via `annotate(Count('favorite'))`, `annotate(Count('comment'))`, `annotate(Avg('rating__score'))` (B1 popular favorites, B6 sorting, E8 work statistics). Rationale: aggregation is a query-layer concern, and putting it on the model would cause N+1 queries.
- "Take work offline" (admin) sets `is_published` to `False`; `Novel` has no `is_active` field.
- Corresponding requirements: B5, B6, B7, E1–E4, E7, E8, D7, F2.

### `Chapter` (`novels`)

- Part of `Novel`'s composition (`Novel` deletion → chapters deleted along with it).
- Primary key `id`; foreign key `novel` (DB column `novel_id`), nullable foreign key `volume` (`SET_NULL`, corresponding to C4 volume hierarchy).
- `order`: chapter sequence (corresponding to E6); `(novel, order)` has a `UniqueConstraint`.
- `is_active`: soft-delete/offline flag (corresponding to F2). **Taking offline only sets `is_active` to `False`, without reordering** (keeps the original `order` to avoid violating the unique constraint).
- `is_draft` / `scheduled_at`: individual chapter visibility (v2). When `is_draft=True` or `scheduled_at` has not yet arrived, readers cannot see this chapter; uniformly filtered by `ChapterQuerySet.visible()`.
- `view_count` / `word_count`: view count and word count (v2); `save()` automatically recomputes `word_count` with `count_words()`.
- `published_at`: **the chapter creation time**, written by `NovelService.create_chapter()` with `now()`. This field is not a "publish flag"; visibility is decided by `is_draft` / `scheduled_at`, and work exposure is decided by `Novel.is_published`.
- `count_words(text)`: word count (CJK per character, Latin per word).
- `get_next_chapter()` / `get_prev_chapter()`: reading-page navigation (corresponding to C2), returning only chapters with `is_active=True`.
- `get_absolute_url()`: points to the reading page.
- Corresponding requirements: C1–C3, C4, C6, E5, E6, D3, F2.

### `Favorite` (`interaction`)

- Association class: `User × Novel`, with `created_at`.
- Primary key `id`; foreign keys `user`, `novel`.
- `UniqueConstraint(user, novel)` prevents duplicate favorites (corresponding to D1).
- Corresponding requirements: D1, D2.

### `Comment` (`interaction`)

- Attached under `Chapter` (design decision 2); `parent` self-association supports **multi-level replies** (D6; v2 relaxes to unlimited depth).
- Primary key `id`; foreign keys `user`, `chapter`, and nullable `parent`.
- `is_active`: soft-delete/offline flag (corresponding to F2, D4). **Both offline and delete only set `is_active` to `False`**, without triggering database CASCADE and without reordering other comments; when deleting a root comment, its child replies are hidden together (handled by the view).
- `is_spoiler`: spoiler flag (v2); `likes`: like M2M (v2).
- `get_replies()`: gets the valid replies to this comment (`Comment.objects.active().filter(parent=self)`).
- Multi-level reply rules are validated by **`CommentForm.clean()`**: only check that the parent comment exists in the same chapter (no depth limit) (corresponding to G3).
- Delete permission is decided by `CommentOwnerStrategy` (see Design Patterns); the model does not carry `can_delete`.
- Corresponding requirements: D3–D6.

### `Rating` (`interaction`)

- Association class: `User × Novel`, each person has only one entry per work, which can be modified.
- Primary key `id`; foreign keys `user`, `novel`.
- `score` is constrained to 1–5 and validated in `clean()` (corresponding to G3).
- `UniqueConstraint(user, novel)` guarantees uniqueness; `updated_at` records the last modification time (D7 "modifiable").
- Corresponding requirements: D7.

### Why do only some models have `updated_at`

| Model | `created_at` | `updated_at` | Rationale |
|---|---|---|---|
| `Profile` | ✅ | ✅ | Nickname/avatar/bio are editable (A4) |
| `Novel` | ✅ | ✅ | Work info is editable (E3); B1 "latest update" sorting depends on this field |
| `Rating` | ✅ | ✅ | Score is modifiable (D7), needs "last modification time" |
| `Category` | ❌ | ❌ | Created by admin, changes are extremely rare, no need for a timestamp |
| `Chapter` | ✅ | ❌ | Edit time is not tracked after a chapter is created; what changes on new chapters is `Novel.updated_at` |
| `Favorite` | ✅ | ❌ | Favoriting is a one-time action, there is no "edit favorite" scenario |
| `Comment` | ✅ | ❌ | **This project does not support editing comments** (only posting and deleting, D3/D4), so only a creation time is needed |

> Principle: **only entities whose "users can repeatedly modify them" need `updated_at`**. `Comment` has no editing feature, which is a deliberate scope limitation (see Scope in `agent.md`).

### `NovelService` (`<<service>>`, `novels/services.py`)

**Service Layer Pattern** — encapsulates "cross-model" business flows, leaving views to handle only HTTP.

| Method | Responsibility |
|---|---|
| `publish(novel)` | Set `is_published=True` → save (**does not check chapter count**, rationale see SD-2) |
| `unpublish(novel)` | Set `is_published=False` → save (E7 republish toggle / F2 offline, data retained) |
| `create_chapter(novel, title, content)` | Compute `order` with `get_next_order()`, write `published_at`, create the chapter, and update `novel.updated_at` (for B1 "latest update" sorting) |
| `reorder_chapter(chapter, new_order)` | Move the chapter and reorder the `order` of other chapters (within the same work) |
| `delete_chapter(chapter)` | Set `is_active` to `False` (soft delete), **do not reorder `order`**, avoiding violating the `(novel, order)` unique constraint; also update `novel.updated_at` |
| `delete_novel(novel)` | **Hard-delete** the work itself (FK CASCADE cascades to chapters, comments, favorites, ratings), corresponding to E4 |

**Deletion strategy (unified)**

| Operation | Method | Reason |
|---|---|---|
| `delete_novel()` | **Hard delete** | The work is the aggregate root; users expect the entire work to disappear |
| `delete_chapter()` | **Soft delete** (`is_active=False`) | Keeps the chapter so comments do not lose their anchor; avoids `(novel, order)` unique constraint conflicts |
| Delete comment (D4) | **Soft delete** (`is_active=False`) | Same as above, and D4 requires that only "the commenter or admin" may delete, handled by the view rather than the service |

> `on_delete=CASCADE` only takes effect when `obj.delete()` is actually called; a soft delete does not trigger it.

**Why not put these on the model**: these operations need to change multiple records at once, and putting them in model instance methods easily produces code with "hidden side effects"; extracting them into a service makes them independently unit-testable.

**Note**: E2 (create work) and E3 (edit work) use the normal `ModelForm` and do not use the service — both involve only a single model and `ModelForm` is sufficient; only operations involving multiple models or sequence adjustment go through the service. E2's `author` is set to `request.user` by the view after `form.save(commit=False)`, and is not taken from the form (see SD-2).

### `PermissionStrategy` (`<<strategy>>`, `accounts/permissions.py`)

**Strategy Pattern** — abstracts the "who can edit/delete" rules into swappable objects.

```python
# Conceptual sketch
class PermissionStrategy:
    def can_edit(self, obj, user) -> bool: ...

class AuthorOrAdminStrategy(PermissionStrategy):
    # Novel: the author themselves or admin
    # Chapter: pass chapter.novel (Chapter has no author field)
    def can_edit(self, novel, user):
        if user.is_admin():
            return True
        return novel.author_id == user.pk

class CommentOwnerStrategy(PermissionStrategy):
    # Comment: the commenter themselves or admin
    def can_edit(self, comment, user):
        return user.is_admin() or comment.user_id == user.pk
```

> **Why the parameter is called `novel` rather than `obj`**: `AuthorOrAdminStrategy` only guards `Novel` and `Chapter`, and `Chapter` has no `author` field, so `chapter.novel` must be obtained first before deciding. Therefore the calling side always passes in a **`Novel` instance** (when handling a chapter, pass `chapter.novel`), and the strategy itself does not need to `isinstance`-check the type.

**Benefits**: `Novel` and `Chapter` share `AuthorOrAdminStrategy`, while `Comment` uses `CommentOwnerStrategy`; rules are centralized and testable, and new strategies such as "co-authors" can be added later without touching existing code. Admin decisions uniformly go through `User.is_admin()`.

---

## Design Patterns Used

| Pattern | Class / Location | Description |
|---|---|---|
| **Active Record** | All Models (Django ORM) | Model instances themselves are responsible for data access such as `save()` / `delete()` |
| **Service Layer** | `NovelService` | Encapsulates cross-model flows such as publishing works and chapter ordering |
| **Strategy** | `PermissionStrategy` and its subclasses | Permission-decision rules are swappable and centrally managed |
| Template Method (framework) | `Rating.clean()`, `Model.save()` | Hook mechanism provided by Django |
| Decorator (framework) | `@login_required`, `@require_POST` | Django view decorators |
| Front Controller (framework) | `config/urls.py` | Unified request entry point |

---

## Relationship Summary

| Relationship | Type | Multiplicity | Implementation |
|---|---|---|---|
| User — Profile | OneToOne | 1 : 0..1 | `Profile.user = OneToOneField(User, on_delete=CASCADE)`; automatically created on registration via a `post_save` signal, so it always exists in the normal flow, but the data layer allows it not to exist |
| User — Novel | Association (FK) | 1 : 0..N | `Novel.author = ForeignKey(User, on_delete=CASCADE)` |
| Category — Novel | Association (FK) | 1 : 0..N | `Novel.category = ForeignKey(Category, on_delete=PROTECT)` |
| Novel — Chapter | Composition | 1 : 0..N | `Chapter.novel = ForeignKey(Novel, on_delete=CASCADE)`; **publishing a work does not require chapters** (zero-chapter works can be published; the details page shows "No chapters yet") |
| Chapter — Comment | Composition | 1 : 0..N | `Comment.chapter = ForeignKey(Chapter, on_delete=CASCADE)`; taking offline uses `is_active=False`, not deletion |
| Comment — Comment | Self-association | 0..1 : 0..N | `parent = ForeignKey('self', null=True, on_delete=CASCADE)` |
| User — Comment | Association (FK) | 1 : 0..N | `Comment.user = ForeignKey(User, on_delete=CASCADE)` |
| User × Novel (favorite) | ManyToMany via `Favorite` | M : N (each pair 0..1) | Two FKs + `UniqueConstraint` |
| User × Novel (rating) | ManyToMany via `Rating` | M : N (each pair 0..1) | Two FKs + `UniqueConstraint` |
| NovelService → Novel / Chapter | Dependency | — | Accepts model instances as parameters |
| PermissionStrategy ← AuthorOrAdmin / CommentOwner | Inheritance | — | Subclasses override `can_edit()` |

> **Multiplicity justification**: the relationship between `Novel` and `Chapter` is written `0..*` because **a work can be created and published without any chapters**. Although `Favorite` / `Rating` are drawn as `User 1 — 0..* Favorite`, `Novel 1 — 0..* Favorite`, they are constrained by `UniqueConstraint(user, novel)`, so **there is at most one entry per (user, novel) pair**.

> **UML fidelity**: the relationship symbols and multiplicities in this diagram have been manually verified one by one and validated by actual rendering with mermaid-cli. Mermaid's `classDiagram` provides a simplified version of UML support (no comment boxes, partial annotation syntax); if a standard UML presentation is needed, this diagram's structure can be used to redraw in draw.io.

---

## Requirement Traceability (Traceability)

| Class / Element | Corresponding requirement IDs |
|---|---|
| `User` | A1, A2, A6, F1 |
| `Profile` | A3, A4, A5 |
| `Category` | B4, F1, G1 |
| `Novel` | B1–B7, E1–E4, E7, E8, D7 |
| `Chapter` | C1–C4, C6, E5, E6, D3, F2 |
| `Volume` | C4 |
| `Tag` | B6 (tag filter) |
| `Favorite` | D1, D2 |
| `Comment` | D3–D6, F2, G3 |
| `Rating` | D7, G3 |
| `ReadingProgress` | C5 |
| `Notification` | Notifications (v2) |
| `Follow` | Follow author (v2) |
| `Report` | F2 (moderation queue, v2) |
| `OutlineItem` | Writing outline (v2) |
| `NovelService` | E4, E5, E6, E7, F2 |
| `PermissionStrategy` | A6, D4, E3, E4 |

---

## Correspondence with Code

| Class | Django App / File |
|---|---|
| `User` | Django built-in (`django.contrib.auth`) |
| `Profile` | `accounts/models.py` |
| `Category`, `Tag`, `Novel`, `Volume`, `Chapter` | `novels/models.py` |
| `NovelService` | `novels/services.py` |
| `Favorite`, `ReadingProgress`, `Comment`, `Rating`, `Notification`, `Follow`, `Report`, `OutlineItem` | `interaction/models.py` |
| `PermissionStrategy` et al. | `accounts/permissions.py` |

---

## Validated

This Mermaid syntax has been actually rendered with `@mermaid-js/mermaid-cli` (v12.2.0) and passes, and PNG can be exported normally.

## How to Preview

1. Open <https://mermaid.live> and paste the `mermaid` block above.
2. Or install the VS Code extension **Markdown Preview Mermaid Support** to preview this file directly.
3. Export: mermaid.live → `Actions` → `Download PNG / SVG`.

> **Vector version**: the same directory also provides `class-diagram.svg` (vector; no loss when zooming/printing), and `class-diagram.png` is retained as a preview thumbnail. The SVG is generated by `mmdc -i . -o class-diagram.svg`.
