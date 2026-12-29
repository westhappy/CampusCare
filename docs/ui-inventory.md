# UI inventory

This lists every screen, shared component and store in the Vue application in `frontend/src`. Update it in the same pull request as any change to a route, component or store.

## Source layout

| Folder | Contents |
|---|---|
| `views/` | One component per page |
| `components/` | Parts used inside a page |
| `router/` | Page addresses and the roles that may open them |
| `stores/` | Pinia stores for state shared between pages |
| `services/` | The Axios client |

`App.vue` holds the sign-in form, navigation and page frame. `campus.css` holds the shared styles and design values.

## Screens

Students, maintenance staff and administrators sign in on the same form. It appears at any address until the account signs in, so a shared link still opens the right page afterwards.

| Address | View | Who can open it | Purpose | API resources |
|---|---|---|---|---|
| Any, signed out | `App.vue` | Everyone | Sign in or create a student account | `login`, `register`, `me` |
| `/` | `Report.vue` for students, `Reports.vue` for the team | All roles | Report an issue, or see work orders | `categories`, `issues` |
| `/issues` | `Reports.vue` | All roles | Search, filter and page through reports | `issues`, `categories` |
| `/followed` | `Reports.vue` | All roles | The same list, limited to followed reports | `issues?following=1`, `categories` |
| `/issues/:id` | `Report.vue` | All roles, if the API allows the report | Details, history, repair actions, comments and rating | `issues/{id}` and its `status`, `comments`, `follow`, `feedback` |
| `/notifications` | `Inbox.vue` | All roles | Read notifications and mark them as read | `notifications` |
| `/profile` | `Profile.vue` | All roles | Edit account details | `me`, `departments` |
| `/dashboard` | `Dashboard.vue` | Staff, administrators | Repair figures and the priority queue | `dashboard` |
| `/operations` | `Operations.vue` | Administrators | Access roles, audit log and settings | `operations/accounts`, `operations/audit`, `operations/settings`, `departments` |
| `/students` | `Students.vue` | Administrators | Approve, disable and restore student accounts | `students` |
| `/directory` | `Directory.vue` | Administrators | Departments, service targets and categories | `directory`, `departments`, `categories`, `operations/settings` |
| Any other | `NotFound.vue` | All roles | Explain that the page does not exist | None |

Roles are set once, in `meta.roles` in `router/index.js`. The navigation and the page frame both read them. This controls what is shown. The API checks access again on every request.

## Components

| Component | Used by | Purpose |
|---|---|---|
| `AccessDenied.vue` | `App.vue` | Replaces a page that the current role may not open |
| `RepairJourney.vue` | `Report.vue` | Shows the six repair stages and the current step |
| `RepairPanel.vue` | `Report.vue` | Follow button, repair actions, assignment and comments |
| `Rating.vue` | `Report.vue` | Collects or shows the student's rating after resolution |

## Shared state

| Store | State | Used for |
|---|---|---|
| `stores/session.js` | `user` | The signed-in account, sign-in and sign-out |
| `stores/live.js` | `connected`, `revision`, `unread` | Connection status, the signal to fetch again, and the unread count |

Search text, filters and page numbers stay in the address, so Back and shared links work. Form drafts stay inside their component.

## Shared styles

| Element | Class | Notes |
|---|---|---|
| Page frame and navigation | `workspace`, `rail`, `workspace__link` | Side rail on wide screens, two-column menu at 900 px and below |
| Panel | `card` | Red and black lower edge |
| Search and filters | `finder`, `search-row` | Report lists |
| Report row | `ticket` | Number, title, location, status and link |
| Report form | `report-form` | Six columns, collapsing to one in narrow containers |
| Main, secondary and text buttons | `btn-success`, `btn-outline-success`, `btn-link` | Bootstrap classes restyled in red, black and white. At least 44 px high. |

## States to check on every data page

- Loading, with a visible message
- Error, with a message and a way to try again
- Empty, with a next step where one helps
- Restricted, through `AccessDenied.vue`
- Narrow, tablet and desktop widths without sideways scrolling
