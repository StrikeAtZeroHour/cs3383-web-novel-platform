# UML Sequence Diagrams

> Web Novel Platform — dynamic behavior models for the five core use cases
> Requirements baseline: [`../../agent.md`](../../agent.md); classes: [`02-class-diagram.md`](02-class-diagram.md); database tables: [`03-er-diagram.md`](03-er-diagram.md).

## Why This Document Is Needed

A Use Case diagram only answers "what can the system do", and a Class / ER diagram only answers "what does the data look like". **What is missing between the two is "what steps does a single operation actually go through"**. Sequence Diagrams fill this gap, and they are also direct evidence that the design patterns (Service Layer, Strategy) exist.

## Narrative Order of the Five Diagrams

These five diagrams are not chosen at random; they are arranged **along a complete creation-to-interaction lifecycle**:

```text
SD-2 Create a new novel  →  SD-3 Create a chapter under one's own novel  →  SD-1 Reader favorites
                        ↓                        ↓
                  SD-5 Delete a novel            SD-4 Comment / reply
```

| Diagram | Triggered by | Target | Data change |
|---|---|---|---|
| **SD-2** | Logged-in user | Novel (**create**) | `INSERT novels_novel` |
| **SD-3** | Novel author | Chapter (create / delete) | `INSERT` / `UPDATE is_active` |
| **SD-1** | Logged-in user | Favorite | `INSERT interaction_favorite` |
| **SD-4** | Logged-in user | Comment / reply | `INSERT interaction_comment` |
| **SD-5** | Novel author / admin | Novel (**delete**) | `DELETE` + CASCADE |

> Note the **ordering relationship between SD-2 and SD-3**: a `Novel` must exist before a `Chapter` can be created under it (FK `chapter.novel_id → novel.id`). Therefore SD-3 always operates on "the novel the user has just created", and verifies ownership via `AuthorOrAdminStrategy`.

## Legend and Common Assumptions

### Participant Naming Mapping

| Name in Diagram | Entity | File Location |
|---|---|---|
| **Actor** (`Guest` / `User` / `Admin`) | The user in the browser | — |
| `View` | Django View (function-based or class-based view) | `novels/views.py`, `interaction/views.py` |
| `Form` / `NovelForm` / `CommentForm` | Django `ModelForm`, responsible for validation | `novels/forms.py`, `interaction/forms.py` |
| `Service` | `NovelService` (Service Layer) | `novels/services.py` |
| `Strategy` | `AuthorOrAdminStrategy` / `CommentOwnerStrategy` | `accounts/permissions.py` |
| `Model` | Django ORM model (Active Record) | `*/models.py` |
| `DB` | SQLite (`db.sqlite3`) | — |

### Request Entry Point Is Not Drawn in the Diagrams

Every Django request goes through `URLRouter → View`. Drawing these two steps in every diagram would only make the diagrams harder to read. **This document assumes the following**:

```text
Browser --HTTP--> config/urls.py --dispatch--> View
```

`config/urls.py` is the Front Controller (see the Design Patterns table in the Class diagram); the diagrams always show the **Actor connected directly to the `View`**.

### Meaning of `Check login`

For use cases that require login, the `View` contains a self-message `Check login`, meaning:

- Implemented as `LoginRequiredMixin` (class view) or `@login_required` (function view)
- The `alt` branch "not logged in → 302 redirect to `/accounts/login/`" appears only once in each diagram to avoid repetition

---

## SD-1: Favorite / Unfavorite a Novel (Favorite a Novel)

**Corresponding use case**: `Favorite Novel`　**Requirements**: D1, D2, A6

> Favoriting and unfavoriting **share the same endpoint**; the view checks whether a `Favorite` already exists to decide whether to create or delete it (toggle).

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant V as View
    participant M as Model
    participant DB as SQLite

    User->>V: POST /novels/5/favorite/
    activate V
    V->>V: Check login

    alt Not logged in
        V-->>User: 302 redirect to login page
    else Logged in
        V->>M: Favorite.objects.filter(user=user, novel=novel).first()
        activate M
        M->>DB: SELECT ... WHERE user_id=? AND novel_id=?
        DB-->>M: existing favorite or None
        M-->>V: existing
        deactivate M

        alt Already favorited (toggle off)
            V->>M: existing.delete()
            activate M
            M->>DB: DELETE FROM interaction_favorite WHERE id=?
            DB-->>M: deleted
            M-->>V: ok
            deactivate M
            V-->>User: 302 redirect to novel detail
            note over V: flash message "Removed from favorites"
        else Not favorited yet (toggle on)
            V->>M: Favorite.objects.create(user=user, novel=novel)
            activate M
            M->>DB: INSERT INTO interaction_favorite
            DB-->>M: inserted row
            M-->>V: favorite
            deactivate M

            V-->>User: 302 redirect to novel detail
            note over V: flash message "Added to favorites"
        end
    end
    deactivate V
