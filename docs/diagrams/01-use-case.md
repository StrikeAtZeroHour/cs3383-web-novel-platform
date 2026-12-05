# Use Case Diagram

> Web Novel Platform — use cases
> See [`../../agent.md`](../../agent.md) for the matching requirements list and [`02-class-diagram.md`](02-class-diagram.md) for the class design.

## Legend

| Symbol | Meaning |
|---|---|
| Rounded box (stadium) | Use Case |
| Bracket node | Actor |
| `-->` | Association between an actor and a use case |
| `-.->\|<<include>>\|` | Mandatory included sub-use-case |
| `-.->\|<<extend>>\|` | Optional extension (an optional feature) |
| Dashed box (subgraph) | System boundary |

## Notes

Mermaid has **no native `useCaseDiagram` syntax**, so this UML use case diagram is simulated with `flowchart` stadium nodes (`([text])`). This is not standard UML syntax, but the visual result is close.

> **Why is the diagram entirely in English?**
> When Mermaid CLI renders PNGs on a machine without CJK fonts, Chinese text turns into boxes (mermaid.live in a browser is usually fine).
> To make sure the diagram renders correctly everywhere, the `mermaid` blocks are always in English; see the "Use case descriptions" tables below for the detailed explanations.

If the report needs strict UML (oval use cases + stick figures), the same structure can be redrawn in draw.io.

---

## Actors

| Actor | Description | Requirements |
|---|---|---|
| **Guest** | Not logged in | — |
| **User** | Every logged-in user (**everyone can create**) | A1, A2 |
| **Admin** | `is_staff` / `is_superuser` | F1, F2 |

> This project makes **no reader / author distinction**: any logged-in user can publish novels (same as Pixiv / AO3).
> Admin is also a User and has all of User's abilities.

---

## Use Case Diagram

```mermaid
flowchart LR

    %% ================= Actors =================
    Guest["Guest"]
    User["User"]
    Admin["Admin"]

    %% ================= System boundary =================
    subgraph SYS["Web Novel Platform"]
        direction TB

        subgraph R["1. Reading (no login)"]
            direction TB
            UC_Browse([Browse Novels])
            UC_Search([Search Novels])
            UC_Filter([Filter by Category])
            UC_Detail([View Novel Detail])
            UC_Read([Read Chapter])
            UC_AuthorPage([View Author Page])
        end
        subgraph AC["2. Account"]
            direction TB
            UC_Register([Register])
            UC_Login([Login])
            UC_Logout([Logout])
            UC_Profile([View Profile])
            UC_EditProfile([Edit Profile])
            UC_ChangePwd([Change Password])
        end

        subgraph IA["3. Interaction (login required)"]
            direction TB
            UC_Fav([Favorite Novel])
            UC_MyFav([View My Favorites])
            UC_Comment([Post Comment])
            UC_Reply([Reply to Comment])
            UC_DelComment([Delete Own Comment])
            UC_Rate([Rate Novel 1-5])
            UC_Translate([Translate Content])
        end

        subgraph CR["4. Creation (login required)"]
            direction TB
            UC_MyNovels([Manage My Novels])
            UC_CreateNovel([Create Novel])
            UC_EditNovel([Edit Novel])
            UC_DeleteNovel([Delete Novel])
            UC_ManageChapter([Manage Chapters])
            UC_Publish([Publish Novel])
        end

        subgraph AD["5. Administration"]
            direction TB
            UC_AdminPanel([Enter Admin Panel])
            UC_Takedown([Takedown Content])
        end

        subgraph DB["6. Discussion Board"]
            direction TB
            UC_DiscList([Browse Discussions])
            UC_DiscCreate([Post Discussion])
            UC_DiscReply([Reply to Discussion])
            UC_DiscLike([Like Discussion])
            UC_DiscReport([Report Discussion])
        end
    end

    %% ================= Guest =================
    Guest --> UC_Browse
    Guest --> UC_Search
    Guest --> UC_Filter
    Guest --> UC_Detail
    Guest --> UC_Read
    Guest --> UC_AuthorPage
    Guest --> UC_Register
    Guest --> UC_Login
    Guest --> UC_DiscList
    Guest --> UC_Translate

    %% ================= User =================
    User --> UC_Logout
    User --> UC_Profile
    User --> UC_Fav
    User --> UC_MyFav
    User --> UC_Comment
    User --> UC_Reply
    User --> UC_DelComment
    User --> UC_Rate
    User --> UC_MyNovels
    User --> UC_CreateNovel
    User --> UC_EditNovel
    User --> UC_DeleteNovel
    User --> UC_ManageChapter
    User --> UC_Publish
    User --> UC_DiscCreate
    User --> UC_DiscReply
    User --> UC_DiscLike
    User --> UC_DiscReport

    %% ================= Admin =================
    Admin --> UC_AdminPanel
    %% D4: admin may also delete anyone's comment (rule lives in CommentOwnerStrategy)
    Admin --> UC_DelComment

    %% ================= include / extend / generalization =================
    %% Generalization: these are variants of "Browse Novels"
    UC_Filter -.->|generalizes| UC_Browse
    UC_Search -.->|generalizes| UC_Browse

    %% Extend: optional add-ons launched from View Profile
    UC_EditProfile -.->|extend| UC_Profile
    UC_ChangePwd -.->|extend| UC_Profile

    %% Reply is a comment with a parent (an "is-a" variant of Post Comment)
    UC_Reply -.->|generalizes| UC_Comment

    %% Publishing / editing / deleting all require selecting one's own novel first
    UC_Publish -.->|include| UC_MyNovels
    UC_EditNovel -.->|include| UC_MyNovels
    UC_DeleteNovel -.->|include| UC_MyNovels
    UC_ManageChapter -.->|include| UC_MyNovels

    %% Login as a precondition (simplified as include; see note below)
    %% NOTE: MyNovels/Edit/Delete/ManageChapters/Publish do NOT draw "include Login"
    %%       to avoid an include cycle (Edit -> MyNovels -> Login -> ...),
    %%       which UML forbids. "Requires login" is a precondition for all of them.
    UC_Fav -.->|include| UC_Login
    UC_Comment -.->|include| UC_Login
    UC_Rate -.->|include| UC_Login
    UC_CreateNovel -.->|include| UC_Login
    UC_AdminPanel -.->|include| UC_Login
    UC_DiscCreate -.->|include| UC_Login
    UC_DiscReply -.->|include| UC_Login
    UC_DiscLike -.->|include| UC_Login
    UC_DiscReport -.->|include| UC_Login

    %% Takedown can only happen inside Admin Panel
    UC_Takedown -.->|extend| UC_AdminPanel

    %% Discussion board relationships
    UC_DiscReply -.->|generalizes| UC_DiscCreate
    UC_DiscCreate -.->|include| UC_DiscList
    UC_DiscReply -.->|include| UC_DiscList

    %% Translate is an optional add-on launched from any comment/discussion post
    UC_Translate -.->|extend| UC_Comment
```

