# CampusCare data model

Each relationship below reads from parent to child. Optional references are marked with a question mark. Soft-deleting an issue retains its history. Database cascades only apply on a physical delete.

```mermaid
erDiagram
    departments o|--o{ users : membership
    users o|--o{ departments : heads
    categories ||--o{ issues : classifies
    departments o|--o{ issues : handles
    users ||--o{ issues : reports
    users o|--o{ issues : assigned
    issues ||--o{ issue_history : records
    users ||--o{ issue_history : changes
    issues ||--o{ comments : contains
    users ||--o{ comments : writes
    comments o|--o{ comments : replies
    issues ||--o{ attachments : includes
    users ||--o{ attachments : uploads
    users ||--o{ bookmarks : follows
    issues ||--o{ bookmarks : followed
    users ||--o{ feedback : rates
    issues ||--o{ feedback : receives
    users o|--o{ audit_logs : actor
    users ||..o{ notifications : polymorphic
    settings {
        bigint id PK
        string key UK
        text value
    }
```

| Table | Keys and lifecycle |
|---|---|
| users | Unique email. department_id? clears when the department is removed. |
| departments | Unique name. head_user_id? clears on user deletion. slas_hours defaults to 48 as in the brief. |
| categories | Unique name. Deactivation preserves existing references. |
| issues | reporter_id and category_id restrict deletion. assigned_to? and department_id? clear on deletion. Indexed by status, category, assignee, creation time and reporter on MySQL. |
| comments | issue_id cascades. user_id restricts deletion. parent_id? clears on deletion. Validate same-issue replies and internal visibility in the future comment service. |
| attachments | issue_id cascades. uploaded_by restricts deletion. Unique private file path. File cleanup needs a storage job. |
| bookmarks | Unique user and issue pair. Both keys cascade. |
| notifications | UUID primary key. Indexed by morph type, recipient ID and read timestamp. Application handles recipient cleanup. |
| feedback | Unique issue and user pair. Rating 1 through 5. Issue removal cascades, author removal is restricted. |
| settings | Unique key with a value and optional description. No foreign keys. |
| audit_logs | user_id? clears on deletion. The action and details remain. |
| issue_history | issue_id cascades and changed_by restricts actor deletion. Initial old_status is null. |

Sanctum adds personal_access_tokens outside the twelve core tables. Seed data uses example.invalid accounts with generated passwords. Use the separate student creation command for interactive tests.

## Assignment targets

Migration 000003 adds nullable issues.target_hours. New assignments copy departments.slas_hours at assignment time. For pre-existing assignments, the migration uses the department target available at migration time. This is an approximation if past targets changed. Unassigned issues have no target. The application setting campus.default_sla provides the initial target for newly created departments.

## Browser session invalidation

Migration 000004 adds users.session_version, an internal unsigned counter with a default of zero. Disable and administrative role changes advance it in the same transaction as the account update. A later restore keeps that value. The browser session retains the value from login and the API rejects earlier sessions on the next protected request. This field is hidden in serialized user data. Run migrations before serving the updated application.