```

### Explanation

| Step | Design Rationale |
|---|---|
| **One endpoint, two behaviors** | Favoriting and unfavoriting are **mutually exclusive** operations and do not need two URLs; the branch is determined by "whether already favorited", and the front end only needs one button |
| Call `filter().first()` first, then decide | If already favorited, take `delete()`; if not favorited, take `create()`; both paths perform exactly one write |
| Return `302` instead of `200` | Post/Redirect/Get pattern, preventing duplicate submissions when the user refreshes |
| **No real-time update of the favorite count** | After create or delete, redirect directly to the detail page with a 302; the count is computed when the page reloads, needing no extra query |
| `UniqueConstraint(user, novel)` | The last line of defense at the database level: even if concurrent requests pass the check simultaneously, the unique constraint still blocks duplicate rows |

### Mapping

| Element in Diagram | Class Diagram | ER Diagram |
|---|---|---|
| `Model` (favorite) | `Favorite` | `interaction_favorite` |
| `UniqueConstraint` | `Favorite.UniqueConstraint(user, novel)` | `UNIQUE(user_id, novel_id)` |

---

## SD-2: Create a Novel (Create a Novel)

**Corresponding use case**: `Create Novel`　**Requirements**: E2

> This is the **starting point** of platform content: after the user provides a title, the system creates a new novel row in `novels_novel` and binds `author` to the currently logged-in user.
> A new novel's `is_published` is always `False` (not exposed); "publishing" is a separate subsequent action, see the "Publish" section below.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant V as View
    participant F as NovelForm
    participant M as Model
    participant DB as SQLite

    User->>V: GET /novels/create/
    activate V
    V->>V: Check login
    V-->>User: 200 render empty form
    deactivate V

    User->>V: POST /novels/create/ (title="My First Novel", category=3, status="ongoing")
    activate V
    V->>V: Check login

    alt Not logged in
        V-->>User: 302 redirect to login page
    else Logged in
        V->>F: NovelForm(data, files)
        activate F
        F->>F: is_valid()

        alt Validation failed (empty title / invalid category)
            F-->>V: form.errors
            V-->>User: 200 render form with error messages
        else Validation passed
            F->>M: form.save(commit=False)
            M-->>F: novel (unsaved, id=None)
            F->>M: novel.author = request.user
            F->>M: novel.is_published = False
            F->>M: novel.save()
            activate M
            M->>DB: INSERT INTO novels_novel (title, author_id, category_id, status, is_published, ...)
            DB-->>M: novel.id = 12
            M-->>F: saved
            deactivate M
            F-->>V: novel (id=12)
            V-->>User: 302 redirect to /novels/12/
            note over V: flash message "Novel created"
        end
        deactivate F
    end
    deactivate V
```

### Explanation

| Step | Design Rationale |
|---|---|
| **`GET` first renders an empty form** | Standard Create flow: see the form first, then `POST` after filling it in. The diagram splits it into two requests to avoid confusion |
| `form.save(commit=False)` | `author` and `is_published` must be filled in before saving; calling `save()` directly would fail because `author` is empty |
| `novel.author = request.user` | **The author identity is decided by the server, not by form input**. If the front end were allowed to send `author`, a user could forge the author |
| `novel.is_published = False` | New novels are always unpublished (E7); exposure requires pressing "Publish" separately |
| Validation failure returns `200`, not `302` | The fields already filled in by the user and the error messages must be preserved |
| Success returns `302` to the detail page | Post/Redirect/Get, avoiding duplicate creation on refresh |
| **Does not go through `NovelService`** | Creating a novel involves only a single model, so `ModelForm` is sufficient; the service is reserved for operations that "cross models / need ordering" (see the notes in the Class diagram) |

### What State Is the Novel In After Creation

```text
Create (SD-2)  →  is_published=False   →  becomes True only after someone presses "Publish"
              ↗
Users cannot see it   →   the author can see it (My Novels)
```

| Action | Who Can Do It | `is_published` |
|---|---|---|
| Create a new novel | Logged-in user | `False` |
| Publish | The author / admin | `True` |
| Unpublish | admin | `False` |
| Delete | The author / admin | Record is gone (hard delete) |

### Accompanying Action: Publish (Publish, E7)

"Publish" switches a novel from "not exposed" to "exposed"; it only takes two steps, so no separate diagram is drawn:

```text
POST /novels/12/publish/
  → Check login
  → AuthorOrAdminStrategy.can_edit(novel, request.user)   ← author or admin only
  → NovelService.publish(novel)
        novel.is_published = True
        novel.save()          →  UPDATE novels_novel SET is_published=1
  → 302 redirect to My Novels
```