---

## Use case descriptions

### 1. Reading (no login required)

| Use case (English on the diagram) | Description | Requirements | Classes involved |
|---|---|---|---|
| Browse Novels | Browse the novel list (home page, pagination) — **Search / Filter are variants** | B1, B2 | `Novel` |
| Search Novels | Search by title / author (generalizes `Browse Novels`) | B3 | `Novel` |
| Filter by Category | Filter by category (generalizes `Browse Novels`) | B4 | `Novel`, `Category` |
| View Novel Detail | Cover, summary, status, chapter list, favorite count, average rating | B5, B6 | `Novel`, `Chapter`, `Favorite`, `Rating` |
| Read Chapter | Read the body; previous / next chapter (the table of contents lives on the chapter page) | C1, C2, C3, C4 | `Chapter` |
| View Author Page | All published novels by one author | B7 | `Novel` |

### 2. Account

| Use case (English on the diagram) | Description | Requirements | Classes involved |
|---|---|---|---|
| Register | Username, email, password | A1 | `User`, `Profile` |
| Login / Logout | Django authentication | A2 | `User` |
| View Profile | Nickname, avatar, bio + "My Novels / My Favorites" tabs | A3 | `Profile`, `Novel`, `Favorite` |
| Edit Profile | Change nickname, avatar, bio (reached from the profile page; `extend`s `View Profile`) | A4 | `Profile` |
| Change Password | Django `PasswordChangeForm` (reached from the profile page; `extend`s `View Profile`) | A5 | `User` |

### 3. Interaction (login required)