| Design Point | Explanation |
|---|---|
| Goes through `NovelService.publish()` | Consistent with the Class diagram and SD-3 / SD-5: **business actions live in the service, the view only handles HTTP** |
| Requires a permission check | Only the author or an admin can publish; otherwise anyone could publish someone else's novel |
| **Does not check the chapter count** | "Whether there are chapters" cannot be a publishing condition. After a zero-chapter novel is published, the detail page shows "no chapters yet" (see design decision #7 in `agent.md`). Chapters separately use `is_draft` / `scheduled_at` to control per-chapter visibility, which is unrelated to publishing the novel |

### Mapping

| Element in Diagram | Class Diagram | Requirements |
|---|---|---|
| `NovelForm` (form, not in the Class diagram) | — | E2, G3 |
| `Novel.author` | `Novel` | E2 |
| `Novel.is_published` | `Novel` | E2, E7, F2 |
| `Novel.category` | `Novel`, `Category` | E2, B4 |

---

## SD-3: Create and Delete Chapters Under One's Own Novel (Manage Chapters)

**Corresponding use case**: `Manage Chapters`　**Requirements**: E5, E6

**Assumption**: Novel 12 was created by the current user (see SD-2), so `novel.author_id == user.id`.

This diagram answers two questions:

1. **Who can create chapters?** Only the novel's author or an admin (`AuthorOrAdminStrategy`)
2. **How are chapter numbers maintained?** Creation must compute `order`; deletion **must not** touch `order`

```mermaid
sequenceDiagram
autonumber
actor User
participant V as View
participant P as AuthorOrAdminStrategy
participant S as NovelService
participant M as Model
participant DB as SQLite

Note over User,DB: Part A - Create chapter under my own novel

User->>V: POST /novels/12/chapters/add/ (title, content)
activate V
V->>V: Check login

alt Not logged in
    V-->>User: 302 redirect to login page
else Logged in
    V->>M: Novel.objects.get(pk=12)
    activate M
    M->>DB: SELECT * FROM novels_novel WHERE id=12
    DB-->>M: row (author_id=7)
    M-->>V: novel
    deactivate M

    V->>P: can_edit(novel, user)
    activate P
    P->>M: user.is_admin()
    M-->>P: False
    P->>P: author_id(7) == user.id(7)
    P-->>V: True
    deactivate P

    alt Not author and not admin
        V-->>User: 403 Forbidden
    else Owner or admin
        V->>S: create_chapter(novel, title, content)
        activate S
        S->>M: novel.get_next_order()
        activate M
        M->>DB: SELECT MAX("order") FROM novels_chapter WHERE novel_id=12
        DB-->>M: 2
        M-->>S: 3
        deactivate M
        S->>M: Chapter.objects.create(novel, order=3, title, content, published_at=now())
        activate M
        M->>DB: INSERT INTO novels_chapter (novel_id=12, "order"=3, ...)
        DB-->>M: row
        M-->>S: chapter
        deactivate M
        S-->>V: chapter
        deactivate S
        V-->>User: 302 redirect to /novels/12/chapters/3/
    end
end
deactivate V

Note over User,DB: Part B - Delete chapter (soft delete)

User->>V: POST /novels/12/chapters/3/delete/
activate V
V->>V: Check login
V->>M: Chapter.objects.get(pk=3) and Novel.objects.get(pk=12)
activate M
M->>DB: SELECT ... FROM novels_chapter JOIN novels_novel
DB-->>M: row
M-->>V: chapter, novel
deactivate M

V->>P: can_edit(novel, user)
activate P
P-->>V: True (owner)
deactivate P

alt Not author and not admin
    V-->>User: 403 Forbidden
else Owner or admin
    V->>S: delete_chapter(chapter)
    activate S
    S->>M: chapter.is_active = False
    S->>M: chapter.save()
    activate M
    M->>DB: UPDATE novels_chapter SET is_active=0 WHERE id=3
    DB-->>M: ok
    M-->>S: saved
    deactivate M
    S-->>V: done
    deactivate S
    Note over S: "order" is NOT recomputed<br/>to keep UNIQUE(novel_id, order) valid
    V-->>User: 302 redirect to /novels/12/
end
deactivate V
```

### Explanation

| Step | Design Rationale |
|---|---|
| **Look up `novel` first, then check permission** | The permission rule is "is this user the author of **this novel**", so the `novel` object must exist first to know what to compare against |
| `can_edit(novel, user)` rather than `can_edit(chapter, user)` | A chapter has no `author` field; the author is obtained via `chapter.novel.author`. Passing `novel` means the strategy does not need to know the object type |
| Call the service only after the permission check passes | The service only handles data, not permissions (see the note below); the view is the single gatekeeper |
| `get_next_order()` computes `order` | Provided by the model, avoiding the view writing its own `Max('order')` aggregation |
| Write `published_at` | Written by the service as `now()` when the chapter is created; v2 additionally uses `is_draft` / `scheduled_at` to control per-chapter visibility, while novel exposure is still decided by `is_published` (SD-2) |
| **Deletion only changes `is_active`** | If a real `DELETE` were performed, comments (`Comment.chapter` CASCADE) would disappear as well, and the user could not recover them |
| **`order` is not recomputed after deletion** | Suppose 1,2,3 and 2 is deleted; changing 3 to 2 would conflict with "the 4th chapter added in the future" or with existing data; leaving a gap at `order=3` is the safest option |
| Unique constraint `(novel, order)` | On creation, `get_next_order()` guarantees no collision; not recomputing on deletion guarantees no conflicts are introduced |

### Why the Service Does Not Check Permissions

Permission checks are made uniformly at the **view layer** by calling `PermissionStrategy`, for these reasons:

- Every method of `NovelService` can be called directly in unit tests without first faking a `User` or `Request`
- The permission rules live in exactly one place (`accounts/permissions.py`), so changing the rules never misses the service
- The service can be reused by management commands and seed scripts, unrestricted by the HTTP session

### Relationship to SD-5

| | SD-3 | SD-5 |
|---|---|---|
| Target | Chapter (child object) | Novel (aggregate root) |
| Permission check | `AuthorOrAdminStrategy.can_edit(novel, user)` | `AuthorOrAdminStrategy.can_edit(novel, user)` |
| Deletion style | **Soft delete** (`is_active=False`) | **Hard delete** (`delete()` + CASCADE) |
| Rejection result | `403 Forbidden` | `403 Forbidden` |

> The two diagrams use **the same strategy class**, demonstrating the reusability of the Strategy Pattern: the rule is written once and shared by `Novel` and `Chapter`.

### Mapping

| Element in Diagram | Class Diagram | Requirements |
|---|---|---|
| `AuthorOrAdminStrategy.can_edit()` | `PermissionStrategy` subclass | A6, E5 |
| `NovelService.create_chapter()` | `NovelService` | E5 |
| `Novel.get_next_order()` | `Novel` | E6 |
| `NovelService.delete_chapter()` | `NovelService` | E5 |
| `Chapter.is_active` / `Chapter.published_at` | `Chapter` | E5, F2 |

> **Service method not drawn in the diagram**: `reorder_chapter(chapter, new_order)` (E6 drag-and-drop sorting) has a flow shaped like Part B (check permission → adjust `order` → save), but it additionally needs to handle "temporarily holding the unique constraint while two chapters are swapped". To keep the diagram from becoming too complex, this method is only presented in the Class diagram and the test cases.

---

## SD-4: Comment and Reply (Comment and Reply)

**Corresponding use case**: `Post Comment` / `Reply to Comment`　**Requirements**: D3, D6, G3

In the Use Case diagram, `Reply to Comment` is a **generalization** of `Post Comment` (a reply is simply a comment carrying a `parent`). The two therefore share **exactly the same** flow; the only difference is whether `parent_id` has a value, which is shown with an `opt` block in the diagram. **Since v2, replies are unlimited in depth**: `parent` may point to any valid comment in the same chapter.

> Replies have **no depth limit**: `CommentForm.clean()` only checks that the comment referenced by `parent_id` exists and has not been soft-deleted; it does not require the parent itself to be a top-level comment, so "a reply to a reply" is also allowed.

```mermaid
sequenceDiagram
    autonumber
    actor U as User
    participant V as View<br/>comment_create
    participant F as CommentForm
    participant M as Model/QuerySet
    participant C as Comment<br/>(instance)
    participant DB as SQLite

    U->>V: POST /novels/3/chapters/7/comments/<br/>content=... , parent_id=42 (hidden, optional)
    activate V
    Note over V: @login_required runs first<br/>(before the view body)
    alt Not logged in
        V-->>U: 302 redirect to /accounts/login/?next=...
    else Logged in
        Note over V: @require_POST runs next
        alt Not a POST request
            V-->>U: 405 Method Not Allowed
        else POST
            V->>M: get_object_or_404(Novel, pk=3)
            activate M
            M->>DB: SELECT ... FROM novels_novel WHERE id = 3
            DB-->>M: novel row or no row
            M-->>V: novel or Http404
            M->>M: Chapter.objects.active()
            M->>DB: SELECT ... FROM novels_chapter<br/>WHERE novel_id = 3 AND order = 7 AND is_active = 1
            DB-->>M: chapter row or no row
            M-->>V: chapter or Http404
            deactivate M
            opt Novel or chapter not found
                V-->>U: 404 Not Found
            end
            Note over V,M: code path continues only if both objects exist<br/>(get_object_or_404 raised otherwise)

            V->>F: CommentForm(request.POST)
            activate F
            F->>F: is_valid() runs clean_content() then clean()
            F->>F: clean_content() strip text<br/>blank raises Comment cannot be empty.
            opt parent_id is provided (this is a reply)
                F->>M: Comment.objects.active().filter(pk=42).first()
                activate M
                M->>DB: SELECT ... FROM interaction_comment<br/>WHERE id = 42 AND is_active = 1
                DB-->>M: parent row or no row
                M-->>F: parent or None
                deactivate M
                alt parent is None
                    F->>F: raise ValidationError<br/>The comment you replied to no longer exists.
                else parent found
                    F->>F: cleaned_data parent = parent<br/>(no depth limit, multi-level replies allowed)
                end
            end

            alt Validation failed (blank content, unknown parent, or extra error)
                F-->>V: is_valid() returns False, form.errors
                V->>V: error = form.errors.get(__all__)
                Note over V: messages.error(error text)<br/>or fallback Please check your comment and try again.
                V-->>U: 302 redirect to novels:chapter_read<br/>novel_pk = 3, order = 7
                Note over DB: nothing is written to SQLite
            else Validation passed
                F-->>V: is_valid() returns True
                V->>F: form.save(commit=False)
                activate F
                F-->>V: comment (unsaved, no id yet)
                deactivate F
                V->>C: comment.user = request.user
                V->>C: comment.chapter = chapter
                V->>C: comment.parent = cleaned_data.get(parent)
                V->>C: comment.save()
                activate C
                Note over C: plain Model.save(), no override
                C->>DB: INSERT INTO interaction_comment<br/>(user_id, chapter_id, parent_id, content,<br/>is_active, is_spoiler, created_at)
                DB-->>C: new row, id assigned
                deactivate C
                V->>V: messages.success(Comment posted.)
                V-->>U: 302 redirect to novels:chapter_read<br/>novel_pk = 3, order = 7
            end
        end
        deactivate F
    end
    deactivate V

    opt Follow-up request, NOT part of comment_create
        U->>V: GET /novels/3/chapters/7/<br/>(browser follows the 302)
        V->>DB: SELECT novel, chapter, comments<br/>and their replies
        DB-->>V: rows
        V-->>U: 200 chapter page
    end
```

### Explanation

| Step | Design Rationale |
|---|---|
| Validation lives in `CommentForm` | This is a **form-layer** rule (user input), not a data-integrity rule, so it belongs neither in `Model.clean()` nor in the database |
| `clean_content()` | Empty after `strip()` → `Comment cannot be empty.`; prevents whitespace-only comments |
| `clean()` queries `Comment.objects.active()` | If the comment referenced by `parent_id` has been soft-deleted, return `The comment you replied to no longer exists.`. **Use `active()` rather than `get(pk=)`** so that soft-deleted comments can no longer be replied to |
| **Replies are unlimited in depth** | `clean()` only checks that `parent_id` exists and is **active**; it does not require the parent to be a top-level comment (source comment: `Multi-level replies are allowed`); the generalization in the Use Case diagram still holds, because a reply is just a comment carrying a `parent` |
| **Failure also returns `302`** | Both branches end with `return redirect('novels:chapter_read', novel_pk=novel.pk, order=order)`; on failure, `messages.error` takes `form.errors.get('__all__')[0]`, falling back to fallback text when there is no `__all__` error |
| The two share one View | `Reply` merely adds `parent_id`, so no separate view is needed |
| `comment.user = request.user` | The commenter is decided by the session, not by form input |
| Fill in the three foreign keys after `save(commit=False)` | `user` / `chapter` are not obtained from the form, and `parent` is verified via `clean()`; all three are filled in before `save()`, so only one `INSERT` is issued |
| `Comment` gets its own lifeline | `form.save(commit=False)` returns a **`Comment` instance**; attribute assignments and `save()` are sent to that instance, not to the class-level `Model` |
| **`comment.save()` is just an ordinary `Model.save()`** | `Comment` inherits `models.Model` and **does not override `save()`** (unlike `Chapter.save()`, which computes `word_count` first), so this line issues exactly **one** `INSERT INTO interaction_comment`, containing the three foreign keys just set (`user_id`, `chapter_id`, `parent_id`) plus `content`; `is_active` takes default `1`, `is_spoiler` takes default `0`, and `created_at` is filled by `auto_now_add` |
| **The success path always writes** | `messages.success` is only called **after** `comment.save()`; in the diagram, SQLite receives an `INSERT` on the validation-passed branch and "nothing is written at all" on the validation-failed branch, so the two paths are clearly distinguished |

### Why No Database Constraint Is Used

"The reply target must exist and not be deleted" is a **cross-row** check (the parent is in another row and is in a soft-deleted state), which neither a single-table `CHECK` nor a `FOREIGN KEY` can express. Guaranteeing it at the database level would require a trigger or CASCADE on delete, which is too costly for a prototype. **Application-layer validation + unit test coverage** is a reasonable trade-off.

### Mapping

| Element in Diagram | Class Diagram | Requirements |
|---|---|---|
| `CommentForm.clean_content()` / `clean()` | (form, not in the Class diagram) | G3 |
| `Comment.parent` | `Comment` (self-relation; the code allows any depth, while the D6 spec is one level) | D6 |
| `Comment.objects.active()` / `.top_level()` | `Comment` QuerySet | D3, D6 |
| `INSERT INTO interaction_comment` (`Comment.save()`) | `Comment` | D3, D6 |
| `messages.error` / `messages.success` | Django framework | — |

---

## SD-5: Permission Decision for Deleting a Novel (Delete Novel with Permission Check)

**Corresponding use case**: `Delete Novel`　**Requirements**: E4, A6, F1

This diagram is direct evidence that the **Strategy Pattern** exists. Without a Strategy, this decision logic would be scattered across the `if` statements of every view; once extracted, the three object types `Novel`, `Chapter`, and `Comment` can share the same "author or admin" semantics.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant V as View
    participant P as AuthorOrAdminStrategy
    participant S as NovelService
    participant M as Model
    participant DB as SQLite

    User->>V: POST /novels/9/delete/
    activate V
    V->>V: Check login

    alt Not logged in
        V-->>User: 302 redirect to login page
    else Logged in
        V->>P: can_edit(novel, user)
        activate P
        P->>M: user.is_admin()
        activate M
        M-->>P: True / False
        deactivate M
        P->>M: novel.author_id
        activate M
        M-->>P: author_id
        deactivate M
        P->>P: is_admin() OR author_id == user.id
        P-->>V: allowed (bool)
        deactivate P

        alt allowed is False
            V-->>User: 403 Forbidden
        else allowed is True
            V->>S: delete_novel(novel)
            activate S
            S->>M: novel.delete()
            activate M
            M->>DB: DELETE FROM novels_novel WHERE id=9
            DB-->>M: cascaded rows removed
            M-->>S: ok
            deactivate M
            S-->>V: done
            deactivate S
            V-->>User: 302 redirect to My Novels
            note over V: flash message "Novel deleted"
        end
    end
    deactivate V
```

### Explanation

| Step | Design Rationale |
|---|---|
| `can_edit()` rather than `can_delete()` | Editing and deleting share the same permission rule (author or admin), so a single method avoids duplication |
| `user.is_admin()` rather than reading `is_staff` directly | The Class diagram defines `User.is_admin()` as the **single authoritative source** for admin determination; if the rule changes later (e.g. adding a "moderator" group), only one place needs updating |
| Return `403` rather than `404` | The object really exists and the user already knows its ID, so hiding its existence is pointless; `403` makes debugging and testing clearer |
| Check permission first, then call the service | The service is not responsible for permissions (see the SD-3 explanation), avoiding the need to pass a user into every service method |
| **Novels are hard-deleted** | Unlike the soft deletion of chapters / comments: a novel is the aggregate root, and the user expects the whole novel to disappear; CASCADE also removes chapters, comments, favorites, and ratings |

### Meaning of the Three Branches

| Branch | Condition | Result |
|---|---|---|
| The author | `novel.author_id == user.id` | Allowed |
| admin | `user.is_admin()` is true | Allowed (regardless of who the author is) |
| Other logged-in users | Neither of the above | `403 Forbidden` |

### Mapping

| Element in Diagram | Class Diagram | Requirements |
|---|---|---|
| `AuthorOrAdminStrategy.can_edit()` | `PermissionStrategy` subclass | A6 |
| `User.is_admin()` | `User` (external) | F1 |
| `NovelService.delete_novel()` | `NovelService` | E4 |

---

## Design Pattern Evidence Comparison

| Design Pattern | Proven By | Concrete Evidence |
|---|---|---|
| **Service Layer** | SD-3, SD-5 | Three-tier `View → Service → Model`; `order` computation and "no reordering on soft delete" live in the service |
| **Strategy** | SD-3, SD-5 | Both diagrams use `AuthorOrAdminStrategy.can_edit()`, proving the rule is reusable |
| **Active Record** | All five | `Model` itself provides `objects.create()`, `.save()`, `.delete()`, and custom methods (`get_next_order()`, `is_admin()`) |
| **Template Method** (framework) | SD-2, SD-4 | `Form.is_valid()` / `Form.clean()` are hooks provided by Django; overriding them is enough |
| **Decorator** (framework) | All five | The `Check login` self-message = `@login_required` / `LoginRequiredMixin` |

> **Note**: SD-2 (creating a novel) **deliberately does not use** `NovelService`, because it involves only a single model. This is actually a good thing — it proves that the Service Layer is not about "wrapping a layer everywhere", but is used only where models must be crossed or ordering must be computed. The report can proactively explain this criterion.

---

## Requirements Traceability Table

| Requirement | Description | Covered By |
|---|---|---|
| A6 | Permission rules | SD-1 (login precondition), SD-3 (novel ownership), SD-4, SD-5 (three branches) |
| D1 | Favorite / unfavorite | SD-1 |
| D2 | My Favorites | SD-1 (written on favorite, read on the list page) |
| D3 | Chapter comments | SD-4 |
| D6 | One-level replies | SD-4 (`CommentForm.clean()` only verifies that the parent exists; the code allows cross-level replies) |
| **E2** | **Create novel** | **SD-2** |
| E4 | Delete novel | SD-5 |
| E5 | Chapter management | SD-3 (permission → create / delete, `order` strategy) |
| E6 | Chapter ordering | SD-3 (`get_next_order()`, no reordering) |
| E7 | Publish control | SD-2 (new novels default to `is_published=False`; the publish steps are described in text) |
| F1 | Django Admin | SD-5 (`user.is_admin()`) |
| F2 | Content unpublishing | SD-2 (`is_published` switch), SD-3 (soft delete) |
| G3 | Form validation | SD-2 (`NovelForm.is_valid()`), SD-4 (`CommentForm.clean()`) |

### Why E7 "Publish" Has No Separate Diagram

The complete "publish" flow has only 4 steps (check login → check permission → `is_published=True` → save), exactly the same shape as the save section of SD-2. Drawing it as a separate diagram would highly duplicate SD-2, so it is described in the SD-2 "Accompanying Action: Publish" section and marked as `SD-2` in the traceability table.

---

## Verified

All twelve Mermaid blocks have been actually rendered with `@mermaid-js/mermaid-cli` (v12.2.0), with PNG outputs in the same directory:

| Diagram | File | Status |
|---|---|---|
| SD-1 Favorite a novel | `sequence-1-favorite.png` | ✅ |
| SD-2 Create a novel | `sequence-2-create-novel.png` | ✅ |
| SD-3 Chapter management | `sequence-3-chapter.png` | ✅ |
| SD-4 Comment and reply | `sequence-4-comment.png` | ✅ |
| SD-5 Delete with permission | `sequence-5-delete-permission.png` | ✅ |
| SD-6 Reading progress / continue reading (C5) | `sequence-6-reading-progress.png` | ✅ |
| SD-7 Draft / scheduled publishing (C6) | `sequence-7-chapter-draft.png` | ✅ |
| SD-8 Multi-level replies + likes (D6 v2) | `sequence-8-comment-like.png` | ✅ |
| SD-9 Follow author + notifications (v2) | `sequence-9-follow-notify.png` | ✅ |
| SD-10 Content report (F2 v2) | `sequence-10-report.png` | ✅ |
| SD-11 Discussion board post / reply / like (v2 community) | `sequence-11-discussion.png` | ✅ |
| SD-12 On-demand comment translation (v2 community) | `sequence-12-translate.png` | ✅ |

## How to Preview

1. Open <https://mermaid.live> and paste any `mermaid` block.
2. Or install the VS Code extension **Markdown Preview Mermaid Support** to preview this file directly.

> **Vector version**: Each sequence diagram also provides a `.svg` with the same name next to its PNG (e.g. `sequence-1-favorite.svg`); the vector format stays sharp when enlarged / printed. The PNG is retained as a preview thumbnail. SVG is generated with `mmdc -i … -o <name>.svg`.

---

# v2 Extensions: Reading / Interaction / Management

> The following v2 extension flows cover features not in SD-1 to SD-5; SD-3/SD-4 also cover multi-level replies, likes, spoilers, and drafts/scheduled publishing.

## SD-6 Reading progress / continue reading (C5)

```mermaid
sequenceDiagram
    actor R as Reader (authenticated)
    participant V as novels:chapter_read
    participant RP as ReadingProgress
    participant DB as SQLite
    R->>V: GET /novels/{pk}/chapters/{order}/
    V->>DB: Chapter.objects.visible() (active, not draft, scheduled due)
    V->>DB: Chapter.view_count + 1 (published, non-author only)
    V->>RP: update_or_create(user, novel, defaults={chapter})
    RP->>DB: INSERT/UPDATE interaction_readingprogress
    V-->>R: 200 render chapter page
    Note over R,V: reading position recorded
    R->>V: GET /novels/{pk}/
    V->>RP: filter(user, novel).first()
    V-->>R: show "Continue reading" -> Ch.N
```

## SD-7 Draft / scheduled publishing (C6)

```mermaid
sequenceDiagram
    actor A as Author
    participant V as chapter_create / chapter_toggle_draft
    participant S as NovelService
    participant F as ChapterForm
    participant DB as SQLite
    A->>V: POST new chapter (with scheduled_at) / POST toggle-draft
    V->>V: author_or_admin.can_edit(novel, user)? no -> 403
    alt create chapter
        V->>F: is_valid()
        F-->>V: cleaned title, content, scheduled_at
        V->>S: create_chapter(novel, title, content)
        S->>DB: INSERT novels_chapter(order = MAX+1, published_at = now)
        V->>DB: UPDATE scheduled_at
    else toggle draft
        V->>DB: "is_draft = not is_draft, save only is_draft"
    end
    Note over DB: visible() filter: is_draft=False AND (scheduled_at is null OR <= now)
    A-->>V: 302 redirect to novel page
    Note over A,DB: draft / not-yet-due chapters return 404 to readers
```

## SD-8 Comment + like (D6 v2)

```mermaid
sequenceDiagram
    actor R as Reader
    participant V as comment_create / comment_like_toggle
    participant F as CommentForm
    participant DB as SQLite
    R->>V: POST comment (optional parent_id)
    V->>F: is_valid()
    F-->>V: parent exists and is active (any depth)
    V->>DB: INSERT interaction_comment (parent = target)
    R->>V: POST /comments/{pk}/like/
    V->>DB: likes M2M add/remove (toggle)
    V-->>R: 302 redirect to chapter page
```

> Note: `Comment.is_spoiler` exists in the schema (v2) but the UI has no control to set it yet; likes are implemented as an M2M toggle.

## SD-9 Follow author + notifications (v2)

```mermaid
sequenceDiagram
    actor R as Reader
    participant V as follow_toggle
    participant DB as SQLite
    R->>V: POST /users/{username}/follow/
    V->>V: if target == self -> block
    V->>DB: Follow add/remove (toggle)
    V-->>R: 302 redirect to author page
    Note over DB: notification list /notifications/ + mark-all-read endpoint exist,
    Note over DB: but no Notification row is auto-created on follow/reply yet
```

> Note: the `Notification` model, list page and "mark all read" endpoint are implemented; auto-generating notifications (new chapter / reply) is currently only exercised in tests, not wired into the live flow (v2 prototype).

## SD-10 Content report (F2 v2)

```mermaid
sequenceDiagram
    actor R as Reader
    participant V as report_create
    participant DB as SQLite
    R->>V: POST /novels/{pk}/report/ with reason
    V->>V: require non-empty reason
    V->>DB: INSERT interaction_report(status=open)
    V-->>R: 302 redirect back
    Note over DB: admin reviews/acts on reports in Django Admin
```

## SD-11 Discussion board: post, reply, like (v2 community)

```mermaid
sequenceDiagram
    actor U as User
    participant L as discussion_list
    participant C as discussion_create
    participant D as discussion_detail
    participant RP as discussion_reply
    participant LK as discussion_like_toggle
    participant F as DiscussionForm / DiscussionReplyForm
    participant DB as SQLite
    U->>L: GET /discussions/ optional ?novel=
    L->>DB: Discussion.objects.filter(is_active=True) + filter(novel)
    L-->>U: 200 board page with pagination
    U->>C: POST /discussions/new/ title, body, optional novel+chapter
    C->>F: is_valid()
    F-->>C: chapter must belong to novel, else non-field error
    C->>DB: INSERT interaction_discussion(user=request.user)
    C-->>U: 302 redirect to discussion_detail
    U->>D: GET /discussions/{pk}/
    D->>DB: Discussion + top-level active replies
    D-->>U: 200 detail with threaded replies
    U->>RP: POST /discussions/{pk}/reply/ content, optional parent_id
    RP->>F: DiscussionReplyForm validate
    F-->>RP: parent must be active in same discussion
    RP->>DB: INSERT interaction_discussionreply
    RP-->>U: 302 redirect to detail
    U->>LK: POST /discussions/{pk}/like/
    LK->>DB: likes M2M add/remove toggle
    LK-->>U: 302 redirect to detail
```

> Note: deleting a discussion is a soft delete handled by `discussion_delete`; the owner or an admin sets `is_active=False` and hides all replies. Guests may browse the board and detail pages but every write action requires login.

## SD-12 On-demand comment translation (v2 community)

```mermaid
sequenceDiagram
    actor R as Reader
    participant P as chapter_read page
    participant V as comment_translate
    participant T as TranslationService
    participant Cache as Django cache
    participant G as Online translator
    participant DB as SQLite
    R->>P: click "Translate" on a comment
    P->>V: POST /comments/{pk}/translate/ with CSRF token
    V->>DB: get active Comment by pk, else 404
    V->>T: translate_text(comment.content, target=UI language)
    T->>Cache: lookup key bt:target:md5
    alt cache hit
        Cache-->>T: cached translation
    else cache miss
        T->>G: GoogleTranslator(source=auto, target).translate
        G-->>T: translated text
        T->>Cache: store result for 24h
    end
    alt success
        T-->>V: translated text
        V-->>P: 200 JSON ok=true, translated
        P-->>R: show translation inline, button becomes Hide translation
    else failure
        T-->>V: raise TranslationError
        V-->>P: 502 JSON ok=false, error
        P-->>R: show translation failed message
    end
```