| Use case (English on the diagram) | Description | Requirements | Classes involved |
|---|---|---|---|
| Favorite Novel | Add / remove from favorites (no duplicates) | D1 | `Favorite` |
| View My Favorites | The favorites tab on the profile page | D2 | `Favorite` |
| Post Comment | Post a comment under a chapter | D3 | `Comment` |
| Reply to Comment | Multi-level reply (**generalizes** `Post Comment`: it is a comment with a `parent`) | D6 | `Comment` |
| Delete Own Comment | The author or an admin can delete (a separate use case, with no extension relationship to posting) | D4 | `Comment`, `PermissionStrategy` |
| Rate Novel 1-5 | One rating per user per novel; can be changed | D7 | `Rating` |
| Translate Content | On-demand translation of a chapter comment, a discussion post or a discussion reply into the current UI language (`<<extend>>` `Post Comment`; no login) | v2 community | `TranslationService` |

### 4. Creation (login required)

| Use case (English on the diagram) | Description | Requirements | Classes involved |
|---|---|---|---|
| Manage My Novels | List your own novels and their status | E1 | `Novel` |
| Create Novel | Title, cover, summary, category, status (see SD-2: `author = request.user`, `is_published=False`) | E2 | `Novel` |
| Edit Novel | Change novel information | E3 | `Novel`, `PermissionStrategy` |
| Delete Novel | Also deletes the chapters and comments | E4 | `NovelService` |
| Manage Chapters | Add / edit / delete / reorder chapters under your own novel (see SD-3: check ownership first) | E5, E6 | `Chapter`, `NovelService`, `PermissionStrategy` |
| Publish Novel | Make the novel visible (`is_published=True` through `NovelService.publish()`); no chapter required | E7 | `Novel`, `NovelService`, `PermissionStrategy` |

### 5. Administration

| Use case (English on the diagram) | Description | Requirements | Classes involved |
|---|---|---|---|
| Enter Admin Panel | Only `is_staff` users can enter Django Admin | F1 | `User` |
| Takedown Content | **Novels**: `is_published=False`; **chapters / comments**: `is_active=False` | F2 | `Novel`, `Chapter`, `Comment` |

> Takedown can only be triggered inside the Admin Panel (it is implemented as a Django Admin action), so the diagram attaches it to `Enter Admin Panel` with `<<extend>>`; Admin does not connect to it directly.

### 6. Discussion Board (browsing without login, interaction requires login)

| Use case (English on the diagram) | Description | Requirements | Classes involved |
|---|---|---|---|
| Browse Discussions | Site-wide discussion list, filterable by novel | v2 community | `Discussion` |
| Post Discussion | Create a discussion, optionally pinned to a novel and chapter | v2 community | `Discussion`, `DiscussionForm` |
| Reply to Discussion | Multi-level reply (**generalizes** `Post Discussion`: it is a reply with a `parent`) | v2 community | `DiscussionReply` |
| Like Discussion | Toggle a like on a post | v2 community | `Discussion`, `DiscussionReply` |
| Report Discussion | Report a post that breaks the rules | F2 | `Report` |

> **Why translation is `<<extend>>` rather than its own association**: translation is an extra action a reader may choose *after* they have already seen a comment / post; reading works without it, so it extends `Post Comment`. It is implemented as `POST /comments/<pk>/translate/` returning JSON, with no login required (the content is already public).

### System

| Use case | Description | Requirements |
|---|---|---|
| Switch language (English / Traditional Chinese / Japanese / Russian) | Navbar drop-down; Django i18n + gettext | G1 |

> Language switching is not drawn as a separate use case because it is global UI behaviour available on every page; it is implemented as the `{% url 'set_language' %}` form in the template.

---

## Relationship notes (why the diagram connects as it does)

### Generalization (is-a)

| Child use case | Parent use case | Reason |
|---|---|---|
| `Reply to Comment` | `Post Comment` | A reply **is** a comment with a `parent`; it is a kind of comment |
| `Reply to Discussion` | `Post Discussion` | A reply **is** a discussion reply with a `parent`; it is a kind of discussion post |
| `Filter by Category` | `Browse Novels` | Browsing with a category condition is one way of browsing |
| `Search Novels` | `Browse Novels` | Browsing with a keyword condition is one way of browsing |

> **Why not `<<extend>>`**: filtering / searching are not extra steps added *after* browsing; they are **a form of browsing itself**. Extend would imply "the user chooses to add a filter during the browsing flow", which does not match actual use.
>
> **Why `Reply` does not use `<<include>>`**: include means "a sub-step that always runs". But a reply **does not first post an ordinary comment and then a reply** — the reply *is* that comment. So `Reply` is a **variant** (is-a) of `Post Comment`, not its sub-step. The earlier misuse of include ("they share a create flow") only meant that the code can be reused, not a UML include.

### `<<include>>`: mandatory sub-behaviour

| Base use case | Includes | Reason |
|---|---|---|
| `Publish` / `Edit` / `Delete` / `Manage Chapters` | `Manage My Novels` | You must first pick the novel from your own list |
| `Favorite` / `Post Comment` / `Rate` / `Create Novel` / `Enter Admin Panel` | `Login` | Precondition (see the note below) |
| `Post Discussion` / `Reply to Discussion` | `Browse Discussions` | Discussion actions all happen in the discussion board context |
| `Post Discussion` / `Reply to Discussion` / `Like Discussion` / `Report Discussion` | `Login` | Precondition (you must be logged in to post / reply / like / report) |

> ※ The diagram has **9** `<<include>>` edges: 4 point to `Manage My Novels` and 5 point to `Login` (`Favorite`, `Post Comment`, `Rate`, `Create Novel`, `Enter Admin Panel`).
>
> **`Manage My Novels` does not draw `include Login`**: if it did, `Edit / Delete / Manage Chapters / Publish` would indirectly include `Login` through `MyNovels`, forming an `Edit → MyNovels → Login` include cycle, which UML explicitly forbids. "Requires login" is treated as a **precondition** for all of these.

### `<<extend>>`: optional additional behaviour

| Extending use case | Base use case | Reason |
|---|---|---|
| `Edit Profile` | `View Profile` | Only reached by pressing "Edit" on the profile page; viewing alone does not need it |
| `Change Password` | `View Profile` | Reached from the settings area of the profile page; viewing alone does not need it |
| `Takedown Content` | `Enter Admin Panel` | Entering the admin panel is the base behaviour; taking content down is an **optional extra action** |

> **About using extend for `Edit Profile` / `Change Password`**: although their goals differ from "viewing", in the **usage flow** they are optional actions that branch off from the profile page (the user decides on that page whether to change details or password). This is the project's practical use of extend; a strict UML purist might argue they should connect directly to `User`, which is noted under "Known simplifications".

### ⚠️ Known simplifications (state this in the report)

1. **`Login` is shown as `<<include>>`**: strict UML would make "logged in" a **precondition** of each use case, or make `User` generalize `Guest`. This diagram only draws 5 `--> Login` edges (`Favorite`, `Post Comment`, `Rate`, `Create Novel`, `Enter Admin Panel`); every other login-required use case (`View My Favorites`, `Reply`, `Delete Comment`, `Edit/Delete Novel`, `Manage Chapters`, `Publish`, `Manage My Novels`) is treated as the same precondition, so the edge is not drawn again (which also avoids include cycles).
2. **No actor generalization**: `Admin` also has all of `User`'s abilities; its connections are omitted from the diagram to avoid dozens of crossing lines.
3. **Pure navigation links are not drawn**: `View Novel Detail → View Author Page` is only a hyperlink, not an `<<include>>` (viewing the detail does not necessarily open the author page), so the actor connects to `View Author Page` directly.
4. **Generalization uses the dashed arrow `-.->|generalizes|`**: Mermaid `flowchart` has no UML hollow-triangle arrowhead (`--|>`), so a dashed arrow is the compromise; semantically the direction is "child → parent".
5. **The chapter list is merged into `Read Chapter`**: the table of contents is part of the reading page (sidebar contents + previous/next chapter), so it is not a separate use case; C3 is covered by `Read Chapter`.
6. **About using extend for `Edit Profile` / `Change Password`**: both start from the profile page, the user stays in the "my account" context and returns to the view page afterwards, so `extend` expresses "entry point extension". Strict UML could argue the goals differ (viewing vs. editing); this is a practical usage.
7. **`Takedown Content` has no actor edge**: Admin triggers it inside the Admin Panel and it is reachable through the `extend` relationship, which is semantically correct.

> **⚠️ Corrections made (kept for the report)**
>
> | Before | Problem | Fix |
> |---|---|---|
> | `Reply Comment --extend--> Post Comment` | A reply is not an "optional extra step"; it is a subtype of comment | Changed to `<<include>>` (**then changed again to generalization**) |
> | `Reply Comment --include--> Post Comment` | Include means "a mandatory sub-step", but the reply *is* the comment, not post-then-reply | **Changed to `generalizes`** (is-a) |
> | `Delete Comment --extend--> Post Comment` | Deleting has the opposite goal to posting; there is no extension relationship | Made a separate use case |
> | `Publish Novel --extend--> Edit Novel` | Publishing ≠ editing | Each `<<include>>`s `Manage My Novels` |
> | `Edit/Delete/ManageChapters --extend--> My Novels` | The operations under "manage novels" are not optional add-ons | Changed to `<<include>>` |
> | `View Novel Detail --include--> View Author Page` | Viewing the detail does not **necessarily** open the author page; it is only a link | Removed; Guest connects directly instead |
> | The chapter list was once a separate use case | The chapter page already contains the list; drawing it separately creates an isolated node | Removed the node; C3 merged into `Read Chapter` |
> | `Admin --> Takedown` **and** `Takedown --extend--> AdminPanel` | Both "can be initiated" and "can only be attached" — contradictory | Removed `Admin --> Takedown` |
> | `Read Chapter` had no actor edge | C4 "read without login" was invisible | Added `Guest --> Read Chapter` |
> | `Search Novels` / `Filter by Category` parallel to `Browse Novels` | They are actually variants of browsing, not separate use cases | Changed to `generalizes` |
> | `Edit Profile` / `Change Password` connected only to `User` | In practice they are operations branching off the profile page | Changed to `extend` `View Profile` |
>
> **Relationship criteria summary**
>
> | Relationship | Criterion | Usage in this diagram |
> |---|---|---|
> | `generalization` | **Is a kind of (is-a)** | Reply is a Comment; Search/Filter are Browse |
> | `<<include>>` | **A mandatory sub-step** | Pick a novel before creating; login precondition |
> | `<<extend>>` | **Optional additional behaviour that does not change the base goal** | Takedown (fits the definition strictly) |
> | `<<extend>>` (practical use) | An operation branching from the same page/context that returns to the original page | Edit Profile, Change Password (see "Known simplifications" item 6) |

---

## Matching sequence diagrams

Five of the core use cases also have dynamic behaviour diagrams, see [`04-sequence.md`](04-sequence.md):

| Use case | Sequence diagram | What it shows |
|---|---|---|
| `Create Novel` | SD-2 | Enter a title to create a novel; `author = request.user`; `is_published=False` by default |
| `Manage Chapters` | SD-3 | Check ownership first (`AuthorOrAdminStrategy`) → `get_next_order()`; soft delete without renumbering `order` |
| `Favorite Novel` | SD-1 | Favorite / unfavorite toggle; login precondition; `unique_together` |
| `Post Comment` / `Reply to Comment` | SD-4 | `CommentForm.clean()` accepts any reply depth (the parent must exist and be active) |
| `Delete Novel` | SD-5 | `PermissionStrategy` three branches; hard delete with CASCADE |
| `Publish Novel` | The "Follow-up: publish" section of SD-2 | Through `NovelService.publish()`; requires permission; does not check chapter count (a 2-step flow, not a separate diagram) |

> **SD-2 → SD-3 ordering**: a `Novel` must exist before a `Chapter` can be created under it (FK dependency). Every operation in SD-3 therefore first verifies "is this your novel?".
>
> The remaining use cases can be inferred from these 5 diagrams (for example `Rate Novel` has the same shape as `Favorite`: check for an existing rating, then `update`, else `create`; `Edit Novel` is the same as the save step of SD-2, using the `ModelForm`'s `instance=` argument).

---

## Requirements coverage check

> The status column is split into "has an explicit use case on the diagram" and "priority per agent.md", so 🔵 / 🟡 are not mistakenly presented as must-haves.

| Requirement | Priority | Matching use case | Covered on the diagram |
|---|---|---|---|
| A1 Register | ✅ | Register | ✅ |
| A2 Login / logout | ✅ | Login, Logout | ✅ |
| A3 Profile page | ✅ | View Profile | ✅ |
| A4 Edit profile | 🔵 | Edit Profile | ✅ |
| A5 Change password | 🔵 | Change Password | ✅ |
| A6 Permission rules | ✅ | Each use case's Login include + `PermissionStrategy`; admin operations on others' content are covered by F1 Admin | ✅ |
| B1 Home page | ✅ | Browse Novels | ✅ |
| B2 Novel list | ✅ | Browse Novels | ✅ |
| B3 Search | ✅ | Search Novels | ✅ |
| B4 Category filter | ✅ | Filter by Category | ✅ |
| B5 Novel detail page | ✅ | View Novel Detail | ✅ |
| B6 Sort | 🔵 | Browse Novels (list sorting) | ✅ |
| B7 Author page | 🔵 | View Author Page | ✅ |
| C1 Read chapter | ✅ | Read Chapter | ✅ |
| C2 Previous / next chapter | ✅ | Read Chapter (including navigation) | ✅ |
| C3 Table of contents | ✅ | Read Chapter (the chapter page contains the contents) | ✅ |
| C4 Read without login | ✅ | `Guest --> Read Chapter` | ✅ |
| C5 Reading progress | ✅ | Read Chapter (records progress) + View Novel Detail (resume) | ✅ |
| D1 Favorite / unfavorite | ✅ | Favorite Novel | ✅ |
| D2 My favorites | ✅ | View My Favorites | ✅ |
| D3 Chapter comments | ✅ | Post Comment | ✅ |
| D4 Delete comment | ✅ | Delete Own Comment (admin deleting others' covered by Admin) | ✅ |
| D5 Comment pagination | 🔵 | Post Comment (Paginator on the chapter page, 20 per page) | ✅ |
| D6 Comment replies | 🔵 | Reply to Comment (generalizes Post Comment) | ✅ |
| D7 Novel rating | 🔵 | Rate Novel 1-5 | ✅ |
| E1 My novels | ✅ | Manage My Novels | ✅ |
| E2 Create novel | ✅ | Create Novel | ✅ |
| E3 Edit novel | ✅ | Edit Novel | ✅ |
| E4 Delete novel | ✅ | Delete Novel | ✅ |
| E5 Manage chapters | ✅ | Manage Chapters | ✅ |
| E6 Chapter order | ✅ | Manage Chapters | ✅ |
| E7 Publish control | 🔵 | Publish Novel | ✅ |
| E8 Novel statistics | 🟡 | — | ⬜ Not included (bonus) |
| F1 Django Admin | ✅ | Enter Admin Panel | ✅ |
| F2 Content takedown | 🟡 | Takedown Content | ✅ |
| G1 UI and i18n | ✅ | Switch language (global) | ⚠️ Not drawn as a separate use case |
| G3 Form validation | ✅ | The form notes of each use case | ⚠️ Not a separate use case |
| G4 Automated tests | ✅ | — | ➖ Development activity |
| G5 Seed data | 🔵 | — | ➖ Development activity |

---

## Mermaid limitations

1. **Mermaid has no native `useCaseDiagram` syntax** — this diagram is simulated with `flowchart`, using stadium-shaped nodes.
2. **Actors are not stick figures** — they are text nodes.
3. **`<<include>>` / `<<extend>>` use dashed labelled arrows** — semantically correct, but the legend style differs from standard UML.
4. **PNG output does not embed CJK fonts** — for a Chinese diagram, export from mermaid.live in a browser, or install CJK fonts and re-run mermaid-cli.
5. If the report requires a standard UML use case diagram, redraw this structure with **draw.io** (template: UML → Use Case).

---

## Verified

The Mermaid syntax in this section has been rendered with `@mermaid-js/mermaid-cli` (v12.2.0) and produces a valid PNG.

## How to preview

1. Open <https://mermaid.live> and paste the `mermaid` block above.
2. Or install the VS Code extension **Markdown Preview Mermaid Support** to preview this file directly.
3. Export: mermaid.live → `Actions` → `Download PNG / SVG`.

> **Vector version**: the same directory also contains `use-case.svg` (vector; stays sharp when zoomed or printed); `use-case.png` is kept as a preview thumbnail. The SVG is produced with `mmdc -i … -o use-case.svg`.

---

## v2 extensions (supplementary)

| Feature | Implementation | Requirement |
|---|---|---|
| Reading progress | `ReadingProgress` (one row per user per novel); "Continue reading" on the detail page | C5 |
| Rankings / recent updates | `/rankings/` (most popular / most viewed / top rated / most discussed / newest), `/recent/` | — |
| Tag, status, word-count filters | `Tag` M2M + `novel_list` filter parameters | — |
| Volume hierarchy | `Volume` model + create endpoint | C4 |
| Chapter drafts / scheduled publishing | `is_draft` / `scheduled_at` (evaluated at read time) | C6 |
| Table-of-contents page | `/novels/<pk>/toc/` (grouped by volume, anchor links) | — |
| Writing outline | `OutlineItem` + outline endpoint | — |
| Multi-level comments / likes / spoilers | `likes` M2M, `is_spoiler`, `parent` with unlimited depth | — |
| Follow authors | `Follow` | — |
| Notifications | `Notification` (database-polled, not pushed in real time; replies create one automatically) | — |
| Email verification | `Profile.email_verified` | — |
| Password reset | Django `PasswordResetView` | — |
| Content reports | `Report`; admin handles them in the admin panel | F2 |
| Read-only JSON API | `/api/novels/`, `/api/novels/<pk>/` (list) | — |
